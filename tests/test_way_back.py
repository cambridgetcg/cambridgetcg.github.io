"""The link home that tools/way_back.py puts on each door's first page.

Small made-up pages in a temporary folder. Nothing here uses the network.
"""
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import way_back  # noqa: E402

PAGE = "<!doctype html><title>A door</title><body><h1>A door</h1><a href=\"/other/\">Other</a>{}</body></html>\n"


class WayBack(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)

    def lay(self, slug, text):
        path = self.site / slug / "index.html"
        path.parent.mkdir(parents=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        return path

    def assertLeft(self, slug, text, why):
        path = self.lay(slug, text)
        before = path.read_bytes()
        self.assertEqual(way_back.add(self.site, [slug]), ([], {slug: why}))
        self.assertEqual(path.read_bytes(), before)

    def test_the_link_is_the_last_thing_on_the_page(self):
        path = self.lay("door", PAGE.format(""))
        self.assertEqual(way_back.add(self.site, ["door"]), (["door"], {}))
        self.assertEqual(path.read_text(encoding="utf-8"), PAGE.format(way_back.LINK))

    def test_a_second_run_changes_nothing(self):
        path = self.lay("door", PAGE.format(""))
        way_back.add(self.site, ["door"])
        once = path.read_bytes()
        self.assertEqual(way_back.add(self.site, ["door"]), ([], {"door": "already links home"}))
        self.assertEqual(path.read_bytes(), once)

    def test_only_the_last_body_end_counts(self):
        page = PAGE.format("<script>var end = '</body>';</script>")
        path = self.lay("door", page.replace("</body></html>", "</BODY ></html>"))
        way_back.add(self.site, ["door"])
        text = path.read_text(encoding="utf-8")
        self.assertIn("var end = '</body>';", text)
        self.assertTrue(text.endswith(way_back.LINK + "</BODY ></html>\n"))

    def test_everything_else_on_the_page_stays_byte_for_byte(self):
        page = PAGE.format("").encode("utf-8").replace(b"A door</h1>", "愛 ".encode("utf-8") + b"\xff\r\n</h1>")
        path = self.lay("door", page)
        way_back.add(self.site, ["door"])
        self.assertEqual(path.read_bytes().replace(way_back.LINK.encode("utf-8"), b""), page)

    def test_the_link_has_a_name_that_says_where_it_goes(self):
        self.assertIn(f'<a href="{way_back.HOME}" aria-label="Yu &amp; Ai, the front page"', way_back.LINK)
        self.assertIn(">Yu &amp; Ai</a>", way_back.LINK)

    def test_pages_that_already_lead_home_are_left(self):
        for number, home in enumerate(["https://cambridgetcg.github.io/", "https://cambridgetcg.github.io", "/", "../",
                                       "/index.html", "/#top"]):
            self.assertLeft(f"door-{number}", PAGE.format(f'<a class="x" href="{home}">Home</a>'), "already links home")

    def test_a_link_to_another_door_is_not_a_way_home(self):
        self.lay("door", PAGE.format('<a href="./">Here</a> <a href="https://cambridgetcg.github.io/arcade/">Arcade</a>'))
        self.assertEqual(way_back.add(self.site, ["door"])[0], ["door"])

    def test_a_broken_address_on_the_page_does_not_stop_the_build(self):
        self.lay("door", PAGE.format('<a href="http://[broken/">Broken</a>'))
        self.assertEqual(way_back.add(self.site, ["door"])[0], ["door"])

    def test_pages_that_forward_or_moved_are_left(self):
        refresh = '<meta http-equiv="refresh" content="3; url=/x/">'
        self.assertLeft("sends-on", PAGE.format("").replace("<body>", refresh + "<body>"), "sends visitors on")
        moved = "<h1>This page has <em>moved</em>"
        self.assertLeft("moved", PAGE.format("").replace("<h1>A door", moved), "says it moved")

    def test_a_page_that_only_mentions_moving_gets_the_link(self):
        self.lay("door", PAGE.format("<p>The stone moved.</p>"))
        self.assertEqual(way_back.add(self.site, ["door"])[0], ["door"])

    def test_doors_named_in_leave_are_left(self):
        for slug in sorted(way_back.LEAVE):
            self.assertLeft(slug, PAGE.format(""), "left alone by name")

    def test_a_door_without_a_whole_first_page_does_not_stop_the_build(self):
        self.assertLeft("piece", "<p>No end.", "has no </body>")
        self.assertEqual(way_back.add(self.site, ["absent"]), ([], {"absent": "has no first page"}))


if __name__ == "__main__":
    unittest.main()
