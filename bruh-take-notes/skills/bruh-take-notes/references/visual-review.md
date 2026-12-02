# 协调者怎样看片

先用相同的内容、主题、视口、像素比、焦点和输入方式各走一遍。保留整窗定位，细微差异加原像素裁切。到报告默认入口打开图片，读出你要验的标题、回执或数值。高分辨率拼图里读不到那句话，就把单图切换或局部放到读者眼前。

| 这次想证明什么 | 需要看到哪一幕 |
| --- | --- |
| 信息层级与布局 | 默认进入时页面最抢眼的是什么？用户来找的内容是否在那个位置？用可信的数据量再看窄窗。 |
| 保存、错误与恢复 | 点之前、请求中、回执出现及下一次输入。看回执属于谁、控件是否挤动、失败是否保留输入。 |
| 中断与连续性 | 从开始到结束录下来。中途反向、移出、再进入、松手或关闭。看焦点和对象是否连续，有没有被装饰遮住。 |
| 多主题与多宿主 | 到各自真实入口，看同类内容、周边控件、暗色或减弱动态效果是否仍遵守相同决定。 |
| 多端与持久化 | 两端并开，A 操作后观察 B，再由 B 改回；断开恢复后核对内容。截图配实际状态回读。 |

从同一个问题、相同数据和初始状态进入两版。把第一步有用的答案、取得它的操作和用户接下来能做的事分别记下来。新增导出、编辑等能力另走一遍。输入与选择控件的各状态按[控件清点](control-states.md)计入终验。

**对证据提一个反例。** 要验证「同值再次提交应有轻量反馈」，两张不同值的成功图无论多清楚，都还缺第二次同值提交。要验证「关闭后焦点回到原处」，补一次键盘操作，继续输入并录下落点。

每项改动留改前、改后截图；依赖时间的判断补录像。保持原样时也要留下当前宿主的可见依据。遇到黑屏、加载占位、失效链接或过期构建，就重取对应状态。设计稿只能验到画板上的部分，系统替身只能验到替身边界。

协调者在当前版本分别记下任务与视觉结论，写出画面位置、状态或时间点。生成器可以批量登记素材，不能把观察文字自动复制为批准。复用同一段实拍时，每一行指出自己对应的那一幕。用户认可的方向只关联其实际看过的样片。

## 同组状态与切换

拿到原宿主就沿本次任务点开同级案例、页签、上一项和下一项。查看选单里的入口和键盘或手势如何切换，用同一视口重走最短、最长内容。运行[控件清点](control-states.md)时看 `switchers` 报出的页签组，手动补查自绘导航和手势。用同一主题、缩放和滚动起点比较列宽、标题顶线和共享外框。Web 可直接读 `getBoundingClientRect()`，原生宿主可用布局检测器或按像素比换算原图。凡适用，先看出差别再写接受条件。

有关联的清单项可共用 `index[].family` 字符串 ID。只有共用布局或切换关系的状态才放进同一组。一个清单项可以用几个邻近状态做对照。记录不同的布局和切换规则，重复内容可用有代表性的样本和最长、最短项，并在 `variation` 说明覆盖了哪些真实状态。共用基准写可量的位置或尺寸，允许随内容、断点或平台变化的部分记在 `variation`。不同视口分别判断。

派工前把每个涉及的宿主填进 `continuityPlan`。一个真正独立的场景只需 `id`、`host`、`cases`、一个 `states` 入口和 `independent` 的现场依据。并排研究多个独立入口时也写 `independent`，并保存每个代表状态的截图。单独的静态控件沿用现有证据即可。语义页签出现在清点文件时，用 `switch.locator` 引用原定位。页签在本轮授权范围外时，在对应 `controlSurfaces` 的 `outsideSwitchers` 按定位写明具体范围依据。

```json
{
  "id": "result-panel",
  "host": "Desktop web",
  "cases": ["results"],
  "states": {"short": "Select the short report", "long": "Move Down to the long report"},
  "anchors": {"titleTop": "Report title top edge", "panelHeight": "Outer panel height"},
  "variation": "The long report wraps and scrolls inside the panel.",
  "switch": {
    "locator": "#result-tabs",
    "steps": "Press Down, Up, then Down and reverse midway. Track the incoming title.",
    "directions": {"forward": "up", "reverse": "down", "interrupted": "down"},
    "shell": ["panelHeight"]
  }
}
```

终验在同一组的 `review` 填当前 `build`、`revisions`、复核者 `by`、对照结论 `observed`、原图宽高 `viewport: [宽, 高]`，以及每个代表状态的 `frames[状态ID]: {image, anchors}`。每张用同视口、不同状态的完整实拍，可复用条目已保存的对应原图。填写所有约定基准的实测值，单位为 CSS 像素或原生逻辑点。脚本检查同组的稳定基准是否相差超过 1 单位。

有切换时补 `review.motion`，填 `video`、`rate: 1`、来回切换的 `pair: [起始ID, 目标ID]`。正常播放一次，再按需逐帧读数。在 `phases` 的 `forward`、`reverse`、`interrupted` 各记 `{at, points, direction, distorted, shell, observed}`。用录像秒数 `at` 定位这次动作，取同一物件在两帧的坐标写 `points: [[x1,y1],[x2,y2]]`。方向按实际导航决定，允许 `up`、`down`、`left`、`right`、`none`、`mixed`。用 `shell[基准ID]: [最小值, 最大值]` 记这段期间实际量得的外框变化；设计上允许变化的尺寸可从 `shell` 省略，说明预期如何变化。确认没有文字或图形变形后再填 `distorted: false`。即时或减弱动态切换也实走快速改选，记录焦点、内容落点和实际没有位移的结果。
