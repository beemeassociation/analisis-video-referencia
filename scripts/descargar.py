#!/usr/bin/env python3
"""Download reference videos (Instagram, TikTok, YouTube, X) with their metadata.

Usage:
    python3 descargar.py URL [URL ...] --dest DIR

Each video is saved as <id>.mp4 next to <id>.info.json (likes, comments,
caption, upload date). Uses `uvx yt-dlp`, so nothing needs to be installed
beyond uv. Prints one line per video: id, path and the main metrics.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def video_id(url: str) -> str:
    patterns = [
        r"instagram\.com/(?:reel|reels|p|tv)/([\w-]+)",
        r"tiktok\.com/.+/video/(\d+)",
        r"(?:youtube\.com/shorts/|youtu\.be/|v=)([\w-]{11})",
        r"(?:x|twitter)\.com/\w+/status/(\d+)",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    return re.sub(r"\W+", "_", url)[-40:]


def yt_dlp_cmd() -> list[str]:
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    if shutil.which("uvx"):
        return ["uvx", "yt-dlp"]
    sys.exit("Falta yt-dlp: instala uv (https://docs.astral.sh/uv/) o yt-dlp.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--dest", default=".", help="Carpeta de destino")
    args = ap.parse_args()

    dest = Path(args.dest).expanduser()
    dest.mkdir(parents=True, exist_ok=True)
    base = yt_dlp_cmd()

    for url in args.urls:
        vid = video_id(url)
        clean_url = url.split("?")[0]
        out_tpl = str(dest / f"{vid}.%(ext)s")
        mp4 = dest / f"{vid}.mp4"
        if not mp4.exists():
            cmd = base + ["-q", "--no-warnings", "--write-info-json",
                          "-f", "bv*+ba/b", "--merge-output-format", "mp4",
                          "-o", out_tpl, clean_url]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                print(f"ERROR {vid}: {r.stderr.strip()[-300:]}")
                continue
        info_path = dest / f"{vid}.info.json"
        info = json.loads(info_path.read_text()) if info_path.exists() else {}
        likes, comments = info.get("like_count"), info.get("comment_count")
        print(f"{vid}\t{mp4}\t@{info.get('channel') or info.get('uploader_id') or '?'}"
              f"\tlikes={likes}\tcomentarios={comments}\tvistas={info.get('view_count')}"
              f"\tfecha={info.get('upload_date')}")


if __name__ == "__main__":
    main()
