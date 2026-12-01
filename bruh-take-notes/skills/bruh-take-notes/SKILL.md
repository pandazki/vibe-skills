---
name: bruh-take-notes
description: Audit, refine or redesign an interface from user journeys and concrete references. Use for “参考它改好这里”, faithful recreation, or a product-wide UI/UX and motion pass. Produce a browsable audit with comparable visual evidence.
---

# Bruh, Take Notes.

用户！用户！还是用户！到底这句话给了什么信息？用户的动机和动线有没有可能用到你这个信息？！盯着一个真实动作看。人家让用户少猜了哪一步？记下来，回自己的界面试。

## 启动先确认两件事

1. **范围多大？** 整个系统，还是某个子模块？局部就点名到模块、页面或交互。
2. **这次动多深？** Refine 沿用现有风格和交互逻辑。彻底重做可以换风格、重排交互，用用户给的参考，或默认用 affectUI 定方向。

原请求已答的直接记下；有一项没说清，只问那一项，等用户回答再动手。整套系统也可以只做 refine。各模块授权不同时分别记范围和模式。只问方法就答方法，只要审计就停在走查网页。

确认后[建账](references/ledger.md)。Refine 无需用户找风格图：从产品自己的原语出发，内部对照 affectUI 的焦点、等待、打断、恢复等细节，把改进做回原产品。用户给的图或视频按指定用途看。重做先落实风格来源；用户说要补图就等图，采用默认参考就从[授权目录](../bruh-take-notes-affectui/references/index.md)挑出具体原件。在网页里留出处，产品界面说自己的话。

## 先看懂，再派工

- **用户来干嘛？** 从真实入口走到第一个有用结果。全产品先排[旅程主次](references/product-review.md)，再按故事、测试、API 和界面入口逐项[登记覆盖范围](references/inventory.md)。同类交互的连续一致优先于局部精彩。
- **参考到底做对了哪一步？** 去原件里重做同一动作。记下具体状态、帧或原文，再写本项目要借什么、看见什么算有效。[怎样借鉴与复刻](references/using-a-reference.md) · [Take Note 与开工凭据](references/take-note.md)
- **拿什么验？** 留宿主改前实拍，动效或打断补录像。每条改动先跑 `python3 scripts/ledger.py brief <走查目录> --entry <行号>`，拿到本次修订凭据再派工。先做样片，按约定分批。[执行器分工](references/delivery.md)

## 收回来，看成品

协调者重开同一参考，看改前、改后和相邻界面，亲手走改前的同一个任务，再验新增能力。点进输入框、打开选项、改值再退回。哪个瞬间露出了另一套设计语言？[清点控件并验状态](references/control-states.md)。功能通了，视觉有没有跳？这一处漂亮，放回整套产品还对吗？证据缺哪一幕就记哪一幕。[视觉验收](references/visual-review.md)

首轮盘点就交[走查网页](references/ledger.md)。大任务把进度写回主表，用 `next <走查目录> --limit 12` 接续。整合后走完主要用户故事，核对全量清单再终验。
