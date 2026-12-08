"""Captions must cover the spoken intro and outro bumpers (issue #14).

An episode rendered with music opens with the robot voice reading the
show, episode, date and title over the intro bed, and closes with the
host's "Thank you for listening. Goodbye." over the outro bed. For every
such episode with a VTT file, this checks that the first cue is the intro
(it names the show and starts in the first few seconds), the last cue is
the goodbye, and that cues are well formed and in time order without
overlapping.
"""

import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
TIMING = re.compile(r"^(\d{2}):(\d{2}):(\d{2})\.(\d{3}) --> (\d{2}):(\d{2}):(\d{2})\.(\d{3})$")
INTRO_STARTS_BY = 5.0  # seconds: the voice comes in about 2 s into the bed


def seconds(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def cues(path):
    text = path.read_text(encoding="utf-8")
    assert text.startswith("WEBVTT\n\n"), f"{path}: no WEBVTT header"
    out = []
    for block in text.removeprefix("WEBVTT\n\n").strip("\n").split("\n\n"):
        timing, *lines = block.split("\n")
        m = TIMING.match(timing)
        assert m, f"{path}: bad timing line {timing!r}"
        out.append((seconds(*m.groups()[:4]), seconds(*m.groups()[4:]), " ".join(lines)))
    return out


def captioned_music_episodes():
    with open(ROOT / "episodes.json", encoding="utf-8") as f:
        return [e for e in json.load(f) if e.get("music") and e.get("vtt")]


class CaptionTest(unittest.TestCase):
    def test_cues_are_well_formed_and_in_order(self):
        for ep in captioned_music_episodes():
            with self.subTest(episode=ep["no"]):
                timed = cues(ROOT / ep["vtt"])
                for (s1, e1, _), (s2, _, _) in zip(timed, timed[1:]):
                    self.assertLess(s1, e1)
                    self.assertLessEqual(e1, s2)

    def test_first_cue_is_the_spoken_intro(self):
        for ep in captioned_music_episodes():
            with self.subTest(episode=ep["no"]):
                start, _, text = cues(ROOT / ep["vtt"])[0]
                self.assertLess(start, INTRO_STARTS_BY)
                self.assertTrue(text.startswith("The Fitting Room."), text)

    def test_last_cue_is_the_spoken_goodbye(self):
        for ep in captioned_music_episodes():
            with self.subTest(episode=ep["no"]):
                _, _, text = cues(ROOT / ep["vtt"])[-1]
                self.assertEqual(text, "Thank you for listening. Goodbye.")


if __name__ == "__main__":
    unittest.main()
