# 用探针量差距

两张截图并排，眼睛很容易把 8px 和 12px 的间距、500 和 600 的字重看成一样。差距 Δ 里能读数的那一部分，交给探针去读更可靠：它在对象 T 和现状 H 上读同一批部件，量出来的每一条都带着两边的值，改完以后再读一次就知道近了没有。

探针读外观和布局：字体、颜色、边线、圆角、阴影、内边距，以及部件之间的阅读顺序和间距。行为、时序、焦点落在哪、文案有没有说清，它读不出来，这些仍然要亲手操作，并按[一行的记录](take-note.md)留实拍或录像。它列出的是全部不同；哪些属于对齐面 A，哪些是项目有意保留的，由你判断。

## 三步

1. **两边对齐条件。** 给同一个部件在两边起同一个名字，选择器各写各的。把 T 和 H 带到同一个状态、同一个视口，否则量出来的是状态的不同。
2. **两边各读一次。** 在页面里执行 [gap-probe.js](../scripts/gap-probe.js)，把返回值存成 JSON。`frame` 填两边都有的外层容器，位置会换算成相对它的坐标，页面边距不同也能比。
3. **对比。** [gap.py](../scripts/gap.py) 列出不同，`--save` 把这次结果存进走查目录。

```js
const probe = new Function("return (" + await readFile(probePath, "utf8") + ")")();
const target = await targetPage.evaluate(probe, { parts: { title: "h1", field: "#filter" }, frame: "main" });
const host = await hostPage.evaluate(probe, { parts: { title: ".page-title", field: "input[type=search]" }, frame: "main" });
```

```sh
python3 scripts/gap.py probes/target.json probes/host.json
python3 scripts/gap.py probes/target.json probes/host.json --parts title --save /path/to/audit/measured/title-before.json
```

```
比较 1 个部件：title
title · fontFamily · 对象 Georgia · 现状 Helvetica
title · fontSize · 对象 48px · 现状 40px
title · fontWeight · 对象 500 · 现状 700
共 3 处不同。属于对齐面的写进 alignment，其余注明保留。
```

## 读结果

- 边线四边都读。四边相同时给一个值，不同时按上、右、下、左列出，没有边线的一边颜色记 `-`。所以 `none none dotted none` 是只有下边一条点线。圆角同理。
- `cancel→confirm · 间距` 是同一行里相邻两个部件之间的空隙，`title↓label · 间距` 是上下两行之间的空隙，`整体 · 阅读顺序` 是按行读下来的先后。包住其他部件的容器只比自身样式，不参与顺序和间距。
- `部件 · 可见 · 对象 有 · 现状 无` 说明一边找不到这个部件。先确认两边是不是在同一个状态。
- 宽高跟着内容变，默认不比。要对齐尺寸时，在 `--only` 里加上 `size`。

| 选项 | 作用 |
| --- | --- |
| `--parts a,b` | 只比这几个部件。一次探针可以按条目切开，各存一份 |
| `--only type,color,shape,space,size,layout` | 只比这几组属性 |
| `--tolerance 0.5` | 数值相差不超过这么多像素算相同，默认 0.5 |
| `--save 路径` | 存成新文件。已有同名文件时拒绝覆盖，改前和改后各存一份 |

## 记进台账

在条目里用 `measured` 指向保存的结果，路径相对于走查目录：

```json
"measured": {"before": "measured/title-before.json", "after": "measured/title-after.json"}
```

走查网页会在改前实拍下面列出量到的差异，在改后实拍下面给出再量的结果，总览表里也各有一个数。读者不用相信一句「已对齐」，可以直接看差异从几处变成几处。`measured` 是给读者看的读数，可以不填；它不进 `brief` 的回执，也不能代替 `alignment` 里你自己写的那句判断。

改完再量时，T 的探针结果可以沿用，H 重新读一次，部件名和状态保持不变。`measured.after` 里剩下的每一条，要么继续改，要么在 `alignment.after` 写明为什么保留。

探针只读 DOM。原生宿主用平台的布局检测器读同样的属性，或者照常靠同视口实拍并排比较。
