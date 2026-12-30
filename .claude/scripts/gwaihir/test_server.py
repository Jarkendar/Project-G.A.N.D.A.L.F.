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
import subprocess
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
            "reply_to_pr_comment", "preview_seed", "push_seed"})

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
                             ("POST", "/repos/owner/a/git/refs"), ("GET", "/repos/owner/a/actions/secrets"),
                             ("PATCH", "/repos/owner/a/git/refs/heads/dev"),
                             ("DELETE", "/repos/owner/a/git/refs/heads/main")):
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


class Seed(Gwaihir.__base__):
    """preview_seed and push_seed: a throwaway repo stands in for this one, its
    `main` holding a small template. Temporary folders are made beside this file."""

    def setUp(self):
        Gwaihir.setUp(self)
        self.work = tempfile.TemporaryDirectory(dir=HERE)
        work = Path(self.work.name)
        self.saved_seed = gw.REPO_DIR, gw.KICKOFF_DIR
        gw.REPO_DIR, gw.KICKOFF_DIR = work / "gandalf", work / "kickoff"
        self.source = gw.KICKOFF_DIR / "app-1"
        for path in gw.REQUIRED:
            self.put(path, "## T1: first\n" if path == "planning/tasks.md" else "text\n")
        for path in ("claude/settings.json", "scripts/start.sh", "team/git-rules.md"):
            self.put(path, "from main\n", gw.REPO_DIR / "templates" / "execution")
        for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "t")):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                            "-c", "core.hooksPath=/dev/null", *args], cwd=gw.REPO_DIR, check=True,
                           capture_output=True)

    def tearDown(self):
        gw.REPO_DIR, gw.KICKOFF_DIR = self.saved_seed
        self.work.cleanup()
        Gwaihir.tearDown(self)

    writes = Gwaihir.writes

    def put(self, path, text, root=None):
        target = (root or self.source) / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def digest(self):
        return gw.preview_seed(str(self.source)).rsplit("digest: ", 1)[1]

    def pristine(self, private=True, parents=(), files=("README.md",), branches=("main",)):
        base = "/repos/owner/a"
        self.hub.answers.update({
            ("GET", base): {"private": private, "default_branch": "main", "full_name": "owner/a",
                            "html_url": "u"},
            ("GET", base + "/branches"): [{"name": b} for b in branches],
            ("GET", base + "/git/ref/heads/main"): {"object": {"sha": "aa1"}},
            ("GET", base + "/git/commits/aa1"): {"tree": {"sha": "bb2"}, "parents": list(parents)},
            ("GET", base + "/git/trees/bb2"): {"tree": [{"path": f, "type": "blob"} for f in files]},
            ("POST", base + "/git/trees"): {"sha": "cc3"},
            ("POST", base + "/git/commits"): {"sha": "dd4"},
            ("PATCH", base + "/git/refs/heads/main"): {},
        })

    def test_preview_sends_nothing(self):
        reply = gw.preview_seed(str(self.source))
        self.assertIn(".claude/settings.json · 10 B · template", reply)
        self.assertIn("scripts/start.sh · 10 B · template · executable", reply)
        self.assertIn("contract/product.md · 5 B · project", reply)
        self.assertEqual(self.hub.sent, [])

    def test_push(self):
        self.pristine()
        # The checked-out tree is not what is sent: `main` is.
        self.put("claude/settings.json", "edited\n", gw.REPO_DIR / "templates" / "execution")
        self.assertIn("seeded owner/a", gw.push_seed("a", str(self.source), self.digest()))
        tree, commit, ref = self.writes()
        sent = {e["path"]: e for e in tree[2]["tree"]}
        self.assertEqual(sent[".claude/settings.json"]["content"], "from main\n")
        self.assertEqual(commit[2]["parents"], ["aa1"])
        self.assertEqual(ref, ("PATCH", "/repos/owner/a/git/refs/heads/main", {"sha": "dd4", "force": False}))

    def test_only_a_pristine_private_repository(self):
        for change in ({"private": False}, {"parents": [{"sha": "0"}]}, {"files": ("README.md", "a.py")},
                       {"branches": ("main", "dev")}):
            self.pristine(**change)
            self.assertIn("refused", gw.push_seed("a", str(self.source), self.digest()), change)
        self.assertEqual(self.writes(), [])

    def test_stale_digest(self):
        self.pristine()
        digest = self.digest()
        self.put("contract/product.md", "other\n")
        self.assertIn("changed since the preview", gw.push_seed("a", str(self.source), digest))
        self.assertEqual(self.writes(), [])

    def test_refused_files(self):
        for path, text, reason in ((".claude/settings.json", "{}", "not a file a project adds"),
                                   ("scripts/x.sh", "x", "not a file a project adds"),
                                   ("team/git-rules.md", "x", "not a file a project adds"),
                                   ("team/addenda/other.md", "x", "not a file a project adds"),
                                   ("contract/x.md", "ghp_" + "a" * 36, "looks like a token"),
                                   ("contract/x.md", "a" * (gw.MAX_SEED_FILE + 1), "over")):
            self.put(path, text)
            self.assertIn(reason, gw.preview_seed(str(self.source)), path)
            (self.source / path).unlink()
        (self.source / "contract" / "link.md").symlink_to(self.source / "README.md")
        self.assertIn("symlink", gw.preview_seed(str(self.source)))
        (self.source / "contract" / "link.md").unlink()
        (self.source / "contract" / "standards.md").unlink()
        self.assertIn("missing: contract/standards.md", gw.preview_seed(str(self.source)))

    def test_folder_outside_kickoff(self):
        for source in (HERE, str(gw.KICKOFF_DIR), str(self.source) + "/../../gandalf"):
            self.assertIn("a folder under", gw.preview_seed(source), source)

    def test_the_real_template(self):
        gw.REPO_DIR, gw.TEMPLATE_REF = Path(HERE).parents[2], "HEAD"
        try:
            reply = gw.preview_seed(str(self.source))
        finally:
            gw.TEMPLATE_REF = "main"
        for path in (".claude/agents/lead.md", "githooks/pre-push · ", "scripts/board.py"):
            self.assertIn(path, reply)


if __name__ == "__main__":
    unittest.main()
