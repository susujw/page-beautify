---
name: page-beautify
description: >-
  Beautifies web pages by generating four mockups for selection, hero backgrounds that may include
  decorative titles, and category artwork through this skill's own image API
  config, applying MingCute icons first and Remix Icon, Iconoir, IconPark as
  supplements, then implementing the page in code. Use when the user asks to
  美化页面, 改版 UI, 重做落地页, 后台界面美化, 页面视觉, or generate page
  mockups and backgrounds.
---

# 页面美化

按固定顺序做页面美化：先定视觉，再出图，再接入图标，最后写页面。整页效果图只做视觉靶子。搜索、按钮、列表、表格用代码实现。

主要用mingcute 之后remixicon iconoir iconpark 辅助补充

顶部背景图可以包含同城生活从这里开始那些文字 就是 艺术字或者带装饰的直接生成一整张就可以了

下面那些分类也可以用生图来生成

## 视觉要求

生图的核心提示词就是：现代化的页面

做页面的时候还需要告诉ai不要有ai味 不要一条线一个点那些ai风格

生图和写页面都按这个执行。脚本会自动把核心提示词和去 AI 味约束加进每次生图请求。

最好生成第一个页面图片的时候 先给我确认 可以了再接着做

一次出四张图

## 何时使用

- 用户要美化、改版、重做页面视觉
- 需要先出页面效果图，再落地成可运行页面

## 资源分工

| 内容 | 做法 |
|------|------|
| 整页效果图、顶部背景图、分类图形 | 只用本 Skill 的生图配置和 `scripts/generate_image.py` |
| 顶部艺术字、装饰标题 | 跟背景一起生成一整张，不要再拆成普通 HTML 标题叠上去 |
| 分类入口图形 | 用生图，风格跟已确认效果图一致 |
| 功能图标 | 先用 MingCute，缺的再用 Remix Icon、Iconoir、IconPark 补 |
| 插画 | 只用 IconPark |
| 布局、搜索、列表、表单、表格、按钮 | 项目现有框架和组件 |

生图前先读 [reference.md](reference.md) 里的配置说明和提示词模板。示例见 [examples.md](examples.md)。

## 工作流

复制这份清单并跟踪进度：

```text
页面美化进度：
- [ ] 1. 读取现有页面、技术栈、组件库和真实内容
- [ ] 2. 检查本 Skill 的 config.json
- [ ] 3. 写出视觉 brief
- [ ] 4. 一次出四张整页效果图，发给用户选择
- [ ] 5. 用户选定一张并确认可以后，再生成顶部背景图和分类图形
- [ ] 6. 接入功能图标，分类图形用生图，插画用 IconPark
- [ ] 7. 按效果图实现页面，保留原业务逻辑
- [ ] 8. 浏览器对照效果图验收，顶图、艺术字、分类图形不能掉成普通字和图标库图标
```

### 1. 先读现有页面

确认技术栈、目录、主色、字体、组件库、路由和真实数据。后台页保留信息密度；落地页才加大视觉面积。沿用项目已有组件，只改视觉层。

### 2. 检查生图配置

配置文件是本 Skill 目录中的 `config.json`，用户自行填写：

- `base_url`：接口地址
- `model`：模型名
- `api_key`：密钥

在 Skill 目录执行：

```bash
python scripts/generate_image.py check
```

未配置完成时停止生图，请用户填写这三项。不要改用其他内置生图工具，也不要把密钥写进项目或回复。

### 3. 写视觉 brief

用几句话锁定：页面类型、色板、布局分区、顶部标题是否进背景图、分类图形风格、功能图标风格、插画场景。已有品牌色时跟品牌色走。整体必须是现代化的页面。画幅默认交给模型自动决定。功能图标默认 MingCute。分类入口跟效果图走，效果图是立体或插画图形时用生图。

### 4. 生成整页效果图

核心提示词固定为「现代化的页面」，再补页面类型和结构。尺寸默认自动，不要写死宽高。一次出四张图，四张都是同一页面、同一真实内容，但构图、色调和标题气质要能区分，方便选择。按 reference.md 的 mockup 提示词生成，保存到项目的 `assets/mockups/` 或现有静态资源目录：

```bash
python scripts/generate_image.py generate --kind mockup --format png --background opaque --prompt "..." --out <项目内路径>/page-mockup-1.png
python scripts/generate_image.py generate --kind mockup --format png --background opaque --prompt "..." --out <项目内路径>/page-mockup-2.png
python scripts/generate_image.py generate --kind mockup --format png --background opaque --prompt "..." --out <项目内路径>/page-mockup-3.png
python scripts/generate_image.py generate --kind mockup --format png --background opaque --prompt "..." --out <项目内路径>/page-mockup-4.png
```

