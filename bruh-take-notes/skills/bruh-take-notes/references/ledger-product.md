# 全产品计划与终验字段

`productPlan.journeys` 记录优先级，`walks` 记录[从入口到结果的实拍](walk.md)。两者用同一个 story 关联终验故事，避免重复维护入口。

范围是整个系统时，一圈的四步不变，多出来的是先后和覆盖：哪个组件是主产品，哪些旅程最常走，每个组件在每个宿主上是否有人看过。这些记在产品计划里。建账用 `--scope product`，下面以全系统 refine 为例。

```sh
python3 scripts/ledger.py init /path/to/audit --scope product --target "整个工作台" --mode refine
python3 scripts/ledger.py plan /path/to/audit
python3 scripts/ledger.py check /path/to/audit --scope product
python3 scripts/ledger.py render /path/to/audit --scope product
python3 scripts/ledger.py finish /path/to/audit --scope product
```

后续命令沿用已确认的范围。用户改了范围或深度，就另开走查目录，原有证据保留。

探索、发现和暂停期间，计划和复核可以先空着。`check` 只查原有字段和媒体格式；产品门槛单独列在网页的终验待办里，`render` 不会因为门槛没过而拦住交接。只有 `finish` 同时要求条目和故事都关闭、所有产品门槛通过。网页上只要还有没满足的门槛，就显示「走查进行中」，所以 `check` 成功不等于产品终验通过。

`plan` 在首批实作前检查范围和旅程。主要故事先在 `stories` 登记，可保持 `open`；此时不要求完成后的媒体或两项视觉复核。

先登记[覆盖来源与分片](inventory.md)，每一行的改动照常[走一圈](take-note.md)。产品级主表增加下面的计划，复用 `index` 和 `stories`，不另建一套界面清单：

```json
{
  "scope": "product",
  "productPlan": {
    "primaryProduct": "inbox",
    "components": [
      {
        "id": "inbox",
        "scope": "主收件箱、消息阅读和空状态",
        "visualMandate": "以消息为重心；清楚区分未读、正文与次要操作，保持可读的行长",
        "hosts": ["Electron，1440 × 900"]
      },
      {
        "id": "settings",
        "parent": "inbox",
        "scope": "通知偏好与保存反馈",
        "visualMandate": "沿用收件箱字体、间距和控件语言，清楚表达保存状态",
        "hosts": ["Electron，1440 × 900"]
      }
    ],
    "journeys": [
      {
        "id": "read-message",
        "tier": "primary",
        "components": ["inbox"],
        "cases": ["inbox-reading"],
        "frequency": {
          "basis": "assumption",
          "detail": "无使用统计；按产品用途假设每次打开都会阅读消息，待真实使用验证"
        },
        "firstUsefulOutcome": "从默认入口打开第一封消息并读到完整正文",
        "story": "read-first-message"
      },
      {
        "id": "change-preference",
        "tier": "secondary",
        "components": ["settings"],
        "cases": ["settings-save"],
        "frequency": {"basis": "source", "detail": "产品规范 docs/settings.md：通知偏好为可选路径"},
        "firstUsefulOutcome": "保存通知偏好并看到生效反馈"
      }
    ]
  }
}
```

- `primaryProduct` 引用主产品组件，作为层级根节点；其它组件通过 `parent` 连接它，不能循环。主产品的实际范围要覆盖核心使用体验，不可用设置面板等附属功能冒充。每个组件声明具体范围、视觉方向和需要实测的宿主。跨客户端或不兼容的宿主分别声明；不要求为了凑数量增加相同宿主。
- 每个 `index` 项增加 `component`，引用计划组件；所有声明组件至少有一个实际清单项。旅程的 `cases` 引用这些项，`components` 须与引用项所属组件一致。
- 旅程按 `primary` / `secondary` 分层，并填写频率来源或明确的假设以及具体的首次有用结果。没有真实数据时不用编造访问量。通常登记多个分层旅程；真正只有一条路线的单用途产品可只列一个主要旅程，并在 `productPlan.singleJourneyReason` 解释原因。至少有一个主要旅程。
- 至少一个主要旅程必须经过主产品。其他高频旅程可以在独立宿主完成。每个主要旅程必须链接一个 `passed` 故事；故事关联条目须覆盖该旅程的全部清单项。故事在原有字段外增加 `host`、`build`、`sourceEntry`、`captureOrigin: "real-host"`，且 `evidence` 至少含一张实际宿主截图；可同时保留录像。不要把组件样片、独立组件页或测试输出当成主产品故事。

另外增加 `productReviews`。每个声明的组件 × 宿主组合各有一条复核，包含两个独立维度。以下为一条的形状；上例还需要 `settings` 的复核：

```json
{
  "component": "inbox",
  "host": "Electron，1440 × 900",
  "usability": {
    "result": "passed",
    "verdict": "实机从默认入口读到完整消息；标题、未读提示和正文的先后顺序清楚，设置入口保持次要位置。",
    "host": "Electron，1440 × 900",
    "build": "desktop 5a471c2",
    "sourceEntry": "启动 Electron → 默认收件箱 → 第一封消息",
    "captureOrigin": "real-host",
    "evidence": ["media/inbox-real-host.png"]
  },
  "visual": {
    "result": "passed",
    "verdict": "截图中正文行长和标题字重符合计划；侧栏、消息列表和正文区沿用一致间距，未读强调没有压过正文。",
    "host": "Electron，1440 × 900",
    "build": "desktop 5a471c2",
    "sourceEntry": "启动 Electron → 默认收件箱 → 第一封消息",
    "captureOrigin": "real-host",
    "evidence": ["media/inbox-real-host.png"]
  }
}
```

`usability` 评价任务可用性与信息层级；`visual` 对照视觉方向评价实际呈现，重设计也需要该复核。两者独立填写 `result`、`verdict` 和实机采集字段；终验时都须为 `passed`。同一张真实宿主截图可复用于多个有关判断和故事，不按清单项额外要求两套截图，也不设任意图片数量。组件所有声明宿主都须有复核；维度内 `host` 须与该复核一致。

结论由协调者打开证据、操作实际产品以后填写，指出画面里看得到的依据。验收的分量来自有人亲眼看过，所以从 `row.observed` 复制出验收结论、批量把条目改成 `accepted`、替 Owner 写批准，都会让这份记录失去意义。脚本会拦下几种明显的情况：已修改行的观察、处理结论和验收结论三个字段完全相同时，要求单独复核；两个维度的结论折叠空白后完全相同时拒绝，证据路径可以复用。测试通过、关闭的条目数和截图数，都代替不了这两个判断。

这些校验只检查记录结构、覆盖关系、声明来源、媒体基本格式和完成状态。它们判定不了审美，也鉴定不了截图是否来自声明的宿主。`captureOrigin` 是采集者对来源的明确记录，图片内容、构建和真实操作仍要协调者核对。
