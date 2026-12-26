# 白域写真 · baiyu-portraits

用同一张正脸照拍九个场景。桃花长阶分成撑伞和回眸两个镜头，整组共十张。也可以只选一幕，或自己写一个新场景。

**[复制文章十张选片的提示词](PROMPTS.md)**　·　[下载九幕版 ZIP](https://github.com/xinbs/baiyu-portraits/archive/refs/tags/v2.0.0.zip)　·　[原项目和许可](UPSTREAM.md)

## 先试一张

打开 [PROMPTS.md](PROMPTS.md)，找到「江南鱼灯」。把年龄、发型、眼镜等描述改成自己的，附上一张有权使用的成年人物照片，在支持参考图的生图工具里粘贴整段文字。无需安装任何脚本。

想拍回眸，先做桃花长阶的背影。下一张先附最初的正脸，再附选好的背影。第一张给五官，第二张延续发簪、衣裙、伞和远殿。换到别的场景时，重新附最初那张正脸。

这里只提供技能、输入文字和脚本。请不要将人像提交到 GitHub 仓库或公开 Issue。真正出图需要你自己的图像生成工具，请先确认它如何处理人像。

## 安装与使用

任选一种安装方式。脚本导出需要 **Python 3.9+ 和 Node.js 22+**，无需安装第三方包。若助手未接入生图工具，可以先让它给出每张图的提示词和附图顺序。

### Codex

在对话框中发送下面这句。技能位于仓库根目录，路径是一个英文句点。

~~~text
用 $skill-installer 从 GitHub 仓库 xinbs/baiyu-portraits 安装 Skill。路径为 .，安装名为 baiyu-portraits。
~~~

或在装有 Git 的 macOS、Linux 终端手动安装，二选一即可。

~~~bash
git clone https://github.com/xinbs/baiyu-portraits.git ~/.agents/skills/baiyu-portraits
~~~

新开对话，附上人像，输入下面这句。找不到技能时可重启 Codex 再试。

~~~text
用 $baiyu-portraits 给这张正脸照拍九幕写真。先拍撑伞上山的背影，等我选好，再用原始正脸和背影拍回眸。保持远殿在左上、红伞在右。其余场景分开出图。
~~~

### Claude Code

在装有 Git 的 macOS、Linux 终端安装。

~~~bash
git clone https://github.com/xinbs/baiyu-portraits.git ~/.claude/skills/baiyu-portraits
~~~

在本地 Claude Code 对话中输入下面这行。

~~~text
/baiyu-portraits 按九幕联拍导出十个镜头的提示词和附图顺序，先不出图。
~~~

### 手动安装或升级

把 ZIP 解压后直接包含 SKILL.md 的目录改名为 baiyu-portraits，放入用户主目录下的 `.agents/skills/`（Codex）或 `.claude/skills/`（Claude Code）。Windows 用户主目录是 `%USERPROFILE%`。避免多套一层文件夹。

已有旧版时先确认安装位置，保留自己的修改。通过 Git 克隆且工作区干净时，在原目录运行 `git pull --ff-only`。安装器或 ZIP 用户可先把原文件夹备份到技能搜索路径之外再安装。打开新对话，确认目录中有 `scripts/direct.py`。

安装位置见 [Codex 文档](https://developers.openai.com/codex/skills/) 与 [Claude Code 文档](https://code.claude.com/docs/en/skills)。

## 九幕联拍

| 场景 | 镜头代号 | 按顺序附图 |
| --- | --- | --- |
| 桃花长阶、红伞回眸 | stairs、turn | 背影附正脸。回眸附正脸和选定的背影 |
| 竹海听雨 | bamboo | 正脸 |
| 江南鱼灯 | fish | 正脸 |
| 莲舟萤火 | lotus | 正脸 |
| 雪里白狐 | snow | 正脸 |
| 雨夜车窗 | car | 正脸。沿用上游 A2，增加布光和构图要求 |
| 旧影院 | cinema | 正脸 |
| 金月飞天 | moon | 正脸 |
| 凤冠逆光 | crown | 默认只附正脸。另有戏妆参考时加 --light，先正脸再样片 |

只选 turn 会自动把 stairs 排在前面，已有背影就复用。判断连贯性时，先看远殿和红伞有没有换边，再看握伞的手、发饰、光向和服装。文章凤冠沿用首轮选片，[完整输入](PROMPTS.md) 也沿用那一条，脚本导出的是后来复拍的版本。

## 在终端导出

在技能根目录运行。Windows 可把 python3 换成 py -3。默认人物没有固定的性别、年龄数字和配饰。需要定制时，将 [人物示例](references/subject.example.json) 复制到自己的工作区，修改 person、hair、keep、ratio 后，用 --profile 指向它。

~~~bash
# 全组。把 --json 去掉可直接阅读
python3 scripts/direct.py --series --json

# 撑伞和回眸两张
python3 scripts/direct.py turn

# 演示人物、凤冠双图版，附上游输出用于核对
python3 scripts/direct.py --series --light --profile references/subject.example.json --trace

# 查看可选镜头，或混选原项目和中文场景
python3 scripts/direct.py --list
python3 scripts/direct.py A2 car bamboo lotus

# 临时设计两幕，不必改场景库
python3 scripts/direct.py --scene "竹林听雨" --scene "山上看云" --style "中国水墨" --lighting "雨后侧逆光" --ratio 4:5
~~~

--series、--example 和单独选镜头三种方式任选其一。--scene 可重复，--style 和 --lighting 影响整组。--crop 只在另有同一人脸部裁切图时使用。脚本不读照片、不联网，生成每张图片时仍需按 refs 附图。输出的 prompt 是最终指令，trace.upstream 用于查看调整前的文字。相同输入也可能出现面部差异或道具换位。

## 从原项目到白域写真

[hungphamwp/bo-anh-dien-anh-ai](https://github.com/hungphamwp/bo-anh-dien-anh-ai/tree/27e33d45b984cadb219c4f3f788f2cf903fe5441) 提供五组共 40 个场景、人物配置和生成器。白域用原版 ve.mjs 的 --chi-in 模式逐镜导出，在外层处理角色代词、画幅、背影和双图分工。比如，原生成器默认末图是脸部特写，回眸镜头把末图用作上一张背影，脚本会改写这条指令。

仓库已附固定版本的原项目所需文件，无需另外下载。白域入口不启动 Muse。上游脚本的联网模式和许可详见 [UPSTREAM.md](UPSTREAM.md)。

第一版的六幕可继续使用 [旧版输入](references/first-edition.md) 和 `python3 scripts/plan.py rain fish snow`。该脚本只用 Python 标准库，rain 是夜行电车，九幕版的 car 是汽车后座。运行完整测试可用 `python3 -m unittest discover -s tests -v`。
