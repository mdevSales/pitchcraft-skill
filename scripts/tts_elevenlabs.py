#!/usr/bin/env python3
"""Generate ElevenLabs narration aligned to per-slide hold times.

Usage:
  ELEVEN_KEY=sk_... tts_elevenlabs.py <narration_json> <out_wav> [--voice VOICE_ID]

narration_json is a JSON file: [{"slide": 1, "hold": 12, "text": "..."}, ...]
Each entry generates one narration clip, then pads with silence so the clip
duration exactly equals `hold` seconds — so it lines up with the video.

Voice defaults to Matilda (XrExE9yKIg1WjnnlVkGX). Other good choices:
  George   JBFqnCBsd6RMkjVDRZzb   warm, captivating storyteller
  Bella    hpp4J3VqNfWAUOO0d1Us   bright, professional, warm
  Sarah    EXAVITQu4vr4xnSDxMaL   mature, reassuring, anchor
  Charlie  IKne3meq5aSn9XLyUdCD   deep, confident, energetic
  Alice    Xb7hH8MSUJpSbSDYk0k2   clear, engaging educator
"""
import json, os, subprocess, sys, urllib.request
from pathlib import Path

API_KEY = os.environ["ELEVEN_KEY"]
MODEL = "eleven_multilingual_v2"


def tts(voice_id: str, text: str, out_mp3: Path):
    body = json.dumps({
        "text": text,
        "model_id": MODEL,
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.75,
            "style": 0.35,
            "use_speaker_boost": True,
        },
    }).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        data=body,
        headers={
            "xi-api-key": API_KEY,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        out_mp3.write_bytes(r.read())


def duration_of(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ]).decode().strip()
    return float(out)


def build(voice_id: str, entries, out_wav: Path):
    work = out_wav.parent / f".tts_{out_wav.stem}_cache"
    work.mkdir(parents=True, exist_ok=True)
    concat_list = work / "list.txt"
    lines = []
    for e in entries:
        idx, hold, text = e["slide"], e["hold"], e["text"]
        mp3 = work / f"slide{idx}.mp3"
        wav = work / f"slide{idx}.wav"
        pad_wav = work / f"slide{idx}_pad.wav"
        if not mp3.exists():
            print(f"  TTS slide {idx}...", flush=True)
            tts(voice_id, text, mp3)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(mp3),
            "-ar", "48000", "-ac", "2", str(wav),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        d = duration_of(wav)
        pad = max(0.15, hold - d)
        subprocess.run([
            "ffmpeg", "-y", "-i", str(wav),
            "-af", f"apad=pad_dur={pad:.3f}",
            "-ar", "48000", "-ac", "2", str(pad_wav),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        actual = duration_of(pad_wav)
        print(f"  slide {idx}: {d:.2f}s + {pad:.2f}s pad = {actual:.2f}s (target {hold}s)", flush=True)
        lines.append(f"file '{pad_wav.name}'")
    concat_list.write_text("\n".join(lines) + "\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=str(work))
    print(f"  wrote {out_wav} ({duration_of(out_wav):.2f}s)", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    entries = json.loads(Path(sys.argv[1]).read_text())
    out_wav = Path(sys.argv[2])
    voice_id = "XrExE9yKIg1WjnnlVkGX"  # Matilda
    if "--voice" in sys.argv:
        voice_id = sys.argv[sys.argv.index("--voice") + 1]
    build(voice_id, entries, out_wav)
