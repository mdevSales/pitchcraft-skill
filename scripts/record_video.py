#!/usr/bin/env python3
"""Record the deck as one continuous 1920x1080 clip — no scene splices, no glitches.

Usage:
  record_video.py <deck_url> <segment_json> <out_mp4> [--start-arrows N]

segment_json is a JSON file: [{"label": "Slide 1 title", "seconds": 10}, ...]
"""
import json, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def record(url: str, timings, start_arrow_count: int, out_mp4: Path):
    workdir = out_mp4.parent / f".{out_mp4.stem}_capture"
    workdir.mkdir(parents=True, exist_ok=True)
    print(f"Recording → {out_mp4}", flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            record_video_dir=str(workdir),
            record_video_size={"width": 1920, "height": 1080},
        )
        page = context.new_page()
        page.goto(url, wait_until="networkidle")
        page.wait_for_timeout(600)

        for _ in range(start_arrow_count):
            page.keyboard.press("ArrowRight")
            page.wait_for_timeout(50)
        page.wait_for_timeout(400)

        for i, item in enumerate(timings):
            label, seconds = item["label"], item["seconds"]
            print(f"  {label}: hold {seconds}s", flush=True)
            page.wait_for_timeout(seconds * 1000)
            if i < len(timings) - 1:
                page.keyboard.press("ArrowRight")

        context.close()
        browser.close()

    webm = next(workdir.glob("*.webm"))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(webm),
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-vf", "scale=1920:1080",
        "-movflags", "+faststart", "-an",
        str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Done: {out_mp4}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(2)
    url = sys.argv[1]
    timings = json.loads(Path(sys.argv[2]).read_text())
    out_mp4 = Path(sys.argv[3])
    start_arrows = 0
    if "--start-arrows" in sys.argv:
        start_arrows = int(sys.argv[sys.argv.index("--start-arrows") + 1])
    record(url, timings, start_arrows, out_mp4)
