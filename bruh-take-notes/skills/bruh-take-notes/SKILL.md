---
name: bruh-take-notes
description: Find and study visual references to refine or redesign an interface. Use when a user brings a design they admire or wants an agent to discover one. Implement in the project’s design language and verify the result in a visual audit.
---

# Bruh, Take Notes.

Bruh，你看看人家这一下做得多好。用户！用户！还是用户！到底这句话给了什么信息？用户的动机和动线有没有可能用到你这个信息？！盯着一个真实动作看。人家让用户少猜了哪一步？记下来，回自己的界面试。

## 启动先确认两件事

1. **范围多大？** 整个系统，还是某个子模块？局部就点名到模块、页面或交互。
2. **这次动多深？** Refine 沿用现有风格和交互逻辑。彻底重做可以换风格、重排交互，用用户指定或你调研选定的视觉参考落实新方向。

原请求已答的直接记下；有一项没说清，只问那一项，等用户回答再动手。整套系统也可以只做 refine。各模块授权不同时分别记范围和模式。只问方法就答方法，只要审计就停在走查网页。

确认后[建账](references/ledger.md)。用户给了资料，就从它出发。没有资料，先从用户要完成的动作、平台和原产品的视觉原语找方向，再主动寻找相关产品、设计师作品、平台指南或本项目优秀的既有界面。说明你选了谁的作品、具体哪一处值得研究。用户点名参考库时，可用 [affectUI 版](../bruh-take-notes-affectui/SKILL.md)或 [Beautiful UI 版](../bruh-take-notes-beautifului/SKILL.md)深入对应目录。

向设计者学习，也让读者找得到原作。观察信息层级、字重、留白、材质、状态和节奏。把结论写成用本项目的原语可以独立实现的决定，为作者和作品留下链接。[如何研究参考](references/using-a-reference.md)

## 先看懂，再派工

- **用户来干嘛？** 从真实入口走到第一个有用结果。全产品先排[旅程主次](references/product-review.md)，再按故事、测试、API 和界面入口逐项[登记覆盖范围](references/inventory.md)。同类交互的连续一致优先于局部精彩。
- **参考到底做对了哪一步？** 去原件里重做同一动作。记下具体状态、帧或原文，再写这处设计为何有效、本项目用什么原语实现、看见什么算有效。[如何观察和转化](references/using-a-reference.md) · [Take Note 与开工凭据](references/take-note.md)
- **拿什么验？** 留宿主改前实拍，动效或打断补录像。每条改动先跑 `python3 scripts/ledger.py brief <走查目录> --entry <行号>`，拿到本次修订凭据再派工。先做样片，按约定分批。[执行器分工](references/delivery.md)

## 收回来，看成品

协调者重开同一参考，看改前、改后和相邻界面，亲手走改前的同一个任务，再验新增能力。点进输入框、打开选项、改值再退回。哪个瞬间露出了另一套设计语言？[清点控件并验状态](references/control-states.md)。功能通了，视觉有没有跳？这一处漂亮，放回整套产品还对吗？证据缺哪一幕就记哪一幕。[视觉验收](references/visual-review.md)

首轮盘点就交[走查网页](references/ledger.md)。大任务把进度写回主表，用 `next <走查目录> --limit 12` 接续。整合后走完主要用户故事，核对全量清单再终验。
