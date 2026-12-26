from pathlib import Path
import unittest

PLUGIN = Path(__file__).resolve().parents[1] / 'marketplace/plugins/three-kingdoms-focus-studio'

class SoundDesignTests(unittest.TestCase):
    def test_each_route_has_sound_design_gate(self):
        for path in ('CODEX.md', 'skills/yt-focus-music-pipeline/SKILL.md', 'skills/three-kingdoms-music-shorts/SKILL.md', 'skills/three-kingdoms-vocal-single/SKILL.md'):
            with self.subTest(path=path):
                self.assertIn('sound-design.md)', (PLUGIN / path).read_text())
    def test_sound_design_contract_preserves_music_and_approval(self):
        guide = PLUGIN / 'skills/yt-focus-music-pipeline/references/sound-design.md'
        self.assertTrue(guide.is_file(), '缺少可攜式多音軌聲音設計規範')
        text = guide.read_text()
        for phrase in ('Lyria', '獨立音軌', '逐格', 'LUFS', '不重複提交', '授權', '不加聲音'):
            self.assertIn(phrase, text)
