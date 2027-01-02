"""The check refuses a part that nobody looked for, on made-up harnesses."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import parts_told  # noqa: E402

LOOKED = {p: "nothing" for p in parts_told.PLACES}


def faults(loom, jenny="its command", file=None, checked="2"):
    parts = {"checked": {"loom": checked, "jenny": "1"}, "models": {"loom": loom, "jenny": jenny}}
    if loom is None:
        del parts["models"]["loom"]
    return parts_told.check(parts, {"loom": {"verified": "2", **(file or {})}, "jenny": {"verified": "1"}})


class Parts(unittest.TestCase):
    def test_told_everywhere_or_looked_for_in_all_five_places_is_right(self):
        self.assertEqual(faults("its protocol"), ([], []))
        self.assertEqual(faults({"no": "any", **LOOKED}), ([], []))

    def test_a_harness_left_out_is_refused(self):
        self.assertIn("nothing for loom", faults(None)[0][0])

    def test_a_no_after_a_look_at_the_protocol_alone_is_refused(self):
        bad, _ = faults({"no": "not sent", "protocol": "no such message"})
        self.assertIn("was not looked for in: docs, changelog, commands, hooks", bad[0])

    def test_a_new_version_is_looked_at_again(self):
        self.assertIn("look again", faults("its protocol", checked="1")[0][0])

    def test_a_gap_is_refused_until_the_person_accepts_it(self):
        for line in ({"unread": "a hook"}, {"open": "a flag"}, {"no": "any", **LOOKED, "changelog": "not reached: 404"}):
            bad, accepted = faults(line)
            self.assertEqual((len(bad), accepted), (1, []), line)
            bad, accepted = faults({**line, "accepted": " "})
            self.assertEqual((len(bad), accepted), (1, []), line)
            bad, accepted = faults({**line, "accepted": "the owner, 2 January 2027"})
            self.assertEqual((bad, len(accepted)), ([], 1), line)

    def test_limits_are_in_the_file_of_each_that_tells_them(self):
        parts = {"checked": {"loom": "2"}, "limits": {"loom": "loom usage --json"}}
        self.assertIn("disagree", parts_told.check(parts, {"loom": {"verified": "2"}})[0][0])
        file = {"verified": "2", "limits": {}}
        self.assertEqual(parts_told.check(parts, {"loom": file})[0], [])


if __name__ == "__main__":
    unittest.main()
