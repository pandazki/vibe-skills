// Pass to page.evaluate on the align target and on the host, naming the same parts on both sides.
// Save each result as JSON, then run gap.py on the pair to list where the host differs.
({ parts, frame = null }) => {
  const origin = frame ? document.querySelector(frame)?.getBoundingClientRect() : null;
  const round = value => Math.round(value * 10) / 10;
  // One value when all four agree, otherwise top right bottom left, so a single ruled edge is not missed.
  const four = values => values.every(value => value === values[0]) ? values[0] : values.join(" ");
  const sides = ["Top", "Right", "Bottom", "Left"];
  const read = selector => {
    const matches = [...document.querySelectorAll(selector)].filter(el => el.getClientRects().length);
    if (!matches.length) return { matches: 0 };
    const el = matches[0], box = el.getBoundingClientRect(), css = getComputedStyle(el);
    // Typed values stay in the page; a label is enough to tell which element was read.
    const label = el.innerText || el.getAttribute("aria-label") || el.getAttribute("placeholder") || "";
    return {
      matches: matches.length,
      label: label.trim().replace(/\s+/g, " ").slice(0, 60),
      x: round(box.x - (origin?.x ?? 0)), y: round(box.y - (origin?.y ?? 0)),
      width: round(box.width), height: round(box.height),
      fontFamily: css.fontFamily.split(",")[0].replace(/["']/g, "").trim(),
      fontSize: css.fontSize, fontWeight: css.fontWeight, lineHeight: css.lineHeight,
      letterSpacing: css.letterSpacing, textAlign: css.textAlign,
      color: css.color, background: css.backgroundColor,
      borderStyle: four(sides.map(side => css[`border${side}Style`])),
      borderWidth: four(sides.map(side => css[`border${side}Width`])),
      borderColor: four(sides.map(side => css[`border${side}Style`] === "none" ? "-" : css[`border${side}Color`])),
      radius: four(["TopLeft", "TopRight", "BottomRight", "BottomLeft"].map(corner => css[`border${corner}Radius`])),
      shadow: css.boxShadow,
      paddingTop: css.paddingTop, paddingRight: css.paddingRight,
      paddingBottom: css.paddingBottom, paddingLeft: css.paddingLeft,
      rowGap: css.rowGap, columnGap: css.columnGap,
    };
  };
  return {
    schema: 1, url: location.href, viewport: [innerWidth, innerHeight],
    frame: origin ? frame : null,
    parts: Object.fromEntries(Object.entries(parts).map(([name, selector]) => [name, read(selector)])),
  };
}
