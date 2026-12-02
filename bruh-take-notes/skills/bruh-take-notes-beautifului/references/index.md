# 从任务找到原件

官网 [Beautiful UI](https://www.beautifului.dev/)，由 [Turbo Product design studio](https://turbodesign.co/) 创作。以下为 2026-12-02 的导航核实与浏览器实看起点，当前目录以 `glance` 为准。命令只读首页导航，不获取组件实现。

| 用户动作 | pick key | 优先原件与要看的一步 |
| --- | --- | --- |
| 等待、追踪进度 | `waiting` | Loading State、Thinking、Streaming Text、Tool Chips、Task Rows；展开后是否仍能看出当前工作 |
| 回答、授权与确认改动 | `approval` | Approval Card、Recommendation Card、Diff Table；选择如何影响下一步与计数 |
| 组织输入与编辑 | `compose` | Chat、Prompt Bar、Selection Actions、Code Block；打开选项后输入区域如何保持清楚 |
| 查知识与读来源 | `knowledge` | Search、Context Cards、Insight Cards；结果、来源、下一步的层级 |
| 浏览和批量处理记录 | `records` | Records Table、Filter Table、Diff Table；筛选或勾选前后的对照 |
| 导航与代理工作空间 | `workspace` | Sidebar Nav、Flowchart、Fine-tune Card、Agent Screen；展开后密度和定位 |

## 已亲看的起点，使用时重验

- [Task Rows](https://www.beautifului.dev/#task-rows) 有 Capsules / List，任务标题可展开子项。实看 List 是共用白底容器、细行分隔、左侧状态符号、右侧数量与状态胶囊；Capsules 将任务分开成卡片。状态会随演示变化，记录截图的时刻，不凭静态标题认定可重试。
- [Approval Card](https://www.beautifului.dev/#approval-card) 实际有三题、预设回答、Custom answer、前后题、Skip、Continue 与 Dismiss。初始 Continue 禁用。逐题选择后再检查状态变化，不能从隐藏 DOM 文本推断三题同时显示。
- [Chat](https://www.beautifului.dev/#chat-composer) 的 hash 不是 `#chat`。有 Flavors / Suppliers、Chat prompt、Send；白面板内使用浅灰用户气泡与更轻的过程文字。切页签后核对对话、输入与当前页签是否一致。
- [Prompt Bar](https://www.beautifului.dev/#prompt-bar) 有 Rounded / Pill。实看 Pill 时，`/` 命令面板和模型菜单都在输入栏上方；模型菜单为 Sprinkles 5 / Vanilla 1 / Freezer Burn 0.4，附 Flagship / Basic / Stale。另有附件与来源、dictation、发送。分别打开，检验键盘、关闭与恢复；不要把示例模型当真实模型服务。
- [Diff Table](https://www.beautifului.dev/#diff-table) 有可切换的改动行、Include adding Pistachio 勾选与 Apply 3 changes。实测取消 Pistachio 后，计数由 2 removals · 1 addition 变为 2 removals · 0 additions，按钮由 Apply 3 changes 变为 Apply 2 changes。使用时再对照行颜色与动作名称。

共用的外观观察：浅灰舞台承托白卡片，细边线与柔阴影区分层级，主文字接近黑色，辅助信息灰色，绿色用于完成、蓝色用于部分主要动作。以上是这次截图的观察，不是必须照搬的 token。切换官网 Light / Dark 后分别记录所选主题；不要把主题差异误判为组件规则。

其余导航已逐一核实有对应 section：`loading-state`、`thinking-state`、`streaming-text`、`tool-chips`、`recommendation-card`、`context-cards`、`records-table`、`filter-table`、`sidebar-nav`、`search`、`flowchart`、`insight-cards`、`code-block`、`fine-tune-card`、`selection-actions`、`agent-screen`。这只是目录核实，不能替代任务相关 demo 的亲手操作。
