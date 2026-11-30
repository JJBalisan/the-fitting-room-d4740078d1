"""Episodes 1-3 must store their music credit inline (issue #1).

The published feed must not depend on podcast-kit's MUSIC_CREDIT constant.
For each episode, feed.xml's <description> is the summary, one space, then
the music credit. This test checks that episodes 1-3 carry a `music_credit`
field and that summary + " " + music_credit equals the feed description
exactly, so the next rebuild produces the same feed text.
"""

import json
import pathlib
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"


def load_episodes():
    with open(ROOT / "episodes.json", encoding="utf-8") as f:
        return {ep["no"]: ep for ep in json.load(f)}


def load_feed_descriptions():
    tree = ET.parse(ROOT / "feed.xml")
    out = {}
    for item in tree.getroot().iter("item"):
        no = int(item.findtext(ITUNES + "episode"))
        out[no] = item.findtext("description")
    return out


class MusicCreditTest(unittest.TestCase):
    def setUp(self):
        self.episodes = load_episodes()
        self.descriptions = load_feed_descriptions()

    def test_episodes_1_to_3_store_credit_inline(self):
        for no in (1, 2, 3):
            with self.subTest(episode=no):
                ep = self.episodes[no]
                self.assertTrue(ep.get("music"))
                self.assertIn("music_credit", ep)
                credit = ep["music_credit"]
                self.assertIsInstance(credit, str)
                self.assertTrue(credit)
                self.assertEqual(credit, credit.strip())

    def test_credit_matches_published_feed(self):
        for no, ep in self.episodes.items():
            if not ep.get("music_credit"):
                continue
            with self.subTest(episode=no):
                expected = ep["summary"] + " " + ep["music_credit"]
                self.assertEqual(self.descriptions[no], expected)


if __name__ == "__main__":
    unittest.main()
