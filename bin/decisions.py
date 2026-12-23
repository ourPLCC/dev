#!/usr/bin/env python3
"""Keep the ourPLCC Decisions project complete.

Standard library only. Reads its token from GH_TOKEN. Adds every open issue
in a non-archived ourPLCC repo to the project, reports setup problems, and
stamps the project's description with the time it last ran.
"""
import collections
import json
import urllib.request

ORG = "ourPLCC"
PROJECT_NUMBER = 2
LABELS = ("approved", "no-approval-needed")
MISSING_QUERY = f"org:{ORG} is:issue is:open archived:false -project:{ORG}/{PROJECT_NUMBER}"
STUCK_QUERY = f"org:{ORG} is:issue is:open archived:true project:{ORG}/{PROJECT_NUMBER}"
GRAPHQL_URL = "https://api.github.com/graphql"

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
    with urlopen(request) as response:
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
    """Add each issue to the project; return a finding for each that failed."""
    findings = []
    for issue in issues:
        try:
            api(ADD_MUTATION, {"projectId": project, "contentId": issue.id})
        except GraphQLError as error:
            findings.append(f"could not add {issue.url}: {error}")
    return findings
