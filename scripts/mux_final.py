#!/usr/bin/env python3
"""Splice intro + optional demo + outro into one final MP4.

  intro-video.mp4  intro-narration.wav  →  intro-voiced.mp4  ┐
  demo.mp4                                                   ├── concat → final.mp4
  outro-video.mp4  outro-narration.wav  →  outro-voiced.mp4  ┘

Normalizes all to 30fps h264 yuv420p 1920×1080, aac 48kHz stereo.

Usage:
  mux_final.py <intro_mp4> <intro_wav> <outro_mp4> <outro_wav> <final_mp4> [--demo demo.mp4]
"""
import subprocess, sys
from pathlib import Path


def mux_audio(video_mp4: Path, audio_wav: Path, out_mp4: Path):
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(video_mp4),
        "-i", str(audio_wav),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest",
        str(out_mp4),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def concat(inputs, out_mp4: Path):
    n = len(inputs)
    input_args = []
    for src in inputs:
        input_args += ["-i", str(src)]
    v_chain = "".join(
        f"[{i}:v]fps=30,scale=1920:1080,setsar=1[v{i}];" for i in range(n)
    )
    a_chain = "".join(
        f"[{i}:a]aresample=48000[a{i}];" for i in range(n)
    )
    concat_ins = "".join(f"[v{i}][a{i}]" for i in range(n))
    filt = v_chain + a_chain + f"{concat_ins}concat=n={n}:v=1:a=1[v][a]"
    subprocess.run([
        "ffmpeg", "-y", *input_args,
        "-filter_complex", filt,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        str(out_mp4),
    ], check=True)


if __name__ == "__main__":
    if len(sys.argv) < 6:
        print(__doc__); sys.exit(2)
    intro_mp4, intro_wav, outro_mp4, outro_wav, final_mp4 = map(Path, sys.argv[1:6])
    demo = None
    if "--demo" in sys.argv:
        demo = Path(sys.argv[sys.argv.index("--demo") + 1])

    workdir = final_mp4.parent
    intro_voiced = workdir / "intro-voiced.mp4"
    outro_voiced = workdir / "outro-voiced.mp4"

    print("muxing intro narration…")
    mux_audio(intro_mp4, intro_wav, intro_voiced)
    print("muxing outro narration…")
    mux_audio(outro_mp4, outro_wav, outro_voiced)

    parts = [intro_voiced]
    if demo:
        parts.append(demo)
    parts.append(outro_voiced)

    print(f"concatenating {len(parts)} segments…")
    concat(parts, final_mp4)
    print(f"done → {final_mp4}")
