"""Packaging CLI regression: exports are the public installation boundary."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class PackageCLI(unittest.TestCase):
    def test_archives_include_waveform_and_preserve_existing_skills(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / 'codex'
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('dist', '__pycache__'))
            result = subprocess.run([sys.executable, str(copy / 'scripts/package_plugins.py')],
                                    capture_output=True, text=True,
                                    env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            music = next(p for p in report['plugins'] if p['name'] == 'three-kingdoms-focus-studio')
            self.assertIn('audio-reactive-waveform', music['skills'])
            self.assertIn('three-kingdoms-music-shorts', music['skills'])
            self.assertEqual(len(music['skills']), 9)
            learning = next(p for p in report['plugins'] if p['name'] == 'learning-game-studio')
            self.assertEqual(set(learning['skills']), {'learning-mechanics', 'learning-game-feel'})
            for archive in (f"three-kingdoms-focus-studio-{music['version']}-codex.zip",
                            'minimax-codex-plugins-bundle.zip'):
                with zipfile.ZipFile(copy / 'dist' / archive) as package:
                    names = package.namelist()
                    for item in ('yt-focus-music-pipeline/references/lyria.md',
                                 'yt-focus-music-pipeline/scripts/check_lyria.py',
                                 'three-kingdoms-music-shorts/scripts/check_short.py',
                                 'three-kingdoms-music-shorts/references/cat-comedy.md',
                                 'three-kingdoms-music-shorts/templates/shorts-plan.md',
                                 'three-kingdoms-music-review/scripts/trim_wav.py',
                                 'three-kingdoms-music-review/templates/listening.md',
                                 'yt-publish-strategy/templates/paired-release.md'):
                        self.assertTrue(any(n.endswith('/skills/' + item) for n in names), item)
                    for suffix in ('SKILL.md', 'scripts/render_waveform.py', 'requirements.txt',
                                   'assets/gold-mirrored.json', 'references/local-setup.md'):
                        self.assertTrue(any(n.endswith('skills/audio-reactive-waveform/' + suffix) for n in names), suffix)
                    self.assertFalse(any('__pycache__' in n or n.endswith(('.mov', '.wav', '.mp3')) for n in names))

    def test_archive_carries_afp_corpus_and_renderer(self):
        """AFP 套件可攜：語料與渲染器必須真的進了匯出檔，否則安裝後 skill 空殼。"""
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / 'codex'
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('dist', '__pycache__'))
            result = subprocess.run([sys.executable, str(copy / 'scripts/package_plugins.py')],
                                    capture_output=True, text=True,
                                    env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            afp = next(p for p in report['plugins'] if p['name'] == 'afpds-studio')
            self.assertEqual(set(afp['skills']), {'afpds-expert', 'afp-renderer'})
            archive = copy / 'dist' / f"afpds-studio-{afp['version']}-codex.zip"
            with zipfile.ZipFile(archive) as package:
                names = package.namelist()
                for suffix in ('SKILL.md', 'agents/openai.yaml',
                               'corpus/index.json',
                               'scripts/afp_render/render.py'):
                    self.assertTrue(
                        any(n.endswith('skills/afpds-expert/' + suffix)
                            or n.endswith('skills/afp-renderer/' + suffix)
                            for n in names), suffix)
                self.assertFalse(any('__pycache__' in n or n.endswith('.pyc') for n in names))


if __name__ == '__main__':
    unittest.main()
