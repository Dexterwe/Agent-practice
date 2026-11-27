---
name: 本地 Agent 任务工作台
description: 中文任务输入、执行结果与文件差异审批的现有视觉系统。
colors:
  ink: "#24362f"
  muted: "#63716a"
  line: "#dfe5df"
  accent: "#23654e"
  accent-hover: "#174b39"
  paper: "#ffffff"
  canvas: "#f6f7f5"
  composer: "#fafbf9"
  field-border: "#becbc1"
  field-placeholder: "#6e7b73"
  subdued-bg: "#f0f3ef"
  disabled-bg: "#e2e8e1"
  disabled-ink: "#667367"
  secondary-border: "#bac8be"
  secondary-ink: "#355443"
  secondary-hover-bg: "#edf3ed"
  secondary-hover-border: "#8ca596"
  status-ink: "#5a695f"
  success-ink: "#226044"
  success-bg: "#eaf4ec"
  warning-ink: "#85541b"
  warning-bg: "#fbf1df"
  code-bg: "#f3f5f1"
  inline-code-bg: "#edf2ec"
  inline-code-ink: "#315c40"
  diff-bg: "#fdfefd"
  diff-add-bg: "#e6f4e8"
  diff-add-ink: "#21613a"
  diff-remove-bg: "#fcebe8"
  diff-remove-ink: "#934638"
  diff-hunk-bg: "#eef5fa"
  diff-hunk-ink: "#436780"
  diff-header-ink: "#5c6d61"
  error-bg: "#fcf1e4"
  error-ink: "#775020"
typography:
  headline:
    fontFamily: "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "-0.02em"
  title:
    fontFamily: "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
    fontSize: "15px"
    fontWeight: 600
  body:
    fontFamily: "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
    fontSize: "14px"
    lineHeight: 1.95
  label:
    fontFamily: "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
    fontSize: "13px"
    fontWeight: 500
    lineHeight: 1.5
  hint:
    fontFamily: "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif"
    fontSize: "12px"
    lineHeight: 1.9
  code:
    fontFamily: "'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
    fontSize: "12px"
    lineHeight: 1.9
rounded:
  inline-code: "4px"
  status: "5px"
  quote: "6px"
  button: "7px"
  field: "8px"
  workbench: "14px"
spacing:
  "4": "4px"
  "8": "8px"
  "10": "10px"
  "12": "12px"
  "14": "14px"
  "16": "16px"
  "18": "18px"
  "20": "20px"
  "22": "22px"
  "24": "24px"
  "28": "28px"
  "30": "30px"
  "48": "48px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    rounded: "{rounded.button}"
    padding: "10px 18px"
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
  button-primary-disabled:
    backgroundColor: "{colors.disabled-bg}"
    textColor: "{colors.disabled-ink}"
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.secondary-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.button}"
    padding: "10px 18px"
  button-secondary-hover:
    backgroundColor: "{colors.secondary-hover-bg}"
  task-input:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.field}"
    padding: "14px"
    width: "100%"
  status-neutral:
    backgroundColor: "{colors.subdued-bg}"
    textColor: "{colors.status-ink}"
    rounded: "{rounded.status}"
    padding: "5px 10px"
  status-active:
    backgroundColor: "{colors.success-bg}"
    textColor: "{colors.success-ink}"
  status-warning:
    backgroundColor: "{colors.warning-bg}"
    textColor: "{colors.warning-ink}"
  workbench:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.workbench}"
  diff:
    backgroundColor: "{colors.diff-bg}"
    typography: "{typography.code}"
    padding: "14px 0"
---

# Design System: 本地 Agent 任务工作台

## Overview

**Creative North Star: "任务工作台"**

此处沿用页面已有标题作为描述，不新增品牌隐喻。界面把中文任务、执行结果和可核对的代码差异置于同一个工作区。正文与辅助信息有明确层级，绿色集中用于主要操作、链接和执行状态。

