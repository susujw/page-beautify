# page-beautify

页面美化 Skill。先出整页效果图并确认，再生成顶部背景、分类图形，接入图标，最后写成可运行页面。

## 安装

把整个目录放到对应工具的技能目录，例如：

- Cursor：`~/.cursor/skills/page-beautify/`
- Codex：`~/.codex/skills/page-beautify/`
- Claude Code：`~/.claude/skills/page-beautify/`

然后复制配置模板并填写自己的接口：

```bash
cp config.example.json config.json
```

在 `config.json` 中填写：

- `base_url`：OpenAI 兼容的生图接口地址
- `model`：模型名
- `api_key`：密钥

检查配置：

```bash
python scripts/generate_image.py check
```

`config.json` 只留在本机，不要提交到仓库。

## 使用

在 Agent 对话里直接说要美化或重做的页面，例如：

```text
帮我设计一个同城 app 的首页
```

一次出四张整页效果图，先选一张再确认。确认前不会继续生成背景、分类图或改页面代码。

## 规则摘要

- 生图核心提示词：现代化的页面
- 写页面时去掉 AI 味，不要一条线一个点那些风格
- 顶部背景可以把艺术字标题直接生成一整张
- 分类入口可以用生图
- 功能图标优先 MingCute，缺了再按 Remix Icon、Iconoir、IconPark 补
- 插画用 IconPark

详细流程见 [SKILL.md](SKILL.md)，配置和提示词见 [reference.md](reference.md)。

## License

MIT
