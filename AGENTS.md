# Fab7 marketplace

The plugins, harness files and team templates that Weft and RingFrame read. It holds data, not application code, and it lands on people's machines
as it is.

## Layout

| Path | What it is |
| --- | --- |
| `products/weft/harnesses/` | What Weft knows of each harness: how to start it, what it speaks, what it does not report |
| `products/weft/weaves/` | Team templates |
| `products/weft/tools/` | The tunnels Weft can use |
| `products/ringframe/plugins/` | The `rf` plugin, one folder per harness |
| `products/ringframe/config/` | RingFrame's harness profiles |
| `products/ringframe/bundle.toml` | Which schema each part is written in |

## Rules

- **A harness's difference belongs here,** as data any harness could state. If the code cannot read it yet, extend the schema. Never add a special case in Weft.
- **State only what the harness does.** Check its documentation or a captured event. Write what it does not report under `gaps`.
- **Change all four** (Claude Code, Codex, Antigravity, Grok Build), or say why one does not need it.
- **Compatibility is by schema, not version.** A change an existing reader cannot read is a new schema in `bundle.toml`. Never add a minimum version.
- **Grant nothing.** No permission in a plugin, skill or agent file.
- **A hook never blocks and always exits 0,** on bad input too.
- **`config/` is copied as it is** to `~/.fab7/rf/config/`. Never edit that copy.
- **A rule goes in the agent file or the team it is for,** once a measurement has shown that it helps. A rule not yet measured is not kept here.
- **`config/deltas/` stays empty:** Weft v0.9.0 and v0.9.1 refuse a configuration without the folder.

## Check a change

```sh
python3 .github/scripts/hooks_match_signal.py        # the plugins' hooks match the harness files
python3 .github/scripts/test_hooks_match_signal.py
python3 .github/scripts/templates_match_skill.py     # the team templates are what the weave skill says
python3 .github/scripts/test_templates_match_skill.py
```

`.github/workflows/check.yml` runs these and the rest. To try a change in Weft, use `bin/reinstall-local --plugin --force` from the
[weft](https://github.com/fab7hq/weft) repository, then start a new session. A running session keeps the plugin it began with.

## Releases

One tag, `vX.Y.Z`, covers everything here. Change a plugin's `version` only when releasing. Release this repository before a Weft that needs it.
