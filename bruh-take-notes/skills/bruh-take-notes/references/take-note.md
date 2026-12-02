# 改前参考笔记

从已确认的范围和模式出发，在目标宿主和参考原件里定位同一步。多份材料各管什么要说清：风格看哪张图，折返看哪段录像，保存语义看哪个契约。

在 `referencePolicy.sources` 用稳定 ID 登记来源。用户指定的材料用 `mode: "supplied"`，默认选择的材料用 `"fallback"`。发现阶段可留 `"undecided"`，派工前须选定。静态外观看截图；时序、焦点和恢复看录像或有定位的规范、源码，并区分实测与推断。

单个控件用 `--scale component`，下面给出一行的笔记。页面、模块和产品先完成[宿主参考研究](reference-fit.md)，每行回执会同时锁定该宿主选中的整屏原件与问题。

## 实施前记录和预检

1. 先从这个用户故事登记[要进入的宿主与状态](control-states.md)，包含点开以后才出现的输入和选项。目标条目使用 `open`，登记唯一的 `id` 和当前 `revision`。实际打开目标宿主，保存 `before` 截图，填写 `captureOrigin: "real-host"`。新设计截修改前的接入点或空宿主，在 `alignment.before` 写下现场观察和取舍。涉及动作或时序时设 `temporal: true`，补 `videoBefore`。确有录像限制时填写 `videoBeforeException` 并保留实拍截图。
2. 将作品名、可核实的作者或团队以及具体画面记入定位，让读者能回到原作。将来源记录到主表顶层 `takeNotes`。每条填写 `id`、`source`、`locator` 和 `observation`，改动条目引用的笔记还须填写 `sourceId`。`locator` 指到版本、节点、时间点、标题或代码位置。`observation` 描述打开参考后看到的机制。用 `media` 保存本地截图或录像。写下参考的焦点、时序等行为时，设 `claimType: "behavior"`，附录像或带定位的文档、代码原文 `excerpt`。外观观察可用 `appearance`。`claimType` 描述参考，条目上的 `temporal` 描述本次改动。若随台账保存原始文件，用 `sourceFile` 记录相对路径，脚本也会检查摘录是否出现在文件中。
3. 在当前条目填 `takeNote.id` 引用笔记。用 `translation` 写清楚本宿主准备怎么改及取舍，用 `prediction` 写出改后要重做的动作和应该看到的具体结果。新条目可用 `mode: "adapt"` 标记项目原语上的独立实现。用户授权按指定设计稿对齐外观时，可用 `visual-match`，并在 `translation` 里写明要对齐的对象、状态和属性。
4. 在改代码或分派实现前运行 `python3 scripts/ledger.py brief /path/to/audit --entry ENTRY-ID`。成功后，检查 `preflight/ENTRY-ID/REVISION.json` 已生成，把它和主表及证据一同交接。另一个条目即使引用同一条笔记，也要在自己的修订中预检。不同清单项共用笔记时，逐个写本宿主的做法和预测。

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

同样的资料重复运行 `brief` 会复用原回执。回执绑定条目、修订、参考笔记、已选来源的登记、改前判断、取舍和预测，以及基线和本地来源文件的内容摘要。参考、基线或决定需要变化时，提高修订号，以正式开始该修订前的宿主为基线，重新预检。已有改后证据的当前修订不能补发改前回执。文件摘要用于发现改动。实施先后和证据真实性要靠实际执行、可追溯的交接和人工复核。线上来源的可复查内容来自保存的证据和定位信息。

## 从参考里读出反馈的分寸

这句「已备好」到底给谁看？用户此刻想核对哪份附件，还是想知道你的程序跑到哪一步？顺着用户的手再走一次。文件名和可用的发送按钮已经交代了什么？「名字还没生成」又帮他作了哪个决定？

回参考的同一刻看：哪条信息直接露出，哪条等到用户需要才出现？换成键盘或触屏还能找到吗？再试一次被拒、结果未知或缺输入的情况。删完人家连哪一步失败、怎么重试都找不到，这能叫改好了吗？

把那一幕记进 `observation`，把本产品的取舍和能推翻它的反例写进 `translation`、`prediction`。在 `alignment.before` 和 `alignment.after` 留下实拍定位，改后重走到恢复成功。缺的画面就记待验。

## 改后复查

返回目标宿主重走预测里的操作，并重新打开同一来源。`alignment.after` 记录结果与参考对照后的实际差异、预测是否成立和有意保留的项目做法。协调者亲自操作后，将独立看到的结果写进当前版本的 `acceptance.verdict`。复查时播放涉及时间和焦点的录像。情况与预测不符时继续修订或如实记录阻塞。

保留项可用 `takeNote.id` 和 `takeNote.translation` 记录参考如何支持保留。适用项目既有契约或受具体限制时，可填 `referenceExemption`，说明依据、当前实测和为什么保留。保留项沿用当前实拍和验收记录。

`check` 和 `render` 可以打开旧主表和未完成笔记。`finish` 对每个改动修订检查回执及复查结论，对每个保留项检查参考笔记或保留依据。证据缺失的旧记录可继续浏览，终验保持待完成。
