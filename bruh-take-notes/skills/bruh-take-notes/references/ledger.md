# 主表与走查网页

先走用户的任务，再按需改进，每次走查都有两个读者。用户要能不重测就判断每条差距是不是真的变小了。接手的人，包括下一次会话里的你，要能从断点继续。两者读的是同一份 `audit.json`：录入、交接和复验都改它，走查网页 `index.html` 从它生成。截图和录像放在同一个走查目录下，整个目录可以一起移动或分享，网页离线就能打开。

## 走查网页给用户看什么

只看用户体验时，用无参数的 init 建草稿，在 walks 写入[主线、分支、证据与疑点](walk.md)，用 walk 生成只读页。它可以没有参考和改动条目。继续改进时，在同一目录确认范围与深度，保留已有材料。完整走查页按以下顺序审查。

1. **这一轮对着什么。** 顶部写范围、改动深度和对齐对象，以及对象是用户指定的还是本轮选定的。对象不对，下面的条目都不必看了。
2. **用户旅程。** 选步骤看实拍和结果，展开分支检查恢复路径。选「对比」拖动分隔线，同一步的改前图在左，改后图在右。两版都有实拍时，放大图里也能切换改前、改后。Esc 返回原步骤。选「全部步骤」可以并排看图，窄屏按顺序向下读。点关联条目查看设计决定和复验。历史台账可以没有这一段。
3. **总览。** 每条差距一行：对着什么、改前差在哪、预测改完会看到什么、改后实测、进度。没走完的行写明停在哪一步、在等什么。读完这张表，用户就知道哪几行值得点开。
4. **整页的对照。** 页面级的走查在这里放整页改前改后，以及改前一眼能答的问题在成品里还能不能答。全产品走查的质量门槛也在这一段。
5. **证据条目。** 每条一张卡：对象、改前、改后三栏实拍，差距和再量的结果写在各自的图下面，用过探针的附读数。卡片下半按「定、改、评」列出这一行留下的记录，右上角四格显示走到了哪一步。
6. **故事和支撑材料。** 最终用户故事、输入控件状态、同组状态对照、覆盖来源和走查清单。

条目可以按文字搜索，也可以按状态和清单项筛选。点截图在原页放大。成对的改前、改后实拍可以拖动对比。有关联旅程的故事可直接复走主线或分支。只在同一步有两张对应实拍时对比，不把相邻的故事截图当成前后两版。

表是从你写的字段拼出来的，字段写得好不好审，决定了这张表有没有用：

- **一行只装一条差距。** 两条差距并成一行，就没法分别预测和验收，其中一条没改好也会被另一条的「通过」盖住。
- **标题写差距或结果。** 「搜索不到时说明原因并提供原处恢复」读者知道要验什么，「优化空状态」不知道。
- **`alignment.before` 要能单独读懂。** 写清在哪个状态、看哪里、现状和对象各是什么。总览表里它旁边没有截图。
- **`prediction` 写成能照着重做的动作和结果。** 读者拿它去对改后实拍。
- **`alignment.after` 对着预测回答。** 成立了什么，还差什么，哪些是有意保留的。

## 命令

在 skill 目录运行，使用 Python 3.9 或更新版本。

```sh
python3 scripts/ledger.py init /path/to/audit --scope interaction --target "消息输入框" --mode refine --scale component
python3 scripts/ledger.py next /path/to/audit
python3 scripts/ledger.py check /path/to/audit
python3 scripts/ledger.py render /path/to/audit
python3 scripts/ledger.py finish /path/to/audit
```

