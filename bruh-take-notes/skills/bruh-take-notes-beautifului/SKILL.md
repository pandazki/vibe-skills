---
name: bruh-take-notes-beautifului
description: Refine or redesign UI using Beautiful UI by Turbo Product design studio as the required visual and interaction reference. Use when the user requests Beautiful UI, beautifului.dev, or this optional Bruh edition. Study real demos and reimplement natively without copying component source.
---

# Bruh, Take Notes. · Beautiful UI

这是可选版本，参考 [Beautiful UI](https://www.beautifului.dev/)，作者是 [Turbo Product design studio](https://turbodesign.co/)。与 affectUI 版并列，不替换主流程，也不把两家的目录或访问方式混用。

Codex 调用：`用 $bruh-take-notes-beautifului refine 当前项目的任务列表。`
Claude Code 调用：`/bruh-take-notes-beautifului refine 当前项目的任务列表。`

先按[主流程确认范围和深度](../bruh-take-notes/SKILL.md#启动先确认两件事)。Refine 从项目自己的视觉语言出发；重做再按用户指定的参考方向对齐。范围和深度已说明就直接记录。

## 先扫目录，再打开原件

下列命令在本 skill 目录运行。`glance` 从官方首页的真实 hash 导航和对应 section 读取当前全目录，一次完整看过再挑，不只看精选。网络或格式失败如实说明，在浏览器核实，不冒充已看过。

```sh
python3 scripts/beautifului.py glance
python3 scripts/beautifului.py routes
python3 scripts/beautifului.py pick compose
python3 scripts/beautifului.py find task
```

按[任务索引与实测起点](references/index.md)缩小范围，打开命令返回的完整链接。亲手切换 demo 实际提供的变体，展开内容、输入、选择、退出再回来。菜单打开后也要看，别只凭默认截图判断。记录当前真正存在的控件与状态；示例动画不证明生产后端能力。此版本通过公开网页观察，不要求 key，不假设 Pro、MCP 或组件下载接口。

## 读出视觉语言，写成自己的实现

先实拍参考，再回答：密度、层级、圆角、边线、阴影、字重、状态色与动效在这个动作里各做了什么？选两三个相关 demo 横向比较，区分共用规则与局部效果。Refine 把机制翻译到项目已有原语；重做也先写明确的视觉规则，避免把每个漂亮组件各搬一套。

在走查目录保存 `design-notes.md`，写出处与作者、观察日期、选中 demo 和变体、截图/录像定位、看到的视觉规则、宿主映射及有意差异。同步把可验的观察写进主表 `takeNotes`，每个改动行写自己的 `translation` 和 `prediction`。笔记文件不能代替逐行笔记。

只观察公开演示与截图，使用项目原有技术栈重新实现。不要点 Copy code / View code 获取组件实现，不抓取打包脚本或第三方源码，不把网页组件源码搬进项目。界面内用产品自己的内容；审计页与设计笔记保留 Beautiful UI / Turbo 的来源署名。

## 逐行开工，回宿主终验

[建账、证据与交接](../bruh-take-notes/SKILL.md)复用主流程。登记 `referencePolicy.mode = "supplied"`，`sources[hash-id] = 完整官方 hash 网址`；笔记的 `sourceId` 和 `source` 同样填写。例如 `task-rows` 对应 `https://www.beautifului.dev/#task-rows`。`locator` 点名变体与状态，`media` 留参考实拍；行为主张附录像或有定位的原文，不能靠截图推断时序。[笔记字段](../bruh-take-notes/references/take-note.md)

```sh
python3 scripts/beautifului.py brief /path/to/audit entry-1 entry-2
python3 scripts/beautifului.py finish /path/to/audit
```

本版入口先核对每行引用是否来自当前官方目录，再调用共享 ledger，生成本次修订回执并检查证据。保留项也用对应原件解释。实现后重新打开同一 demo 和宿主，重做预测动作，对照改前改后及相邻界面。核对展开、焦点、选择、禁用、退出和恢复，记录真实差异。[控件与实拍对账](../bruh-take-notes/references/control-states.md)
