# Resume after an interruption

The owner runs `scripts/start.sh` and says "kontynuuj". No repair is asked of
the owner.

1. `git fetch`. Read `execution/events.jsonl` and the board.
2. Compare with git: branches, worktrees, pushed commits. **Where the record and
   git disagree, git wins** — append an event that says what is true.
3. A merge on local `main` that was not pushed: test it; push if it passes,
   otherwise `git reset --keep HEAD~1`.
4. Uncommitted work in a task's worktree: review it, commit what is sound.
5. Go on from the last push. At worst delete the task branch and its worktree
   and redo the task.
