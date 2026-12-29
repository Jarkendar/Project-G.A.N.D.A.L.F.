# Project kickoff — from an MVP description to a building team

**Status: plan v4 approved by the owner on 2026-12-29. Not started** — nothing
below exists yet.

**How to use this file.** It is self-contained: a fresh session and a fresh
A.U.L.E. can work from it without the planning conversation. Implement it on
branch `feat/project-kickoff`, off an up-to-date `main`, in the four commits of
§ 9. The approval covers §§ 1–10; anything outside them needs a new plan. Items
in § 11 are still to be confirmed with the owner.

## 1. Goal and flow

A project whose MVP is worked out goes from this system into a new repository
that a team of agents builds on a stronger Linux computer. Git is the only
handoff: the new repository knows nothing about G.A.N.D.A.L.F.

1. The owner says the project is ready ("projekt dopracowany, zaczynamy").
   Círdan asks what is missing and shows the MVP contract, the tasks and the
   standards in full; the owner edits and approves.
2. Gwaihir creates a **private** repository and pushes **one commit straight to
   `main`** with everything needed to start.
3. On the Linux computer the owner creates a key, adds it as a deploy key,
   clones the repository and runs `scripts/start.sh`. The session starts as the
   coordinator.
4. The coordinator does the tasks **one at a time** and merges into `main`
   itself.

The planned pilot is a new repository (none exists for it yet): a thin slice
without UI, three tasks.

## 2. A task is a loop

- On the task's branch: implement, test and review, repeated in any order as
  often as needed. Every commit is pushed.
- **One merge at the end**, then a test on `main`, then the push. If that test
  fails, the merge is undone locally (it was not pushed) and the loop goes on.
