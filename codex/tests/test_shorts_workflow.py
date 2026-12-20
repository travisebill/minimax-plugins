"""Keep the standalone Shorts workflow usable through both entry points."""
import hashlib
import json
from pathlib import Path
import unittest

PLUGIN = Path(__file__).resolve().parents[1] / 'marketplace/plugins/three-kingdoms-focus-studio'
SKILLS = PLUGIN / 'skills'
SHORTS = SKILLS / 'three-kingdoms-music-shorts'


class ShortsWorkflow(unittest.TestCase):
    def test_standalone_and_routed_workflow(self):
        guide = (SHORTS / 'SKILL.md').read_text(encoding='utf-8')
        pipeline = (SKILLS / 'yt-focus-music-pipeline/SKILL.md').read_text(encoding='utf-8')
        for text in (guide, pipeline):
            self.assertIn('references/cat-comedy.md)', text)
            self.assertIn('故事篇 A', text)
            self.assertIn('音樂篇 B', text)
        self.assertIn('templates/shorts-plan.md)', guide)
        self.assertNotIn('預設兩案共用音樂', guide)
        self.assertNotIn('雙版共用相同音軌', guide)

    def test_installed_resources_match_provenance(self):
        record = json.loads((PLUGIN / 'UPSTREAM.json').read_text(encoding='utf-8'))
        manifest = json.loads((PLUGIN / 'plugin.json').read_text(encoding='utf-8'))
        self.assertEqual(record['codex_version'], manifest['version'])
        by_path = {item['codex_path']: item for item in record['files'] if item['codex_path']}
        for path in (SHORTS / 'SKILL.md', SHORTS / 'references/cat-comedy.md',
                     SHORTS / 'templates/shorts-plan.md', SHORTS / 'agents/openai.yaml'):
            with self.subTest(resource=path.name):
                key = path.relative_to(PLUGIN).as_posix()
                self.assertEqual(by_path[key]['codex_sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
