#!/usr/bin/env python3
"""Replace a published episode's audio in place, after a corrected re-render.

podcast-kit's publish_episode.py only publishes the next episode number, so
it cannot do this. JJ chose on 1 Dec 2026 to replace episodes 3, 4 and 5 in
place: same episode number, GUID, file name and enclosure URL. This does
what publish_episode.py's steps 4 to 6 do, for an existing entry, using the
kit's own modules:

    $B/venv-mlx/bin/python corrections/replace_in_place.py N WORKDIR

WORKDIR holds the re-render: script.txt, out.mp3, out.chapters.json,
out.vtt and ep.jpg. The episode's files are overwritten, its transcript is
rendered from script.txt, bytes and duration are measured from the copied
MP3, the correction note is added to the summary once, and feed.xml is
rebuilt. Nothing is committed or pushed. KIT_BIN names the kit's bin
directory (default ~/.local/share/threshold-and-bar/bin).
"""

import json
import os
import pathlib
import shutil
import sys

KIT = os.environ.get(
    "KIT_BIN", os.path.expanduser("~/.local/share/threshold-and-bar/bin")
)
sys.path.insert(0, KIT)

import build_feed  # noqa: E402
import render_episode  # noqa: E402
import transcript_html  # noqa: E402

SALE = (
    "the introduction no longer calls the Watson and Wolfe closing-down"
    " sale the most time-sensitive item, because the sale has no stated"
    " deadline"
)
NOTES = {
    3: f"Corrected 1 Dec 2026: {SALE}.",
    4: f"Corrected 1 Dec 2026: {SALE}, and Rains' free delivery is now"
    " given as applying to orders of ninety-nine pounds or more, not over"
    " ninety-nine pounds.",
    5: "Corrected 1 Dec 2026: the Style segment no longer refers to an"
    " earlier topic on light against dark, which was covered in the"
    " written digest but never on the podcast.",
}


def main(argv):
    if len(argv) != 3 or not argv[1].isdigit() or int(argv[1]) not in NOTES:
        sys.exit("usage: replace_in_place.py {3|4|5} WORKDIR")
    no, work = int(argv[1]), pathlib.Path(argv[2])
    repo = pathlib.Path(__file__).resolve().parent.parent
    nnn = f"{no:03d}"
    sources = {
        "out.mp3": repo / "audio" / f"ep{nnn}.mp3",
        "out.chapters.json": repo / "audio" / f"ep{nnn}.chapters.json",
        "out.vtt": repo / "audio" / f"ep{nnn}.vtt",
        "ep.jpg": repo / "covers" / f"ep{nnn}.jpg",
    }
    missing = [n for n in [*sources, "script.txt"] if not (work / n).is_file()]
    if missing:
        sys.exit(f"missing in {work}: {', '.join(missing)}")
    eps = json.loads((repo / "episodes.json").read_text(encoding="utf-8"))
    (e,) = [x for x in eps if x["no"] == no]
    for name, dst in sources.items():
        shutil.copyfile(work / name, dst)
    mp3 = sources["out.mp3"]
    (repo / "audio" / f"ep{nnn}.transcript.html").write_text(
        transcript_html.render(
            (work / "script.txt").read_text(encoding="utf-8"),
            e["title"],
            build_feed.LANG,
        ),
        encoding="utf-8",
    )
    e["bytes"] = mp3.stat().st_size
    e["duration"] = render_episode.hms(render_episode.duration(str(mp3)))
    if NOTES[no] not in e["summary"]:
        e["summary"] = e["summary"] + " " + NOTES[no]
    (repo / "episodes.json").write_text(json.dumps(eps, indent=2) + "\n")
    build_feed.build(repo)
    print(json.dumps({k: e[k] for k in ("no", "file", "bytes", "duration")}))


if __name__ == "__main__":
    main(sys.argv)
