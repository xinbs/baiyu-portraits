"""Compile a shot list via unmodified upstream ve.mjs in print-only mode."""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "vendor/bo-anh-dien-anh-ai"


def load(path):
    return Path(path).read_text(encoding='utf-8')


def read(path):
    return json.loads(load(path))


def neutral(text):
    for old, new in [('his', 'their'), ('him', 'them'), ("men's ", ''), ('menswear', 'tailoring'),
                     ('Young Vietnamese prince', 'Vietnamese royal heir'), ('young CEO', 'CEO')]:
        text = re.sub(r'\b' + re.escape(old) + r'\b', new, text)
    return text


def catalog():
    recipes = read(ROOT / 'references/recipes.json')
    recipes['crown-solo'] = dict(recipes['crown'], title='凤冠逆光·无光影参考')
    for group, body in read(UPSTREAM / 'config/bo-canh.json').items():
        for i, (name, value) in enumerate(body['canh'].items(), 1):
            recipes[group[0] + str(i)] = dict(
                title=name, source=group + '/' + name, scene=neutral(value),
                style=neutral(body['phong_cach']))
    return recipes


def profile(path, ratio):
    values = dict(person='adult subject', hair='same hairstyle as in the portrait',
                  keep='', ratio='9:16')
    if path:
        data = read(path)
        if not isinstance(data, dict) or set(data) - values.keys():
            raise ValueError('人物配置只接受 person、hair、keep、ratio')
        values.update(data)
    if ratio:
        values['ratio'] = ratio
    if any(not isinstance(v, str) or '\n' in v for v in values.values()):
        raise ValueError('人物配置每项应为单行文字')
    if not values['person'].strip() or not values['hair'].strip():
        raise ValueError('person 和 hair 不能为空')
    if not re.fullmatch(r'[1-9]\d{0,2}:[1-9]\d{0,2}', values['ratio']):
        raise ValueError('画幅示例 9:16、1:1、3:2')
    return values


