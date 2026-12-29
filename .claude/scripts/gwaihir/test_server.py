#!/usr/bin/env python3
# Cases for Gwaihir's server, on a fake GitHub — no network, never the real
# token (TOKEN_PATH points into a temporary folder).
#
#   python3 .claude/scripts/gwaihir/test_server.py
#
# The server needs the MCP SDK, which lives in the Gimli venv: run from another
# Python, the test starts itself again under that one.

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, "..", "gimli", ".venv", "bin", "python")

try:
    import mcp  # noqa: F401
except ImportError:
    if os.path.exists(VENV) and not os.environ.get("GWAIHIR_TEST_REEXEC"):
        os.environ["GWAIHIR_TEST_REEXEC"] = "1"
        os.execv(VENV, [VENV, *sys.argv])
    raise

import asyncio
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, HERE)
import mcp_server as gw  # noqa: E402

TOKEN = "github_pat_TEST123"


class FakeGitHub:
    """Stands in for the opener: records every request, answers by (method, path)."""

    def __init__(self):
        self.sent = []
        self.answers = {("GET", "/user"): {"login": "owner"}}

    def open(self, req, timeout=None):
        path = urlsplit(req.full_url).path
        body = json.loads(req.data) if req.data else None
        self.sent.append((req.get_method(), path, body, req))
        answer = self.answers.get((req.get_method(), path), 404)
        if isinstance(answer, int):
            raise urllib.error.HTTPError(req.full_url, answer, "x", {}, io.BytesIO(b'{"message": "no"}'))
        return io.BytesIO(json.dumps(answer).encode())


class Gwaihir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.saved = gw.TOKEN_PATH, gw._opener
        gw.TOKEN_PATH = Path(self.tmp.name) / "github.token"
        gw.TOKEN_PATH.write_text(TOKEN + "\n")
        gw._opener = self.hub = FakeGitHub()
        gw._logins.clear()

    def tearDown(self):
        gw.TOKEN_PATH, gw._opener = self.saved
        self.tmp.cleanup()

    def writes(self):
        return [(m, p, b) for m, p, b, _ in self.hub.sent if m != "GET"]

    def test_tool_list(self):
        names = {t.name for t in asyncio.run(gw.server.list_tools())}
        self.assertEqual(names, {
            "list_repos", "get_repo", "list_branches", "read_path", "list_issues", "get_issue",
            "list_pull_requests", "get_pull_request", "create_repository", "create_pull_request",
            "reply_to_pr_comment"})

    def test_no_token(self):
        gw.TOKEN_PATH.unlink()
        for reply in (gw.list_repos(), gw.get_repo("a"), gw.create_repository("a"),
                      gw.reply_to_pr_comment("a", 1, "hi")):
            self.assertIn("no GitHub token", reply)
        self.assertEqual(self.hub.sent, [])

    def test_bad_token_is_not_echoed(self):
        gw.TOKEN_PATH.write_text("secret one\nsecret two\n")
        reply = gw.list_repos()
        self.assertIn("single token", reply)
        self.assertNotIn("secret", reply)
        self.assertEqual(self.hub.sent, [])

    def test_no_route_to_merge_delete_or_settings(self):
        for method, path in (("PUT", "/repos/owner/a/pulls/1/merge"), ("POST", "/repos/owner/a/merges"),
                             ("DELETE", "/repos/owner/a"), ("PATCH", "/repos/owner/a"),
                             ("POST", "/repos/owner/a/git/refs"), ("GET", "/repos/owner/a/actions/secrets")):
            with self.assertRaises(gw.Refused):
                gw._request(method, path)
        self.assertEqual(self.hub.sent, [])

    def test_repository_is_private(self):
        self.hub.answers[("POST", "/user/repos")] = {
            "full_name": "owner/a", "private": True, "html_url": "u"}
        self.assertIn("created owner/a", gw.create_repository("a", "d"))
        self.assertEqual(self.writes(), [("POST", "/user/repos",
                         {"name": "a", "description": "d", "private": True, "auto_init": True})])

    def test_names_that_reach_elsewhere(self):
        for name in ("other/repo", "..", ".", "a?x=1", ""):
            self.assertIn("not a repository name", gw.get_repo(name))
        self.assertIn("not a path", gw.read_path("a", "docs/../../x"))
        self.assertIn("branch names", gw.create_pull_request("a", "other:main", "main", "t"))
        self.assertEqual(self.writes(), [])

    def test_issue_is_not_answered(self):
        reply = gw.reply_to_pr_comment("a", 7, "hi")
        self.assertIn("not a pull request", reply)
        self.assertEqual(self.writes(), [])

    def test_replies(self):
        self.hub.answers[("GET", "/repos/owner/a/pulls/7")] = {"number": 7}
        for path in ("/repos/owner/a/issues/7/comments", "/repos/owner/a/pulls/7/comments/99/replies"):
            self.hub.answers[("POST", path)] = {"html_url": "u"}
        self.assertIn("replied", gw.reply_to_pr_comment("a", 7, "hi"))
        self.assertIn("replied", gw.reply_to_pr_comment("a", 7, "hi", 99))
        self.assertEqual([p for _, p, _ in self.writes()],
                         ["/repos/owner/a/issues/7/comments", "/repos/owner/a/pulls/7/comments/99/replies"])

    def test_redirect_is_not_followed(self):
        self.hub.answers[("GET", "/repos/owner/a")] = 301
        self.assertIn("not followed", gw.get_repo("a"))
        self.assertIsNone(gw._NoRedirect().redirect_request(None, None, 301, "", {}, "https://x"))

    def test_rejected_token(self):
        self.hub.answers[("GET", "/user")] = 401
        reply = gw.list_issues("a")
        self.assertIn("rejected the token", reply)
        self.assertNotIn(TOKEN, reply)

    def test_read_file(self):
        self.hub.answers[("GET", "/repos/owner/a/contents/d/f%20g.md")] = {
            "type": "file", "encoding": "base64", "path": "d/f g.md", "size": 2, "content": "aGk=\n"}
        self.assertEqual(gw.read_path("a", "d/f g.md"), "# d/f g.md\nhi")
        self.assertEqual(self.hub.sent[-1][3].get_header("Authorization"), f"Bearer {TOKEN}")


if __name__ == "__main__":
    unittest.main()
