"""The template check refuses a team that is not what the weave skill says, on made-up ones."""

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import templates_match_skill  # noqa: E402

COACH = "---\nname: coach\nrole: coach\noutput:\n  expect: One change\n---\n\nCoach.\n"
SKILL = f"""## 7. Write the words

**The lead's playbook.** Write these headings, in this order:

- `# How you work`: word for word:

  ```markdown
  # How you work
  - Decide.
  ```
- `# When it is done`: what must be true.
- `# Plans`, when an agent has `route: plan`: what makes one good.

Every heading but `# How you work` is at most six lines.

**The coach's file.** As it is here:

```markdown
{COACH}```
"""
TEAM = "---\nname: loom\nsteps:\n  - weaver\n  - agent: checker\n    back: weaver\n---\n\nWeave.\n"
LEAD = "---\nname: lead\nrole: lead\noutput:\n  expect: Cloth\n---\n\n# How you work\n- Decide.\n\n# When it is done\nWoven.\n"
AGENT = "---\nname: {0}\noutput:\n  expect: A report\n---\n\nWork.\n"


def problems(skills=(SKILL, SKILL), **files):
    """What the check says of one template, its files changed by name (`team`, `lead`, …; None: no file)."""
    tmp = pathlib.Path(tempfile.mkdtemp())
    for i, text in enumerate(skills):
        folder = tmp / "plugins" / f"p{i}" / "skills" / "weave"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(text)
    agents = tmp / "weaves" / "loom" / "agents"
    agents.mkdir(parents=True)
    made = {"team": TEAM, "lead": LEAD, "coach": COACH, "weaver": AGENT.format("weaver"),
            "checker": AGENT.format("checker"), **files}
    for name, text in made.items():
        if text is not None:
            (agents.parent / "team.md" if name == "team" else agents / f"{name}.md").write_text(text)
    return templates_match_skill.check(tmp / "plugins", tmp / "weaves")


class Templates(unittest.TestCase):
    def refused(self, words, **files):
        found = problems(**files)
        self.assertEqual(len(found), 1, found)
        self.assertIn(words, found[0])

    def test_a_team_as_the_skill_says_passes(self):
        self.assertEqual(problems(), [])

    def test_a_playbook_without_a_heading_is_refused(self):
        self.refused("no # How you work", lead=LEAD.replace("# How you work\n- Decide.\n\n", ""))

    def test_a_playbook_out_of_order_is_refused(self):
        self.refused("in its order", lead=LEAD.replace("# How you work\n- Decide.\n\n", "") + "\n# How you work\n- Decide.\n")

    def test_other_words_under_how_you_work_are_refused(self):
        self.refused("word for word", lead=LEAD.replace("- Decide.", "- Ask."))

    def test_a_long_heading_is_refused(self):
        self.refused("more than 6 lines", lead=LEAD + "x\n" * 6)

    def test_a_planner_needs_the_plans_heading_and_no_one_else_may_have_it(self):
        planner = AGENT.format("weaver").replace("output:", "execution:\n  route: plan\noutput:")
        self.refused("no # Plans", weaver=planner)
        self.assertEqual(problems(weaver=planner, lead=LEAD + "\n# Plans\nNames its files.\n"), [])
        self.refused("in its order", lead=LEAD + "\n# Plans\nNames its files.\n")

    def test_an_agent_no_step_names_is_refused(self):
        self.refused("`steps` names", team=TEAM.replace("  - weaver\n", ""))

    def test_a_limit_that_leaves_half_a_round_or_none_is_refused(self):
        limited = lambda n, steps="": TEAM.replace("steps:\n", f"limits:\n  steps_per_item: {n}\nsteps:\n").replace("  - weaver\n", f"  - agent: weaver\n{steps}" if steps else "  - weaver\n")
        self.assertEqual(problems(team=limited(6)), [])
        self.refused("leaves 3", team=limited(5))
        self.refused("leaves 0", team=limited(2))
        each = "    for_each: thread\n"
        self.refused("at most how many", team=limited(6, each))
        lead = LEAD.replace("Woven.", "Woven, at most three threads.")
        self.assertEqual(problems(team=limited(6, each), lead=lead), [])
        self.refused("leaves 1", team=limited(5, each), lead=lead)

    def test_a_long_prompt_need_or_expect_is_refused(self):
        self.refused("prompt has more", weaver=AGENT.format("weaver") + "x\n" * 8)
        self.refused("need has more", team=TEAM + "x\n" * 10)
        self.refused("over 200", weaver=AGENT.format("weaver").replace("A report", "x" * 201))

    def test_another_coach_or_none_is_refused(self):
        self.refused("coach's file", coach=COACH + "More.\n")
        self.refused("is missing", coach=None)

    def test_harnesses_whose_skills_differ_are_refused(self):
        found = problems(skills=(SKILL, SKILL.replace("- Decide.", "- Ask.")))
        self.assertTrue(any("is not" in f and "p1" in f for f in found), found)


if __name__ == "__main__":
    unittest.main()
