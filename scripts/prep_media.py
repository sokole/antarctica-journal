#!/usr/bin/env python3
"""Prepare photos and short video clips for a journal post. Works fully OFFLINE.

Usage (from the repo root):
    python scripts/prep_media.py RAW_FOLDER --slug moss-hunting --title "Hunting for moss" \
        [--date 2026-12-20] [--location "Lake Fryxell"] [--tags science,plants]

What it does:
  * Photos (jpg/png/heic/webp): rotates them upright, shrinks to 1600 px on the long edge,
    saves as JPEG, and REMOVES ALL METADATA (including GPS location) ->
    src/assets/media/<date>-<slug>-NN.jpg
  * Videos (mp4/mov/m4v): trims to 30 s, shrinks to 720p-ish, H.264 + AAC, strips metadata,
    makes a poster image -> public/media/video/<date>-<slug>-NN.mp4 (+ .jpg poster)
    (needs ffmpeg: `winget install Gyan.FFmpeg`)
  * Creates a DRAFT post at src/content/posts/<date>-<slug>.md with the photos/videos
    already listed (or prints the YAML to paste if the post already exists).

Requires: pip install pillow   (optional: pip install pillow-heif for iPhone HEIC photos)
"""
from __future__ import annotations

import argparse
import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

try:  # optional HEIC support
    from pillow_heif import register_heif_opener

    register_heif_opener()
    HEIC_OK = True
except ImportError:
    HEIC_OK = False

REPO = Path(__file__).resolve().parent.parent
PHOTO_DIR = REPO / "src" / "assets" / "media"
VIDEO_DIR = REPO / "public" / "media" / "video"
POST_DIR = REPO / "src" / "content" / "posts"

PHOTO_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi"}
MAX_EDGE = 1600
JPEG_QUALITY = 82
MAX_VIDEO_SECONDS = 30
VIDEO_BOX = 1280  # longest side in pixels


def human(n: int) -> str:
    return f"{n / 1_000_000:.1f} MB" if n >= 1_000_000 else f"{n / 1000:.0f} KB"


def prep_photo(src: Path, dest: Path) -> None:
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)  # apply camera rotation before dropping EXIF
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        im.thumbnail((MAX_EDGE, MAX_EDGE), Image.Resampling.LANCZOS)
        # No exif= argument -> no metadata (no GPS, camera serial, etc.) is written.
        im.save(dest, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True)


def find_ffmpeg() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    # winget installs ffmpeg here but the PATH update needs a new terminal
    for p in (Path.home() / "AppData/Local/Microsoft/WinGet/Packages").glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
        return str(p)
    return None


def prep_video(ffmpeg: str, src: Path, dest: Path) -> None:
    scale = (
        f"scale=w='min({VIDEO_BOX},iw)':h='min({VIDEO_BOX},ih)':force_original_aspect_ratio=decrease,"
        "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(src), "-t", str(MAX_VIDEO_SECONDS),
         "-vf", scale, "-c:v", "libx264", "-preset", "slow", "-crf", "28", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "96k", "-ac", "2", "-map_metadata", "-1", "-movflags", "+faststart", str(dest)],
        check=True,
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-ss", "1", "-i", str(dest), "-frames:v", "1", "-q:v", "4",
         str(dest.with_suffix(".jpg"))],
        check=True,
    )


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("raw", type=Path, help="folder with original photos/videos")
    ap.add_argument("--slug", required=True, help="short-name-for-post, e.g. moss-hunting")
    ap.add_argument("--title", default=None)
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD (default: today)")
    ap.add_argument("--location", default="")
    ap.add_argument("--tags", default="", help="comma-separated, e.g. science,camp-life")
    args = ap.parse_args()

    slug = args.slug.strip().lower().replace(" ", "-")
    stem = f"{args.date}-{slug}"
    files = sorted(p for p in args.raw.iterdir() if p.is_file())
    photos = [p for p in files if p.suffix.lower() in PHOTO_EXT]
    videos = [p for p in files if p.suffix.lower() in VIDEO_EXT]
    if not photos and not videos:
        print(f"No photos or videos found in {args.raw}")
        return 1

    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    gallery, clips, total = [], [], 0

    for i, src in enumerate(photos, 1):
        if src.suffix.lower() in {".heic", ".heif"} and not HEIC_OK:
            print(f"  SKIP {src.name}: HEIC needs `pip install pillow-heif`")
            continue
        dest = PHOTO_DIR / f"{stem}-{i:02d}.jpg"
        prep_photo(src, dest)
        size = dest.stat().st_size
        total += size
        print(f"  photo {src.name} ({human(src.stat().st_size)}) -> {dest.relative_to(REPO)} ({human(size)})")
        gallery.append(dest.name)

    if videos:
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            print("  SKIP videos: ffmpeg not found. Install with `winget install Gyan.FFmpeg`, then open a new terminal.")
        else:
            for i, src in enumerate(videos, 1):
                dest = VIDEO_DIR / f"{stem}-{i:02d}.mp4"
                prep_video(ffmpeg, src, dest)
                size = dest.stat().st_size + dest.with_suffix(".jpg").stat().st_size
                total += size
                print(f"  video {src.name} ({human(src.stat().st_size)}) -> {dest.relative_to(REPO)} ({human(size)})")
                if size > 15_000_000:
                    print("    WARNING: clip is large for a Starlink data cap - consider a shorter clip.")
                clips.append(dest.name)

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    fm = []
    if gallery:
        fm.append("gallery:")
        for name in gallery:
            fm += [f"  - image: ../../assets/media/{name}", '    alt: "TODO: describe this photo for someone who cannot see it"', '    caption: ""']
    if clips:
        fm.append("videos:")
        for name in clips:
            fm += [f"  - file: /media/video/{name}", '    caption: ""']

    post = POST_DIR / f"{stem}.md"
    if post.exists():
        print(f"\n{post.relative_to(REPO)} already exists. Paste this into its front matter:\n")
        print("\n".join(fm))
    else:
        title = args.title or slug.replace("-", " ").capitalize()
        lines = [
            "---",
            f"title: {yaml_str(title)}",
            f"date: {args.date}",
            'summary: "TODO: one sentence for the post card"',
            f"location: {yaml_str(args.location)}",
            f"tags: [{', '.join(tags)}]",
            *fm,
            "draft: true",
            "---",
            "",
            "Write your post here. Short paragraphs and bold key words work best for 3rd and 4th graders.",
            "",
        ]
        post.write_text("\n".join(lines), encoding="utf-8")
        print(f"\nCreated draft post: {post.relative_to(REPO)}")

    print(f"Total media added: {human(total)}  (keep each post under ~25 MB on Starlink)")
    print("Next: edit the post (alt text, captions, words), set draft: false, then preview with `npm run dev`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
