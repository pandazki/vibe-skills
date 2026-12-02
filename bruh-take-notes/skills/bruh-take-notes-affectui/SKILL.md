---
name: bruh-take-notes-affectui
description: Study visual and interaction design in affectUI when the user chooses that library. Credit the original work, implement with the project’s own primitives, and verify each change.
---

# Bruh, Take Notes. · affectUI

先和用户[确认范围和改动深度](../bruh-take-notes/SKILL.md#启动先确认两件事)，等答案齐了再查库。选择这个版本后，从 affectUI 寻找贴近任务的原件。Refine 保留项目原有设计语言；重做按已确认的视觉方向落实。

## 先扫全库，再挑原件

在本 skill 目录先跑 `glance`，看本次授权范围的所有分区、分类与条目。一轮扫一次，换权限再扫。用 `--category` 展开用途和链接，再按[用户旅程](references/index.md)缩小范围。

```sh
python3 scripts/affectui.py glance
python3 scripts/affectui.py glance --category Feedback
python3 scripts/affectui.py pick files
```

默认 Free。`AFFECTUI_TOKEN` 验证成功后包含 Pro。用户指定已配置的客户端时，各命令沿用 `--credential codex` 或 `--credential claude`。本地终端可用 `--credential prompt` 隐藏输入；`--credential free` 固定免费范围。验证失败就说明并按 Free 继续，key 留在凭据通道。

精选里没找到？用 `find "upload retry"` 搜当前可用目录。打开贴近任务的原件，亲手点、退、再来一次。用官方预览或 MCP 的 `get_component` 对照作者说明。记录你亲眼看到的层级、视觉反馈和动线，再用本项目的原语独立实现。只找到相邻机制，就写清它能证明哪一步。

## 记下做法，回产品验

Bruh，人家这一下为什么顺？把组件名字拿掉，你还能讲清用户刚才看见了什么、接下来能做什么吗？在 `takeNotes` 记作品名、作者或团队、原件链接与定位；为每个宿主单独写本地设计决定与预测。登记 `referencePolicy.mode = "supplied"`、`sources[slug] = 官方条目网址`，笔记用相同的 `sourceId` 和 `source`。[笔记字段](../bruh-take-notes/references/take-note.md)

[主流程](../bruh-take-notes/SKILL.md)负责建账、网页、分派和实拍。派工与终验走本目录的入口，核对官方来源、权限和本次修订的证据。输入或选项打开后，再对着原件看焦点与退出位置。[控件场景与实拍对账](../bruh-take-notes/references/control-states.md)。保留项也记下对应原件。

```sh
python3 scripts/affectui.py brief /path/to/audit entry-1 entry-2
python3 scripts/affectui.py finish /path/to/audit
```
