#!/usr/bin/env python3
"""List where the host differs from the align target, from two gap-probe.js results."""

import argparse
import json
import sys
from pathlib import Path


GROUPS = {
    "type": ("fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textAlign"),
    "color": ("color", "background"),
    "shape": ("borderStyle", "borderWidth", "borderColor", "radius", "shadow"),
    "space": ("paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "rowGap", "columnGap"),
    "size": ("width", "height"),
    "layout": (),
}
# Sizes follow the content on each side, so they are compared only on request.
DEFAULT = ("type", "color", "shape", "space", "layout")
BOX = ("x", "y", "width", "height")


def load(path):
    report = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(report, dict) or report.get("schema") != 1 or not isinstance(report.get("parts"), dict):
        raise ValueError(f"{path} 不是 gap-probe.js 的输出")
    return report


def number(value):
    if type(value) in (int, float):
        return float(value)
    if isinstance(value, str) and value.endswith("px"):
        try:
            return float(value[:-2])
        except ValueError:
            return None
    return None


def same(first, second, tolerance):
    a, b = number(first), number(second)
    if a is not None and b is not None:
        return abs(a - b) <= tolerance
    return str(first).strip().lower() == str(second).strip().lower()


def found(part):
    return isinstance(part, dict) and bool(part.get("matches")) and all(number(part.get(key)) is not None for key in BOX)


def contains(outer, inner):
    return (outer["width"] * outer["height"] > inner["width"] * inner["height"]
            and outer["x"] <= inner["x"] and outer["y"] <= inner["y"]
            and outer["x"] + outer["width"] >= inner["x"] + inner["width"]
            and outer["y"] + outer["height"] >= inner["y"] + inner["height"])


def reading_rows(parts):
    """Group the leaf parts into rows from the top, each row read from its start edge."""
    leaves = {name: part for name, part in parts.items()
              if not any(contains(part, other) for other in parts.values())}
    rows = []
    for name, part in sorted(leaves.items(), key=lambda item: (item[1]["y"], item[1]["x"])):
        middle = part["y"] + part["height"] / 2
        if rows and rows[-1]["top"] <= middle <= rows[-1]["bottom"]:
            rows[-1]["names"].append(name)
            rows[-1]["bottom"] = max(rows[-1]["bottom"], part["y"] + part["height"])
        else:
            rows.append({"top": part["y"], "bottom": part["y"] + part["height"], "names": [name]})
    for row in rows:
        row["names"].sort(key=lambda name: leaves[name]["x"])
    return rows


def spacing(parts, rows):
    gaps = {}
    for row in rows:
        for first, second in zip(row["names"], row["names"][1:]):
            gaps[f"{first}→{second}"] = round(parts[second]["x"] - parts[first]["x"] - parts[first]["width"], 1)
    for above, below in zip(rows, rows[1:]):
        gaps[f"{above['names'][0]}↓{below['names'][0]}"] = round(below["top"] - above["bottom"], 1)
    return gaps


def compare(reference, host, groups, tolerance, only=None):
    """Return the parts seen on both sides, every visible difference, and the parts seen on neither."""
    targets, currents = ({name: part for name, part in side["parts"].items() if only is None or name in only}
                         for side in (reference, host))
    differences, shared, absent = [], [], []

    def shown(value):
        return f"{value:g}px" if type(value) in (int, float) else value

    def differ(part, prop, target, current):
        differences.append({"part": part, "property": prop, "reference": shown(target), "host": shown(current)})

    for name in (name for name in targets if name in currents):
        target, current = targets[name], currents[name]
        if found(target) and found(current):
            shared.append(name)
        elif found(target) != found(current):
            differ(name, "可见", "有" if found(target) else "无", "有" if found(current) else "无")
            continue
        else:
            absent.append(name)
            continue
        for group in groups:
            for prop in GROUPS[group]:
                if prop == "borderWidth" and target.get("borderStyle") == current.get("borderStyle") == "none":
                    continue
                if not same(target.get(prop), current.get(prop), tolerance):
                    differ(name, prop, target.get(prop), current.get(prop))
    if "layout" in groups and shared:
        target_rows = reading_rows({name: targets[name] for name in shared})
        current_rows = reading_rows({name: currents[name] for name in shared})
        order = [" / ".join("、".join(row["names"]) for row in rows) for rows in (target_rows, current_rows)]
        if order[0] != order[1]:
            differ("整体", "阅读顺序", order[0], order[1])
        target_gaps, current_gaps = spacing(targets, target_rows), spacing(currents, current_rows)
        for pair, target in target_gaps.items():
            if pair in current_gaps and not same(target, current_gaps[pair], tolerance):
                differ(pair, "间距", target, current_gaps[pair])
    return shared, differences, absent


def main():
    parser = argparse.ArgumentParser(description="对比两次 gap-probe.js 的结果，列出现状和对齐对象差在哪")
    parser.add_argument("reference", type=Path, metavar="对象.json")
    parser.add_argument("host", type=Path, metavar="现状.json")
    parser.add_argument("--tolerance", type=float, default=0.5, help="数值相差不超过这么多像素算相同")
    parser.add_argument("--only", help="只比这些组，逗号分隔：" + ",".join(GROUPS))
    parser.add_argument("--parts", help="只比这些部件，逗号分隔；一次探针可以按条目分开对比")
    parser.add_argument("--save", type=Path, help="把结果存成新的 JSON，可登记到条目的 measured")
    args = parser.parse_args()
    try:
        groups = tuple(args.only.split(",")) if args.only else DEFAULT
        if set(groups) - set(GROUPS):
            raise ValueError("--only 可用 " + "、".join(GROUPS))
        reference, host = load(args.reference), load(args.host)
        only = set(args.parts.split(",")) if args.parts else None
        unknown = (only or set()) - set(reference["parts"]) - set(host["parts"])
        if unknown:
            raise ValueError("--parts 里有两边都没命名的部件：" + "、".join(sorted(unknown)))
        names, differences, absent = compare(reference, host, groups, args.tolerance, only)
        if absent:
            print(f"两边都找不到、未比较：{'、'.join(absent)}", file=sys.stderr)
        for label, own, other in (("对象", reference, host), ("现状", host, reference)):
            alone = [name for name in own["parts"] if name not in other["parts"] and (only is None or name in only)]
            if alone:
                print(f"只在{label}一侧命名、未比较：{'、'.join(alone)}", file=sys.stderr)
        for label, side in (("对象", reference), ("现状", host)):
            several = [f"{name}（{part['matches']} 个）" for name, part in side["parts"].items()
                       if name in names and type(part.get("matches")) is int and part["matches"] > 1]
            if several:
                print(f"{label}一侧的选择器匹配到多个元素，读的是第一个：{'、'.join(several)}", file=sys.stderr)
        if reference.get("viewport") != host.get("viewport"):
            print(f"两边视口不同（对象 {reference.get('viewport')}，现状 {host.get('viewport')}），间距和顺序只作参考。", file=sys.stderr)
        if args.save:
            result = {"schema": 1, "groups": list(groups), "tolerance": args.tolerance, "compared": names,
                      "reference": {"file": args.reference.name, "url": reference.get("url"), "viewport": reference.get("viewport")},
                      "host": {"file": args.host.name, "url": host.get("url"), "viewport": host.get("viewport")},
                      "differences": differences}
            args.save.parent.mkdir(parents=True, exist_ok=True)
            with args.save.open("x", encoding="utf-8") as output:
                json.dump(result, output, ensure_ascii=False, indent=2)
                output.write("\n")
    except (OSError, ValueError) as error:
        print(f"对比失败 · {error}", file=sys.stderr)
        return 1
    print(f"比较 {len(names)} 个部件：{'、'.join(names)}")
    for gap in differences:
        print(f"{gap['part']} · {gap['property']} · 对象 {gap['reference']} · 现状 {gap['host']}")
    print(f"共 {len(differences)} 处不同。" + ("属于对齐面的写进 alignment，其余注明保留。" if differences else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
