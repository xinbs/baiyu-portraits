# 白域写真 · baiyu-portraits

一张正脸照，六场戏。用同一位成年主角，拍雨夜车窗、江南鱼灯、雪里白狐、凤冠逆光、桃花长阶和金月飞天。

**[直接复制中文提示词](PROMPTS.md)**　·　[下载 ZIP](https://github.com/xinbs/baiyu-portraits/archive/refs/heads/main.zip)　·　[查看 Skill 规则](SKILL.md)

## 先试一张，无需安装

1. 打开 [PROMPTS.md](PROMPTS.md)，找到「江南鱼灯」，复制整段。
2. 在支持参考图的生图工具里附上自己或已获授权的成年人物正脸照。按照片修改发型、眼镜、年龄等描述。示例中的 20 岁是创作设定。
3. 粘贴提示词，生成一张竖图。试下一幕时，重新附最初的正脸照。别把鱼灯那张当成下一个场景的主角参考。

本项目提供场景、提示词和参考图顺序。实际出图需要你自己的图像生成工具。请先确认服务如何处理人像，不要把照片提交到 GitHub 仓库或公开 Issue。

## 安装到本地助手

按平时用的助手选一项即可。下面的终端命令适用于已安装 Git 的 macOS 或 Linux。

### Codex

可以直接在 Codex 对话框发这句话，仓库根目录就是 Skill。

~~~text
用 $skill-installer 从 GitHub 仓库 xinbs/baiyu-portraits 安装 Skill。路径为 .，安装名为 baiyu-portraits。
~~~

也可以在终端手动安装，二选一即可。

~~~bash
git clone https://github.com/xinbs/baiyu-portraits.git ~/.agents/skills/baiyu-portraits
~~~

打开新对话，附上正脸照，输入下面这句。如果暂时找不到 Skill，重启 Codex 再试。

~~~text
用 $baiyu-portraits 给这张照片拍雨夜车窗、江南鱼灯、雪里白狐三幕。前两幕留眼镜，第三幕摘掉。每一幕都重新附原照，分开出图。
~~~

### Claude Code

~~~bash
git clone https://github.com/xinbs/baiyu-portraits.git ~/.claude/skills/baiyu-portraits
~~~

在本地 Claude Code 对话中输入下面这句。没有接入生图工具时，先拿提示词即可。

~~~text
/baiyu-portraits 写一组桃花长阶的中文提示词，先背影，再回眸。逐张列出参考图顺序。
~~~

### 不用 Git

解压 ZIP，把含有 `SKILL.md` 的文件夹重命名为 `baiyu-portraits`，放入用户主目录下的 `.agents/skills/`（Codex）或 `.claude/skills/`（Claude Code）。Windows 的用户主目录是 `%USERPROFILE%`。检查文件夹下能直接看到 `SKILL.md`，避免多套一层目录。已有同名安装时先检查旧版及自己的改动。

安装位置可查 [Codex 文档](https://developers.openai.com/codex/skills/) 和 [Claude Code 文档](https://code.claude.com/docs/en/skills)。

## 选场景和参考图

| 场景 | 脚本参数 | 依次附图 |
| --- | --- | --- |
| 雨夜车窗 | `rain` | 正脸 |
| 江南鱼灯 | `fish` | 正脸 |
| 雪里白狐 | `snow` | 正脸 |
| 凤冠逆光 | `crown` 或 `crown --light` | 默认仅正脸。有光影样片时用后者，先正脸、再样片 |
| 桃花长阶 | `stairs`、`turn` | 背影只附正脸。回眸先附正脸，再附生成的背影 |
| 金月飞天 | `moon` | 正脸 |

六个场景共七个镜头。凤冠还有一个单图备选，见提示词末尾。只有一张正脸时，清单默认选单图版。选 `turn` 会自动列出 `stairs`，有满意的背影可直接复用。

## 用 Python 离线导出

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

## 来历

白域实验室参考了 [hungphamwp/bo-anh-dien-anh-ai](https://github.com/hungphamwp/bo-anh-dien-anh-ai) 将人物和场景分开管理的思路。中文提示词、附图规则和清单脚本由本项目另写，不依赖 Muse 或上游项目。仓库不含人物照片和样片。
