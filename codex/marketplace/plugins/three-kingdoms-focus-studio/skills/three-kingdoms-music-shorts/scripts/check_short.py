"""Decode and check one vertical master. Technical results only."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def run(*args):
    return subprocess.run(args, check=True, stdout=subprocess.PIPE, text=True).stdout


def audio_hash(path):
    return run("ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", str(path.resolve()),
               "-map", "0:a:0", "-c:a", "pcm_s16le", "-f", "hash",
               "-hash", "sha256", "-").strip()


def inspect(path, width=1440, height=2560, fps=Fraction(24), seconds=Fraction(30),
            same_audio_as=None):
    if min(width, height, fps, seconds) <= 0 or width * 16 != height * 9:
        raise ValueError("Expected a positive 9:16 delivery profile")
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                          "-of", "json", str(path.resolve())))
    video, = [s for s in info["streams"] if s["codec_type"] == "video"]
    audio, = [s for s in info["streams"] if s["codec_type"] == "audio"]
    # Count actual decoded frames with passthrough timing, not generated duplicates.
    progress = run("ffmpeg", "-v", "error", "-xerror", "-nostdin", "-progress", "pipe:1",
                   "-i", str(path.resolve()), "-map", "0:v:0", "-fps_mode", "passthrough",
                   "-f", "null", "-")
    frames = int([line[6:] for line in progress.splitlines() if line.startswith("frame=")][-1])
    digest = audio_hash(path)
    duration = [Fraction(s["duration"]) for s in (video, audio, info["format"])]
    starts = [Fraction(s["start_time"]) for s in (video, audio)]
    rotation = [float(x["rotation"]) for x in video.get("side_data_list", []) if "rotation" in x]
    checks = {
        "dimensions": (video["width"], video["height"]) == (width, height),
        "orientation": not any(r % 360 for r in rotation)
                       and video.get("sample_aspect_ratio", "1:1") in ("1:1", "N/A"),
        "fps": Fraction(video["avg_frame_rate"]) == fps,
        "frame_count": frames == round(fps * seconds),
        "duration": all(abs(t - seconds) <= Fraction(1, 2) / fps for t in duration),
        "start_sync": all(abs(t) < 1 / fps for t in starts) and abs(starts[0] - starts[1]) < 1 / fps,
        "stereo_48k": (audio["channels"], int(audio["sample_rate"])) == (2, 48000),
    }
    if same_audio_as:
        checks["same_decoded_audio"] = digest == audio_hash(same_audio_as)
    return dict(technical_pass=all(checks.values()), checks=checks, frames=frames,
                fps=video["avg_frame_rate"], dimensions=[video["width"], video["height"]],
                video_audio_container_seconds=list(map(float, duration)),
                start_seconds=list(map(float, starts)), pcm_s16le=digest,
                listening="not-assessed", visual_review="not-assessed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=2560)
    parser.add_argument("--fps", type=Fraction, default=Fraction(24))
    parser.add_argument("--seconds", type=Fraction, default=Fraction(30))
    parser.add_argument("--same-audio-as", type=Path)
    try:
        report = inspect(**vars(parser.parse_args()))
    except (OSError, ValueError, KeyError, ZeroDivisionError, subprocess.CalledProcessError) as exc:
        report = {"technical_pass": False, "error": str(exc)}
    print(json.dumps(report, indent=2))
    return 0 if report["technical_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