| 命令 | 行为 |
| --- | --- |
| `init` | 记下用户确认的范围、要改的界面和深度。局部走查默认按整页研究，只打磨一个控件时加 `--scale component`。重做加 `--style-reference`，写明用户材料或为本次选定的设计参考。库专版加 `--provider`。`--request-file` 从用户原话提取链接，`--supplied` 补附件。空草稿可以浏览，确认补全后才能开工。 |
| `walk` | 检查 walks 和媒体，生成 index.html。只读页无需改动许可或对齐对象。已有改进台账时保留完整走查内容。 |
| `next` / `origins` | `next` 分批列出待办，每个条目报出停在哪一步、下一步补什么；对齐对象还没定时，它排在第一条。`origins` 按清单项反查它来自哪些入口。 |
| `inventory` | 检查登记的来源是否枚举完、候选是否都已映射或明确排除。通过只说明清单覆盖到了。 |
| `brief` | 动手前，把一行这次修订的对象、差距、预测、改前实拍和已登记的同组状态锁成[回执](take-note.md)。 |
| `get` / `apply` | 只读取或写回指定 ID 的小批记录。 |
| `check` | 检查字段、ID、引用和本地媒体，允许在途条目和没走完的故事。 |
| `render` | 重绘网页。主表读得出来时，网页会同时显示检查出的问题和终验待办。审计、样片、每批交付和暂停交接时都可以用。 |
| `finish` | 重绘并做终验。每个清单项都要有关闭的条目，每个条目都已验收或决定保留。至少一个带实拍证据的最终故事，登记的最终故事全部通过。同时核对[输入控件状态](control-states.md)和[同组画面与切换](visual-review.md#同组状态与切换)。 |

`check`、`render`、`finish` 各自的检查不过时退出码为 1。用户只要走查时，录入现状证据和发现，运行 `walk` 并打开网页核对后就可以交付。暂时操作不了的界面，写明阻塞和已经试过的入口。

`init` 会留下 `reference-intake.json`，记着本轮确认的范围和用户给的材料，和各行的回执一起保留。已有台账要开新一轮时，用 `init 原目录 --new-round 轮次ID` 加本轮参数，在返回的新目录里从当前实机重拍基线，原有的回执仍可查阅。

已复核进度的分子是通过复核的改动加原样保留项，分母是全部条目。已实现待验收和受阻的条目留在分母里，所以这个数不会因为跳过难的行而变好看。

## 字段

- `walks` 按任务登记[每个动作的前后结果](walk.md)，可用 case、entries、story 接到清单、差距和验收。finish 检查关联旅程的复走证据。
- `title` 是本轮走查的标题。`index` 是覆盖清单，每项填 `id`、`surface`（界面）和 `state`（场景、状态或分支）。`entries` 是条目，`stories` 是最终用户故事。走到一半时两个数组可以是空的。
- 清单、条目和故事各用唯一的 ID，由英文字母、数字、连字符和下划线组成，首位是字母或数字。条目的 `case` 引用清单 ID，一个清单项可以有多条差距。网页定位和故事引用都靠这套 ID，修订时沿用原 ID 和大小写。
- 条目填 `id`、`case`、`title`、`status` 和正整数 `revision`。一行从打开到关闭要补的字段见[一行，走一圈](take-note.md)。`steps` 是可以照着重走的操作，`verdict` 是实际结论；除 `open` 以外的状态都要有这两项。
- `measured` 可选，用 `before`、`after` 指向 [gap.py](gap.md) 保存的读数。
- 清单项和条目都可以加 `sourceEntry`（可重走的进入方式）、`projectSpec`（项目规范、原语或对应路径）、`expected`、`observed`、`platform`、`host`（具体运行宿主或环境）、`batch`。填了就会显示在网页上。
- 主表、清单项、条目和故事都可以填 `journey`（用户旅程）和 `build`（对应的提交、构建或原型版本）。主表的 `build` 更新为终验覆盖的整合版本；条目自己的 `revision` 仍用来对应那一次验收。
- `acceptance` 含 `by`、`revision` 和 `verdict`，由协调者打开证据并亲手操作后填写，`revision` 要等于条目的当前修订。实现完成、等集中复核时，状态用 `implemented`。
- 最终故事填 `id`、`title` 和 `result`（`open`、`passed`、`failed`、`blocked`）。执行过的故事用 `steps`、`expected`、`observed` 记下沿途操作和最新整合版本的实测。通过时，`entries` 引用实际涉及的条目，`evidence` 至少有一张终验截图或一段终验录像。
- 全产品走查另外维护[来源清册](inventory.md)和[产品计划](ledger-product.md)。

| 条目状态 | 这时要有什么 |
| --- | --- |
| `open` | 待走查或待处理。看到了现象就填现状截图和 `alignment.before`。 |
| `implemented` | 改完待集中验收。成对截图 `before`、`after`，`alignment` 的前后两句，以及对象笔记 `takeNote`。 |
| `accepted` | `implemented` 的证据，加当前修订的 `acceptance`。 |
| `keep` | `after` 放当前截图，填保留依据和 `acceptance`，在结论里说明为什么不改。 |
| `blocked` | `blocker` 写具体障碍，结论里写验证停在哪一步，能保存的现状截图一起放进来。 |

媒体路径相对于走查目录，用 `/` 分隔，例如 `media/drawer-before.png`。截图可以是 PNG、JPEG、WebP 或 GIF，录像可以是 MP4、MOV 或 WebM。改前和改后各用一份文件，同一张图不能既当改前又当改后。涉及动画、手势或时序的条目设 `temporal: true`，用 `videoBefore` 和 `video` 放成对录像；确有技术限制录不了改前时，在 `videoBeforeException` 写明原因，保留两张截图和改后录像。脚本只检查格式和文件读不读得出，图里是什么，要协调者打开图、播放录像来核对。

要返工时保留条目 ID，`revision` 加一，清掉原来的 `acceptance`，修完回到 `implemented`。旧记录可以填进 `history`，每条写一个更早且不重复的 `revision` 和 `verdict`，按需带上当时的媒体、`alignment` 或 `acceptance`。历史折叠显示，当前状态和终验只看当前修订。历史里引用的媒体文件要随台账保留。

没有 `takeNote` 的旧台账用 `reference`（`source`、`reason`，可带 `media`）说明依据，可以照常阅读。只有补得出回执的记录才能重新宣称通过。

## 小批读写

记录多的时候，每个执行器只接一组行号，由协调者合并。让脚本在进程里读全表，agent 的上下文里只放这一批，免得把整份 JSON 读进来再重写一遍。

```sh
python3 scripts/ledger.py next /path/to/audit --limit 12
python3 scripts/ledger.py origins /path/to/audit --id inbox --limit 8
python3 scripts/ledger.py get /path/to/audit --section entries --id open-message > edit.json
# 编辑 edit.json 的 record，保留 base 和 ID
python3 scripts/ledger.py apply /path/to/audit --file edit.json
```

新增记录用 `{"section":"entries","record":{...}}`，更新沿用 `get` 的输出，多条可以包成 JSON 数组一次提交。确认改进范围后可写的分区是 `walks`、`coverageSources`、`index`、`entries`、`stories`、`takeNotes` 和 `referenceStudies`；候选分片、`productPlan` 和宿主终验按各自的格式维护。同一批重复提交没有副作用。原行已被别人改过时整批拒绝，重新读那一行再合并。`apply` 在把条目写成已实现、已验收或保留之前会核对笔记要求，不通过就整批不写。直接编辑 JSON 也可以，同样要过 `finish`。

[一行的完整示例](ledger-example.md) · [全产品计划与终验字段](ledger-product.md)
