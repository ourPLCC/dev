#!/usr/bin/env python3
"""Keep the ourPLCC Decisions project complete.

Standard library only. Reads its token from GH_TOKEN. Adds every open issue
in a non-archived ourPLCC repo to the project, reports setup problems, and
stamps the project's description with the time it last ran.
"""
import argparse
import collections
import io
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

ORG = "ourPLCC"
PROJECT_NUMBER = 2
LABELS = ("approved", "no-approval-needed")
MISSING_QUERY = f"org:{ORG} is:issue is:open archived:false -project:{ORG}/{PROJECT_NUMBER}"
STUCK_QUERY = f"org:{ORG} is:issue is:open archived:true project:{ORG}/{PROJECT_NUMBER}"
GRAPHQL_URL = "https://api.github.com/graphql"
TIMEOUT_SECONDS = 30
DESCRIPTION = ("Every ourPLCC issue that needs decisions, and whether the leads have approved it. "
               "How this works: see the README in Project details "
               f"(https://github.com/orgs/{ORG}/projects/{PROJECT_NUMBER}?pane=info). "
               "Last checked by ourPLCC Decisions bot: {:%Y-%m-%d %H:%M} UTC")

Issue = collections.namedtuple("Issue", "id url")


class GraphQLError(Exception):
    pass


def graphql(token, query, variables=None, *, urlopen=urllib.request.urlopen):
    """Run one GraphQL request and return its data; raise GraphQLError on errors."""
    request = urllib.request.Request(
        GRAPHQL_URL,
        data=json.dumps({"query": query, "variables": variables or {}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        body = json.load(response)
    if body.get("errors"):
        raise GraphQLError("; ".join(e.get("message", str(e)) for e in body["errors"]))
    if not body.get("data"):
        raise GraphQLError("response has no data")
    return body["data"]


PROJECT_QUERY = """
query($org: String!, $number: Int!) {
  organization(login: $org) { projectV2(number: $number) { id } }
}"""

SEARCH_QUERY = """
query($q: String!, $after: String) {
  search(type: ISSUE, query: $q, first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { ... on Issue { id url } }
  }
}"""

ADD_MUTATION = """
mutation($projectId: ID!, $contentId: ID!) {
  addProjectV2ItemById(input: {projectId: $projectId, contentId: $contentId}) { item { id } }
}"""


REPOS_QUERY = """
query($org: String!, $after: String) {
  organization(login: $org) {
    repositories(first: 100, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes {
        name isArchived hasIssuesEnabled
        approved: label(name: "approved") { id }
        exempt: label(name: "no-approval-needed") { id }
      }
    }
  }
}"""

# The alias REPOS_QUERY gives each of LABELS.
LABEL_ALIASES = {"approved": "approved", "no-approval-needed": "exempt"}


def project_id(api):
    data = api(PROJECT_QUERY, {"org": ORG, "number": PROJECT_NUMBER})
    return data["organization"]["projectV2"]["id"]


def search_issues(api, query):
    """Every issue the search finds, following pages."""
    issues, after = [], None
    while True:
        page = api(SEARCH_QUERY, {"q": query, "after": after})["search"]
        issues += [Issue(n["id"], n["url"]) for n in page["nodes"] if n]
        if not page["pageInfo"]["hasNextPage"]:
            return issues
        after = page["pageInfo"]["endCursor"]


def missing_labels(api):
    """A finding for each decision label missing from a covered repo."""
    repos, after = [], None
    while True:
        page = api(REPOS_QUERY, {"org": ORG, "after": after})["organization"]["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    findings = []
    for repo in sorted(repos, key=lambda r: r["name"]):
        if repo["isArchived"] or not repo["hasIssuesEnabled"]:
            continue
        findings += [f"{repo['name']} is missing the {label} label"
                     for label in LABELS if not repo[LABEL_ALIASES[label]]]
    return findings


def stuck_in_archived(api):
    """A finding for each open issue on the project from an archived repo."""
    return [f"{issue.url} is open in an archived repo"
            for issue in search_issues(api, STUCK_QUERY)]


def add_items(api, project, issues):
    """Add each issue to the project; return (issues added, a finding per failure)."""
    added, findings = [], []
    for issue in issues:
        try:
            api(ADD_MUTATION, {"projectId": project, "contentId": issue.id})
            added.append(issue)
        except GraphQLError as error:
            findings.append(f"could not add {issue.url}: {error}")
    return added, findings


UPDATE_MUTATION = """
mutation($projectId: ID!, $shortDescription: String!) {
  updateProjectV2(input: {projectId: $projectId, shortDescription: $shortDescription}) {
    projectV2 { id }
  }
}"""


def description(now):
    return DESCRIPTION.format(now.astimezone(timezone.utc))


def set_description(api, project, text):
    api(UPDATE_MUTATION, {"projectId": project, "shortDescription": text})


def run(api, *, dry_run, now, out):
    """Add missing issues, run the health checks, stamp the description.

    Returns 1 if anything was found that needs a person, else 0.
    """
    project = project_id(api)
    missing = search_issues(api, MISSING_QUERY)
    added, findings = (missing, []) if dry_run else add_items(api, project, missing)
    findings += missing_labels(api) + stuck_in_archived(api)
    text = description(now)
    if not dry_run:
        set_description(api, project, text)

    out.write(f"## {'Would add' if dry_run else 'Added'} {len(added)} issues\n\n")
    out.writelines(f"- {issue.url}\n" for issue in added)
    if findings:
        out.write("\n## Findings\n\n")
        out.writelines(f"- {finding}\n" for finding in findings)
    out.write(f"\n## {'Would set the description' if dry_run else 'Description'}\n\n{text}\n")
    return 1 if findings else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true",
                        help="print what would be added and reported; write nothing")
    args = parser.parse_args(argv)
    token = os.environ.get("GH_TOKEN")
    if not token:
        print("decisions.py: GH_TOKEN is not set", file=sys.stderr)
        return 2
    out = io.StringIO()
    status = run(lambda q, v: graphql(token, q, v), dry_run=args.dry_run,
                 now=datetime.now(timezone.utc), out=out)
    sys.stdout.write(out.getvalue())
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write(out.getvalue())
    return status


if __name__ == "__main__":
    sys.exit(main())
