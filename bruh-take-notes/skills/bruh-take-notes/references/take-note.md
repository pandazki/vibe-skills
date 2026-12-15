# 一行，走一圈

先从[旅程](walk.md)里选出一个值得比较的动作，把条目 ID 写回该步骤的 entries。没有要改进的任务时，可以停在旅程本身。

台账里的一行是一条差距。它从打开到关闭正好走完一圈，每一步留下一样东西。留下的东西各不相同，后来的人才分得清这一圈是真的走了，还是只填了结论。

| 一步 | 留下什么 | 字段 |
| --- | --- | --- |
| 定 | 对象在哪，在它上面亲眼看到了什么 | `referencePolicy.sources`、`takeNotes` |
| 量 | 改前实拍，一句差距 | `before`、`alignment.before`、`measured.before` |
| 改 | 本项目的取舍、预测、开工回执 | `takeNote.translation`、`takeNote.prediction`、`preflight/条目/修订.json` |
| 评 | 改后实拍、再量的结果、独立的结论 | `after`、`alignment.after`、`measured.after`、`acceptance` |

观察、差距、取舍、预测、再量、验收结论，这六句话各说各的事。脚本会拒绝把一句原样抄进另一格，比如把预测抄成改后的结论，因为那通常说明少走了一步。

只改一个控件时用 `--scale component`，一行的记录就够。页面、模块和产品先完成[整页的对象研究](reference-fit.md)，每行的回执会同时锁定该宿主选中的整屏对象和首屏问题。

## 定：登记对象，记下看到了什么

多份材料各管什么要先说清：风格看哪张图，折返看哪段录像，保存语义看哪个契约。在 `referencePolicy.sources` 用稳定 ID 登记来源。用户指定的材料记 `mode: "supplied"`。用户没指定、由你从项目或备选来源选定的记 `"fallback"`。发现阶段可以先留 `"undecided"`，开工前要定下来，没有对象就量不出差距。

实际打开对象，把看到的记进主表顶层的 `takeNotes`。每条填 `id`、`sourceId`（上面登记的 ID）、`source`、`locator` 和 `observation`。

- `source` 和 `locator` 让读者能回到原处。写作品名和可核实的作者或团队，再指到版本、节点、时间点、标题或代码位置。
- `observation` 写你亲眼看到的机制，例如「清除无匹配的条件后，焦点回到原搜索框」。没有亲手验证的部分标成推断。
- 证据跟着主张的类型走。外观可以用截图证明，`media` 填本地截图。焦点、时序这类行为从截图里推不出来，设 `claimType: "behavior"`，并附录像，或者带定位的文档、代码原文 `excerpt`。原始文件随台账保存时，用 `sourceFile` 记相对路径，脚本会核对摘录确实出现在文件里。

## 量：改前实拍和差距

先在 `controlPlan` 登记这个用户故事[要进入的宿主与状态](control-states.md)，包括点开以后才出现的输入和选项。差距要在真实宿主上量，所以条目要有一张目标宿主的改前截图 `before`，并标 `captureOrigin: "real-host"`。新设计没有改前的样子，就截修改前的接入点或空宿主。

在 `alignment.before` 写差距：同一个动作，现状和对象各是什么，这次打算取舍哪一边。涉及动作或时序的条目设 `temporal: true` 并补 `videoBefore`，这类差距截图里看不到。确实录不了时在 `videoBeforeException` 写明限制，保留实拍截图。外观和布局上能读数的差距可以用[探针](gap.md)量，结果登记到 `measured.before`。

这时条目是 `open`，有唯一的 `id` 和当前 `revision`。

## 改：取舍、预测，然后锁定

在条目的 `takeNote` 里用 `id` 引用笔记，再写两句。

- `translation`：本宿主准备怎么改，哪些属性继续由项目决定。
- `prediction`：改后要重做的动作，和应该看到的具体结果。

`mode` 记这一行的对齐面有多宽。`adapt` 是借机制，在项目原语上独立实现。用户授权按指定设计稿对齐外观时用 `visual-match`，并在 `translation` 里写明对齐的对象、状态和属性。

改代码或派工之前运行：

