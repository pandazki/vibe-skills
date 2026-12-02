# 主表与网页

在项目的走查目录维护 `audit.json`。录入、交接和复验沿用同一份主表。截图和录像放在该目录下，连同生成的 `index.html` 一起移动或分享。网页可以直接在浏览器中离线打开。

在 skill 目录运行，使用 Python 3.9 或更新版本。

```sh
python3 scripts/ledger.py init /path/to/audit --scope interaction --target "消息输入框" --mode refine --scale component
python3 scripts/ledger.py check /path/to/audit
python3 scripts/ledger.py render /path/to/audit
python3 scripts/ledger.py finish /path/to/audit
```

默认局部范围是完整页面。仅打磨具体控件时显式选 component。库专版加 `--provider`，从用户原话用 `--request-file` 记录链接，用 `--supplied` 补附件。保留 `reference-intake.json` 与本轮回执。既有台账添加新一轮可用 `init 原目录 --new-round ID` 加本轮参数。[研究记录与验收示例](reference-fit.md)

| 命令 | 行为 |
| --- | --- |
| `init` | 记下用户确认的范围、具体对象和模式。重做加 `--style-reference`，写明用户材料或为本次选择的具体设计参考。空草稿可以浏览，补全确认后才能开工。 |
| `inventory` | 检查登记来源是否枚举结束、候选是否全部映射或明确排除；通过仅代表清单覆盖。 |
| `next` / `origins` | 分批读下一组待办，或按清单项反查它来自哪些入口。 |
| `brief` | 在首次修改前，把参考观察、该行预期、实拍基线和已登记的同组状态固定为修订凭据。 |
| `get` / `apply` | 仅读取或写回指定 ID 的小批记录。 |
| `check` | 检查字段、ID、引用和本地媒体，允许在途条目和未完成的故事。 |
| `render` | 重绘网页。主表可读取时，网页也会显示检查问题和终验待办。适合审计、样片、每批交付及暂停交接。 |
| `finish` | 重绘并检查终验。所有清单项都须有关闭条目，所有当前条目都须已经验收或决定保留。至少有一个带实拍证据的最终故事，所有已登记的最终故事均须通过。核对[输入控件状态](control-states.md)和[同组画面与切换](visual-review.md#同组状态与切换)。 |

`check`、`render`、`finish` 在各自的检查失败时退出为 1。只要求走查时，录入现状证据和发现，运行 `check`、`render` 即可交付。对暂不可操作的界面，说明阻塞和已尝试的入口。在网页中搜索标题、ID、参考、步骤、判定等，也可用状态和清单项筛选。点击条目标题或清单、故事里的链接可跳到对应条目。截图可以打开原图。

已复核进度的分子包括通过复核的改动和原样保留项，分母是全部条目。两者另列计数，已实现待验收和受阻的条目仍留在分母里。

## 字段

- `title` 是本轮走查标题。`index` 为覆盖清单，每项填 `id`、`surface`（界面）和 `state`（场景、状态或分支）。`entries` 是条目数组。`stories` 是最终用户故事数组。空数组可用于在途的走查。
- 清单、条目、故事各自使用唯一的 ID，可包含英文字母、数字、连字符和下划线，首位用字母或数字。条目的 `case` 引用清单 ID。一个清单项可以对应多个具体判断。网页定位和故事引用依赖这套 ID，修订时沿用原 ID 和原有大小写。
- 条目填写 `id`、`case`、`title`、`status` 和正整数 `revision`。用字符串数组 `steps` 记录可重走的操作，用 `verdict` 写下实际结论。除 `open` 外，所有状态都要求步骤和结论。正在走查且已观察到现象时，也填写步骤、判定和现状截图 `before`。
- 清单项和条目都可加 `sourceEntry`（可重走的进入方式）、`projectSpec`（项目规范、原语或对应路径）、`expected`、`observed`、`platform`、`host`（具体运行宿主或环境）、`batch`。这些字段都是字符串，填过的字段都会显示在网页。
- 主表、清单项、条目和故事均可填写 `journey`（用户旅程）和 `build`（相应的项目提交、构建或原型版本）。将主表的 `build` 更新为本次终验覆盖的整合版本。条目自己的 `revision` 仍用于匹配当次验收。
- 新改动从 [Take Note 协议](take-note.md) 开始。全产品另维护[发现来源及未走的候选](inventory.md)。既有台账可直接阅读；只有能验证新协议的记录才可重新宣称通过。
- 旧版 `reference` 包含 `source` 和 `reason`。来源尽量指到节点、段落、文件位置或录屏时间点。理由写明该例支持的取舍。能保存参考画面时，用 `reference.media` 填本地截图或录像路径数组，网页会标记参考画面，并把它和改前、改后放在一起看。无法导出画面时可省略 `media`，仍保留来源和理由。`alignment.before` 记录修改前对参考、原界面和相邻宿主的判断。`alignment.after` 对照新的实拍结果，记录沿用和有意不同的地方。
- `acceptance` 包含 `by`、`revision` 和 `verdict`。协调者打开证据并操作后填写；其中版本须等于当前条目版本。实作完成待集中复核时使用 `implemented`。
- 最终故事填 `id`、`title` 和 `result`。`result` 可用 `open`、`passed`、`failed`、`blocked`。执行过的故事用 `steps`、`expected`、`observed` 记录沿途操作和最新整合版本的实测。通过时，`entries` 引用实际涉及的条目 ID，`evidence` 至少提供一张终验截图或一段终验录像。

| 条目状态 | 补充要求 |
| --- | --- |
| `open` | 待走查或待处理。已有观察时，填现状截图和待处理项。 |
| `implemented` | 实作完毕待集中验收。填写成对截图 `before`、`after`，以及 `reference` 和 `alignment`。 |
| `accepted` | 填齐 `implemented` 的证据，再填写当前版本的 `acceptance`。 |
| `keep` | 用 `after` 放当前截图，填 `reference` 和 `acceptance`，在结论中说明保留依据。 |
| `blocked` | 用 `blocker` 描述具体障碍，在结论中写明验证止于哪一步。能保存的现状截图一并放入。 |

媒体路径相对于走查目录，使用 `/`，例如 `media/drawer-before.png`。截图可用 PNG、JPEG、WebP 或 GIF，录像可用 MP4、MOV 或 WebM。填写正要验收的实拍文件，改前和改后各用一份独立文件。涉及动画、手势或时序时，改动条目设置 `temporal: true`，用 `videoBefore` 和 `video` 放成对录像。遇到真实技术限制时，在 `videoBeforeException` 说明改前无法录像的原因并保留两张截图和改后录像。脚本检查基本格式和文件可读性，协调者仍需打开图、播放录像并核对内容。

需要返工时，保留条目 ID 并增加 `revision`，清掉原 `acceptance`，完成修正后回到 `implemented`。可将旧记录填入 `history`，每个对象填写较早且不同的 `revision` 和 `verdict`，按需加入 `before`、`after`、`videoBefore`、`video`、`videoBeforeException`、`alignment` 或旧版 `acceptance`。历史折叠显示，当前状态和终验只按当前版本计。若留了历史媒体路径，文件也要随台账保留。

## 小批读写

从 skill 目录执行。每个执行器只接一组行号，协调者负责合并。记录数量大时将候选按来源分片；只在进程内读全表，避免让 agent 把完整 JSON 放进上下文或重写为一次回复。

```sh
python3 scripts/ledger.py next /path/to/audit --limit 12
python3 scripts/ledger.py origins /path/to/audit --id inbox --limit 8
python3 scripts/ledger.py get /path/to/audit --section entries --id open-message > edit.json
# 编辑 edit.json 的 record，保留 base 和 ID
python3 scripts/ledger.py apply /path/to/audit --file edit.json
```

新增用 `{"section":"entries","record":{...}}`，更新沿用 `get` 输出，可将多条包装成 JSON 数组一次提交。相同批次重复应用无副作用；原行已被他人修改则整批拒绝，重新读那一行再合并。支持 coverageSources、index、entries、stories、takeNotes；候选分片、productPlan 和宿主终验仍按相应格式维护。`apply` 在写入已实现/验收/保留状态前核对笔记要求；不通过则整批不写。直接编辑 JSON 也须过独立的 finish 校验。

[单项完整示例](ledger-example.md) · [全产品计划与终验字段](ledger-product.md)
