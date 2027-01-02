"""Every part Weft shows is told by every harness, or says where it was looked for.

`.github/parts.toml` has a line for each part and harness. A part nobody asked
about is how a limit that two harnesses told all along stayed out of Weft, and
a gap that was only printed is how the others stayed: a gap is refused too,
until it is closed or the person accepts it by name."""

import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLACES = ("docs", "changelog", "commands", "protocol", "hooks")
# The tables of a harness file that Weft reads a part from: one that is told is
# in the file, and one that is not is not.
TABLES = {"limits": "limits"}


def wrong(line):
    """What is wrong with one harness's line for one part; None when nothing is."""
    if isinstance(line, str):
        return None if line.strip() else "says nothing"
    if not isinstance(line, dict):
        return "is neither where it is told nor why it is not"
    kinds = [k for k in ("no", "unread", "open", "off") if str(line.get(k, "")).strip()]
    if len(kinds) != 1:
        return "is one of `no`, `unread`, `open` and `off`"
    if kinds == ["no"]:
        missing = [p for p in PLACES if not str(line.get(p, "")).strip()]
        if missing:
            return f"was not looked for in: {', '.join(missing)}"
    return None


def gaps_of(line):
    """What is told and not read yet, not tried, or not looked at."""
    if not isinstance(line, dict):
        return []
    said = [f"told, and Weft does not read it: {line['unread']}"] if line.get("unread") else []
    said += [f"not tried: {line['open']}"] if line.get("open") else []
    missed = [p for p in PLACES if str(line.get(p, "")).startswith("not reached")]
    return said + [f"its {p} was {line[p]}" for p in missed]


def check(parts, harnesses):
    """The faults, a gap nobody accepted among them, and the gaps the person accepted."""
    parts = dict(parts)
    checked = parts.pop("checked", {})
    bad, accepted = [], []
    for name, file in harnesses.items():
        if checked.get(name) != file.get("verified"):
            bad.append(f"{name}: verified on {file.get('verified')}, its parts were looked at on "
                       f"{checked.get(name)}: look again at each line that is not where it is told, then set `checked`")
    for part, lines in parts.items():
        for name in sorted(set(lines) - set(harnesses)):
            bad.append(f"{part}: there is no harness {name}")
        for name, file in harnesses.items():
            if name not in lines:
                bad.append(f"{part}: nothing for {name}")
                continue
            line = lines[name]
            if why := wrong(line):
                bad.append(f"{part}: {name} {why}")
            for gap in gaps_of(line):
                by = str(line.get("accepted", "")).strip()
                (accepted if by else bad).append(f"{part}: {name}: {gap}" + (f" (accepted: {by})" if by else ""))
            table = TABLES.get(part)
            if table and isinstance(line, str) != (table in file):
                bad.append(f"{part}: {name}'s file and its line disagree on [{table}]")
    return bad, accepted


def main():
    parts = tomllib.loads((ROOT / ".github/parts.toml").read_text())
    files = sorted((ROOT / "products/weft/harnesses").glob("*.toml"))
    bad, accepted = check(parts, {f.stem: tomllib.loads(f.read_text()) for f in files})
    print("".join(f"accepted gap: {g}\n" for g in accepted), end="")
    print("\n".join(bad) or "parts OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