- Done criteria live in three places:
  - `team/definition-of-done.md` (from the template): build, tests, lint,
    reviewer's approval, scribe entry;
  - `contract/standards.md` (code standards for the project's technology);
  - `planning/tasks.md` (criteria of each task).
- The coordinator does not change criteria, MVP scope or the approved
  architecture without the owner: it files a Change Request (problem, why the
  current state is not enough, proposal, rationale, consequences). It may
  reorder and split tasks and choose implementation details.
- **The 3-attempts limit does not count loop rounds.** It stops a task after
  **3 consecutive rounds on the same problem** without progress. A second
  ceiling: 10 rounds per task. After either, the task is marked blocked and the
  owner is asked.

## 3. Board and resume

- Source of truth: `planning/tasks.md` and `execution/events.jsonl`
  (append-only). `scripts/board.py` generates **both** `execution/board.md` (for
  analysis) and `execution/board.canvas` (Obsidian Canvas, for reading), so they
  cannot disagree. Hand edits to either are overwritten. The owner reads them in
  his own clone after `git pull`.
- The board shows, per task: phase (to do, implementing, testing, review,
  fixes, merge, done, blocked), branch, last pushed commit, agent, attempt,
  next step.
- Code is written in a separate git worktree inside the repository; state and
  journal are committed only on `main`, so deleting a task branch loses neither.
  State is pushed before each phase.
- After an interruption (token limit, crash): `start.sh`, then "kontynuuj". The
  coordinator compares the state with git (git wins) and goes on from the last
  push, with no repair by the owner. At worst it deletes the task branch and
  redoes the task. Deleting its own task branches is allowed.
- No outside influence through GitHub issues in v1.

## 4. The scribe (mandatory)

`execution/journal/journal.md`, two kinds of entry:

- **problem**, in detail: what happened, who hit it, what was tried, who solved
  it and how (or "unresolved"), the lesson for later projects;
- **went smoothly**, one line per task.

Single steps are not logged. A problem is written when it happens, not at the
end of the task. A hook before push refuses a task merge without an entry.
Analysing journals is a later, separate agent or skill; for now Gwaihir can
read the file for the owner. The format is fixed so that it is easy to analyse
and to carry back.

## 5. Keys and isolation on the Linux computer

Recommended (see § 11): a separate Linux user (for example `builder`), without
`sudo` and without a `gh` login, the owner's home directory closed to it
(`chmod 700`). That user holds the clone and this project's **write deploy
key**, protected by a passphrase; `start.sh` loads it into a dedicated
`ssh-agent`. One key per project.

| Option | What stays open |
|---|---|
| Key in a sibling folder, owner's account | The session has the whole account: other keys, `gh`, files. |
| **`builder` user (recommended)** | The session can use this project's key (force-push and pushing to `main` included), read everything `builder` can, including other projects' code, and has full network. Other projects' keys are protected by their passphrase only while they are **not** loaded (see below). |
| Docker | Stronger isolation; too much for the pilot. |

**Correction to the approved text of v4:** the passphrase does not protect
another project's key if that key is loaded in an `ssh-agent` on the `builder`
account at the same time (same user). Work on one project at a time, or accept
the risk.

Cost: creating the user once, a separate Claude Code login, access to the
project's SDK (Android for the pilot) for that user.

A how-to for the account was written separately, in
`brain/knowledge/reports/2026-12-29_konto-builder-instrukcja.md`.

## 6. Guards in the new repository

- **GitHub does not protect `main`** in the pilot (the owner's decision).
- Hooks and permission rules keep the file tools inside the repository (and the
  temp directory), and refuse force-push, deleting `main`, `gh`, and edits of
  the protective files. A git pre-push hook is the second guard.
- A new agent the coordinator wants to create needs the owner's approval.
  Task agents start no sub-agents of their own.
- This protects against mistakes, not against circumvention: a script, or
  `git push --no-verify`, gets past it. `doctor.sh` checks at start that the
  protective files match the first commit.
- Limits (one task at a time, rounds, attempts) are configurable.

## 7. What goes into the new repository

**Fixed template, `templates/execution/` in this repo** (not named `.claude`
there, so that no session here loads it):

- agents `lead` (coordinator), `implementer`, `tester`, `reviewer`, `scribe` —
  predefined archetypes; a project adds a short addendum to them instead of
  rewriting them;
- definition of done, git rules (a branch per task, Conventional Commits, merge
  after test and review, no force-push), Change Request, resume procedure;
- `.claude/settings.json`, hooks, `scripts/start.sh`, `scripts/doctor.sh`,
  `scripts/board.py`;
- instructions for creating the user and the key.

**Written per project by Círdan, `.md` only:** README, the contract (product,
architecture, acceptance, constraints and technology, `standards.md`),
`planning/tasks.md`, environment requirements, addenda to the archetypes. Facts
about the project only: nothing from `core/` or `current/`, and no assessment of
the owner from the dossier.

## 8. Delivery from this repo

- Círdan writes the project's files to `/tmp/gandalf-kickoff/<slug>-<time>/`
  after the owner's `y` to their full text (the existing `tmp:<subfolder>`
  place of the write guard covers it).
- Gwaihir's server gets two tools:
  - `preview_seed` (read-only) — file list, sizes and a digest of what would be
    pushed;
  - `push_seed` — one commit on `main`, **only** into a private repository that
    holds nothing but its initial README, so it works once per repository; it
    refuses if the digest no longer matches.
- The server composes the commit itself: permissions, hooks, scripts and agent
  frontmatter come **from the template on `main` of this repo**; Círdan's files
  add only Markdown content, and an addendum never reaches an agent's tool list.
- The repository is created with the existing `create_repository`.

The owner approves: Círdan's full text (`y`), then Gwaihir's plan and the
permission prompt for creating the repository and for the push. Inside the new
repository the coordinator commits, merges and pushes on its own.

## 9. Changes and commits

Items marked **[behaviour]** change how a system behaves; keep that mark in the
pull request.

1. **Template** — `templates/execution/**`, a new directory. **[behaviour]** the
   instructions and permissions of future teams.
2. **Delivery**
   - `.claude/scripts/gwaihir/mcp_server.py`, `test_server.py`, `README.md`:
     `preview_seed`, `push_seed`;
   - `.claude/settings.json` **[behaviour]**: `preview_seed` on `allow`,
     `push_seed` on `ask`.
3. **Agents**
   - `.claude/agents/cirdan.md` **[behaviour]**: task `start-projektu`;
   - `.claude/agents/gwaihir.md` **[behaviour]**: pushes the starting set;
   - `.claude/agents/gandalf.md` **[behaviour]**: the route "start a project".
4. **Documentation**
   - `.claude/rules/dev.md` **[behaviour]**: agent table; changes to the
     template are marked like changes to agents;
   - `IMPLEMENTATION.md`: the description, the deferred list (§ 10) and the
     reversal of two decisions of 2026-12-25 (a new repository holds only a
     README; pull requests only from branches already on GitHub).

**Out of scope:** existing repositories, parallel tasks, updating projects
already created, automatic restart, CI, an agent registry. `README.md` is not
touched.

**Risks:** hooks, resume and the `builder` user can only be checked on the
owner's computer. In the pilot, interrupt a session on purpose once.

## 10. Deferred to later projects

- **Protection of `main`.** Needs GitHub Pro (about 4 USD a month, confirm on
  the billing page). Setup: a write deploy key for pushing, plus a ruleset on
  `main` — require a pull request, restrict updates, block force-push and
  deletion, admin bypass for pull requests only; the deploy key not on the
  bypass list. For the agent to open pull requests itself it would need a
  fine-grained token with `Pull requests: write` and no `Contents: write`.
- **Sandbox** — introduce or test after a successful pilot.
- Docker, issues as input, analysis of the journals.

## 11. To confirm with the owner before implementing

- **The `builder` user: required or optional for the pilot?** v4 recommends it
  and was approved as a whole; before that the owner had raised that it might be
  more than the pilot needs.

## Implementation notes

Details from the planning that the approved text does not spell out. They fit
it; if one does not hold, say so to the owner.

- Template `templates/execution/claude/` is written as `.claude/` in the new
  repository; the server sets the executable bit on the scripts.
- The seeded `settings.json`: `"agent": "lead"`;
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`; `ask` on edits of
  `.claude/agents/**`; `deny` on reading the keys. The lead holds `Agent`
  without a type list, so that it can use an agent created mid-run.
- Server: it reads the template from `main` (not from whatever is checked out);
  staged paths are an allowlist (`README.md`, `contract/`, `planning/`,
  `environment/requirements.md`, `team/` addenda); no symlinks; a size limit;
  content that looks like a token is refused.
- The commit uses the Git Data API (tree, commit, then a non-forced ref update);
  an empty repository does not work with it, hence the initial README. The new
  `PATCH` route is for `main` of such a pristine repository only; the test that
  today refuses `POST …/git/refs` and the route list need a matching look.
- A change to the template later does not reach projects already created.

## Verified facts

From official documentation (code.claude.com/docs, docs.github.com), checked
2026-12-29. **Docs only, nothing tested live.**

- New agent files under `.claude/agents/` are picked up within seconds, without
  a restart (exceptions: `--add-dir` directories; before Claude Code v2.1.329,
  an agents directory created mid-session).
- A main-thread agent can start sub-agents, which can start further ones
  (default three layers; `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, 1 = no
  nesting). `Agent(type, …)` restricts only the main-thread agent.
- Project `allow` rules apply only after the folder is trusted; `deny` and `ask`
  apply regardless. `ask` prompts and `deny` blocks in every permission mode.
  Edit rules cover the built-in editing tools; a script run through Bash gets
  around them.
- Sandbox: supported on Linux, off by default; covers shell tools only; docs say
  it is not a security boundary. `ssh-agent` is blocked in it unless all unix
  sockets are opened, or `git` is excluded from the sandbox.
- Deploy keys: one repository, optional write, no expiry. The docs do not say
  whether they can force-push or delete branches — **assume they can**. REST or
  settings access is not stated (inferred: none).
- A fine-grained token with `Contents: write` can merge, delete branches, manage
  releases and force-push.
- Branch protection and rulesets are not available for private repositories on
  the Free plan.
- A commit to `main` through the Git Data API works once the README commit
  exists, with `Contents: write` (plus `Workflows` for `.github/workflows`).
