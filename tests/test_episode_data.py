"""episodes.json must agree with the media files and the published feed.

Issue #7: each entry stores its own `guid`, so editing `guid_prefix` in
show.json or a change to the kit's GUID format cannot re-key published
episodes (podcast-kit's build_feed.py prefers a stored `guid`). These tests
check that every entry has one, that they are unique, and that each equals
the GUID feed.xml already published for that episode.

Issue #16: `bytes` and `duration` copy facts held in the MP3s. These tests
check them against the files (size on disk; duration from ffprobe, rounded
to the nearest second as podcast-kit's render_episode.hms does) and against
the feed's enclosure length and itunes:duration. They also check that every
file an entry names exists. The duration test is skipped when ffprobe is not
installed; the CI workflow installs it.
"""

import json
import pathlib
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
FILE_KEYS = ("file", "chapters", "transcript", "vtt", "cover")


def load_episodes():
    with open(ROOT / "episodes.json", encoding="utf-8") as f:
        return json.load(f)


def load_feed_items():
    tree = ET.parse(ROOT / "feed.xml")
    out = {}
    for item in tree.getroot().iter("item"):
        no = int(item.findtext(ITUNES + "episode"))
        out[no] = {
            "guid": item.findtext("guid"),
            "length": int(item.find("enclosure").get("length")),
            "duration": item.findtext(ITUNES + "duration"),
        }
    return out


def hms(seconds):
    """HH:MM:SS, rounded to the nearest second (podcast-kit's hms)."""
    total = int(round(seconds))
    return f"{total // 3600:02d}:{total % 3600 // 60:02d}:{total % 60:02d}"


def probe_seconds(path):
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", str(path),
        ],
        capture_output=True, text=True, check=True,
    ).stdout.strip()  # fmt: skip
    return float(out)


class GuidTest(unittest.TestCase):
    def setUp(self):
        self.episodes = load_episodes()
        self.feed = load_feed_items()

    def test_every_entry_stores_a_guid(self):
        for ep in self.episodes:
            with self.subTest(episode=ep["no"]):
                guid = ep.get("guid")
                self.assertIsInstance(guid, str)
                self.assertTrue(guid)

    def test_guids_are_unique(self):
        guids = [ep.get("guid") for ep in self.episodes]
        self.assertEqual(len(guids), len(set(guids)))

    def test_stored_guid_matches_published_feed(self):
        for ep in self.episodes:
            with self.subTest(episode=ep["no"]):
                self.assertEqual(ep.get("guid"), self.feed[ep["no"]]["guid"])


class MediaFactsTest(unittest.TestCase):
    def setUp(self):
        self.episodes = load_episodes()
        self.feed = load_feed_items()

    def test_every_named_file_exists(self):
        for ep in self.episodes:
            for key in FILE_KEYS:
                if not ep.get(key):
                    continue
                with self.subTest(episode=ep["no"], key=key):
                    self.assertTrue((ROOT / ep[key]).is_file(), ep[key])

    def test_bytes_match_file_size(self):
        for ep in self.episodes:
            with self.subTest(episode=ep["no"]):
                size = (ROOT / ep["file"]).stat().st_size
                self.assertEqual(ep["bytes"], size)

    def test_bytes_match_feed_enclosure(self):
        for ep in self.episodes:
            with self.subTest(episode=ep["no"]):
                self.assertEqual(ep["bytes"], self.feed[ep["no"]]["length"])

    def test_duration_matches_feed(self):
        for ep in self.episodes:
            with self.subTest(episode=ep["no"]):
                self.assertEqual(ep["duration"], self.feed[ep["no"]]["duration"])

    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe is not installed")
    def test_duration_matches_audio(self):
        for ep in self.episodes:
            with self.subTest(episode=ep["no"]):
                seconds = probe_seconds(ROOT / ep["file"])
                self.assertEqual(ep["duration"], hms(seconds))

    def test_feed_has_no_episode_missing_from_episodes_json(self):
        self.assertEqual(
            sorted(self.feed), sorted(ep["no"] for ep in self.episodes)
        )


if __name__ == "__main__":
    unittest.main()
