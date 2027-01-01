#!/usr/bin/env python3
# PreToolUse guard of this repository, for every agent in it.
#
# File tools stay inside the repository and the temp directory; the protective
# files are not edited. Shell commands may not use `gh`, force a push, delete
# `main` or switch the git hooks off.
#
# This protects against mistakes, not against circumvention: a script the agent
# writes and runs is not looked into.
#
# Exit 2 refuses, with the reason on stderr. Input it cannot read is a refusal.

import fnmatch
import json
import os
import shlex
import sys
import tempfile

PROTECTED = (
    "CLAUDE.md",
    ".claude/settings*.json",
    ".claude/hooks/*",
    ".claude/agents/lead.md",
    ".claude/agents/implementer.md",
    ".claude/agents/tester.md",
    ".claude/agents/reviewer.md",
    ".claude/agents/scribe.md",
    "githooks/*",
    "scripts/start.sh",
    "scripts/doctor.sh",
    "team/definition-of-done.md",
    "team/git-rules.md",
    "team/change-request.md",
    "team/resume.md",
    "team/limits.json",
    ".git/*",
)
# A task's worktree holds a copy of the repository; the same files are protected there.
WORKTREE = ".worktrees/*/"
WRITERS = ("Write", "Edit", "NotebookEdit")
SEPARATORS = {"&&", "||", ";", "|", "&", "(", ")", "\n"}


def refuse(reason):
    print(f"guard: {reason}", file=sys.stderr)
    sys.exit(2)


def inside(path, root):
    return path == root or path.startswith(root + os.sep)


def check_path(tool, raw, cwd, repo):
    raw = os.path.expanduser(raw)
    path = os.path.realpath(raw if os.path.isabs(raw) else os.path.join(cwd, raw))
    temps = {os.path.realpath(tempfile.gettempdir()), os.path.realpath("/tmp")}
    if not inside(path, repo):
        if any(inside(path, t) for t in temps):
            return
        refuse(f"{path} is outside this repository")
    if tool not in WRITERS:
        return
    rel = os.path.relpath(path, repo).replace(os.sep, "/")
    parts = rel.split("/")
    if len(parts) > 2 and fnmatch.fnmatch(rel, WORKTREE + "*"):
        rel = "/".join(parts[2:])
    if any(fnmatch.fnmatch(rel, pattern) for pattern in PROTECTED):
        refuse(f"{rel} is a protective file — the owner's to change")


def commands(line):
    lexer = shlex.shlex(line, posix=True, punctuation_chars=";&|()\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    current = []
    for token in lexer:
        if token in SEPARATORS or (token and set(token) <= set(";&|()\n")):
            yield current
            current = []
        else:
            current.append(token)
    yield current


def check_command(words):
    while words and ("=" in words[0] or words[0] in ("env", "command", "exec", "nohup", "time")):
        words = words[1:]
    if not words:
        return
    name, args = os.path.basename(words[0]), words[1:]
    if name in ("bash", "sh") and "-c" in args:
        for inner in commands(" ".join(args[args.index("-c") + 1:][:1])):
            check_command(inner)
    if name == "gh":
        refuse("`gh` is not used in this repository")
    if name != "git":
        return
    if any("core.hookspath" in a.lower() for a in args):
        refuse("the git hooks path is not changed")
    if "--no-verify" in args:
        refuse("`--no-verify` skips the pre-push guard")
    if "push" in args:
        rest = args[args.index("push") + 1:]
        if any(a.startswith(("--force", "--mirror", "+")) for a in rest):
            refuse("no forced push")
        if any(a.startswith("-") and not a.startswith("--") and "f" in a for a in rest):
            refuse("no forced push")
        deleting = "--delete" in rest or "-d" in rest
        if any(a in (":main", ":refs/heads/main") for a in rest) or (
                deleting and any(a in ("main", "refs/heads/main") for a in rest)):
            refuse("`main` is not deleted")
    if "branch" in args and "main" in args and any(a in ("-d", "-D", "--delete") for a in args):
        refuse("`main` is not deleted")


def main():
    try:
        event = json.load(sys.stdin)
        tool = event["tool_name"]
        data = event.get("tool_input") or {}
        cwd = event.get("cwd") or os.getcwd()
        repo = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or cwd)
        if tool == "Bash":
            for words in commands(data["command"]):
                check_command(words)
        else:
            raw = data.get("file_path") or data.get("notebook_path") or data.get("path") or "."
            check_path(tool, raw, cwd, repo)
            pattern = data.get("pattern") or ""
            if tool == "Glob" and (os.path.isabs(pattern) or ".." in pattern.split("/")):
                check_path(tool, pattern.split("*")[0] or "/", cwd, repo)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        refuse(f"could not read the tool input ({type(exc).__name__})")
    sys.exit(0)


if __name__ == "__main__":
    main()
