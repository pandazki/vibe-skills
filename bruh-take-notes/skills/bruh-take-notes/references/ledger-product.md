# 全产品计划与终验字段


范围选整个系统时用 `--scope product`。下面以全系统 refine 为例。

```sh
python3 scripts/ledger.py init /path/to/audit --scope product --target "整个工作台" --mode refine
python3 scripts/ledger.py plan /path/to/audit
python3 scripts/ledger.py check /path/to/audit --scope product
python3 scripts/ledger.py render /path/to/audit --scope product
python3 scripts/ledger.py finish /path/to/audit --scope product
```

后续命令沿用已确认的范围。若用户改变范围或模式，另开走查目录，保留原有证据。

探索、发现和暂停期间，允许先留空计划或复核。`check` 检查原有字段和媒体格式；产品完成门槛单独列为网页上的终验待办，`render` 不会因为未完成产品门槛而阻止交接。只有 `finish` 同时要求原有条目/故事关闭与所有产品门槛通过。网页存在任何未满足门槛时显示“走查进行中”，不能把 `check` 成功当成产品终验通过。

`plan` 在首批实作前检查范围和旅程。主要故事先在 `stories` 登记，可保持 `open`；此时不要求完成后的媒体或两项视觉复核。

先登记[覆盖来源与分片](inventory.md)，逐行改动须经过[参考预检](take-note.md)。以下片段仅展示产品计划。产品级主表增加以下计划，复用 `index` 和 `stories`，不用另建一套界面清单：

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

结论由协调者打开证据、操作实际产品后填写，明确指出画面中可见的依据。不要从 `row.observed` 自动复制生成验收结论，不要批量把条目改成 `accepted`，不要虚构 Owner 批准。在产品终验中，如果已修改行的观察、处理结论和验收结论三个字段完全相同，脚本会要求单独复核。脚本也会拒绝两个维度在折叠空白后完全相同的结论，允许证据路径复用。测试成功、关闭条目数量和截图数量都不能代替这两个判断。

这些校验只检查记录结构、覆盖关系、声明来源、媒体基本格式和完成状态，不能判定审美，也不能鉴定截图是否来自声明宿主。`captureOrigin` 是采集者对来源的明确记录，协调者仍需核对图片内容、构建和真实操作。

在仓库根运行小型合成夹具和回归控制：

```sh
python3 -m unittest discover -s tests -v
```

`tests/test_product_ledger.py` 的 `fixture()` 给出完整小型产品记录，媒体为测试专用合成图片，不可作为真实走查证据。负控制包含：旧交互台账升级产品后不能直接终验、主产品未覆盖、缺少频率依据、未通过主要故事、漏宿主、缺任一维度、复制两维结论、组件循环、缺少截图，以及恢复时试图降级。正常的旧单次交互仍通过，探索阶段的页面仍显示缺失门槛。
