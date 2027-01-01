# Git rules

- A branch per task, `task/T<n>-<slug>`, in the worktree `.worktrees/T<n>`.
- Conventional Commits: `feat: …`, `fix: …`, `test: …`, `docs: …`.
- Every commit is pushed.
- One merge per task, after test and review:
  `git merge --no-ff task/T<n>-<slug> -m "merge(T<n>): <title>"`.
- State and journal (`execution/`, `planning/`) are committed on `main` only.
- Never a forced push, never `--no-verify`, never delete `main`.
- A task branch of this team may be deleted and its task redone.
