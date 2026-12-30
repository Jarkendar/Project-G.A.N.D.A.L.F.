#!/usr/bin/env bash
# Starts a session as the coordinator, with this project's deploy key in an
# ssh-agent of its own. Key: ~/.ssh/deploy_<folder name>, or DEPLOY_KEY=<path>.
set -eu
cd "$(dirname "$0")/.."

key=${DEPLOY_KEY:-$HOME/.ssh/deploy_$(basename "$PWD")}
[ -f "$key" ] || { echo "no deploy key at $key — see docs/setup-linux.md" >&2; exit 1; }

git config core.hooksPath githooks
git config merge.ff false
git config core.sshCommand "ssh -i '$key' -o IdentitiesOnly=yes"

scripts/doctor.sh

eval "$(ssh-agent -s)" >/dev/null
trap 'ssh-agent -k >/dev/null' EXIT
ssh-add "$key"

claude "$@"
