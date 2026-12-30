# Definition of done

A task is done when all of this holds:

1. The project builds.
2. All tests pass, the new ones included.
3. Lint passes.
4. The reviewer approved the last commit of the task branch.
5. The criteria of the task in `planning/tasks.md` are met, and the code follows
   `contract/standards.md`.
6. The scribe's entry for the task is in `execution/journal/journal.md`.
7. After the merge the tests pass on `main`, and `main` is pushed.

The commands for build, tests and lint are in `contract/standards.md`.
