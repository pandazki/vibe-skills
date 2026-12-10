// A small in-page port of the skill's gap.py compare(), so the lesson can list differences in the browser.
// It follows gap.py group by group; test_compare.py checks it line for line against gap.py on saved probe results.
const GAP_GROUPS = {
  type: ["fontFamily", "fontSize", "fontWeight", "lineHeight", "letterSpacing", "textAlign"],
  color: ["color", "background"],
  shape: ["borderStyle", "borderWidth", "borderColor", "radius", "shadow"],
  space: ["paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "rowGap", "columnGap"],
  size: ["width", "height"],
  layout: [],
};
const GAP_DEFAULT = ["type", "color", "shape", "space", "layout"];
const GAP_BOX = ["x", "y", "width", "height"];

function gapCompare(reference, host, groups = GAP_DEFAULT, tolerance = 0.5, only = null) {
  const number = value => {
    if (typeof value === "number") return value;
    if (typeof value === "string" && value.endsWith("px")) {
      const text = value.slice(0, -2).trim();
      const parsed = text === "" ? NaN : Number(text);
      return Number.isNaN(parsed) ? null : parsed;
    }
    return null;
  };
  const same = (first, second) => {
    const a = number(first), b = number(second);
    if (a !== null && b !== null) return Math.abs(a - b) <= tolerance;
    return String(first).trim().toLowerCase() === String(second).trim().toLowerCase();
  };
  const found = part => Boolean(part && typeof part === "object" && part.matches)
    && GAP_BOX.every(key => number(part[key]) !== null);
  const contains = (outer, inner) => outer.width * outer.height > inner.width * inner.height
    && outer.x <= inner.x && outer.y <= inner.y
    && outer.x + outer.width >= inner.x + inner.width
    && outer.y + outer.height >= inner.y + inner.height;
  const round1 = value => Math.round(value * 10) / 10;
  const shown = value => typeof value === "number" ? `${Number(value.toPrecision(6))}px` : value;

  // Leaf parts grouped into rows from the top, each row read from its start edge.
  const readingRows = parts => {
    const names = Object.keys(parts).filter(name => !Object.values(parts).some(other => contains(parts[name], other)));
    const sorted = names.map((name, index) => ({ name, index }))
      .sort((a, b) => parts[a.name].y - parts[b.name].y || parts[a.name].x - parts[b.name].x || a.index - b.index);
    const rows = [];
    for (const { name } of sorted) {
      const part = parts[name], middle = part.y + part.height / 2, last = rows[rows.length - 1];
      if (last && last.top <= middle && middle <= last.bottom) {
        last.names.push(name);
        last.bottom = Math.max(last.bottom, part.y + part.height);
      } else {
        rows.push({ top: part.y, bottom: part.y + part.height, names: [name] });
      }
    }
    for (const row of rows) row.names.sort((a, b) => parts[a].x - parts[b].x);
    return rows;
  };
  const spacing = (parts, rows) => {
    const gaps = {};
    for (const row of rows) {
      for (let i = 0; i + 1 < row.names.length; i += 1) {
        const first = row.names[i], second = row.names[i + 1];
        gaps[`${first}→${second}`] = round1(parts[second].x - parts[first].x - parts[first].width);
      }
    }
    for (let i = 0; i + 1 < rows.length; i += 1) {
      gaps[`${rows[i].names[0]}↓${rows[i + 1].names[0]}`] = round1(rows[i + 1].top - rows[i].bottom);
    }
    return gaps;
  };

  const pick = side => Object.fromEntries(Object.entries(side.parts).filter(([name]) => only === null || only.includes(name)));
  const targets = pick(reference), currents = pick(host);
  const differences = [], shared = [], absent = [];
  const differ = (part, property, target, current) =>
    differences.push({ part, property, reference: shown(target), host: shown(current) });

  for (const name of Object.keys(targets).filter(name => name in currents)) {
    const target = targets[name], current = currents[name];
    if (found(target) && found(current)) {
      shared.push(name);
    } else if (found(target) !== found(current)) {
      differ(name, "可见", found(target) ? "有" : "无", found(current) ? "有" : "无");
      continue;
    } else {
      absent.push(name);
      continue;
    }
    for (const group of groups) {
      for (const property of GAP_GROUPS[group]) {
        if (property === "borderWidth" && target.borderStyle === "none" && current.borderStyle === "none") continue;
        if (!same(target[property], current[property])) differ(name, property, target[property], current[property]);
      }
    }
  }
  if (groups.includes("layout") && shared.length) {
    const subset = side => Object.fromEntries(shared.map(name => [name, side[name]]));
    const targetRows = readingRows(subset(targets)), currentRows = readingRows(subset(currents));
    const order = [targetRows, currentRows].map(rows => rows.map(row => row.names.join("、")).join(" / "));
    if (order[0] !== order[1]) differ("整体", "阅读顺序", order[0], order[1]);
    const targetGaps = spacing(targets, targetRows), currentGaps = spacing(currents, currentRows);
    for (const [pair, target] of Object.entries(targetGaps)) {
      if (pair in currentGaps && !same(target, currentGaps[pair])) differ(pair, "间距", target, currentGaps[pair]);
    }
  }
  return { shared, differences, absent };
}
