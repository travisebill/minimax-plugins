"""Exercise the shipped CLI without contacting any provider."""

import subprocess
import sys
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "marketplace/plugins/three-kingdoms-focus-studio/skills"
CHECK = SKILLS / "yt-focus-music-pipeline/scripts/check_lyria.py"


class LyriaPolicyTest(unittest.TestCase):
    def check(self, ok, selected="Lyria 4", latest="Lyria 4", stage="before",
              interface="flow", result=None):
        args = [sys.executable, str(CHECK), "--stage", stage, "--interface", interface,
                "--latest", latest, "--selected", selected]
        if result is not None:
            args.extend(["--result", result])
        process = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(process.returncode, 0 if ok else 2, process.stderr)

    def test_flow(self):
        self.check(True)
        for result in ("Lyria 4", "Made with Lyria 4"):
            self.check(True, stage="candidate", result=result)

    def test_floor_and_unverified_names(self):
        for value in ("Lyria 3", "Lyria 3.5", "Lyria 3.99", "Lyria 04", "Lyria 4 preview",
                      "Auto", "", "lyria-3-clip-preview", "Lyria 4 / Lyria 3.5"):
            with self.subTest(value=value):
                self.check(False, selected=value, latest=value)

    def test_future_release(self):
        self.check(False, latest="Lyria 4.1")
        self.check(True, latest="Lyria 4.1", selected="Lyria 4.1")
        self.check(True, latest="Lyria 10", selected="Lyria 10")

    def test_result_is_independent_and_required(self):
        for result in (None, "", "Lyria 3.5", "Made with Lyria 3.5", "lyria-4", "Lyria 4 preview"):
            with self.subTest(result=result):
                self.check(False, stage="candidate", result=result)
        self.check(False, result="Lyria 4")
        self.check(False, selected="Lyria 3.5", stage="candidate", result="Lyria 4")

    def test_api(self):
        self.check(True, interface="api", selected="lyria-4")
        self.check(True, interface="api", selected="lyria-4", stage="candidate", result="lyria-4")
        self.check(False, interface="api", selected="lyria-3.5")
        self.check(False, interface="api", selected="lyria-4", stage="candidate", result="Lyria 4")
        self.check(False, interface="api", selected="lyria-4", stage="candidate")

    def test_direct_entry_points(self):
        for name in ("yt-focus-music-pipeline", "three-kingdoms-focus-music",
                     "three-kingdoms-video-project", "three-kingdoms-vocal-single",
                     "three-kingdoms-music-review", "three-kingdoms-music-shorts",
                     "music3-instrumental-prompts"):
            with self.subTest(name=name):
                body = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("references/lyria.md", body)
                self.assertNotRegex(body, r"(?i)lyria[ -]3(?:\b|\.)")
