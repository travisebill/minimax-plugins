"""Regression tests for the standalone audio and vertical video helpers."""
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

PACKAGE = Path(__file__).resolve().parents[1] / "marketplace/plugins/three-kingdoms-focus-studio"
SKILLS = PACKAGE / "skills"
TRIM = SKILLS / "three-kingdoms-music-review/scripts/trim_wav.py"
CHECK = SKILLS / "three-kingdoms-music-shorts/scripts/check_short.py"
spec = spec_from_file_location("trim_wav", TRIM)
editor = module_from_spec(spec)
spec.loader.exec_module(editor)


class MusicDelivery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.source = self.work / "source.wav"
        self.output = self.work / "cut.wav"
        self.frames = bytes(range(256)) * 64
        with wave.open(str(self.source), "wb") as f:
            f.setparams((2, 2, 48000, 0, "NONE", ""))
            f.writeframes(self.frames)

    def test_fade_preserves_remainder_and_source(self):
        orig = self.source.read_bytes()
        result = editor.trim(self.source, self.output, 32, fade_ms=10)
        self.assertEqual(result["fade_frames"], 480)
        self.assertEqual(result["listening"], "not-assessed")
        self.assertEqual(self.source.read_bytes(), orig)
        with wave.open(str(self.output), "rb") as f:
            self.assertEqual(f.getnframes(), 4096 - 32)
            self.assertEqual(f.readframes(1), bytes(4))
            f.setpos(480)
            self.assertEqual(f.readframes(4096), self.frames[512 * 4:])

    def test_24bit_exclusive_end(self):
        with wave.open(str(self.source), "wb") as f:
            f.setparams((1, 3, 44100, 0, "NONE", ""))
            f.writeframes(self.frames[:12000])
        editor.trim(self.source, self.output, 100, 111)
        with wave.open(str(self.output), "rb") as f:
            self.assertEqual(f.readframes(100), self.frames[300:333])

    def test_refuse_overwrite_and_invalid_ranges(self):
        for start, end, fade in [(-1, None, 0), (4, 4, 0), (1, 5000, 0), (10, 11, 10)]:
            with self.assertRaises(ValueError):
                editor.trim(self.source, self.output, start, end, fade)
            self.assertFalse(self.output.exists())
        with self.assertRaises(FileExistsError):
            editor.trim(self.source, self.source, 1)

    def test_truncation_never_delivers_partial_cut(self):
        self.source.write_bytes(self.source.read_bytes()[:-4])
        with self.assertRaises(ValueError):
            editor.trim(self.source, self.output, 8)
        self.assertFalse(self.output.exists())

    def test_release_manifest(self):
        upstream = json.loads((PACKAGE / "UPSTREAM.json").read_text())
        version = json.loads((PACKAGE / "plugin.json").read_text())["version"]
        self.assertEqual(upstream["codex_version"], version)
        table = {f["codex_path"]: f["codex_sha256"] for f in upstream["files"] if f["codex_path"]}
        for path in (TRIM, CHECK, SKILLS / "three-kingdoms-music-shorts/SKILL.md"):
            self.assertEqual(table[path.relative_to(PACKAGE).as_posix()],
                             hashlib.sha256(path.read_bytes()).hexdigest())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "media tools required")
    def test_actual_decode_and_rejections(self):
        def render(name, tone=None):
            args = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=90x160:r=24:d=1"]
            if tone is not None:
                args.extend(["-f", "lavfi", "-i", f"sine=f={tone}:r=48000:d=1", "-ac", "2"])
            file = self.work / (name + ".mov")
            subprocess.run(args + ["-c:v", "mpeg4", "-c:a", "pcm_s16le", str(file)], check=True)
            return file

        def review(path, *options):
            p = subprocess.run([sys.executable, str(CHECK), str(path), "--width", "90",
                                "--height", "160", "--seconds", "1", *options],
                               capture_output=True, text=True)
            result = json.loads(p.stdout)
            self.assertEqual(p.returncode, 0 if result["technical_pass"] else 1)
            return result

        video = render("one", 440)
        ok = review(video)
        self.assertTrue(ok["technical_pass"], ok)
        self.assertEqual(ok["frames"], 24)
        self.assertEqual(ok["visual_review"], "not-assessed")
        self.assertFalse(review(video, "--seconds", "30")["technical_pass"])
        self.assertFalse(review(video, "--same-audio-as", str(render("two", 880)))["technical_pass"])
        self.assertFalse(review(render("silent"))["technical_pass"])
        self.assertFalse(review(self.source)["technical_pass"])


if __name__ == "__main__":
    unittest.main()
