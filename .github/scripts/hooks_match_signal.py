"""RingFrame's plugin hook files and Weft's [signal] stay in step.

For each Weft harness file with [signal]: every hook a row names is registered in
RingFrame's plugin hook file for that harness, with the row's tool as its matcher
where it names one (an entry matching every tool registers each) and the row's reply as its --reply; nothing else is
registered; every entry runs the weft-signal shim with the file's id; and no
entry runs ringframe. A hooks module the file loads (`modules`) registers the
hooks it reports through the shim: `weft-signal`, then the id and the hook.

Every shipped harness file says where the prompt its harness received is: a
[signal] with `prompt` and a row that forwards it. Weft proves a send by that
report, and sends nothing to a harness without one.
"""

import json
import pathlib
import re
import shlex
import sys
import tomllib

PLUGINS = pathlib.Path("products/ringframe/plugins")
HARNESSES = pathlib.Path("products/weft/harnesses")


def hook_files(plugins):
    """Every hooks.json in RingFrame's plugins."""
    for path in sorted(plugins.rglob("hooks.json")):
        yield path, json.loads(path.read_text())


def entries(doc):
    """(hook, matcher, command) for every registered command."""
    for table in doc.values():
        if not isinstance(table, dict):
            continue
        for hook, listed in table.items():
            for e in listed:
                commands = [c["command"] for c in e["hooks"]] if "hooks" in e else [e["command"]]
                for command in commands:
                    yield hook, e.get("matcher"), command


MODULE_SIGNAL = re.compile(r"""weft-signal[`'"]\s*,\s*['"]([\w.-]+)['"]\s*,\s*['"](\w+)['"]""")


def module_signals(path, doc):
    """(id, hook) for every report through the shim in the hooks modules a file loads."""
    for module in doc.get("modules", []):
        for harness, hook in MODULE_SIGNAL.findall((path.parent / module).read_text()):
            yield harness, hook


def words_of(command):
    """A command's words, with `;`, `&&` and `>` as words of their own."""
    lex = shlex.shlex(command, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    return list(lex)


def signal_args(command):
    """(reply, id, hook) from a command that runs the shim, else None."""
    words = words_of(command)
    for i, w in enumerate(words):
        if w.endswith("weft-signal"):
            rest = words[i + 1 :]
            reply = None
            if rest[:1] == ["--reply"]:
                reply, rest = rest[1], rest[2:]
            if len(rest) < 2:
                return None
            return reply, rest[0], rest[1]
    return None


def same_reply(a, b):
    if a is None or b is None:
        return a == b
    try:
        return json.loads(a) == json.loads(b)
    except ValueError:
        return a == b


def check(plugins=PLUGINS, harnesses=HARNESSES):
    bad = []
    signals = {}
    for path in sorted(harnesses.glob("*.toml")):
        table = tomllib.loads(path.read_text()).get("signal")
        if table is None or "prompt" not in table:
            bad.append(f"{path.stem}: [signal] does not say where the received prompt is (prompt)")
        elif not any(r.get("forward") == "prompt" for r in table.get("on", [])):
            bad.append(f"{path.stem}: no [signal] row forwards the received prompt")
        if table is not None:
            signals[path.stem] = table
    seen = {}  # id -> [(hook, matcher)]
    for path, doc in hook_files(plugins):
        root = plugins / path.relative_to(plugins).parts[0]
        if not any(root.rglob("weft-signal")):
            bad.append(f"{path}: no hooks/weft-signal shim in its plugin")
        for hook, matcher, command in entries(doc):
            where = f"{path}: {hook}"
            if any(w == "ringframe" or w.endswith("/ringframe") for w in words_of(command)):
                bad.append(f"{where} runs ringframe")
            args = signal_args(command)
            if args is None:
                bad.append(f"{where} does not run weft-signal: {command}")
                continue
            reply, harness, named = args
            if named != hook:
                bad.append(f"{where} names the hook {named}")
            table = signals.get(harness)
            if table is None:
                bad.append(f"{where} names {harness}, which has no harness file with [signal]")
                continue
            rows = [r for r in table.get("on", []) if r["hook"] == hook
                    and (r.get("tool") is None or r.get("tool") == matcher)]
            if not rows:
                bad.append(f"{where} (matcher {matcher}) is in no [signal] row of {harness}")
                continue
            want = rows[0].get("reply", table.get("reply"))
            if not same_reply(reply, want):
                bad.append(f"{where} replies {reply!r}; [signal] says {want!r}")
            seen.setdefault(harness, []).append((hook, matcher))
        for harness, hook in module_signals(path, doc):
            table = signals.get(harness)
            if table is None:
                bad.append(f"{path}: its module names {harness}, which has no harness file with [signal]")
            elif not any(r["hook"] == hook and r.get("tool") is None for r in table.get("on", [])):
                bad.append(f"{path}: its module reports {hook}, which is in no [signal] row of {harness}")
            else:
                seen.setdefault(harness, []).append((hook, None))
    for harness, table in signals.items():
        for field in ("session", "workspace", "on"):
            if field not in table:
                bad.append(f"{harness}: [signal] has no {field}")
        for row in table.get("on", []):
            if row.get("forward") == "tool" and row.get("outcome") not in ("succeeded", "failed"):
                bad.append(f"{harness}: {row['hook']} forwards a tool with no outcome")
            # An entry with no matcher, or an empty one, runs for every tool.
            if not any(h == row["hook"] and (row.get("tool") is None or not m or m == row.get("tool"))
                       for h, m in seen.get(harness, [])):
                bad.append(f"{harness}: [signal] row {row['hook']} {row.get('tool') or ''} is not registered")
    return bad


if __name__ == "__main__":
    problems = check()
    print("\n".join(problems) or "hooks match [signal]")
    sys.exit(1 if problems else 0)