def compile_shot(key, spec, who, args, folder):
    refs = ['人像']
    role = '图一是唯一的人物参考，保留眉眼、鼻尖、唇峰、下颌比例与年龄感。'
    if key == 'crown':
        refs.append('光影')
        role += '图二只取侧脸角度、光影、戏妆和色彩，勿混入图二的五官。'
    elif key == 'turn':
        refs.append('stairs')
        role += '图二只延续衣裙、红伞、发饰、天气和场景。'
    use_crop = args.crop and not spec.get('back')
    if use_crop:
        refs.append('脸部特写')
        role += '末图是同一个人的脸部裁切，仅供五官细节。'
    style = args.style or spec['style']
    shot = spec['scene']
    lighting = args.lighting or spec.get('lighting')
    if lighting:
        shot += ' 光线以此要求为准。' + lighting
    if not spec.get('restyle'):
        shot += ' ' + who['keep']
    shot = shot.strip()
    nv = dict(nguoi=who['person'], toc=spec.get('hair', who['hair']),
              ti_le=who['ratio'], linh_vat='', anh_mau=refs)
    group = {'portrait': dict(phong_cach=style, canh={key: shot})}
    for filename, data in [('nhan-vat.json', nv), ('bo-canh.json', group)]:
        (folder / filename).write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    result = subprocess.run(
        ['node', str(UPSTREAM / 'scripts/ve.mjs'), 'portrait', key, '--chi-in'],
        cwd=folder, check=True, capture_output=True, encoding='utf-8', timeout=15)
    header, raw = result.stdout.strip().split('\n', 1)
    if not header.startswith('### portrait / ' + key + ' ') or shot not in raw:
        raise ValueError('上游返回格式与预期不符')
    # Rewrite only fixed upstream fragments, never a user's own scene text.
    before, sep, after = raw.partition(style + ' Scene: ' + shot)
    if not sep or not after.startswith(' The face is large'):
        raise ValueError('无法定位上游场景段落')
    if not use_crop:
        before = before.replace('; the last image is a close-up of the face', '').replace(
            'from the close-up', 'from the first portrait')
    if key in ('crown', 'turn'):
        before = before.split('Ignore the clothes')[0] + 'Ignore only the original portrait clothing, background and pose. '
    if spec.get('art') or args.style:
        before = before.replace('Still frame from an award-winning theatrical feature film, starring', 'One artwork featuring')
        after = ' A single main subject. Natural anatomy. No text, logo or watermark.'
    if spec.get('back'):
        before = 'Show the same ' + nv['nguoi'] + ' from behind. '
        role = '图一只给人物体态，拍纯背影，勿露正脸。'
    prompt = f"画幅 {who['ratio']}，单幅，禁止拼图。{role}\n{before}{sep}{after}"
    out = dict(title=spec['title'], refs=refs, prompt=prompt)
    if args.trace:
        out['trace'] = dict(source=spec.get('source', key), person=nv, group=group, upstream=raw)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('shots', nargs='*', help='stairs turn bamboo fish lotus snow car cinema moon crown rain 或 A1…E8')
    p.add_argument('--profile', help='人物 JSON 文件')
    p.add_argument('--example', choices=['car', 'cinema'], help='加载实测构图和光线，可覆盖人物配置')
    p.add_argument('--ratio', help='覆盖人物画幅')
    p.add_argument('--scene', action='append', default=[], help='用自然语言增加一个场景，可重复')
    p.add_argument('--style', help='替换整组视觉风格')
    p.add_argument('--lighting', help='补充整组光线要求')
    p.add_argument('--light', action='store_true', help='凤冠有额外光影样片')
    p.add_argument('--crop', action='store_true', help='已备好同一人的额外脸部特写，放在最后')
    p.add_argument('--series', action='store_true', help='一次导出九幕十镜，含撑伞背影和回眸')
    p.add_argument('--list', action='store_true', help='查看镜头代号')
    p.add_argument('--trace', action='store_true', help='在 JSON 中附上游原始输出')
    p.add_argument('--json', action='store_true')
    args = p.parse_args()
    db = catalog()
    try:
        who = profile(args.profile, args.ratio)
    except (ValueError, OSError) as e:
        p.error(str(e))
    width, height = map(int, who['ratio'].split(':'))
    fields = dict(subject='她' if who['person'] == 'adult woman' else '主角',
                  orientation='竖幅' if width < height else '横幅' if width > height else '方幅')
    examples = read(ROOT / 'references/examples.json')
    db['car'] = dict(db['A2'], title='雨夜车窗', lighting=examples['car']['lighting'])
    cinema = examples['cinema']
    db['cinema'] = dict(title='旧影院', style=cinema['style'], art=True,
                        scene=cinema['scene'][0].format(**fields), lighting=cinema['lighting'].format(**fields))
    if '眼镜' not in who['keep'] and 'glasses' not in who['keep'].lower():
        for key in ('car', 'cinema'):
            db[key]['lighting'] = db[key]['lighting'].replace('眼镜不能遮瞳孔。','眼部无遮挡。').replace('无框眼镜的金属镜腿','脸侧轮廓').replace('近侧镜腿','近侧脸颊')
    if args.list:
        for k, spec in db.items():
            print(k, spec['title'], spec['scene'][:72])
        return
    try:
        if (args.series or args.example) and (args.shots or args.scene or (args.series and args.example)):
            p.error('--series、--example 与单独点场景三种用法任选一种')
        selected = list(args.shots)
        if args.example:
            selected = [args.example]
        if args.series:
            selected = ['stairs','turn','bamboo','fish','lotus','snow','car','cinema','moon','crown']
        for index, scene in enumerate(args.scene, 1):
            if not scene.strip():
                p.error('场景不能为空')
            key = 'custom' if index == 1 else f'custom{index}'
            db[key] = dict(title='自定义场景', style='有叙事感的电影肖像，光线自然。', scene=scene.strip())
            selected.append(key)
        if not selected:
            selected = ['rain', 'fish', 'snow', 'moon', 'crown', 'stairs', 'turn']
        order = {}
        for k in selected:
            if k == 'crown' and not args.light:
                k = 'crown-solo'
            if k == 'turn':
                order['stairs'] = db['stairs']
            if k not in db:
                p.error(f'未知镜头 {k}。用 --list 查看或用 --scene 描述新场景')
            order[k] = db[k]
        with tempfile.TemporaryDirectory() as d:
            plan = {k: compile_shot(k, v, who, args, Path(d)) for k, v in order.items()}
        if args.example:
            alias = 'A2' if args.example == 'car' else 'custom'
            plan = {alias: plan[args.example]}
    except FileNotFoundError as e:
        p.error('需要 Node.js 22+。也可用 plan.py 读取旧版模板。' if e.filename == 'node' else str(e))
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        p.error(str(e))
    if args.json or args.trace:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        for key, row in plan.items():
            print('## ' + key + ' · ' + row['title'] + '\n\n依次附图  ' + ' → '.join(row['refs']) + '\n\n' + row['prompt'] + '\n')


if __name__ == '__main__':
    main()
