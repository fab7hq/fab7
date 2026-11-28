# Software delivery

A team that takes issues from a board to a reviewed change in DEV: a lead hands out the work, a builder plans and
builds, a reviewer with a clean context reads the change. Every step waits for your Send until you set
`you_decide: within_limits`.

Asks you:
- the harness of each agent (`defaults: harness:` in `team.md`, or `execution: harness:` in an agent's file);
- the command that prints the board's open issues, one a line (`watch:` in `team.md`, run in this repo).
