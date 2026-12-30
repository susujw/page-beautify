# 页面美化参考

按需阅读。主流程以 [SKILL.md](SKILL.md) 为准。

## 生图配置

配置文件：本 Skill 目录下的 `config.json`。

必填三项：

| 字段 | 含义 |
|------|------|
| `base_url` | 接口地址，例如 `https://api.example.com/v1` |
| `model` | 生图模型名 |
| `api_key` | 密钥 |

脚本会把地址规范成 OpenAI 兼容的图片接口：

- `https://host/v1` → `https://host/v1/images/generations`
- `https://host` → `https://host/v1/images/generations`
- 若已写成完整 `/images/generations`，则原样使用

可选字段：

| 字段 | 默认 | 含义 |
|------|------|------|
| `timeout_sec` | `180` | 超时秒数 |
| `default_size` | `auto` | 普通素材尺寸，默认自动 |
| `mockup_size` | `auto` | 整页效果图尺寸，默认自动 |
| `background_size` | `auto` | 背景图尺寸，默认自动 |
| `default_format` | `png` | 普通素材默认格式 |
| `mockup_format` | `png` | 整页效果图格式 |
| `background_format` | `jpeg` | 背景图格式 |
| `default_background` | `auto` | 普通素材默认背景 |
| `auth_header` | `Authorization` | 鉴权头名称 |
| `auth_scheme` | `Bearer` | 鉴权前缀；若接口要求直接传密钥，改成空字符串 |
| `extra_headers` | `{}` | 额外请求头 |
| `extra_body` | `{}` | 额外请求体字段 |

检查配置：

```bash
python scripts/generate_image.py check
```

生成图片：

```bash
python scripts/generate_image.py generate --kind mockup --format png --background opaque --prompt "..." --out assets/mockups/home.png
python scripts/generate_image.py generate --kind background --format jpeg --background opaque --prompt "..." --out assets/backgrounds/hero-title.jpg
python scripts/generate_image.py generate --kind asset --transparent --format png --prompt "..." --out assets/categories/cat-food.png
```

## 按需求传格式和透明参数

尺寸默认自动，请求里不传固定宽高。只有用户明确要求具体尺寸时，才加 `--size`。

每次生图都按用途给接口传参，不要一律用同一种格式。

| 用途 | `--kind` | `output_format` | `background` | 文件 |
|------|----------|-----------------|--------------|------|
| 整页效果图 | `mockup` | `png` | `opaque` | `.png` |
| 铺满背景、头图、带艺术字的顶图 | `background` | `jpeg` | `opaque` | `.jpg` |
| 分类图形、要叠在页面上的素材、抠图 | `asset` | `png` | `transparent` | `.png` |
| 需要透明且更小体积 | `asset` | `webp` | `transparent` | `.webp` |

对应命令参数：

- `--format png|jpeg|webp` → 请求体 `output_format`
- `--background auto|opaque|transparent` → 请求体 `background`
- `--transparent` → `background=transparent`，格式若不是 png/webp 会改成 png
- `--compression 0-100` → 仅 jpeg/webp 传 `output_compression`；png 不传
- `--quality` 仅在接口明确支持时再传。默认不传，由当前接口自行决定画质

透明图必须同时满足：`background=transparent`，并且 `output_format` 为 `png` 或 `webp`。提示词里写透明不够，接口参数也要带上。返回后检查 alpha；如果只是画了棋盘格，重新生成。

脚本只读取本 Skill 的 `config.json`。检查命令会脱敏显示密钥。不要把密钥写进项目代码、提交记录或回复正文。

若接口不是 OpenAI 兼容格式，先改 `extra_body` / `auth_header`；仍不通再改 `scripts/generate_image.py` 的请求与解析，不要临时另写一次性脚本。

## 核心提示词

每次生图都以这句话开头：

```text
现代化的页面
```

并紧接着写：

```text
不要有ai味 不要一条线一个点那些ai风格
```

`scripts/generate_image.py` 会自动加上这两段。调用时 `--prompt` 只需补页面类型、结构和品牌信息。

## 整页效果图提示词

效果图只用于定调。搜索、按钮、列表、表格最后用代码实现。顶部艺术字和分类图形在确认后继续生图落地。一次出四张图，四张都发给用户选择。用户选定一张并确认可以之前，不继续。

```text
现代化的页面。不要有ai味 不要一条线一个点那些ai风格。
[页面类型：后台仪表盘 / 登录页 / 营销落地页 / App首页]，画幅自动，真实产品界面。
结构清楚：顶栏、内容区、主操作。色板：[主色/辅色/背景色]。留白舒适，层级明确。
像已经上线的成熟产品，不像生成器拼出来的概念稿。
顶部主标题可以是艺术字或带装饰，直接画进头图。
分类入口如果是立体或插画图形，就按同一套画风画清楚。
搜索、按钮、底栏不要糊成无法点击的装饰。
不要设备外壳，不要水印。
```

后台页补充：信息密度中等，侧栏 + 顶栏 + 表格/卡片，少用大面积装饰图。
落地页和 App 首页补充：首屏主视觉、艺术字标题、分类入口、卖点分区。

