"""Create a new PCM audition cut, leaving source and tail samples intact."""
import argparse
import hashlib
import json
from pathlib import Path
import wave


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def trim(source, output, start, end=None, fade_ms=0):
    with wave.open(str(source), "rb") as src:
        channels, width, rate, count = src.getparams()[:4]
        stop = count if end is None else end
        if not 0 <= start < stop <= count:
            raise ValueError("Expected 0 <= start < end <= source frame count")
        fade = round(rate * fade_ms / 1000)
        if fade_ms < 0 or fade >= stop - start or (fade_ms and fade < 2):
            raise ValueError("Fade must be zero or 2+ frames shorter than the cut")
        if width not in (2, 3, 4) or channels not in (1, 2):
            raise ValueError("Use mono/stereo 16, 24 or 32 bit signed PCM WAV")
        src.setpos(start)
        header = bytearray(src.readframes(fade))
        if len(header) != fade * width * channels:
            raise ValueError("Truncated WAV")
        for i in range(0, len(header), width):
            sample = int.from_bytes(header[i:i + width], "little", signed=True)
            gain = (i // (channels * width)) / (fade - 1)
            header[i:i + width] = round(sample * gain).to_bytes(width, "little", signed=True)
        with output.open("xb") as raw:
            try:
                with wave.open(raw, "wb") as dst:
                    dst.setparams(src.getparams()._replace(nframes=stop - start))
                    dst.writeframesraw(header)
                    remaining = stop - start - fade
                    while remaining:
                        n = min(remaining, 65536)
                        data = src.readframes(n)
                        if len(data) != n * width * channels:
                            raise ValueError("Truncated WAV")
                        dst.writeframesraw(data)
                        remaining -= n
            except BaseException:
                output.unlink(missing_ok=True)
                raise
    return dict(source=str(source), source_sha256=digest(source), output=str(output),
                output_sha256=digest(output), rate=rate, start_frame=start,
                end_exclusive=stop, fade_frames=fade, duration_s=(stop - start) / rate,
                listening="not-assessed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start-frame", type=int, required=True)
    parser.add_argument("--end-frame", type=int)
    parser.add_argument("--fade-ms", type=float, default=0)
    args = parser.parse_args()
    print(json.dumps(trim(args.source, args.output, args.start_frame,
                          args.end_frame, args.fade_ms), ensure_ascii=False, indent=2))
