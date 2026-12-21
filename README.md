# The Fitting Room (unlisted)

Weekly spoken version of the fashion digest, narrated by the
`weekly-fashion-podcast` scheduled task from the Notion "Weekly Fashion
Digest" archive. The repo is public only because free GitHub Pages needs
that; the name is random and the page carries noindex. Treat the feed URL as
a secret.

This repo holds data only: `show.json`, `episodes.json`, `feed.xml`, covers
and audio. The task publishes with the shared kit (`podcast-kit`):
`~/.local/share/threshold-and-bar/bin/publish_episode.py` adds an episode.

`tests/` checks the data: every entry stores its feed `guid`, and `bytes`,
`duration` and file paths match the MP3s and `feed.xml`. They run on every
push (`.github/workflows/tests.yml`); locally, run
`python3 -m unittest discover -s tests` (the duration check needs ffprobe).

## Media checks

Tests run on hosted Ubuntu by default. Set the repository variable
`CI_RUNNER=self-hosted` to opt main pushes and main manual runs into a
prepared Linux x64 runner with Python 3.12 and ffprobe. Pull requests and
other refs stay hosted. Only hosted runners install ffmpeg. Both runners
require a working ffprobe before testing. Clear the variable to roll back.
