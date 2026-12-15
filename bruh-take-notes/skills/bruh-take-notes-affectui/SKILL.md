---
name: bruh-take-notes-affectui
description: Study visual and interaction design in affectUI when the user chooses that library. Credit the original work, implement with the project’s own primitives, and verify each change.
---

# Bruh, Take Notes. · affectUI

用户点名了 affectUI，这一轮的对象 T 就在它的目录里找。[主 skill](../bruh-take-notes/SKILL.md) 的[走查方法](../bruh-take-notes/references/walk.md)照常用。打磨界面先在项目里走一遍任务，带着疑点选对象，再量差距、写预测、改进并沿原路复验。只研究参考就直接查库，不要求改动许可。这一版只多管两件事：怎样在库里把对象找准，以及核对官方来源和访问权限。

要改进时先和用户[确认范围和深度](../bruh-take-notes/SKILL.md#定对着什么借哪一面)，答案齐了再查库；范围没定就翻目录，容易被好看的条目带着走。建账用 `--provider affectui`。Refine 只向库借做法，项目原有的设计语言不动；重做按已确认的视觉方向落实。

## 先扫全库，再挑原件

对象要从比较里选出来，碰巧先看到的那一个不算。所以在本 skill 目录先跑 `glance`，看本次授权范围的所有分区、分类与条目。一轮扫一次，换权限再扫。用 `--category` 展开用途和链接，再按[用户旅程](references/index.md)缩小范围。

```sh
python3 scripts/affectui.py glance
python3 scripts/affectui.py glance --category Feedback
python3 scripts/affectui.py find "file browser" --job "compare versions" --save /path/to/audit/discovery/files.json
python3 scripts/affectui.py pick files
```

命令显示实际验证的 Pro 或 Free。默认读取环境及本机已配置的官方客户端凭据，自动模式只读取请求头、环境变量和指定的 affectUI 钥匙串项。使用自定义凭据助手时按所在客户端加 `--credential codex` 或 `--credential claude`。显式 `--credential free` 限于 Free。授权拒绝或网络失败时记录原因，仍可检查可用的免费原件。凭据留在原来的配置里，不抄进台账。

整页先用短名词搜页面，主要任务另填 `--job`。从分类发现更合适的布局时，按其名称继续 `find … --job … --save …`，将新结果加入 `moreSearches`。打开搜索返回的相关 Screens 看全页次序、Blocks 看哪些数据应放在一起，再用 Components 解决具体动作。保存搜索结果，在 [referenceStudies](../bruh-take-notes/references/reference-fit.md) 记录逐项去向、整屏可见的区域、改前能回答的问题与成品预期。只改控件时照常挑最贴合该动作的原件。用官方预览或 MCP 对照作者说明，亲手操作以后再保存实拍，差距要在动作里量。

## 记下做法，回产品验

Bruh，人家这一下为什么顺？把组件名字拿掉，你还能讲清用户刚才看见了什么、接下来能做什么吗？在 `takeNotes` 记作品名、作者或团队、原件链接与定位；为每个宿主单独写本地设计决定与预测。登记 `referencePolicy.mode = "supplied"`、`sources[slug] = 官方条目网址`，笔记用相同的 `sourceId` 和 `source`。[笔记字段](../bruh-take-notes/references/take-note.md)

建账、网页、分派和实拍都照[主流程](../bruh-take-notes/SKILL.md)。派工和终验走本目录的入口，它在锁定和终验之外还会核对官方来源、权限和本次修订的证据。输入或选项打开后，再对着原件看焦点与退出位置。[控件场景与实拍对账](../bruh-take-notes/references/control-states.md)。保留项也记下对应原件。

在宿主有同级视图或切换时，按[同组状态与切换](../bruh-take-notes/references/visual-review.md#同组状态与切换)登记参照的入口和共享基准，终验对照同视口的实拍。

```sh
python3 scripts/affectui.py brief /path/to/audit entry-1 entry-2
python3 scripts/affectui.py finish /path/to/audit
```
