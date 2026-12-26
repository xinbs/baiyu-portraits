"""Print an ordered shot list. No network, no photo access."""
import argparse
import json
from pathlib import Path

def main():
    db = json.loads((Path(__file__).resolve().parents[1] / "references/scenes.json").read_text(encoding="utf-8"))
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('shots', nargs='*', help=', '.join(db))
    p.add_argument('--light', action='store_true', help='已提供独立的凤冠光影参考图')
    p.add_argument('--json', action='store_true', help='导出 JSON 镜头清单')
    args = p.parse_args()
    plan = {}
    def add(key):
        if key not in db:
            p.error('没有该镜头 '+key+'，可选 '+', '.join(db))
        if key=='crown' and not args.light:
            key='crown-solo'
        if key=='turn':
            add('stairs')
        plan[key]=db[key]
    for key in args.shots or ['rain','fish','snow','moon','crown','stairs','turn']:
        add(key)
    if args.json:
        print(json.dumps(plan,ensure_ascii=False,indent=2))
    else:
        for key,row in plan.items():
            print('## '+key+' · '+row['title']+'\n\n依次附图  '+' → '.join(row['refs'])+'\n\n'+row['prompt']+'\n')

if __name__=='__main__':
    main()
