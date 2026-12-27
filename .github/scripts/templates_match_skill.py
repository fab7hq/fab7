"""The team templates are what the weave skill says a team is.

The skill is the one source: the playbook's headings, their order and the words of
`# How you work` are read from its **The lead's playbook**, and the coach's file from
**The coach's file**. Every harness's copy of the skill gives the same ones. Each
template is then held to the skill's list, **Before you write**: its need, playbook,
prompts and `output.expect` within their sizes, `steps` naming every agent but the
lead and the coach, and `steps_per_item` with room for whole rounds of rework.
"""

import pathlib
import re
import sys

PLUGINS = pathlib.Path("products/ringframe/plugins")
TEMPLATES = pathlib.Path("products/weft/weaves")
HOW = "# How you work"
PLANS = "# Plans"
DEFAULT_LIMIT = 4
NUMBERS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
NEED_LINES, HEADING_LINES, PROMPT_LINES, EXPECT_CHARS = 10, 6, 8, 200


def skill_rules(text):
    """The skill's playbook headings in order, its `# How you work`, and its coach's file."""
    playbook = text.partition("**The lead's playbook.**")[2].partition("Every heading but")[0]
    headings = re.findall(r"^- `(# [^`]+)`", playbook, re.M)
    how = re.search(r"^ *```markdown\n(.*?)^ *```", playbook, re.M | re.S)
    coach = re.search(r"\*\*The coach's file\.\*\*.*?^```markdown\n(.*?)^```", text, re.M | re.S)
    if not headings or not how or not coach:
        return None
    return headings, "\n".join(line.strip() for line in how[1].strip().splitlines()), coach[1].strip()


def parts(text):
    """A file's frontmatter and its words."""
    _, front, body = text.split("---\n", 2)
    return front, body.strip()


def sections(body):
    """The playbook's (heading, its words) in order."""
    found = re.split(r"^(# .+)$", body, flags=re.M)
    return list(zip(found[1::2], (words.strip() for words in found[2::2])))


def lead_problems(body, rules, plans):
    headings, how, _ = rules
    wanted = [h for h in headings if h != PLANS or plans]
    have = sections(body)
    if [h for h, _ in have] != wanted:
        missing = [h for h in wanted if h not in dict(have)]
        yield f"its headings are not the skill's, in its order{': no ' + ', '.join(missing) if missing else ''}"
    for heading, words in have:
        if heading == HOW:
            if f"{heading}\n{words}" != how:
                yield f"`{HOW}` is not the skill's, word for word"
        elif len(words.splitlines()) > HEADING_LINES:
            yield f"`{heading}` has more than {HEADING_LINES} lines"


def limit_problems(front, steps, playbook):
    """`steps_per_item` is the team's order once, a `for_each` step as many times as the playbook lets it run, and then
    whole rounds: a fix that can no longer be checked again is lost work."""
    said = re.search(r"^  steps_per_item: (\d+)$", front, re.M)
    limit = int(said[1]) if said else DEFAULT_LIMIT
    once = len(re.findall(r"^  - ", steps, re.M))
    for each in re.findall(r"^    for_each: ([\w-]+)$", steps, re.M):
        most = re.search(rf"\bat most ({'|'.join(NUMBERS)}) {each}s?\b", playbook, re.I)
        if not most:
            yield f"its playbook does not say at most how many a `for_each: {each}` step runs for"
            return
        once += NUMBERS.index(most[1].lower()) - 1
    rounds = limit - once
    if re.search(r"^    back: ", steps, re.M) and (rounds < 2 or rounds % 2):
        yield f"`steps_per_item` is {limit}: its order takes {once}, which leaves {rounds} for rounds of two, a fix and its check"


def template_problems(folder, rules):
    """(file, what is wrong) for one template."""
    front, need = parts((folder / "team.md").read_text())
    if len(need.splitlines()) > NEED_LINES:
        yield "team.md", f"its need has more than {NEED_LINES} lines"
    steps = front.partition("\nsteps:\n")[2]
    listed = re.findall(r"^  - (?:agent: )?([\w-]+)$", steps, re.M)
    agents = {f.stem: (*parts(f.read_text()), f.read_text()) for f in sorted((folder / "agents").glob("*.md"))}
    workers = [name for name in agents if name not in ("lead", "coach")]
    if sorted(listed) != workers:
        yield "team.md", f"`steps` names {sorted(listed)}, the team has {workers}"
    elif "lead" in agents:
        for problem in limit_problems(front, steps, agents["lead"][1]):
            yield "team.md", problem
    plans = any(re.search(r"^  route: plan$", front, re.M) for front, _, _ in agents.values())
    for name, (front, body, whole) in agents.items():
        file = f"agents/{name}.md"
        expect = re.search(r"^  expect: (.+)$", front, re.M)
        if not expect or len(expect[1]) > EXPECT_CHARS:
            yield file, f"`output.expect` is missing or over {EXPECT_CHARS} characters"
        if name == "lead":
            for problem in lead_problems(body, rules, plans):
                yield file, problem
        elif name == "coach":
            if whole.strip() != rules[2]:
                yield file, "is not the skill's coach's file, word for word"
        elif len(body.splitlines()) > PROMPT_LINES:
            yield file, f"its prompt has more than {PROMPT_LINES} lines"
    for name in ("lead", "coach"):
        if name not in agents:
            yield f"agents/{name}.md", "is missing"


def check(plugins, templates):
    skills = {path: skill_rules(path.read_text()) for path in sorted(plugins.rglob("skills/weave/SKILL.md"))}
    if not skills:
        return [f"{plugins}: no weave skill"]
    bad = [f"{path}: no playbook or coach's file to read" for path, rules in skills.items() if rules is None]
    if bad:
        return bad
    first, rules = next(iter(skills.items()))
    bad = [f"{path}: its playbook or coach's file is not {first}'s" for path, r in skills.items() if r != rules]
    # There may be no template; the skill's copies are held to each other all the same.
    folders = sorted(f for f in templates.iterdir() if f.is_dir()) if templates.is_dir() else []
    for folder in folders:
        bad += [f"{folder / file}: {problem}" for file, problem in template_problems(folder, rules)]
    return bad


if __name__ == "__main__":
    problems = check(PLUGINS, TEMPLATES)
    print("\n".join(problems) or "templates OK")
    sys.exit(1 if problems else 0)
