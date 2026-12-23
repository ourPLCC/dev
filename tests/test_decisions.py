import importlib.util
import io
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("decisions", ROOT / "bin" / "decisions.py")
decisions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(decisions)


def url(repo, number):
    return f"https://github.com/ourPLCC/{repo}/issues/{number}"


def search_page(*issues, cursor=None):
    """One page of search results; issues are (id, url) pairs or {} nodes."""
    nodes = [i if isinstance(i, dict) else {"id": i[0], "url": i[1]} for i in issues]
    return {"search": {"pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
                       "nodes": nodes}}


class FakeApi:
    """Stands in for api(query, variables) -> data.

    Queries are answered from canned responses keyed by kind ("search:<q>",
    "repositories", "project"), in order; a canned exception is raised.
    Mutations are recorded in self.mutations as (kind, variables).
    """

    def __init__(self):
        self.responses = {}
        self.fail_content = {}
        self.calls = []
        self.mutations = []

    def on(self, key, *responses):
        self.responses.setdefault(key, []).extend(responses)

    def __call__(self, query, variables=None):
        variables = dict(variables or {})
        self.calls.append((query, variables))
        if "addProjectV2ItemById" in query:
            self.mutations.append(("add", variables))
            if variables.get("contentId") in self.fail_content:
                raise decisions.GraphQLError(self.fail_content[variables["contentId"]])
            return {"addProjectV2ItemById": {"item": {"id": "item"}}}
        if "updateProjectV2" in query:
            self.mutations.append(("update", variables))
            return {"updateProjectV2": {"projectV2": {"id": variables.get("projectId")}}}
        if "search(" in query:
            key = "search:" + variables["q"]
        elif "repositories(" in query:
            key = "repositories"
        elif "projectV2(number" in query:
            key = "project"
        else:
            raise AssertionError(f"unexpected query: {query}")
        response = self.responses[key].pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class DecisionsApiTest(unittest.TestCase):
    def fake_urlopen(self, body):
        self.requests = []

        def urlopen(request):
            self.requests.append(request)
            return FakeResponse(json.dumps(body).encode())

        return urlopen

    def test_graphql_returns_data(self):
        urlopen = self.fake_urlopen({"data": {"x": 1}})
        self.assertEqual(decisions.graphql("t", "{ x }", urlopen=urlopen), {"x": 1})
        request = self.requests[0]
        self.assertEqual(request.full_url, "https://api.github.com/graphql")
        self.assertEqual(request.get_header("Authorization"), "Bearer t")
        self.assertEqual(json.loads(request.data), {"query": "{ x }", "variables": {}})

    def test_graphql_raises_on_errors_with_200(self):
        urlopen = self.fake_urlopen(
            {"data": None, "errors": [{"message": "Resource not accessible by integration"}]})
        with self.assertRaises(decisions.GraphQLError) as caught:
            decisions.graphql("t", "{ x }", urlopen=urlopen)
        self.assertIn("Resource not accessible by integration", str(caught.exception))

    def test_project_id(self):
        api = FakeApi()
        api.on("project", {"organization": {"projectV2": {"id": "P"}}})
        self.assertEqual(decisions.project_id(api), "P")

    def test_search_follows_pages(self):
        api = FakeApi()
        api.on("search:q", search_page(("I1", url("plcc", 1)), cursor="c1"),
               search_page(("I2", url("plcc", 2))))
        self.assertEqual(decisions.search_issues(api, "q"),
                         [decisions.Issue("I1", url("plcc", 1)), decisions.Issue("I2", url("plcc", 2))])
        self.assertEqual(api.calls[1][1]["after"], "c1")

    def test_search_skips_empty_nodes(self):
        api = FakeApi()
        api.on("search:q", search_page({}, ("I1", url("plcc", 1))))
        self.assertEqual(decisions.search_issues(api, "q"), [decisions.Issue("I1", url("plcc", 1))])

    def test_search_uses_the_missing_query(self):
        api = FakeApi()
        api.on("search:" + decisions.MISSING_QUERY, search_page())
        decisions.search_issues(api, decisions.MISSING_QUERY)
        self.assertEqual(api.calls[0][1]["q"],
                         "org:ourPLCC is:issue is:open archived:false -project:ourPLCC/2")

    def test_add_items_adds_each_issue(self):
        api = FakeApi()
        issues = [decisions.Issue("I1", url("plcc", 1)), decisions.Issue("I2", url("plcc", 2))]
        self.assertEqual(decisions.add_items(api, "P", issues), [])
        self.assertEqual(api.mutations, [("add", {"projectId": "P", "contentId": "I1"}),
                                         ("add", {"projectId": "P", "contentId": "I2"})])

    def test_add_items_continues_past_a_failure(self):
        api = FakeApi()
        api.fail_content["I1"] = "gone"
        issues = [decisions.Issue("I1", url("plcc", 1)), decisions.Issue("I2", url("plcc", 2))]
        self.assertEqual(decisions.add_items(api, "P", issues),
                         [f"could not add {url('plcc', 1)}: gone"])
        self.assertEqual([m[1]["contentId"] for m in api.mutations], ["I1", "I2"])


def repo(name, *, labels=(), archived=False, issues=True):
    return {"name": name, "isArchived": archived, "hasIssuesEnabled": issues,
            "approved": {"id": "L1"} if "approved" in labels else None,
            "exempt": {"id": "L2"} if "no-approval-needed" in labels else None}


def repos_page(*repos, cursor=None):
    return {"organization": {"repositories": {
        "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
        "nodes": list(repos)}}}


BOTH = ("approved", "no-approval-needed")


class HealthCheckTest(unittest.TestCase):
    def test_reports_each_missing_label(self):
        api = FakeApi()
        api.on("repositories", repos_page(repo("languages")))
        self.assertEqual(decisions.missing_labels(api),
                         ["languages is missing the approved label",
                          "languages is missing the no-approval-needed label"])

    def test_repo_with_both_labels_is_clean(self):
        api = FakeApi()
        api.on("repositories", repos_page(repo("plcc-ng", labels=BOTH)))
        self.assertEqual(decisions.missing_labels(api), [])

    def test_ignores_archived_and_issues_off_repos(self):
        api = FakeApi()
        api.on("repositories", repos_page(repo("plccp", archived=True), repo("dev", issues=False)))
        self.assertEqual(decisions.missing_labels(api), [])

    def test_repositories_follow_pages(self):
        api = FakeApi()
        api.on("repositories",
               repos_page(repo("plcc", labels=("no-approval-needed",)), cursor="c1"),
               repos_page(repo("languages", labels=("no-approval-needed",))))
        self.assertEqual(decisions.missing_labels(api),
                         ["languages is missing the approved label",
                          "plcc is missing the approved label"])
        self.assertEqual(api.calls[1][1]["after"], "c1")

    def test_stuck_in_archived(self):
        api = FakeApi()
        api.on("search:" + decisions.STUCK_QUERY, search_page(("I3", url("plccp", 3))))
        self.assertEqual(decisions.stuck_in_archived(api),
                         [f"{url('plccp', 3)} is open in an archived repo"])
        self.assertEqual(api.calls[0][1]["q"],
                         "org:ourPLCC is:issue is:open archived:true project:ourPLCC/2")


if __name__ == "__main__":
    unittest.main()
