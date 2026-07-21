#!/usr/bin/env python3
"""Align a single self-recorded audio file to per-slide slide timings and
produce a padded narration WAV.

Two modes:
  --continuous   ONE take that follows the whole script; script trusts recorder's
                 own pacing. We just re-encode to 48kHz stereo WAV. No slide
                 alignment done — the user must have paced themselves to hit each
                 slide transition. Use when the recording follows the deck live.
  --per-slide    ONE recording file PER SLIDE in the directory (slide1.m4a,
                 slide2.m4a, …). We pad each to the target hold time and concat.
                 Use when the user recorded slide-by-slide takes.

Usage:
  mux_self_recording.py continuous <input_audio> <out_wav>
  mux_self_recording.py per-slide <input_dir> <narration_json> <out_wav>
"""
import json, subprocess, sys
from pathlib import Path


def duration_of(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ]).decode().strip()
    return float(out)


def continuous(input_audio: Path, out_wav: Path):
    subprocess.run([
        "ffmpeg", "-y", "-i", str(input_audio),
        "-ar", "48000", "-ac", "2", str(out_wav),
    ], check=True)
    print(f"wrote {out_wav} ({duration_of(out_wav):.2f}s)")


def per_slide(input_dir: Path, entries, out_wav: Path):
    work = out_wav.parent / f".mux_{out_wav.stem}_cache"
    work.mkdir(parents=True, exist_ok=True)
    concat_list = work / "list.txt"
    lines = []
    for e in entries:
        idx, hold = e["slide"], e["hold"]
        src = None
        for ext in (".m4a", ".mp3", ".wav", ".aac"):
            candidate = input_dir / f"slide{idx}{ext}"
            if candidate.exists():
                src = candidate
                break
        if src is None:
            sys.exit(f"missing slide{idx}.(m4a|mp3|wav|aac) in {input_dir}")
        wav = work / f"slide{idx}.wav"
        pad_wav = work / f"slide{idx}_pad.wav"
        subprocess.run([
            "ffmpeg", "-y", "-i", str(src),
            "-ar", "48000", "-ac", "2", str(wav),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        d = duration_of(wav)
        pad = max(0.15, hold - d)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(wav),
            "-af", f"apad=pad_dur={pad:.3f}",
            "-ar", "48000", "-ac", "2", str(pad_wav),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  slide {idx}: {d:.2f}s + {pad:.2f}s pad = {duration_of(pad_wav):.2f}s (target {hold}s)")
        lines.append(f"file '{pad_wav.name}'")
    concat_list.write_text("\n".join(lines) + "\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=str(work))
    print(f"wrote {out_wav} ({duration_of(out_wav):.2f}s)")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(2)
    mode = sys.argv[1]
    if mode == "continuous":
        continuous(Path(sys.argv[2]), Path(sys.argv[3]))
    elif mode == "per-slide":
        entries = json.loads(Path(sys.argv[3]).read_text())
        per_slide(Path(sys.argv[2]), entries, Path(sys.argv[4]))
    else:
        print(__doc__); sys.exit(2)
