# 控件要点进去量

控件的差距常藏在点开以后。静止时和对象一模一样的输入框，聚焦时可能冒出浏览器默认的蓝框，展开的选项可能是一张系统菜单。用户点开的那一刻，还认得出是同一个产品吗？所以控件按状态量：静止、聚焦，再加它真正起作用的那个状态。

先找到产品里已有的输入原语，再到对象里做同一件事，对照外框、插入点、焦点、展开的选项和退出后的落点。触屏上的命中面、键盘选中项、读屏名称也属于这个动作。系统控件可以是项目有意采用的原语，留下依据和打开后的实拍就行。

## 先数实物，再收证据

凭印象列控件，总会漏掉弹层里和编辑态才出现的那几个，所以先让脚本数。

派工前在主表 `controlPlan` 写下每个需要实走的 `{host, entry, cases}`，例如「桌面 / 对话」「桌面 / 交接稿编辑」「手机 / 对话」「手机 / 交接稿编辑」。每一项的 host、entry 和下面的实测记录用相同的名称。新建走查的 `brief` 只锁定当前清单项关联的场景，其他模块可以继续枚举。同一项补进新场景时重新预检。旧台账要重新终验的话，先补齐这张表。

在目标页面、弹层和编辑态分别清点。Web 和 Electron 在对应 frame 里用浏览器执行 [visible-controls.js](../scripts/visible-controls.js)，把返回值存进走查目录；Playwright 可以用 `await frame.evaluate(await readFile(probePath, "utf8"))`。脚本读可见的输入、选择、开关和滑杆的位置与外观，不采集输入值。打开面板或进入编辑以后再跑一次。自绘 canvas、原生 App 或读不到 DOM 的宿主，用可访问性树或实际操作清点同类对象，存成同样格式的文件，并留一张宿主实拍。

在 `audit.json.controlSurfaces` 里把这次清点和它覆盖的清单项关联起来。同一宿主、同一原语、相同状态的控件可以合成一组，代表图要能说明整组。主题、宿主、弹出层做法或输入方式不同，看得出差别的，单独记。清点结果为空时填 `emptyReason`，写清检查到了哪个状态。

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

- `revisions` 列出这些清单项下全部条目的当前修订，保留项也算。条目重开以后这里就对不上，提醒你对着当前宿主和对象重新看一遍再登记。
- 每组留静止 `rest`、键盘聚焦 `focus`，和实际起作用的状态：文本是 `editing`，选择器是 `open`，开关是 `changed`，滑杆是 `dragging`。每个状态一张不同的图，图里要认得出控件本身。同一张图充当两个状态会被拒绝，因为那说明其中一个状态其实没拍到。
- 系统弹出的选项没进网页截图时，截宿主屏幕。条件不够、拍不到的状态，这一组记 `blocked`，写明差什么。
- 保留系统选择器或文本缩放角时填 `platformIntent`，写出具体的设计依据。
- 原生宿主填 `method: "native"` 和 `hostImage`，清点文件用 `{"schema":1,"controls":[{"locator":"无障碍标识","kind":"choice"}]}`。

`finish` 会把实际清点和逐组证据对一遍账。漏掉的控件、缺的打开态、重复使用的图，都会留在待验里。脚本能找出漏项；焦点看不看得清、原语选得合不合适、弹层退出连不连贯，要协调者在真实宿主里判断。
