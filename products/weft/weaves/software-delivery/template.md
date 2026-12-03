# Software delivery

A team that takes issues from a board to a reviewed change in DEV: a lead hands out the work, a builder plans and
builds in a worktree of its own, a reviewer with a clean context reads the change, then the builder merges it. The team runs on its own: the lead decides each step,
and you Eval and Seal what it says is ready.

Asks you:
- the harness of each agent (`defaults: harness:` in `team.md`, or `execution: harness:` in an agent's file);
- the command that prints the board's open issues, one a line (`watch:` in `team.md`, run in this repo).
