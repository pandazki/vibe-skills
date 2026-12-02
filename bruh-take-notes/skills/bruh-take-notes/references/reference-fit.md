# 为这次改动选参考

先在真实宿主上看用户原来第一眼就能答出什么。记下答案和位置。找参考时，把整页名称和主要任务分别送进搜索，再看相关控件。比如排班页面先找 shift schedule 和 compare staffing，再看换班菜单。将用户原话传给 `--request-file` 提取其中的网址，用可重复的 `--supplied` 补附件或单个精确链接；分别写清采用、局部借用、未采用或访问受限的理由。

建账使用 `init … --scope interaction --target "排班" --mode refine`。页面和模块默认 `--scale screen`；仅改一个控件时加 `--scale component`。全产品用 `--scope product`。按用户请求选 `--provider affectui|beautifului`，普通研究默认 general。已有台账开始新一轮，用 `init 原目录 --new-round 轮次ID …`。在返回的新目录做本轮，从当前实机重拍基线。原有修订回执可继续查阅。

## 从搜索结果到整页决定

每个不同的 `index.surface` 建一条 `referenceStudies`。产品走查按计划的 `component + host + surface` 分开。相同宿主和界面的多个状态共用一次研究。以下是字段示例，文件与引文须来自本轮真实操作。

```json
{
  "id": "schedule-web",
  "surface": "排班",
  "host": "Web",
  "search": "discovery/schedule.json",
  "candidates": [
    {"source": "https://example.org/week", "use": "layout", "note": "week", "why": "能在同一行比较一个人的七个班次。"},
    {"source": "https://example.org/dropdown", "use": "detail", "note": "chooser", "why": "只借选择班次时的键盘恢复。"}
  ],
  "before": "media/roster-before.png",
  "translation": "将现有周日期做列头，让空缺留在对应班组行。",
  "questions": [
    {"id": "gap", "question": "周二哪个班组缺人？", "before": "首屏周二列，晚班显示缺一人。",
     "actions": 0, "note": "week", "region": "Vacancies",
     "prediction": "打开当前周就能在晚班行读到周二缺一人。"}
  ]
}
```

`search` 指向保存的查询和结果。在库专版运行 `find "整页英文名称" --job "关键任务英文词" --save 走查目录/discovery/schedule.json`，读取屏幕、区块和局部候选。通用版保存浏览器或项目搜索的原始输出，再建同形 JSON，字段为 `provider: "general"`、`catalog`（检索入口）、`hostQuery`、`jobQuery`、`results: [{"source":"候选的精确地址"}]` 和 `capture`（原始输出相对路径，含查询和实际结果地址，零结果时用 `emptyResult` 摘录真实空态或访问错误，并在原始输出中保留它）。宿主用简短名词，任务单独填进 `--job`。扫目录或打开原件后发现更贴合的布局，按它的名称继续查，例如 `find "agent analytics" --job "compare model costs" --save 走查目录/discovery/model-usage.json`。把后续结果加到本条 `moreSearches: ["discovery/model-usage.json"]`，逐一核对合并后的候选。后续轮次用户补充材料时，使用 `--new-round` 并传入更新的原话或完整来源。每条结果在 candidates 中给去向；用户给的材料即使不在搜索结果中也要有去向。局部研究记录对应的笔记，拒用 `skip`，无权限或技术限制用 `unavailable`。

打开采用的原件到具体状态，每条 layout 笔记沿用 [takeNotes](take-note.md)，保存带层级的整屏截图到 `media`。增加 `regions: [{"label":"Vacancies","position":"周视图底部按日期对齐的空缺行"}, …]`，至少定位两个同时可见、作用不同的区域。`screenText` 指向从实看页面导出的文本或可访问性树，含确切来源地址和这些可见标签。用户给的截图可直接用本地文件作 source 与 media，通过画面定位区域。用 observation 解释数据怎样组织，用户据此做什么决定。每个问题关联真正启发它的笔记与区域。只找到局部参考，先记录已查结果及各自局限，再用 `use: "first-party"` 收录原产品、相邻产品界面或用户提供的整页资料，保留同样的空间证据。第一方可填实际 localhost、file、app 或 project 地址；线上产品在 study 填 `targetURL` 和含该网址的真实改前页面导出 `beforeText`，同站页面可作对照。库专版仍须打开官方材料并为改动写对应笔记。

仅打磨单个控件时，照常用条目 takeNote、translation、prediction 和实拍。若有用户指定材料，在 `referenceCandidates` 数组中用同一套 source/use/why 字段逐个解释去向；采用或局部借用附 note。无需额外整理整页研究。

## 回到同一屏验收

重新打开选中的整页原件和集成后的目标页面，按原视口、原数据和原起点检查。把 study 的 `review` 填成下面的形状。每个问题在成品上的真实答案、位置、可见前需要的操作数都要对照改前；首屏可读记 0，滚动、切页、展开均算操作。原来一眼能读出的重要答案被藏起来，继续修改。派工时核对当前官方查询；终验按已锁定的搜索和画面回执复核，仍检查采用原件的来源和访问权限。全为保留项的页面在终验核对当前查询。协调者看片判断实际内容。

```json
{
  "image": "media/roster-after.png",
  "revisions": {"edit-week": 2},
  "revisited": {"week": "重看 Vacancies 行，成品把缺口移到同一日期的晚班行。"},
  "answers": {"gap": {"answer": "周二晚班缺一人", "locator": "首屏周二列与晚班行交点", "actions": 0}}
}
```
