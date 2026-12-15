---
name: bruh-take-notes-beautifului
description: Refine or redesign UI using Beautiful UI by Turbo Product design studio as the required visual and interaction reference. Use when the user requests Beautiful UI, beautifului.dev, or this optional Bruh edition. Study real demos, credit the designers, and implement what you learn using the project’s own primitives.
---

# Bruh, Take Notes. · Beautiful UI

这是可选版本，参考 [Beautiful UI](https://www.beautifului.dev/)，作者是 [Turbo Product design studio](https://turbodesign.co/)。这间工作室为同一份内容做了多种可操作的设计，很适合研究一个选择会怎样影响阅读。

Codex 调用：`用 $bruh-take-notes-beautifului refine 当前项目的任务列表。`
Claude Code 调用：`/bruh-take-notes-beautifului refine 当前项目的任务列表。`

用户点名了 Beautiful UI，这一轮的对象 T 就在它的 demo 里找。[主 skill](../bruh-take-notes/SKILL.md) 的[走查方法](../bruh-take-notes/references/walk.md)照常用。打磨界面先在项目里走一遍任务，带着疑点选对象，再量差距、写预测、改进并沿原路复验。只研究参考就直接查库，不要求改动许可。这一版只多管怎样在目录里把对象找准，并核对它确实来自当前的官方目录。

要改进时先按[主流程确认范围和深度](../bruh-take-notes/SKILL.md#定对着什么借哪一面)。Refine 从项目自己的视觉语言出发，只向 demo 借做法；重做再按用户指定的参考方向对齐。范围和深度已说明就直接记录，建账用 `--provider beautifului`。

## 先扫目录，再打开原件

下列命令在本 skill 目录运行。`glance` 从官方首页的真实 hash 导航和对应 section 读取当前全目录。完整看过一遍再挑，对象才是比较出来的，只看精选等于让别人替你选。网络或格式失败时照实说明，改在浏览器里核实；没看到的目录不能算看过。

```sh
python3 scripts/beautifului.py glance
python3 scripts/beautifului.py routes
python3 scripts/beautifului.py pick compose
python3 scripts/beautifului.py find workspace --job "monitor agent" --save /path/to/audit/discovery/workspace.json
```

先查宿主名和用户任务，打开可比的整体布局，再挑局部交互。Agent Screen 可研究工作区，Task Rows 可研究任务行。如果用户要整页打磨，当前权限和目录只有局部参考，保存查询结果并用项目或用户提供的可比整屏补证据。按[整页研究和验收](../bruh-take-notes/references/reference-fit.md)记录可见区域和原页问题。

按[任务索引与实测起点](references/index.md)缩小范围，打开命令返回的完整链接。亲手切换 demo 实际提供的变体，展开内容、输入、选择、退出再回来。菜单打开以后也要看，默认截图里没有展开后的样子。记录当前真正存在的控件与状态；示例动画证明不了生产后端的能力。官方公开网页可以直接操作，无需密钥。

## 读出视觉语言，写成自己的实现

先实拍参考，再回答：密度、层级、圆角、边线、阴影、字重、状态色与动效在这个动作里各做了什么？选两三个相关 demo 横向比较，区分共用规则与局部效果。Refine 把机制翻译到项目已有原语；重做也先写明确的视觉规则，核对这些规则在相邻页面是否连贯。

在主表 `takeNotes` 记录作者与原作链接、demo 变体、画面定位及设计观察。用项目组件独立实现，每个宿主在 `translation` 和 `prediction` 写明自己的取舍和预期结果。在走查网页保留 Beautiful UI 与 Turbo 的署名，让读者能回到那一处设计。

## 逐行开工，回宿主终验

[建账、证据与交接](../bruh-take-notes/SKILL.md)复用主流程。登记 `referencePolicy.mode = "supplied"`，`sources[hash-id] = 完整官方 hash 网址`；笔记的 `sourceId` 和 `source` 同样填写。例如 `task-rows` 对应 `https://www.beautifului.dev/#task-rows`。`locator` 点名变体与状态，`media` 留参考实拍。行为主张附录像或有定位的原文，时序从截图里推不出来。[笔记字段](../bruh-take-notes/references/take-note.md)

```sh
python3 scripts/beautifului.py brief /path/to/audit entry-1 entry-2
python3 scripts/beautifului.py finish /path/to/audit
```

本版入口先核对每行引用是否来自当前官方目录，再调用共享 ledger，生成本次修订回执并检查证据。保留项也用对应原件解释。实现后重新打开同一 demo 和宿主，重做预测动作，对照改前改后及相邻界面。核对展开、焦点、选择、禁用、退出和恢复，记录真实差异。[控件与实拍对账](../bruh-take-notes/references/control-states.md)

在宿主有同级视图或切换时，按[同组状态与切换](../bruh-take-notes/references/visual-review.md#同组状态与切换)登记参照的入口和共享基准，终验对照同视口的实拍。
