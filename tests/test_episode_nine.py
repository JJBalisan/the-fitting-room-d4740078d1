"""Protect episode nine's published identity and spoken bookends."""

import json
import pathlib
import unittest

import test_captions

ROOT = pathlib.Path(__file__).resolve().parents[1]


class EpisodeNineTest(unittest.TestCase):
    def test_original_identity(self):
        episodes = json.loads((ROOT / 'episodes.json').read_text())
        episode = next(item for item in episodes if item['no'] == 9)
        self.assertEqual(episode.get('guid'), 'the-fitting-room-ep009')

    def test_recorded_bookends(self):
        cues = test_captions.cues(ROOT / 'audio/ep009.vtt')
        self.assertEqual(
            cues[0],
            (
                1.46,
                9.36,
                'The Fitting Room. Episode 9. Saturday 12 December 2026. '
                'How a sweatshirt is knitted.',
            ),
        )
        self.assertEqual(
            cues[-1], (639.48, 641.44, 'Thank you for listening. Goodbye.')
        )


if __name__ == '__main__':
    unittest.main()