这是对当前实现的记录：灰白底色、细边线和小幅圆角构成平面容器；审批直接展开在结果区。代码和响应使用等宽字体，说明文字使用中文优先的无衬线字体。页面不依赖照片、装饰插画或浮层来建立层级。

**Key Characteristics:**

- 中文优先，任务、结果和状态可直接扫描。
- 绿色操作色，灰白容器，语义明确的差异行底色。
- 代码使用等宽字体，长行在代码块内部横向滚动。
- 桌面左右分栏，手机依照输入、结果的顺序上下排列。

提取依据：`web/src/style.css` 的实际声明、`web/src/App.vue` 的组件与状态，以及 `.impeccable/review/desktop.jpg`、`.impeccable/review/mobile.jpg` 的审批态截图。`PRODUCT.md` 仅用于核对中文可读、最小操作页的既定范围。前置令牌是规范值；没有提取实现中不存在的品牌承诺或色阶。

## Colors

### Primary

深绿色 `accent` 用于提交、同意审批、品牌图形、链接、输入光标和键盘焦点。`accent-hover` 是可用主要按钮的悬停色。绿色同时出现在成功状态和新增差异中，但这些语义各自使用前置令牌中的独立色对。

### Neutral

`canvas` 是页面底，`paper` 是结果区与可编辑输入底，`composer` 是输入侧栏底。`ink` 承担正文，`muted` 承担说明与统计标签，`line` 分隔区域。`subdued-bg` 用于只读输入及中性状态；禁用按钮使用独立的浅灰绿底与灰绿字。

### Semantic states

`success-*` 标记执行中或已收到回答；`warning-*` 标记等待审批、请求上限或待确认等状态。请求错误提示使用 `error-*`。差异中的 `diff-add-*`、`diff-remove-*` 与 `diff-hunk-*` 分别对应新增、删除和区块标识，`diff-header-ink` 对应文件头。它们是信息色，不是额外的装饰品牌色。

**The State Text Rule.** 状态必须保留可读文字，差异必须保留 `+`、`-`、`@@` 等原始标识；颜色提供辅助识别。

## Typography

中文与界面文字使用前置令牌中的无衬线字体栈。代码、任务标识和原始 API 响应使用等宽字体栈。实现没有声明远程字体加载，实际字形依赖设备上可用的字体。

页面标题使用 `headline`，手机缩小为（24px）；侧栏标签与结果标题使用 `title`。结果正文使用 `body`，手机为（13px）。正文行高宽松以容纳中文与混排代码。按钮采用 `label`；辅助说明主要在（11–12px），行高在（1.8–1.9）。状态标签为（11px / 500）。

结果中的 Markdown 标题使用三级尺寸（23px、19px、16px），字重（600）、行高（1.6）。统计数值使用等宽数字排版与（17px / 500），手机缩小为（16px）。代码块使用 `code`；行内代码相对正文为（0.9em）。

## Layout

页面居中，最大宽度（1400px），默认左右内边距（48px）。顶栏最小高度（82px），下方主内容顶距（44px）。工作区最小高度（600px），桌面采用输入列（320px）与可收缩结果列；视口至少（1300px）时输入列为（350px）。结果列允许缩到内容宽度以下，避免长代码撑宽页面。

输入区默认内边距（28px 24px），结果标题与统计区横向内边距（30px），回答与审批区内边距（28px 30px）。节奏由前置 spacing 中的实际间距构成；并非严格的单一步进网格。

视口不超过（850px）时，页面左右内边距改为（24px），输入列为（285px），结果主要横向内边距为（22px）。不超过（680px）时，页面左右内边距为（18px），工作区切为单列，输入区在结果区之前；输入区右边线改为底边线。顶栏压缩为（68px），隐藏顶栏说明，保留品牌与文档链接。

手机输入框最小高度由（190px）降到（135px），示例任务由纵向分隔行改为可换行的横向文字操作。结果内部主要横向内边距为（20px）。审批操作允许换行，手机按钮等分可用宽度。代码块、表格和差异各自横向滚动，长文件名与正文可换行。页面最小支持宽度在实现中设为（320px）。

## Elevation & Depth

