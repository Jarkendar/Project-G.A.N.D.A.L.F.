#!/usr/bin/env python3
# Cases for the scripts of templates/execution: the guard, the pre-push hook and
# the board. Temporary folders are made beside this file and removed. This file
# is outside templates/execution, so it is not seeded into a new repository.
#
#   python3 templates/test_template.py

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "execution"
GUARD = TEMPLATE / "claude" / "hooks" / "guard.py"
PRE_PUSH = TEMPLATE / "githooks" / "pre-push"
ZERO = "0" * 40

spec = importlib.util.spec_from_file_location("board", TEMPLATE / "scripts" / "board.py")
board = importlib.util.module_from_spec(spec)
spec.loader.exec_module(board)


class Guard(unittest.TestCase):
    repo = "/srv/project"

    def run_guard(self, tool, **tool_input):
        event = {"tool_name": tool, "tool_input": tool_input, "cwd": self.repo}
        return subprocess.run([sys.executable, str(GUARD)], input=json.dumps(event), text=True,
                              capture_output=True, env={**os.environ, "CLAUDE_PROJECT_DIR": self.repo}).returncode

    def test_files(self):
        for tool, path in (("Write", "src/a.kt"), ("Read", "CLAUDE.md"), ("Write", "/tmp/x"),
                           ("Write", ".claude/agents/new.md"), ("Edit", ".worktrees/T1/src/a.kt")):
            self.assertEqual(self.run_guard(tool, file_path=path), 0, path)
        for tool, path in (("Read", "/etc/passwd"), ("Read", "~/.ssh/id"), ("Write", "../other/a"),
                           ("Edit", ".claude/settings.json"), ("Write", ".claude/hooks/x.py"),
                           ("Edit", ".claude/agents/lead.md"), ("Write", "githooks/pre-push"),
                           ("Edit", "team/definition-of-done.md"), ("Edit", ".worktrees/T1/CLAUDE.md"),
                           ("Write", ".git/config")):
            self.assertEqual(self.run_guard(tool, file_path=path), 2, path)

    def test_commands(self):
        for command in ("git push -u origin task/T1-x", "git push origin main", "git branch -D task/T1-x",
                        "git push origin --delete task/T1-x", "git commit -m 'no gh here'", "./gradlew test"):
            self.assertEqual(self.run_guard("Bash", command=command), 0, command)
        for command in ("git push -f origin main", "git push --force-with-lease", "git push origin +main",
                        "git push origin :main", "git push origin --delete main", "git branch -D main",
                        "git push --no-verify", "cd x && gh pr merge 1", "bash -c 'gh auth login'",
                        "git config core.hooksPath /dev/null"):
            self.assertEqual(self.run_guard("Bash", command=command), 2, command)

    def test_unreadable_input(self):
        done = subprocess.run([sys.executable, str(GUARD)], input="{", text=True, capture_output=True)
        self.assertEqual(done.returncode, 2)


class PrePush(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=HERE)
        self.dir = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.base = self.commit("a", "a", "feat: a")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                               "-c", "core.hooksPath=/dev/null", *args],
                              cwd=self.dir, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, name, text, message):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def merge(self, subject):
        self.git("switch", "-q", "-c", "task/T1-x")
        self.commit("b", "b", "feat: b")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "task/T1-x", "-m", subject)
        return self.git("rev-parse", "HEAD")

    def push(self, local, remote, ref="refs/heads/main"):
        return subprocess.run([sys.executable, str(PRE_PUSH)], cwd=self.dir, text=True, capture_output=True,
                              input=f"{ref} {local} {ref} {remote}\n").returncode

    def test_merge_needs_an_entry(self):
        self.assertEqual(self.push(self.merge("merge(T1): x"), self.base), 1)

    def test_merge_with_an_entry(self):
        self.commit("execution/journal/journal.md", "## 2027-01-02 T1 smooth\nok\n", "docs: journal")
        self.assertEqual(self.push(self.merge("merge(T1): x"), self.base), 0)

    def test_other_tasks_entry_is_not_enough(self):
        self.commit("execution/journal/journal.md", "## 2027-01-02 T10 smooth\nok\n", "docs: journal")
        self.assertEqual(self.push(self.merge("merge(T1): x"), self.base), 1)

    def test_unnamed_merge(self):
        self.assertEqual(self.push(self.merge("Merge branch 'task/T1-x'"), self.base), 1)

    def test_force_and_delete(self):
        head = self.commit("c", "c", "feat: c")
        self.assertEqual(self.push(head, self.base), 0)
        self.assertEqual(self.push(self.base, head), 1)
        self.assertEqual(self.push(ZERO, head), 1)
        self.assertEqual(self.push(ZERO, head, "refs/heads/task/T1-x"), 0)


class Board(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=HERE)
        self.root = Path(self.tmp.name)
        (self.root / "planning").mkdir()
        (self.root / "planning" / "tasks.md").write_text("# Tasks\n\n## T1: first\n\n## T2: a | b\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_both_files_agree(self):
        board.main(["event", "T1", "implementing", "--branch", "task/T1-first", "--agent", "implementer"],
                   root=self.root)
        board.main(["event", "T1", "testing", "--agent", "tester"], root=self.root)
        table = (self.root / "execution" / "board.md").read_text()
        self.assertIn("| T1 | first | testing | task/T1-first |  | tester |", table)
        self.assertIn("a \\| b | todo", table)
        nodes = {n["id"]: n for n in json.loads((self.root / "execution" / "board.canvas").read_text())["nodes"]}
        self.assertIn("agent: tester", nodes["T1"]["text"])
        self.assertEqual(nodes["T1"]["x"], nodes["phase-testing"]["x"] + 20)

    def test_refusals(self):
        with self.assertRaises(SystemExit):
            board.main(["event", "T9", "done"], root=self.root)
        (self.root / "execution").mkdir(exist_ok=True)
        (self.root / "execution" / "events.jsonl").write_text('{"task": "T1", "phase": "nap"}\n')
        with self.assertRaises(SystemExit):
            board.main([], root=self.root)


class Shell(unittest.TestCase):
    def test_syntax(self):
        for name in ("start.sh", "doctor.sh"):
            done = subprocess.run(["bash", "-n", str(TEMPLATE / "scripts" / name)], capture_output=True)
            self.assertEqual(done.returncode, 0, name)
        json.loads((TEMPLATE / "claude" / "settings.json").read_text())


if __name__ == "__main__":
    unittest.main()
