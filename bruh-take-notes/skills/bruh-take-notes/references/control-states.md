# 输入控件要点进去看

用户点开的那一刻，还认得出是同一个产品吗？先找到产品里已有的输入原语，在参考里做同一件事。对照外框、插入点、焦点、展开的选项与退出后的落点。触屏上的命中面、键盘选中项、读屏名称也是这个动作的一部分。系统控件可以是项目有意采用的原语，留下依据和打开后的实拍。

## 先数实物，再收证据

派工前在主表 `controlPlan` 写下每个需要实走的 `{host, entry, cases}`。例如「桌面 / 对话」「桌面 / 交接稿编辑」「手机 / 对话」「手机 / 交接稿编辑」。每一项的 host、entry 与下方实测记录使用相同名称。新建走查的 `brief` 只锁定当前清单项关联的场景，其他模块可以继续枚举。补进同项新场景时重新预检；旧台账要重新终验，先补齐这张表。

在目标页面、弹层、编辑态分别清点。Web/Electron 在对应 frame 内用浏览器执行 [visible-controls.js](../scripts/visible-controls.js)，把返回对象保存到走查目录。Playwright 可用 `await frame.evaluate(await readFile(probePath, "utf8"))`。脚本读取可见输入、选择、开关和滑杆的位置与外观，不采集输入值。打开面板或进入编辑后再跑一次。自绘 canvas、原生 App 或无法读取 DOM 的宿主用可访问性树或实际操作清点同类对象，保存同格式清点文件，并留一张宿主实拍。

在 `audit.json.controlSurfaces` 关联本次清点覆盖的清单项。可按同一宿主、同一原语、相同状态合并控件，代表图须能说明整组。不同主题、宿主、弹出层做法或输入方式出现可见差异时单独记录。清点结果为空时填 `emptyReason`，写清检查到的状态。

```json
{
  "host": "桌面浏览器 1200 × 800",
  "entry": "打开周五对话，在发送前编辑草稿",
  "cases": ["friday-chat"],
  "revisions": {"compose-message": 2},
  "method": "dom",
  "inventory": "controls/composer.json",
  "groups": [{
    "controls": ["#draft"],
    "primitive": "Relay 消息编辑区；与参考的静止、输入和退出状态对照",
    "result": "passed",
    "states": {
      "rest": {"image": "media/compose-rest.png", "observed": "细线围住整块编辑区，附件和正文共用这一层。"},
      "focus": {"image": "media/compose-focus.png", "observed": "Tab 到达正文时，紫色焦点沿编辑区外缘出现。"},
      "editing": {"image": "media/compose-edit.png", "observed": "换到第二行仍能看见草稿、附件与发送入口，右下角平整。"}
    }
  }]
}
```

在 `revisions` 记录所关联清单项下各条目的当前修订号。条目重开后，重新对照当前宿主和参考再登记。每组留静止 `rest`、键盘聚焦 `focus` 和实际作用的状态。文本用 `editing`，选择器用 `open`，开关用 `changed`，滑杆用 `dragging`。图中应能辨认控件本身。系统弹出的选项未进入网页截图时，截宿主屏幕；条件不足就记 `blocked`。保留系统选择器或文本缩放角时填写 `platformIntent`，指出具体设计依据。原生宿主填 `method: "native"` 和 `hostImage`，清点文件使用 `{"schema":1,"controls":[{"locator":"无障碍标识","kind":"choice"}]}`。

`finish` 会对账实际清点与逐组证据。遗漏控件、缺少打开态、复用同一张图会留作待验。脚本能找出漏项；焦点是否看得清、原语选得是否合适、弹层退出是否连贯，由协调者在真实宿主里判断。
