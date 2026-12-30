// The classic graph owns IDs, labels, typography and topology. Private I/O
// metadata holds port bindings, collapsed subflows and the larger card layout.
const paletteNames = [
  "violet",
  "blue",
  "green",
  "amber",
  "red",
  "gray",
  "cyan",
];
const validId = (x) =>
  typeof x === "string" && /^[A-Za-z0-9_-]{1,128}$/.test(x);
const coord = (x) => Number.isFinite(x) && Math.abs(x) <= 1e7;
const ink = (x) => typeof x === "string" && /^#[0-9a-f]{6}$/i.test(x);
function requireData(ok) {
  if (!ok) throw Error("無法安全載入模組資料，原圖已保留。");
}
function validateCard(n, depth = 0) {
  requireData(
    depth < 32 &&
      validId(n.id) &&
      typeof n.name === "string" &&
      coord(n.x) &&
      coord(n.y) &&
      ink(n.c) &&
      Object.hasOwn(icons, n.ico) &&
      Array.isArray(n.ports),
  );
  for (let k of ["w", "h"])
    if (n[k] != null)
      requireData(Number.isFinite(n[k]) && n[k] >= 1 && n[k] <= 10000);
  if (n.font) n.font = cleanFont(n.font);
  if (n.classic)
    requireData(
      paletteNames.includes(n.classic.color) &&
        ["rect", "pill", "diamond"].includes(n.classic.shape) &&
        coord(n.classic.x) &&
        coord(n.classic.y),
    );
  if (n.origin) requireData(coord(n.origin.x) && coord(n.origin.y));
  if (n.classic) requireData(n.origin);
  for (let p of n.ports) {
    requireData(
      validId(p.id) &&
        types.includes(p.type) &&
        ["in", "out", "both"].includes(p.dir) &&
        typeof p.name === "string",
    );
    if (p.font) p.font = cleanFont(p.font);
  }
  if (n.inner) {
    requireData(
      coord(n.inner.x) &&
        coord(n.inner.y) &&
        Array.isArray(n.inner.nodes) &&
        Array.isArray(n.inner.edges),
    );
    validateFlow(n.inner, depth + 1);
    const ids = new Set(n.inner.nodes.flatMap((m) => m.ports.map((p) => p.id)));
    requireData(n.ports.every((p) => ids.has(p.id)));
  }
}
function validateFlow(flow, depth = 0) {
  const ids = new Set(),
    nodes = new Set(),
    edges = new Set();
  for (let n of flow.nodes) {
    validateCard(n, depth);
    requireData(!nodes.has(n.id));
    nodes.add(n.id);
    for (let p of n.ports) {
      requireData(!ids.has(p.id));
      ids.add(p.id);
    }
  }
  for (let e of flow.edges) {
    requireData(
      validId(e.id) &&
        !edges.has(e.id) &&
        ids.has(e.a) &&
        ids.has(e.b) &&
        ink(e.c) &&
        ["curve", "step", "straight"].includes(e.style) &&
        ["solid", "dash", "dots"].includes(e.dash) &&
        ["both", "none", "forward", "back"].includes(e.dir) &&
        typeof e.name === "string" &&
        typeof e.condition === "string" &&
        [1.5, 2.6, 4, 6].includes(Number(e.width)) &&
        ["string", "number"].includes(typeof e.width) &&
        Number.isFinite(Number(e.at)) &&
        Number(e.at) >= 0 &&
        Number(e.at) <= 100 &&
        Array.isArray(e.via) &&
        e.via.every((v) => coord(v.x) && coord(v.y)),
    );
    e.width = Number(e.width);
    e.at = Number(e.at);
    edges.add(e.id);
    if (e.font) e.font = cleanFont(e.font);
  }
}
function loadModel() {
  templates = JSON.parse(source.library || "[]");
  for (let t of templates) validateCard(t);
  const seen = new Set();
  let nodes = source.nodes.map((s) => {
    let card = s.module
      ? JSON.parse(s.module)
      : make(
          s.label,
          "Box",
          paletteNames.indexOf(s.color),
          [["輸入", "Any", false, true]],
          [["輸出", "Any"]],
        );
    card.id = s.id;
    card.name = s.label;
    card.font = s.font;
    // Classic duplicates may have copied the source port IDs.
    if (card.ports.some((p) => seen.has(p.id))) {
      card = cloneModule(card);
      card.id = s.id;
    }
    card.ports.forEach((p) => seen.add(p.id));
    card.classic = {
      color: s.color,
      shape: s.shape,
      width: s.width,
      height: s.height,
      x: s.x,
      y: s.y,
    };
    if (s.module) {
      card.x += (s.x - card.anchor.x) * 1.55;
      card.y += (s.y - card.anchor.y) * 1.65;
    } else {
      card.x = s.x * 1.55 - width(card) / 2;
      card.y = s.y * 1.65 - height(card) / 2;
    }
    card.origin = { x: card.x, y: card.y };
    return card;
  });
  const cards = new Map(nodes.map((n) => [n.id, n]));
  function endpoint(id, portId, right) {
    let n = cards.get(id),
      p = n.ports.find((p) => p.id === portId);
    if (p) return p.id;
    p = ports(n, right)[0];
    if (!p) {
      requireData(!n.inner);
      p = port(
        right ? "輸出" : "輸入",
        right ? "out" : "in",
        "Any",
        false,
        true,
      );
      n.ports.push(p);
    }
    p.multi = true;
    return p.id;
  }
  let edges = source.edges.map((s) => {
    let e = s.wire ? JSON.parse(s.wire) : edge("", "", cards.get(s.from).c);
    e.id = s.id;
    e.name = s.label;
    e.font = s.font;
    e.a = endpoint(s.from, e.a, true);
    e.b = endpoint(s.to, e.b, false);
    return e;
  });
  validateFlow({ nodes, edges });
  graph = { nodes, edges };
  sel = nodes.length ? [nodes[0].id] : [];
}
function toClassic() {
  validateFlow(graph);
  const nodes = graph.nodes.map((n) => {
    let { id, name, font, classic, origin, ...meta } = n;
    const x = classic
      ? classic.x + (n.x - origin.x) / 1.55
      : (n.x + width(n) / 2) / 1.55;
    const y = classic
      ? classic.y + (n.y - origin.y) / 1.65
      : (n.y + height(n) / 2) / 1.65;
    const color =
      classic?.color || paletteNames[colors.indexOf(n.c)] || "violet";
    const item = {
      id,
      label: name,
      x,
      y,
      color,
      shape: classic?.shape || "rect",
      module: JSON.stringify({ ...meta, anchor: { x, y } }),
    };
    if (font) item.font = font;
    if (classic?.width) item.width = classic.width;
    if (classic?.height) item.height = classic.height;
    requireData(item.module.length <= 524288);
    return item;
  });
  let edges = graph.edges.map(({ id, name, font, ...meta }) => {
    let item = {
      id,
      label: name,
      from: owner(meta.a).id,
      to: owner(meta.b).id,
      wire: JSON.stringify(meta),
    };
    if (font) item.font = font;
    requireData(item.wire.length <= 65536);
    return item;
  });
  const library = JSON.stringify(templates);
  requireData(library.length <= 1048576);
  return { ...source, nodes, edges, library };
}
