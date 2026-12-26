"""Run with python3 -m unittest discover -s tests."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_plan(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / 'scripts/plan.py'), *args, '--json'],
        cwd=ROOT / 'tests', capture_output=True, encoding='utf-8'
    )


class PlanTest(unittest.TestCase):
    def shots(self, *args):
        result = run_plan(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_default(self):
        shots = self.shots()
        self.assertEqual(list(shots), ['rain', 'fish', 'snow', 'moon', 'crown-solo', 'stairs', 'turn'])
        self.assertEqual(shots['crown-solo']['refs'], ['人像'])

    def test_light(self):
        self.assertEqual(self.shots('crown', '--light')['crown']['refs'], ['人像', '光影'])

    def test_turn(self):
        shots = self.shots('turn', 'turn', 'stairs')
        self.assertEqual(list(shots), ['stairs', 'turn'])
        self.assertEqual(shots['turn']['refs'], ['人像', 'stairs'])

    def test_readme(self):
        self.assertEqual(list(self.shots('rain', 'fish', 'snow')), ['rain', 'fish', 'snow'])
        self.assertEqual(run_plan('unknown-scene').returncode, 2)

    def test_prompts_match(self):
        prompts = (ROOT / 'references/first-edition.md').read_text(encoding='utf-8')
        scenes = json.loads((ROOT / 'references/scenes.json').read_text(encoding='utf-8'))
        for shot in scenes.values():
            self.assertIn(shot['prompt'], prompts)
