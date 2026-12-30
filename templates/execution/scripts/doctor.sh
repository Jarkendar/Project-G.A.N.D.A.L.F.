#!/usr/bin/env bash
# Checks before a session. A FAIL stops scripts/start.sh; a WARN does not.
set -u
cd "$(dirname "$0")/.." || exit 1

failed=0
fail() { echo "FAIL  $*"; failed=1; }
warn() { echo "WARN  $*"; }

for tool in git python3 claude ssh-agent ssh-add; do
  command -v "$tool" >/dev/null || fail "$tool is not installed"
done

git config user.name >/dev/null || fail "git user.name is not set"
git config user.email >/dev/null || fail "git user.email is not set"
[ "$(git config core.hooksPath)" = "githooks" ] || fail "core.hooksPath is not 'githooks' (run scripts/start.sh)"
[ -x githooks/pre-push ] || fail "githooks/pre-push is not executable"
id -nG | grep -qwE 'sudo|wheel' && warn "this user can use sudo"
command -v gh >/dev/null && gh auth status >/dev/null 2>&1 && warn "this user is logged in to gh"
[ -e .claude/settings.local.json ] && warn ".claude/settings.local.json exists — it may widen permissions"

# The protective files as the seed commit wrote them (team/limits.json is the
# owner's to tune, so it is left out).
protected=(CLAUDE.md .claude/settings.json .claude/hooks githooks scripts/start.sh scripts/doctor.sh
  .claude/agents/lead.md .claude/agents/implementer.md .claude/agents/tester.md
  .claude/agents/reviewer.md .claude/agents/scribe.md
  team/definition-of-done.md team/git-rules.md team/change-request.md team/resume.md)
seed=$(git log --diff-filter=A --format=%H -- .claude/settings.json | tail -n 1)
if [ -z "$seed" ]; then
  fail "no commit added .claude/settings.json"
else
  changed=$({ git diff --name-only "$seed" -- "${protected[@]}"
    git ls-files --others -- .claude/hooks githooks; } | grep -v '__pycache__')
  [ -n "$changed" ] && fail "protective files differ from the seed commit: $(echo "$changed" | tr '\n' ' ')"
fi

[ "$failed" = 0 ] && echo "OK    the repository is ready (see environment/requirements.md for the SDK)"
exit "$failed"
