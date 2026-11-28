---
name: weave
description: Set up a Weft weave, a team of agents for one kind of work, from what the person says; then try it with a trial round and change it on their word until it works.
---

A weave is a team of agents in `.fab7/weaves/<name>/` of this repository: `team.md` (the team, then the person's
need in their words) and `agents/<agent>.md` (one file per agent, the lead included: its settings, then its
prompt). Each file is YAML frontmatter, then words. Weft runs it; the person judges and decides.

1. Ask the person what the team should do, in their words. If a template fits, show it:
   `weft weave new <name> --template software-delivery` or `--template research` prints the files it would
   write; for one agent that works on its own triggers, `weft weave new <name> --self`.
2. Write the files with `--yes` once the person says yes. Never overwrite a file: `new` refuses, and so do you.
3. Change the files as the person asks:
   - `team.md`: `does` (one line), `on` (triggers), `defaults` (`harness`, `model`, `effort`, `skills` for every
     agent that sets none), `limits` (`agents_at_once`, `steps_per_item`, `silent_after`), and the need below.
   - each agent: `does` (how the lead picks it); `input` (`skills`, `tools`, `mcp`); `execution` (`harness`,
     `model`, `effort`, `route`, `repos`); `output` (`expect`, the result it hands back); its prompt below.
   - the lead is the one agent with `role: lead`, and its prompt is the playbook: what counts as a work item,
     when one is done, the priorities, when to ask the person. It takes no steps: no `route`, `repos` or
     `needs_me`. A team of one agent has no lead.
   - `you_decide`, `starts_work` and `needs_me` are the person's: write them only as they say.
   - Name no rules: RingFrame applies the project's and the person's rules to every step.
4. Run `weft weave check <name>` and fix each problem it names, with the fix it gives, until it says `"ok": true`.
   It checks the files' format and that each agent's app is installed, nothing else.
5. Run `weft weave test <name>`: the trial round gives each agent one read-only step, which waits for the person's
   Send, and runs each watch once. Show the person what each agent said.
6. Change the files only as the person says, from what the trial round showed: a skill, tool or MCP server an agent
   could not use is set up in that agent's own harness, by the person or as they say. Then check and test again.
   Repeat until the person is content, then tell them to start it with `weft weave start <name>`.
