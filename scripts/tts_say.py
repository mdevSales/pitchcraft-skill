#!/usr/bin/env python3
"""macOS `say` TTS fallback — robotic but zero-setup, works offline.

Usage:
  tts_say.py <narration_json> <out_wav> [--voice VOICE_NAME] [--rate WPM]

VOICE_NAME defaults to the system-default `say` voice. To pick a specific voice,
first run `say -v '?' | grep en_` to list installed English voices.

TIP: The user can install a much better voice via
  System Settings → Accessibility → Spoken Content → System Voice → Manage Voices
  → download "Ava (Premium)" or "Zoe (Premium)" — they sound dramatically better
  than the built-in Samantha/Alex.
"""
import json, subprocess, sys
from pathlib import Path


def duration_of(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ]).decode().strip()
    return float(out)


def say_to_wav(text: str, out_wav: Path, voice: str | None, rate: int | None):
    aiff = out_wav.with_suffix(".aiff")
    cmd = ["say", "-o", str(aiff)]
    if voice:
        cmd += ["-v", voice]
    if rate:
        cmd += ["-r", str(rate)]
    cmd += [text]
    subprocess.run(cmd, check=True)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(aiff),
        "-ar", "48000", "-ac", "2", str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    aiff.unlink()


def build(entries, out_wav: Path, voice: str | None, rate: int | None):
    work = out_wav.parent / f".tts_{out_wav.stem}_cache"
    work.mkdir(parents=True, exist_ok=True)
    concat_list = work / "list.txt"
    lines = []
    for e in entries:
        idx, hold, text = e["slide"], e["hold"], e["text"]
        wav = work / f"slide{idx}.wav"
        pad_wav = work / f"slide{idx}_pad.wav"
        say_to_wav(text, wav, voice, rate)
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
    voice, rate = None, None
    if "--voice" in sys.argv:
        voice = sys.argv[sys.argv.index("--voice") + 1]
    if "--rate" in sys.argv:
        rate = int(sys.argv[sys.argv.index("--rate") + 1])
    build(entries, out_wav, voice, rate)
