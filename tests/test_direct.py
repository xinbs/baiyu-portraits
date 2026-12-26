import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / 'references/subject.example.json'


def run(*args):
    return subprocess.run([sys.executable, str(ROOT / 'scripts/direct.py'), *args, '--trace'],
                          cwd=ROOT / 'tests', text=True, capture_output=True)


class DirectTests(unittest.TestCase):
    def plan(self, *args):
        result = run(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_all_upstream(self):
        keys = [f'{g}{i}' for g in 'ABCDE' for i in range(1, 9)]
        for profile in [EXAMPLE, None]:
            with tempfile.TemporaryDirectory() as tmp:
                if profile:
                    expected = 'same chin-length black bob'
                else:
                    expected = 'same silver curls'
                    profile = Path(tmp) / 'p.json'
                    profile.write_text(json.dumps(dict(person='adult man', hair=expected, ratio='4:5')))
                shots = self.plan(*keys, '--profile', profile)
                self.assertEqual(list(shots), keys)
                self.assertEqual(len({r['trace']['source'] for r in shots.values()}), 40)
                for k, shot in shots.items():
                    self.assertIn(expected, shot['prompt'], k)
                    self.assertNotRegex(shot['prompt'], r"\b(his|him|menswear|men's|prince)\b")
                    self.assertIn(shot['trace']['group']['portrait']['canh'][k], shot['trace']['upstream'])
                    self.assertEqual(shot['refs'], ['人像'])

    def test_no_example_leak(self):
        for row in self.plan().values():
            self.assertNotRegex(row['prompt'], r'20岁|切角无框|中国女性|小花耳钉|chin-length')

    def test_customize(self):
        out = self.plan('--scene', '在旧影院手持票根', '--style', '淡彩', '--lighting', '投影逆光',
                        '--ratio', '4:5')['custom']
        for term in ('旧影院', '淡彩', '投影逆光', '4:5'):
            self.assertIn(term, out['prompt'])
        self.assertNotIn('visible pores', out['prompt'])
        self.assertNotIn('last image', out['prompt'])

    def test_two_pictures(self):
        r = self.plan('crown', 'turn', 'turn', '--light', '--profile', EXAMPLE)
        self.assertEqual(list(r), ['crown', 'stairs', 'turn'])
        self.assertEqual(r['crown']['refs'], ['人像', '光影'])
        self.assertEqual(r['turn']['refs'], ['人像', 'stairs'])
        for row in r.values():
            self.assertNotRegex(row['prompt'], 'last image|well lit|切角无框|chin-length')
        self.assertNotIn('copy the face', r['stairs']['prompt'])
        self.assertIn('crown-solo', self.plan('crown'))

    def test_crop(self):
        plan = self.plan('turn', 'crown', '--light', '--crop')
        self.assertEqual(plan['stairs']['refs'], ['人像'])
        self.assertEqual(plan['crown']['refs'], ['人像', '光影', '脸部特写'])
        self.assertIn('last image', plan['turn']['prompt'])

    def test_reject_bad_input(self):
        for args in [('not-in-catalog',), ('--ratio', '0:3'), ('--scene', '')]:
            self.assertEqual(run(*args).returncode, 2)

    def test_multiple_custom_scenes(self):
        r = self.plan('--scene', '青石巷', '--scene', '雪山')
        self.assertEqual(list(r), ['custom', 'custom2'])
        self.assertIn('青石巷', r['custom']['prompt'])
        self.assertIn('雪山', r['custom2']['prompt'])
        self.assertNotIn('青石巷', r['custom2']['prompt'])

    def test_example_can_change_person(self):
        c = self.plan('--example', 'cinema')['custom']['prompt']
        self.assertIn('旧影院', c)
        self.assertNotIn('chin-length', c)
        self.assertNotIn('切角无框', c)
        wide = self.plan('--example', 'cinema', '--ratio', '16:9')['custom']['prompt']
        self.assertIn('横幅', wide)
        self.assertNotRegex(wide, '她|竖幅')
        self.assertIn('红围巾', self.plan('--example', 'car')['A2']['prompt'])

    def test_series(self):
        shots = self.plan('--series', '--light', '--profile', EXAMPLE)
        self.assertEqual(list(shots), ['stairs', 'turn', 'bamboo', 'fish', 'lotus', 'snow',
                                      'car', 'cinema', 'moon', 'crown'])
        self.assertEqual(shots['turn']['refs'], ['人像', 'stairs'])
        for k in ['stairs', 'turn']:
            for detail in ['左上', '右手', '蝴蝶结', '桃花']:
                self.assertIn(detail, shots[k]['prompt'])
        self.assertNotIn('切角无框', shots['bamboo']['prompt'])
        self.assertIn('切角无框', shots['lotus']['prompt'])
        self.assertIn('保留切角无框眼镜', shots['cinema']['prompt'])
        self.assertEqual(self.plan('turn')['turn']['refs'], ['人像', 'stairs'])

    def test_series_defaults(self):
        shots = self.plan('--series')
        self.assertIn('crown-solo', shots)
        self.assertNotIn('镜腿', shots['car']['prompt'])
        self.assertNotIn('镜腿', shots['cinema']['prompt'])
        self.assertEqual(run('--series','snow').returncode, 2)

    def test_article_prompts(self):
        shots = self.plan('--series', '--light', '--profile', EXAMPLE)
        published = (ROOT / 'PROMPTS.md').read_text(encoding='utf-8')
        actual = re.findall(r'~~~text\n(.*?)\n~~~', published, flags=re.S)
        # The editor retained the original backlit portrait from the first shoot.
        first = json.loads((ROOT / 'references/scenes.json').read_text(encoding='utf-8'))
        expected = [first['crown']['prompt'] if k == 'crown' else s['prompt']
                    for k, s in shots.items()]
        self.assertEqual(actual, expected)
