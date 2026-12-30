// Build an untransformed SVG snapshot. Include paths outside the viewport, but
// leave the editor's selection halos, handles and command buttons behind.
async function exportModules(title) {
  if (!graph.nodes.length) return toast("請先加入模組");
  const doc = globalThis.document;
  const append = (parent, tag, attrs = {}) => {
    const el = doc.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attrs))
      el.setAttribute(key, value);
    if (parent) parent.append(el);
    return el;
  };
  const root = append(null, "svg");
  const rect = (x, y, width, height, rx, fill, stroke = "none") =>
    append(root, "rect", { x, y, width, height, rx, fill, stroke });
  const label = (value, x, y, font, limit, anchor = "start") => {
    const text = append(root, "text", {
      x,
      y,
      style: typeCSS(font),
      fill: font.color,
      "text-anchor": anchor,
      "dominant-baseline": "central",
    });
    text.textContent = value;
    // Keep names readable within the available half row, even for large fonts.
    if (limit && measure.measureText(value).width > limit) {
      text.setAttribute("textLength", limit);
      text.setAttribute("lengthAdjust", "spacingAndGlyphs");
    }
    return text;
  };
  const measure = doc.createElement("canvas").getContext("2d");
  const fontFor = (value, size, weight, color) => {
    const f = cleanFont(value, size, weight, color);
    measure.font =
      (f.italic ? "italic " : "") +
      f.weight +
      " " +
      f.size +
      "px " +
      fontFamilies[f.family];
    return f;
  };
  let x0 = Infinity,
    y0 = Infinity,
    x1 = -Infinity,
    y1 = -Infinity;
  function include(x, y, w, h) {
    x0 = Math.min(x0, x);
    y0 = Math.min(y0, y);
    x1 = Math.max(x1, x + w);
    y1 = Math.max(y1, y + h);
  }
  const defs = wires.querySelector("defs");
  if (defs) root.append(defs.cloneNode(true));
  for (const line of wires.querySelectorAll(".line")) {
    const b = line.getBBox();
    include(b.x, b.y, b.width, b.height);
    append(root, "path", {
      d: line.getAttribute("d"),
      stroke: "white",
      fill: "none",
      "stroke-width": Number(line.getAttribute("stroke-width")) + 6,
    });
    const copy = line.cloneNode(true);
    copy.setAttribute("fill", "none");
    root.append(copy);
  }
  for (const n of graph.nodes) {
    const { x, y, c } = n,
      w = width(n),
      h = height(n);
    include(x, y, w, h);
    rect(x, y, w, h, 15, "white", "#d8dce7");
    append(root, "path", {
      d: "M" + x + " " + (y + 62) + "h" + w,
      stroke: "#eeeef5",
    });
    rect(x + 16, y + 14, 34, 34, 10, c).setAttribute("opacity", ".11");
    const source = $('[data-id="' + n.id + '"] .avatar svg');
    if (source) {
      const glyph = source.cloneNode(true);
      for (const [k, v] of Object.entries({
        x: x + 23,
        y: y + 21,
        width: 20,
        height: 20,
        stroke: c,
      }))
        glyph.setAttribute(k, v);
      root.append(glyph);
    }
    label(n.name, x + 60, y + 31, fontFor(n.font, 16, 700), w - 76);
    for (const p of n.ports) {
      const pos = pt(p.id),
        right = pos.side === "r";
      const left = pos.x + (right ? -17 : 17),
        anchor = right ? "end" : "start";
      append(root, "circle", { cx: pos.x, cy: pos.y, r: 9, fill: "white" });
      append(root, "circle", {
        cx: pos.x,
        cy: pos.y,
        r: 6,
        fill: p.opt ? "white" : c,
        stroke: c,
        "stroke-width": 2,
      });
      const f = fontFor(p.font, 13, 500);
      label(
        (p.dir === "both" ? "↔ " : "") + p.name,
        left,
        pos.y - 7,
        f,
        w / 2 - 34,
        anchor,
      );
      label(
        p.type,
        left,
        pos.y + f.size * 0.65,
        fontFor(null, 11, 400, "#73778c"),
        w / 2 - 34,
        anchor,
      );
    }
  }
  for (const el of all(".edgeLabel")) {
    const e = graph.edges.find((item) => item.id === el.dataset.e);
    if (!e) continue;
    const f = fontFor(e.font, 12, 500, e.c);
    const x = parseFloat(el.style.left),
      y = parseFloat(el.style.top);
    const w = Math.min(
      210,
      Math.ceil(measure.measureText(el.textContent).width) + 20,
    );
    const h = Math.ceil(f.size * 1.3) + 10;
    include(x - w / 2, y - h / 2, w, h);
    rect(x - w / 2, y - h / 2, w, h, 7, "white", e.c).setAttribute(
      "stroke-opacity",
      ".24",
    );
    label(el.textContent, x, y, f, w - 20, "middle");
  }
  const w = Math.ceil(x1 - x0 + 64),
    h = Math.ceil(y1 - y0 + 64);
  const ratio = Math.min(
    3,
    8192 / Math.max(w, h),
    Math.sqrt(25000000 / (w * h)),
  );
  const canvas = doc.createElement("canvas");
  canvas.width = Math.ceil(w * ratio);
  canvas.height = Math.ceil(h * ratio);
  root.setAttribute("viewBox", [x0 - 32, y0 - 32, w, h].join(" "));
  root.setAttribute("width", canvas.width);
  root.setAttribute("height", canvas.height);
  const url = URL.createObjectURL(
    new Blob([new XMLSerializer().serializeToString(root)], {
      type: "image/svg+xml;charset=utf-8",
    }),
  );
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "white";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0);
    const blob = await new Promise((resolve) =>
      canvas.toBlob(resolve, "image/png"),
    );
    if (!blob) throw new Error("PNG encoding failed");
    const link = doc.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = (title || "diagram") + ".png";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
  } catch {
    toast("PNG 匯出失敗，請重試");
  } finally {
    URL.revokeObjectURL(url);
  }
}