## 背景图提示词

顶部背景图可以包含同城生活从这里开始那些文字 就是 艺术字或者带装饰的直接生成一整张就可以了。

无装饰标题、只要氛围底图时：

```text
现代化的页面背景。不要有ai味 不要一条线一个点那些ai风格。
用于 [登录页 / 落地页头图 / 卡片区底纹]。
色板锁定为 [主色/辅色/背景色]。
留出大块干净区域给真实文字和按钮。
不要文字、标志、控件、水印。
风格跟已确认的整页效果图一致。
```

效果图里已有艺术字或带装饰标题时，直接生成整张顶图：

```text
现代化的页面头图。不要有ai味 不要一条线一个点那些ai风格。
用于 App 首页或落地页顶部，直接生成一整张。
画面包含标题文字「[标题原文]」，做成艺术字或带装饰的标题，字形清楚可读。
场景、光线、城市或产品氛围跟已确认效果图一致。
顶部给城市切换和操作留出位置，底部给搜索框留出干净区域。
不要画搜索框、按钮、底栏、状态栏、水印。
不要再留一块空白等后期叠普通标题字。
```

生成后核对标题原文。错字、漏字、变形就重出整张，不要用普通 HTML 标题盖上去。搜索、城市、扫一扫仍用代码叠在图上。

## 分类图形提示词

下面那些分类也可以用生图来生成。

```text
现代化的页面分类图标。不要有ai味 不要一条线一个点那些ai风格。
单个分类图形，透明背景，不要文字。
主题：[美食探店 / 同城好物 / ...]。
风格跟已确认效果图的分类入口一致：立体、柔和、干净，同一套光影和透视。
主体居中，四周留白，不要边框，不要棋盘格。
```

同一组分类连续生成，提示词里重复同一套风格约束。分类名称用代码写在图下方。功能图标仍走 MingCute，不要把底栏和搜索也做成生图。

## 写页面时去掉 AI 味

实现页面时同步遵守：

- 不要有ai味
- 不要一条线一个点那些ai风格

具体要避开的常见样子：细线连小圆点、节点连线、粒子点阵、网格光点、电路纹、霓虹线框、无意义发光描边、漂浮光斑。

现代化的页面靠这些落地：真实文案、清楚层级、稳定间距、克制配色、正常按钮和表格、统一功能图标。顶部艺术字和分类图形跟已确认效果图走，装饰只服务阅读和操作。

## 图标选用

主要用mingcute 之后remixicon iconoir iconpark 辅助补充

1. 每个图标先查 MingCute：https://www.mingcute.com/
2. 没有再查 Remix Icon：https://remixicon.com/
3. 再没有查 Iconoir：https://iconoir.com/
4. 仍没有再用 IconPark：https://iconpark.oceanengine.com/official

同一页面规则：

- 尺寸统一为 16 / 20 / 24
- 颜色用 `currentColor` 或页面主色
- 默认线性；选中、强调再用对应填充
- 补进来的图标要跟 MingCute 的线宽和视觉重量接近
- 按需引入，不整库打包
- 底栏、搜索、点赞这些功能图标用图标库
- 分类入口如果效果图是立体或插画图形，用生图，不要用色块图标顶替

### MingCute 主库

| 项目 | 包 |
|------|----|
| Vue 3.5+ | `@mingcute/vue` |
| React 18/19 | `@mingcute/react` |
| 原生 HTML / 其他 | `@mingcute/vanilla` 或 `@mingcute/svg` |

Vue 3 示例：

```bash
npm install @mingcute/vue --save
```

```vue
<script setup lang="ts">
import { Home1Regular } from '@mingcute/vue/core-regular';
</script>

<template>
  <Home1Regular :size="20" color="currentColor" />
</template>
```

填充态用 `@mingcute/vue/core-filled` 或对应框架的 filled 入口。Vue 低于 3.5 时改用 `@mingcute/svg`。

### 辅助库

| 库 | Vue 3 | React | HTML |
|----|-------|-------|------|
| Remix Icon | `@remixicon/vue` | `@remixicon/react` | `remixicon` |
| Iconoir | `@iconoir/vue` | `iconoir-react` | `iconoir` |
| IconPark | `@icon-park/vue-next` | `@icon-park/react` | `@icon-park/svg` |

Vue 2 项目：MingCute 用 SVG，Remix / Iconoir / IconPark 也优先 SVG 或各自 Vue 2 可用包。

## IconPark 插画

插画没有 npm 包，从官网下载：

https://iconpark.oceanengine.com/illustrations

用法：

1. 打开插画页，按空状态、引导、行业、运营等场景选 **一套专辑**
2. 优先下载 SVG，保存到项目的 `assets/illustrations/` 或现有静态资源目录
3. 同一页面只用同一专辑，避免混搭画风
4. 能改色的插画，把主色改成页面主色
5. 用 `<img>` 或内联 SVG 放到空状态、引导区、卖点区

空状态、无数据、无权限、引导页优先用 IconPark 插画，不调用生图模型画插画。