当前界面没有阴影。深度来自灰白背景层、细边线以及分区的留白。工作区用（1px）边线围合，侧栏、结果标题、执行统计和原始响应区域用同类分隔线组织。审批保持在文档流内，没有模态遮罩、悬浮审批或固定底部操作条。

## Shapes

外层工作区采用 `workbench` 圆角，输入框、文件差异、代码块和错误提示采用 `field` 圆角，按钮采用 `button` 圆角。状态标签、引用块与行内代码分别使用前置令牌中对应的较小圆角。状态点与加载指示器为圆形；它们表达状态，不充当装饰。

## Components

### Buttons

主要按钮使用深绿底与白字；次要按钮使用白底、灰绿边线和深绿灰文字。两者最小高度（42px），内边距与圆角见前置令牌。悬停只作用于可用按钮，过渡为背景色和边线色（150ms ease）。主要按钮禁用时切换到灰绿配色，并显示禁止指针。

提交按钮横向填满输入区，通常在右侧显示箭头，禁用时居中文字。审批中主要按钮为“同意并继续”，次要按钮为“拒绝并继续”，共同放在差异下方。手机“新任务”按钮使用较紧凑的（36px）最小高度与（7px 12px）内边距。

### Inputs / Fields

任务框为白底、细灰绿边线、可纵向调整高度的多行输入，字体（14px）、行高（1.9）。只读态改用 `subdued-bg` 与普通分隔线色，同时保留任务内容。说明文字紧邻字段，并通过关联描述提供上下文。示例任务只填入内容，不自动提交。

### Navigation

顶部为品牌图形、名称、简短说明与右对齐的 API 文档链接。导航没有选中标签或侧边菜单。文档链接悬停时出现下划线，手机隐藏说明文字以保留必要入口。品牌图形与其他图标均来自当前组件中的内联描边 SVG。

### Status chips

状态标签包含同色小圆点与文字，圆角、内边距和色对见前置令牌。执行中和已收到回答共用绿色状态色，需判断的状态用暖色，中性等待用灰绿色。执行中的圆点使用（1.6s ease-in-out）透明度循环；加载圈为（1s linear）旋转。减少动态效果偏好会禁用这些动画及过渡。

### Cards / Containers

工作区是一个共享边框的大容器，内部按输入、结果标题、统计与内容分区。文件差异是结果中的独立细边框容器，顶部文件名行使用代码底色；这类容器不加投影。原始响应使用可折叠 details，展开后显示有限高的代码块（最大高度 340px）。

### Inline approval diff

审批先显示问题与文件数量，再逐文件显示路径与差异，最后给出决定操作和说明。差异保持等宽字体、原始行与前缀，新增、删除和区块标记各自着色。差异横向滚动，单行不被强制折断；文件路径允许换行。差异区可获得键盘焦点。

### Focus and feedback

可聚焦元素使用绿色实线轮廓（2px）与轮廓外偏移（4px）。交互反馈通过状态文字、内联加载、错误提示和禁用/只读状态表达。结果变化后标题可被程序聚焦；手机滚动到结果标题。未实现的实时进度不画成百分比或步骤完成状态。

## Do's and Don'ts

### Do:

- **Do** 使用现有前置令牌维护灰白层级、深绿色操作和语义差异色。
- **Do** 在窄屏保留输入在前、结果在后的阅读顺序。
- **Do** 让代码差异保留等宽字体、前缀和可横向滚动的原始行。
- **Do** 为可操作控件保留可见焦点，为状态保留文字说明。
- **Do** 让审批问题、文件路径、差异和决定按钮在结果区内连贯出现。

### Don't:

- **Don't** 为当前平面容器添加阴影、装饰渐变或新的品牌色。
- **Don't** 仅凭颜色区分等待、错误、成功或差异操作。
- **Don't** 用超出容器的长代码行撑宽整个页面。
- **Don't** 在这个最小任务页新增营销、账户或任务队列界面。
- **Don't** 把加载动画或绿色状态标签表达为未经后端确认的进度与写入成功。
