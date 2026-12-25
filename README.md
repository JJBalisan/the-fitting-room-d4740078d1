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

Tests run on hosted Ubuntu by default. While the repo is private, the
repository variable `CI_RUNNER` sends every run to the runner with that
label, which must have Python 3 and ffprobe. While the repo is public the
variable is ignored. Never attach a runner to a public repo: a pull request
can change the workflow itself. Only hosted runners install ffmpeg and
Python 3.12. A missing tool fails the run by name. Clear the variable to
roll back.
