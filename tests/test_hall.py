"""The front page: built from its sources, with every door on it once.

Whether index.html itself is up to date is hall.py --check's question, which the
Pages build asks. It is not a test, because a failing test here also stops
door-watch from running its daily check.
"""
import copy
import json
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import hall  # noqa: E402

README = (REPO / "static" / "cambridgetcg" / "README.md").read_text(encoding="utf-8")
DOORS = json.loads((REPO / "doors.json").read_text(encoding="utf-8"))["doors"]
PLAN = json.loads((REPO / "tools" / "shelves.json").read_text(encoding="utf-8"))


class FrontPage(unittest.TestCase):
    def test_every_door_is_linked_once(self):
        links = re.findall(r'<a href="([^"]+)"', hall.build(REPO))
        for door in DOORS:
            if door["slug"] in PLAN["here"]:
                continue
            home = door["mode"].partition(":")[2] or f"/{door['slug']}/"
            self.assertEqual(links.count(home), 1, door["slug"])

    def test_every_door_says_what_it_is(self):
        self.assertEqual([d["slug"] for d in DOORS if not d["description"].strip()], [])

    def test_the_profile_lists_are_whole(self):
        listed = len(re.findall(r"^- \*\*\[", README, flags=re.M))
        self.assertGreater(listed, 0)
        self.assertEqual(sum(len(items) for items in hall.profile(README)[1].values()), listed)

    def test_a_door_without_a_shelf_stops_the_build(self):
        extra = dict(DOORS[0], slug="new-door")
        with self.assertRaisesRegex(SystemExit, "new-door"):
            hall.page(README, DOORS + [extra], PLAN)

    def test_a_door_on_two_shelves_stops_the_build(self):
        plan = copy.deepcopy(PLAN)
        plan["kept"]["arcade"] = "Arcade"
        with self.assertRaisesRegex(SystemExit, "arcade"):
            hall.page(README, DOORS, plan)

    def test_a_shelf_for_a_door_that_is_gone_stops_the_build(self):
        with self.assertRaisesRegex(SystemExit, "arcade"):
            hall.page(README, [d for d in DOORS if d["slug"] != "arcade"], PLAN)

    def test_another_site_on_a_shelf_is_linked_once(self):
        plan = copy.deepcopy(PLAN)
        plan["shelves"][0][1]["https://far.example/"] = ["Far", "What is <there>."]
        page = hall.page(README, DOORS, plan)
        self.assertEqual(page.count('<a href="https://far.example/">Far</a><p>What is &lt;there&gt;.</p>'), 1)

    def test_text_is_escaped(self):
        doors = [dict(d, description="<b>& more") if d["slug"] == "arcade" else d for d in DOORS]
        self.assertIn("&lt;b&gt;&amp; more", hall.page(README, doors, PLAN))


if __name__ == "__main__":
    unittest.main()
