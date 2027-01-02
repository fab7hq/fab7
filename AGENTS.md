# Fab7 marketplace

The plugins and harness files that Weft and RingFrame read. It holds data, not application code, and it lands on people's machines
as it is.

Read [ARCHITECTURE.md](ARCHITECTURE.md) for the parts and how they work together, and [ENGINEERING.md](ENGINEERING.md) before changing a file.

## Layout

| Path | What it is |
| --- | --- |
| `products/weft/harnesses/` | What Weft knows of each harness: how to start it, what it speaks, what it does not report |
| `products/weft/steps/` | The rules of the four steps a person can pick for a message |
| `products/weft/tools/` | The tunnels Weft can use |
| `products/ringframe/plugins/` | The `rf` plugin, one folder per harness |
| `products/ringframe/config/` | RingFrame's harness profiles |
| `products/ringframe/bundle.toml` | Which schema each part is written in |
| `.github/parts.toml` | Every part Weft shows, and where each harness tells it |

## Rules

- **A harness's difference belongs here,** as data any harness could state. If the code cannot read it yet, extend the schema. Never add a special case in Weft.
- **State only what the harness does.** Check its documentation or a captured event. Write what it does not report in a comment beside the part it belongs to.
- **"It does not tell this" is a claim, and needs looking in five places:** its docs, its changelog, its own commands, its protocol and its
  hooks. Write what each said in `.github/parts.toml`, and raise it with the person. One harness that lacks what the others have is a
  reason to look again.
- **A gap fails the check.** What a harness tells and Weft does not read is fixed, or stays only by the person's own word, written in its
  line as `accepted`. Never write that for them.
- **Before raising `verified`,** look again at each of its lines there that is not where it is told, then raise `checked` with it. Read the new
  version for what it newly tells too: its changelog, its protocol's messages, its tools and its hooks. A new part gets a line for all four.
- **Change all four** (Claude Code, Codex, Antigravity, Grok Build), or say why one does not need it.
- **Compatibility is by schema, not version.** A change an existing reader cannot read is a new schema in `bundle.toml`. Never add a minimum version.
- **Grant nothing.** No permission in a plugin, skill or agent file.
- **A hook never blocks and always exits 0,** on bad input too.
- **`config/` is copied as it is** to `~/.fab7/rf/config/`. Never edit that copy.
- **No rules and no team templates** until a measurement has shown that they help. Those not yet measured are not kept here.
- **Release after a Weft newer than v0.9.1:** v0.9.0 and v0.9.1 refuse a release without `config/deltas/practices/`, and stay on fab7 v0.9.0.

## Check a change

```sh
python3 .github/scripts/hooks_match_signal.py        # the plugins' hooks match the harness files
python3 .github/scripts/test_hooks_match_signal.py
python3 .github/scripts/parts_told.py                 # every part Weft shows is told by every harness, or was looked for
python3 .github/scripts/test_parts_told.py
python3 .github/scripts/templates_match_skill.py     # every harness's weave skill is the same, and any team template is what it says
python3 .github/scripts/test_templates_match_skill.py
```

`.github/workflows/check.yml` runs these and the rest. To try a change in Weft, use `bin/reinstall-local --plugin --force` from the
[weft](https://github.com/fab7hq/weft) repository, then start a new session. A running session keeps the plugin it began with.

## Releases

One tag, `vX.Y.Z`, covers everything here. Change a plugin's `version` only when releasing. Release this repository before a Weft that needs it.
