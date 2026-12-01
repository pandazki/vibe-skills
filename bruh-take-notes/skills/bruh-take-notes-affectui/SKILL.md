---
name: bruh-take-notes-affectui
description: Refine or redesign UI with affectUI as the required interaction reference. Use when the user requests the affectUI variant or wants to benchmark a product against affectUI. Include Pro only with a verified user key.
---

# Bruh, Take Notes. · affectUI

先和用户[确认范围和改动深度](../bruh-take-notes/SKILL.md#启动先确认两件事)，等答案齐了再查库。Refine 沿用项目风格和交互逻辑；重做用用户指定的风格参考，缺省用 affectUI。两种深度都回到具体的 affectUI 原件看交互。

## 先扫全库，再挑原件

在本 skill 目录先跑 `glance`，看本次授权范围的所有分区、分类与条目。一轮扫一次，换权限再扫。用 `--category` 展开用途和链接，再按[用户旅程](references/index.md)缩小范围。

```sh
python3 scripts/affectui.py glance
python3 scripts/affectui.py glance --category Feedback
python3 scripts/affectui.py pick files
```

默认 Free。`AFFECTUI_TOKEN` 验证成功后包含 Pro。用户指定已配置的客户端时，各命令沿用 `--credential codex` 或 `--credential claude`。本地终端可用 `--credential prompt` 隐藏输入；`--credential free` 固定免费范围。验证失败就说明并按 Free 继续，key 留在凭据通道。

精选里没找到？用 `find "upload retry"` 搜当前可用目录。打开贴近任务的原件，亲手点、退、再来一次。MCP 的 `get_component` 查说明，`get_source` 对源码；没有 MCP 可用 `source SLUG --out /path/to/private/reference.tsx`。只找到相邻机制，就写清它能证明哪一步。

## 记下做法，回产品验

Bruh，人家这一下为什么顺？把组件名字拿掉，你还能讲清用户刚才看见了什么、接下来能做什么吗？在 `takeNotes` 记原件定位；每个宿主另写借法与预测。登记 `referencePolicy.mode = "supplied"`、`sources[slug] = 官方条目网址`，笔记用相同的 `sourceId` 和 `source`。[笔记字段](../bruh-take-notes/references/take-note.md)

[主流程](../bruh-take-notes/SKILL.md)负责建账、网页、分派和实拍。派工与终验走本目录的入口，核对官方来源、权限和本次修订的证据。输入或选项打开后，再对着原件看焦点与退出位置。[控件场景与实拍对账](../bruh-take-notes/references/control-states.md)。保留项也记下对应原件。

```sh
python3 scripts/affectui.py brief /path/to/audit entry-1 entry-2
python3 scripts/affectui.py finish /path/to/audit
```
