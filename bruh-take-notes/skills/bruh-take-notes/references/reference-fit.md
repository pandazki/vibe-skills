# 给页面选同样大小的对象

改一整页时，对象也要是一整页。拿一个下拉菜单当对象，量得出菜单的差距，量不出这一页该先让用户读到什么。所以页面、模块和产品的走查先为每个界面找一个同样大小的 T，再看局部。

整页改动还有一个局部改动没有的风险：重排以后，原来一眼能读到的答案被挪到了第二屏。所以动手前先在真实宿主上记下用户第一眼能答出哪些问题、答案在哪，改完回到同一屏逐个找回。「原来做对的不退步」在页面上就是这样检查的。

找对象时，把整页的名称和主要任务分别送进搜索，再看相关控件。比如排班页面先找 shift schedule 和 compare staffing，再看换班菜单。用户没给参考时，这两个查询先在项目里做；什么时候值得往外找，见[没给参考时，对象从哪里来](project-standard.md)。用户原话传给 `--request-file` 提取网址，附件或单个精确链接用可重复的 `--supplied` 补上。每份材料分别写清采用、局部借用、未采用或访问受限的理由。

建账用 `init … --scope interaction --target "排班" --mode refine`。页面和模块默认 `--scale screen`，只改一个控件时加 `--scale component`，全产品用 `--scope product`。用户点名参考库时加 `--provider affectui|beautifului`，其余默认 general。

## 从搜索结果到整页决定

每个不同的 `index.surface` 建一条 `referenceStudies`。产品走查按计划里的 `component + host + surface` 分开。同一宿主、同一界面的多个状态共用一次研究。下面是字段形状，文件和引文要来自本轮的真实操作。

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

**检索记录。** `search` 指向保存的查询和结果。它说明这个对象是找出来的，以及当时还看过什么。

- 库专版运行 `find "整页英文名称" --job "关键任务英文词" --save 走查目录/discovery/schedule.json`，读屏幕、区块和局部候选。
- 项目内检索运行 `python3 scripts/project_standard.py 项目目录 "宿主名称" --job "主要任务" --audit 走查目录`，它会存好同样形状的记录。
- 其他来源保存浏览器或搜索的原始输出，再建同形 JSON：`provider: "general"`、`catalog`（检索入口）、`hostQuery`、`jobQuery`、`results: [{"source":"候选的精确地址"}]` 和 `capture`（原始输出的相对路径，里面要有查询词和实际结果地址）。零结果时用 `emptyResult` 摘录真实的空态或访问错误，原始输出里也保留它。

宿主用简短名词，任务单独填。扫目录或打开原件以后发现更贴合的布局，就按它的名称继续查，例如 `find "agent analytics" --job "compare model costs" --save 走查目录/discovery/model-usage.json`，把后续结果加到本条的 `moreSearches: ["discovery/model-usage.json"]`，合并后的候选逐一核对。后续轮次用户补了材料，用 `--new-round` 传入更新的原话或完整来源。

**候选的去向。** 每条检索结果都要在 `candidates` 里有去向，用户给的材料即使不在检索结果里也要有。读者因此看得到取舍，不只看到胜出的那一个。`use` 有五种：`layout`（整页对象）、`first-party`（项目自己的整页）、`detail`（只借局部）、`skip`（不用，`why` 写理由）、`unavailable`（没权限或技术限制）。前三种用 `note` 指向对应的笔记。`layout` 对象要么出现在检索结果里，要么是用户启动时给的材料。每条研究至少要有一个 `layout` 或 `first-party`。

**整页对象的证据。** 打开采用的原件到具体状态，笔记沿用 [takeNotes](take-note.md)，整屏截图存进 `media`。再加 `regions: [{"label":"Vacancies","position":"周视图底部按日期对齐的空缺行"}, …]`，至少定位两个同时可见、作用不同的区域。`screenText` 指向从实看页面导出的文本或可访问性树，里面要有确切的来源地址和这些可见标签。这两样说明你看的是整页怎样组织，没有只看一个角落。用户给的截图可以直接拿本地文件当 `source` 和 `media`，在画面上定位区域。`observation` 解释数据怎样组织、用户据此作什么决定。

**项目自己的整页。** 没给参考时，项目里的成熟页面、组件演示页或用户认可过的整页直接登记为 `use: "first-party"`，检索记录存项目内搜索就够。有指定参考、却只找到局部对象时，先记下查过的结果和各自的局限，再用 `first-party` 收录原产品、相邻产品界面或用户提供的整页资料，保留同样的区域证据。第一方地址可以是实际的 localhost、file、app 或 project 地址。线上产品在 study 里填 `targetURL`，并用 `beforeText` 指向含该网址的真实改前页面导出，同站页面可以作对照。库专版仍要打开官方材料，并为改动写对应的笔记。

**首屏问题。** `questions` 记改前一眼能答的问题。每个问题写三句不同的话：用户问什么（`question`）、改前答案在哪（`before`）、改完的预测（`prediction`）。`actions` 是看到答案之前的操作数，首屏可读记 0。`note` 和 `region` 指向启发这个改法的整页对象和它上面的可见区域。

只打磨单个控件时不需要整页研究，照常用条目的 takeNote、translation、prediction 和实拍。有用户指定材料时，在 `referenceCandidates` 数组里用同一套 source/use/why 字段逐个写去向，采用或局部借用的附 note。

## 回到同一屏验收

重新打开选中的整页原件和整合后的目标页面，用原来的视口、数据和起点检查，把 study 的 `review` 填成下面的形状。

```json
{
  "image": "media/roster-after.png",
  "revisions": {"edit-week": 2},
  "revisited": {"week": "重看 Vacancies 行，成品把缺口移到同一日期的晚班行。"},
  "answers": {"gap": {"answer": "周二晚班缺一人", "locator": "首屏周二列与晚班行交点", "actions": 0}}
}
```

- `revisions` 列出这一页全部条目的当前修订，保留项也算。哪一行返工了，这里就对不上，提醒你重新打开原件和目标页面再看一次。
- `revisited` 为每个采用的整页对象写一句改后的新比较。
- `answers` 逐个回答改前的问题：成品上的真实答案、位置、看到之前要几步操作。滚动、切页、展开都算操作。操作数比改前多，说明原来一眼能读出的答案被藏起来了，继续改。

派工时核对当前的官方查询。终验按已经锁定的检索和画面回执复核，仍然检查采用原件的来源和访问权限；全是保留项的页面在终验时核对当前查询。画面里实际是什么，由协调者看片判断。
