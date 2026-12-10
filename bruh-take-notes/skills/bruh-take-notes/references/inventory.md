# 产品覆盖清单与断点续跑

没进清单的界面没人去量。全产品走查因此先把「界面从哪里来」登记清楚：每个来源查到哪了，查出多少候选，每个候选落到了哪一行。漏项有据可查，中断以后也能从断点接着跑。

在 `audit.json` 的 `coverageSources` 登记能枚举的来源。逐一检查用户故事或产品规范、测试、API 与事件、真实界面入口。有多套规范、测试或客户端时分别登记，也可用 `other` 记录线上问题、变更历史和在实机中发现的边界状态。每个来源写明检查范围、版本和可重新定位的入口。

```json
{
  "coverageSources": [
    {
      "id": "desktop-navigation",
      "kind": "ui",
      "scope": "Electron 的启动、菜单、快捷键与深链接，包含有无账号时的入口",
      "version": "desktop 5a471c2",
      "locator": "desktop/src/navigation/registry.ts 和实际 Electron 顶部菜单",
      "status": "in-progress",
      "cursor": "主菜单已查到通知偏好。下一步查系统托盘和深链接。",
      "discovered": 2,
      "candidates": [
        {"id": "open-inbox", "locator": "启动后进入默认收件箱", "cases": ["inbox-loading", "inbox-ready"]},
        {"id": "open-preferences", "locator": "应用菜单 → 偏好设置"}
      ]
    }
  ]
}
```

## 枚举和关账

- `kind` 可用 `stories`、`specs`、`tests`、`api`、`ui`、`other`。`api` 包括请求、事件和错误语义，`ui` 包括菜单、导航、面板、快捷键、深链接和权限入口。按实际产品寻找加载、空、失败、恢复和跨宿主变体。
- 来源 `id` 在 `coverageSources` 唯一，候选项 `id` 在所属来源唯一。保持已有 ID，并用 `locator` 保存文件、测试名、规范章节、路由或操作路径。多个来源可以指向同一条 `index`，一项候选也可以映射多个确实需要分别检查的状态。
- `pending` 表示尚未开始。逐批登记候选项，改为 `in-progress`，在 `cursor` 写清已到哪里和下一步从哪里继续。枚举遇阻时写 `status: "blocked"`、`reason` 和已有断点，恢复后继续补齐。如果版本、范围或来源变化，更新声明并重新打开受影响的来源。
- 确认枚举到末尾后写 `status: "complete"`、`discovered` 和 `endEvidence`。`endEvidence` 指出用了哪个清单、命令、分页末尾或阅读断点来确认范围走完。`discovered` 等于实际登记的候选项数量，无须凑固定数量。已查明没有该类候选项时可写 `status: "inapplicable"`、`discovered: 0` 与具体 `reason`。查不到来源时记录阻塞。
- 每个候选项最终要么在 `cases` 指向已有 `index` ID，要么记录 `exemption`。`{"kind":"outside-ui","reason":"归档后台定时任务仅写内部指标，无用户可见结果"}` 适用于无界面结果的记录。`out-of-scope` 适用于已有具体范围依据的排除项，在 `reason` 记录依据。仍待判断的候选项可先留空映射，遇阻可写 `blocker`，解决后移除它。每个在范围内的 `index` 项至少映射一个候选项。

`plan` 要求登记来源和有来源依据的试做清单项。可以边枚举边准备后续批次。`finish` 要求每个来源完成枚举或说明不适用，所有候选项已处置，且不存在缺少来源的 `index` 项。文件缺失、计数不符、断点尚未续完或候选项未处置都会保留在终验待办。

## 大清单分片

短清单可用内嵌 `candidates`。较长的来源每次把一批候选项写到台账目录内的 UTF-8 JSONL 文件，主表保存来源、断点和分片路径。每个非空行写一个候选对象，各分片的 `count` 为非空行数，`discovered` 为全部候选的数量。新增批次可加新分片，补映射时编辑对应文件和行。协调者保存分片后再更新主表，重新运行 `next` 检查断点。

```json
{
  "id": "behavior-tests",
  "kind": "tests",
  "scope": "客户端行为测试和端到端场景",
  "version": "5a471c2",
  "locator": "desktop/tests 与 e2e/",
  "status": "in-progress",
  "cursor": "desktop/tests 已查完。下一批从 e2e/inbox 开始。",
  "discovered": 240,
  "shards": [
    {"path": "coverage/behavior-tests/desktop.jsonl", "count": 240}
  ]
}
```

```jsonl
{"id":"read-message","locator":"desktop/tests/inbox.test.ts > opens unread message","cases":["inbox-ready","message-reading"]}
{"id":"expired-session","locator":"desktop/tests/session.test.ts > resumes after re-authentication"}
```

完成试做准备后持续枚举所有其他来源。在说「已列出全量清单」和批量推广之前，运行 `python3 scripts/ledger.py inventory /path/to/audit`。它只检查来源、分片和去向，清单没列完时不需要先有改动或故事才能跑。真正不可达的来源仍列为受阻，先做独立可验证的部分。来源清点和全产品终验都过了，才能报告全量完成。

## 继续上次工作

```sh
python3 scripts/ledger.py next /path/to/audit --limit 20
python3 scripts/ledger.py origins /path/to/audit --id inbox-ready --limit 20
python3 scripts/ledger.py render /path/to/audit
python3 scripts/ledger.py finish /path/to/audit
```

`next` 按定对象、来源登记、枚举、映射、规划、走查、实作、复核和故事验收列出一批待办，并统计包括阻塞在内的剩余工作。条目会报出停在一圈的哪一步。显示项含稳定 ID，分片候选包含文件和行。保存本批解决的记录后再次运行，已解决的项移出队列。`origins` 从 `index` ID 查回来源和候选项，网页也会显示每项的来源数量与示例。队列空时运行 `finish` 核对完整门槛，再按网页的最新状态交付。
