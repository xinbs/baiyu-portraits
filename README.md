# 白域写真 · baiyu-portraits

这个测试版把 [原写真项目](UPSTREAM.md) 的人物配置、40 个场景和提示词生成器接入了白域写真。第一版六幕和自定义场景也能使用同一套人物配置。真正出图仍需助手或其他支持参考图的图像工具。

**本版请从测试包解压安装。** GitHub 默认分支仍是第一版。已有旧版时可先解压至独立目录，让助手在本次对话中读取其中的 SKILL.md，避免同名安装冲突。

### 九幕联拍 · 十张图

把正脸照附给助手，说“用白域写真拍九幕，先让我看桃花长阶的背影和回眸。背影选好再拍近景，红伞和远殿别换边。”

~~~bash
# 一次导出九个场景。没有光影样片时凤冠自动使用单图版
python3 scripts/direct.py --series --json
# 只要撑伞和回眸两张，再加竹林、荷塘
python3 scripts/direct.py turn bamboo lotus
# 另有凤冠参考时，按双图方式导出
python3 scripts/direct.py --series --light --profile references/subject.example.json
~~~

九幕包含桃花长阶（背影、回眸）、竹海听雨、江南鱼灯、莲舟萤火、雪里白狐、雨夜车窗、旧影院、金月飞天、凤冠逆光。car 取上游 A2，rain 为另一条中文电车镜头。选 turn 会先列出 stairs。第二镜需要正脸和第一镜成片，脚本本身不生成图像。调优版凤冠写法与第一版 PROMPTS.md 中的选片输入有差异。

### 对助手说

> 读这个目录的 SKILL.md。以我附的正脸为唯一人物，先用原项目 A2 拍一张雨夜车窗，再拍江南鱼灯，最后自己设计一幕旧影院。前两幕保留原来的发型和眼镜，旧影院用手绘质感。分开出图，列出每幕用的参考图。

### 用命令导出

在技能目录中使用 Python 3.9+ 和 Node.js 22+，无需安装第三方包。默认不读取示例人物。为复现原文试拍，在以下命令后加 --profile references/subject.example.json。换人时把示例复制到自己的工作区，修改 person、hair、keep、ratio，再传入实际文件路径。

~~~bash
python3 scripts/direct.py --list
python3 scripts/direct.py --example car
python3 scripts/direct.py --example cinema
python3 scripts/direct.py A2 fish snow
python3 scripts/direct.py crown turn --light --trace
python3 scripts/direct.py --scene "竹林听雨" --scene "山上看云" --style "中国水墨" --lighting "雨后侧逆光" --ratio 4:5 --json
~~~

--example car 给原 A2 加入车灯、眼神及构图要求。--example cinema 是临时场景实测的复现入口。--scene 可重复使用，不要求预先写入库。--style 替换组风格，--lighting 增加布光指令。画幅、场景和造型词仍需检查是否冲突。--trace 可以查看原生成器的输入与输出。复现提示词不保证复现像素。

## 先试一张，无需安装

1. 打开 [PROMPTS.md](PROMPTS.md)，找到「江南鱼灯」，复制整段。
2. 在支持参考图的生图工具里附上自己或已获授权的成年人物正脸照。按照片修改发型、眼镜、年龄等描述。示例中的 20 岁是创作设定。
3. 粘贴提示词，生成一张竖图。试下一幕时，重新附最初的正脸照。别把鱼灯那张当成下一个场景的主角参考。

本项目提供场景、提示词和参考图顺序。实际出图需要你自己的图像生成工具。请先确认服务如何处理人像，不要把照片提交到 GitHub 仓库或公开 Issue。

## 本地安装

解压后把直接含 SKILL.md 的 baiyu-portraits 目录放入用户主目录下的 .agents/skills/（Codex）或 .claude/skills/（Claude Code）。已有同名安装时不要覆盖本地改动。重新打开对话，在 Codex 用 $baiyu-portraits，在 Claude Code 用 /baiyu-portraits 指定技能。

安装位置可查 [Codex 文档](https://developers.openai.com/codex/skills/) 和 [Claude Code 文档](https://code.claude.com/docs/en/skills)。

## 中文六幕和参考图

| 场景 | 脚本参数 | 依次附图 |
| --- | --- | --- |
| 雨夜车窗 | `rain` | 正脸 |
| 江南鱼灯 | `fish` | 正脸 |
| 雪里白狐 | `snow` | 正脸 |
| 凤冠逆光 | `crown` 或 `crown --light` | 默认仅正脸。有光影样片时用后者，先正脸、再样片 |
| 桃花长阶 | `stairs`、`turn` | 背影只附正脸。回眸先附正脸，再附生成的背影 |
| 金月飞天 | `moon` | 正脸 |

六个场景共七个镜头。凤冠还有一个单图备选，见提示词末尾。只有一张正脸时，清单默认选单图版。选 `turn` 会自动列出 `stairs`，有满意的背影可直接复用。

## 兼容第一版的纯 Python 离线导出

在仓库根目录运行。脚本只用 Python 3 标准库，不读照片、不联网。使用 Windows 时可把 `python3` 换成 `py -3`。

~~~bash
# 三个单图场景
python3 scripts/plan.py rain fish snow

# 与文章同序，包含凤冠双图版和桃花长阶的两个镜头
python3 scripts/plan.py rain fish snow crown turn moon --light

# 导出 JSON，方便在其他流程里读取
python3 scripts/plan.py turn --json
~~~

`--light` 用来选择有光影参考的提示词。实际生成时还得自己按顺序附图。脚本原样输出模板，换人物时需单独修改描述。可在 [场景库](references/scenes.json) 中按已有条目添加新场景，再用 `python3 scripts/plan.py 新场景代号` 检查。

## 拍完怎样检查

先对照眉眼、鼻尖和下颌，再看服装、道具、视线和光从哪里来。背影只适合检查构图和衣着。侧脸、重妆、插画风格都可能改变面部细节，连续镜头中的建筑位置也可能移动。相同输入不保证生成相同的脸。