```sh
python3 scripts/ledger.py brief /path/to/audit --entry ENTRY-ID
```

成功后会生成 `preflight/ENTRY-ID/REVISION.json`，把它和主表、证据一起交接。回执绑定这一行这一次修订的对象笔记、已选来源、差距、取舍和预测，以及改前实拍和本地来源文件的内容摘要。它按条目和修订发放：另一个条目即使引用同一条笔记，也要有自己的回执。不同清单项共用一条笔记时，各写各的做法和预测，同一个机制落到不同宿主，改法和结果不会一样。

```json
{
  "controlPlan": [{"host": "桌面浏览器", "entry": "书目无匹配与清除恢复", "cases": ["catalog"]}],
  "referencePolicy": {
    "mode": "fallback",
    "sources": {"offline-patterns": "交互参考集 free-patterns.html"}
  },
  "takeNotes": [
    {
      "id": "clear-search",
      "sourceId": "offline-patterns",
      "source": "交互参考集 free-patterns.html",
      "locator": "#search，输入天气后的无匹配状态",
      "claimType": "behavior",
      "observation": "清除无匹配的条件后，焦点回到原搜索框。",
      "media": ["media/reference-clear.webm"]
    }
  ],
  "entries": [
    {
      "id": "catalog-empty",
      "case": "catalog",
      "status": "open",
      "revision": 1,
      "captureOrigin": "real-host",
      "before": "media/catalog-empty-before.png",
      "temporal": true,
      "videoBefore": "media/catalog-empty-keyboard-before.webm",
      "alignment": {"before": "书目空白后 Tab 跳过结果区，页面没有清除入口。"},
      "takeNote": {
        "id": "clear-search",
        "mode": "adapt",
        "translation": "在无结果文字下提供铅蓝清除动作，沿用书目的输入和列表样式。",
        "prediction": "输入月亮后用 Tab 到清除，再按 Enter，三本书恢复，焦点回到查找书名。"
      }
    }
  ]
}
```

同样的资料重复运行 `brief` 会复用原回执。对象、基线或决定需要变化时，提高修订号，以开始这次修订之前的宿主为基线，重新锁定。已经有改后证据的修订不能补发改前回执。摘要能发现文件被改动；谁先谁后、证据是否真实，它证明不了，要靠实际执行、可追溯的交接和人工复核。线上来源能复查的内容，来自保存下来的证据和定位信息。

## 从参考里读出反馈的分寸

这句「已备好」到底给谁看？用户此刻想核对哪份附件，还是想知道你的程序跑到哪一步？顺着用户的手再走一次。文件名和可用的发送按钮已经交代了什么？「名字还没生成」又帮他作了哪个决定？

回参考的同一刻看：哪条信息直接露出，哪条等到用户需要才出现？换成键盘或触屏还能找到吗？再试一次被拒、结果未知或缺输入的情况。删完人家连哪一步失败、怎么重试都找不到，这能叫改好了吗？

把那一幕记进 `observation`，把本产品的取舍和能推翻它的反例写进 `translation`、`prediction`。在 `alignment.before` 和 `alignment.after` 留下实拍定位，改后重走到恢复成功。缺的画面就记待验。

## 评：改后复查

回到目标宿主重做预测里的操作，并重新打开同一个对象。`alignment.after` 写再量的结果：和对象对照以后还差什么，预测是否成立，哪些是有意保留的项目做法。用过探针的条目把现状再读一次，登记到 `measured.after`。协调者亲自操作以后，把独立看到的结果写进当前修订的 `acceptance.verdict`。涉及时间和焦点的条目要播放录像。结果和预测不符，就继续修订，或者如实记录阻塞。

保留也要有依据。保留项用 `takeNote.id` 和 `takeNote.translation` 写对象如何支持保留。适用项目既有契约或受具体限制时，可以改填 `referenceExemption`，写明依据、当前实测和保留的原因。保留项沿用当前实拍和验收记录，不需要改前回执。

`check` 和 `render` 可以打开旧主表和没写完的笔记。`finish` 对每个改动修订检查回执和复查结论，对每个保留项检查对象笔记或保留依据。证据缺失的旧记录可以继续浏览，终验保持待完成。
