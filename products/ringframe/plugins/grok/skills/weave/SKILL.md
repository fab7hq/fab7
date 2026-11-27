---
name: weave
description: Set up a Weft weave, a team of agents for one kind of work, from what the person says; then check it until it passes.
---

A weave is a team of agents in `.fab7/weaves/<name>/` of this repository: `weave.md` (the lead's playbook) and
`agents/<agent>.md` (one file per agent), each YAML frontmatter then the person's words. Weft runs it; the person
judges and decides.

1. Ask the person what the team should do, in their words. If a template fits, show it:
   `weft weave new <name> --template software-delivery` or `--template research` prints the files it would
   write; for one agent that works on its own triggers, `weft weave new <name> --self`.
2. Write the files with `--yes` once the person says yes. Never overwrite a file: `new` refuses, and so do you.
3. Change the files as the person asks: each agent's `description` (how the lead picks it), `harness`, `repos`,
   `route`, `skills` and `rules`; the lead's purpose, what counts as a work item, when one is done, and when to
   ask the person. `dial`, `bounds` and `needs_me` are the person's: write them only as they say.
4. Run `weft weave check <name>` and fix each problem it names, with the fix it gives, until it says `"ok": true`.
5. Tell the person they can try it with `weft weave test <name>` and start it with `weft weave start <name>`.