提示词里写明：不要有ai味，不要一条线一个点那些ai风格。

四张页面图都生成后立刻停下来，把四张一起发给用户选择。标出第 1 到第 4 张，分别说明差异。用户明确选定一张，并表示可以之前，不生成背景图、分类图、不下载插画、不改页面代码。用户提出修改时，按意见重出四张页面图，再次确认。只有用户选定并确认可以了，才接着做后续步骤。

### 5. 生成顶部背景和分类图形

仅在用户从四张效果图里选定一张，并确认可以之后执行。只给真正需要氛围图的区域出图，例如登录页、落地页头图、App 首页顶图。背景同样是现代化的页面配套画面，不要有ai味，不要一条线一个点那些ai风格。

顶部背景图可以包含同城生活从这里开始那些文字 就是 艺术字或者带装饰的直接生成一整张就可以了。

- 效果图里的主标题是艺术字、手写感或带装饰时，把标题、装饰和场景一起生成整张背景
- 提示词写明标题原文，要求字形清楚、位置稳定
- 搜索框、城市切换、扫一扫等可交互控件不要画进背景，留给代码叠上去
- 生成后检查标题是否写对；写错就重出，不要再用普通字体重叠一层

```bash
python scripts/generate_image.py generate --kind background --format jpeg --background opaque --prompt "..." --out <项目内路径>/page-bg.jpg
```

下面那些分类也可以用生图来生成。

- 效果图里的分类是立体图标、插画入口、彩色图形时，按同一套风格逐个或成组生成
- 分类名称仍用代码写在图形下面，方便改文案
- 透明底分类图用 `--kind asset --transparent --format png`
- 同一组分类的画风、光影、透视、尺寸必须统一

```bash
python scripts/generate_image.py generate --kind asset --transparent --format png --prompt "..." --out <项目内路径>/cat-food.png
```

整页效果图和铺满背景用不透明图。只有需要叠在页面上的独立素材才用透明图。格式和透明参数说明见 [reference.md](reference.md)。

后台表格页通常用纯色或浅渐变即可，不必强行铺满背景图。后台功能图标仍用图标库，不要把表格操作按钮做成生图。

### 6. 接入图标和插画

功能图标选用顺序固定为：MingCute → Remix Icon → Iconoir → IconPark。细节见 [reference.md](reference.md)。

- 底栏、搜索、城市、点赞、更多、扫一扫这类功能图标，先在 MingCute 里找
- MingCute 没有的，再按 Remix Icon、Iconoir、IconPark 的顺序补
- 同一页面功能图标尺寸统一，线性对线性、填充对填充
- 分类入口如果已确认效果图用的是生图图形，不要再用图标库色块图标顶替
- 插画仍从 https://iconpark.oceanengine.com/illustrations 下载 SVG，同一页只用一套专辑

空状态、引导、无数据场景用 IconPark 插画。

### 7. 实现页面

写页面前先明确：不要有ai味，不要一条线一个点那些ai风格。做成现代化的页面。

1. 从已确认的效果图提取主色、背景色、字号、圆角、阴影、间距
2. 先搭结构和真实文案，再铺顶部整图、分类生图、功能图标、插画
3. 顶部艺术字已经在背景图里时，不要再叠一层普通 HTML 大标题
4. 保留原接口、路由、表单校验和权限逻辑
5. 资源路径写进项目，效果图可留作对照，页面本身不用效果图当截图贴上去
6. 装饰只用真实内容需要的分割、留白和生成素材；不要用细线、圆点、节点连线、粒子网格去“科技感”堆砌
7. 落地页要贴近已确认效果图：顶图、标题气质、分类图形、卡片层次都要对上，不能只换成普通字加色块图标

### 8. 验收

在浏览器打开改过的页面，桌面和窄屏都要看。对照已确认效果图检查：顶部背景是否带上艺术字标题、分类是否为同一套生图图形、搜索和底栏是否仍可点。列表和按钮文字可编辑，按钮可点，功能图标齐全，插画风格统一，背景不挡内容。同时检查页面是否仍有 AI 味：一条线一个点、无意义连线、粒子网格、霓虹线框。有浏览器工具时按真实点击路径走一遍，不要只看一张静态截图。

## 失败时

- 配置缺失：请用户填写 `config.json` 的地址、模型、密钥
- 生图失败：展示脚本报错，修正配置或提示词后重试
- 顶部标题写错、缺字、变形：重出整张背景，不要改回普通字体重叠
- 分类图形风格不齐：整组重出，不要混用图标库图标凑数
- MingCute 缺图标：按 Remix Icon、Iconoir、IconPark 顺序补，并记下补了哪些
- IconPark 插画下载失败：换同场景其他专辑，或先用图标把页面做完整并说明缺了哪张插画
