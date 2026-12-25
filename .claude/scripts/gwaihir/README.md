# G.W.A.I.H.I.R. — the GitHub server

`mcp_server.py` is an MCP server (stdio, `.mcp.json`) for the
[G.W.A.I.H.I.R. sub-agent](../../agents/gwaihir.md). It runs in the Gimli
server's venv and needs nothing beyond the MCP SDK.

## Tools

| Tool | Does |
|---|---|
| `list_repos`, `get_repo`, `list_branches`, `read_path` | repositories, branches, files |
| `list_issues`, `get_issue` | issues and their comments |
| `list_pull_requests`, `get_pull_request` | pull requests, reviews, comments, diffs |
| `create_repository` | a **private** repository with a README |
| `create_pull_request` | between two branches already on GitHub |
| `reply_to_pr_comment` | on a pull request only, never on a plain issue |

The three write tools are not on the allow list of `.claude/settings.json`, so
each call asks the owner for permission (unless the session skips prompts).

## Limits, and where they come from

No merge, delete, push or settings change; only repositories the token's user
owns; no redirects followed. `ROUTES` in the server is every request it can
send. These are the **server's** limits: the token can do more (merging needs
the same `Contents: write` as pushing, and `Administration: write` covers
deleting a repository and changing its visibility).

`.claude/settings.json` denies `Read` and `Edit` on `~/.config/gandalf/**` to
every agent. That covers Claude Code's file tools, not a script run from the
shell of a full session.

## Setup (the owner's)

1. Create a fine-grained personal access token. Repository access: "All
   repositories"; expiry: e.g. 90 days. Permissions: Metadata read, Contents
   read/write, Pull requests read/write, Issues read, Administration
   read/write. Nothing else — no Workflows.
2. Save it on the Pi, never paste it into a chat (the command waits, showing
   nothing: paste the token and press Enter):

   ```bash
   mkdir -p ~/.config/gandalf && (umask 077; read -rs T && printf '%s\n' "$T" > ~/.config/gandalf/github.token)
   ```

3. Start a new session and ask for the list of your repositories.

When the token expires, repeat steps 1 and 2; the server reads the file on
every call, so no restart is needed.

## Tests

```bash
python3 .claude/scripts/gwaihir/test_server.py
```

A fake GitHub and a temporary token file — no network.
