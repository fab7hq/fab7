# How the marketplace is built

This repository holds what differs between coding agents, as data. [Weft](https://github.com/fab7hq/weft) and RingFrame read it, so a harness's change needs a new file here and not a new program.

[ENGINEERING.md](ENGINEERING.md) says how the files are written.

## The parts

| Files | Schema | Read by |
| --- | --- | --- |
| `products/weft/harnesses/*.toml` | `weft.harnesses` | Weft: how to start a harness, what it speaks, what its hooks mean |
| `products/weft/steps/steps.toml` | `weft.steps` | Weft: the rules of a step |
| `products/weft/tools/` | `weft.tools` | Weft: the tunnels, and a guide for each |
| `products/ringframe/config/harnesses/*.toml` | `ringframe.profile` | RingFrame: what a harness records, and how it reads for an Eval |
| `products/ringframe/plugins/` | Each harness's own | The harness: hooks and the weave skill |
| `products/ringframe/bundle.toml` | `ringframe.bundle` | Both: which schema each part is written in |

## How it gets to a machine

1. A tag publishes the repository as it is. Nothing is built.
2. Weft looks for the newest release whose schemas it can read, and copies its files under `~/.fab7`.
3. The plugin is installed by the harness's own command, when the person agrees.
4. Without a network, Weft uses the copy that came with it.

## A hook

A harness runs `weft-signal` when something happens, such as a turn that ends. The script passes it to Weft and exits 0. With no Weft there it does nothing. The harness file says what each hook means, in `[signal]`.

## Adding to it

| To add | Do |
| --- | --- |
| A harness | Its file in `products/weft/harnesses/`, its RingFrame profile, a plugin folder, and its marketplace entry if it has one |
| A tunnel | A `.toml` and a guide in `products/weft/tools/` |
| A rule of a step | One line in `products/weft/steps/steps.toml` |

A harness must speak one of the ways Weft knows: `stream-json`, `app-server` or `acp`. Another way needs code in Weft first.
