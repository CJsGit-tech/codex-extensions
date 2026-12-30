const $ = (s) => root.querySelector(s),
  all = (s) => [...root.querySelectorAll(s)],
  esc = (s) =>
    String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll('"', "&quot;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;"),
  uid = () => Math.random().toString(36).slice(2, 11),
  copy = structuredClone;
const desk = $("#desk"),
  world = $("#world"),
  side = $("#side"),
  wires = $("#wires"),
  popup = $("#popup"),
  modal = $("#modal"),
  narrow = () => innerWidth <= 800;
const icon = (k) =>
  Object.hasOwn(icons, k)
    ? '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' +
      icons[k] +
      "</svg>"
    : "";
const btn = (act, ic, label = "", cl = "", hint = label) =>
    '<button data-act="' +
    esc(act) +
    '" class="' +
    cl +
    (!label ? " ic" : "") +
    '" title="' +
    esc(hint) +
    '" aria-label="' +
    esc(hint) +
    '">' +
    icon(ic) +
    esc(label) +
    "</button>",
  ib = (a, i, h, c = "") => btn(a, i, "", c, h),
  flex = '<div class="grow"></div>',
  sep = '<i class="sep"></i>',
  row = (s) => '<div class="row">' + s + "</div>",
  sec = (s) => '<div class="section">' + s + "</div>",
  ttl = (s, x = "") => '<div class="title">' + s + flex + x + "</div>",
  small = (s) => '<div class="sub">' + s + "</div>",
  label = (s) => "<label>" + s + "</label>";
const colors = [
    "#7043df",
    "#3474dc",
    "#089780",
    "#dc7926",
    "#d34b68",
    "#64718b",
    "#242739",
  ],
  types = ["Text", "JSON", "Number", "Image", "File", "Boolean", "Any"],
  glyphs = [
    "Box",
    "Bot",
    "MessagesSquare",
    "Database",
    "Send",
    "Headset",
    "Zap",
    "GitBranch",
    "Merge",
    "Braces",
    "FileText",
    "Filter",
    "Layers",
  ];
const port = (
    name,
    dir,
    type = "Text",
    opt = false,
    multi = dir === "out",
  ) => ({ id: uid(), name, dir, type, opt, multi }),
  make = (name, ico, c, ins, outs, x = 0, y = 0) => ({
    id: uid(),
    name,
    ico,
    c: colors[c],
    x,
    y,
    ports: [
      ...ins.map((p) => port(p[0], "in", ...p.slice(1))),
      ...outs.map((p) => port(p[0], "out", ...p.slice(1))),
    ],
  });
const edge = (a, b, c = colors[0], name = "", opts = {}) => ({
  id: uid(),
  a,
  b,
  c,
  name,
  dir: "forward",
  style: "curve",
  dash: "solid",
  width: 2.6,
  at: 50,
  via: [],
  optional: false,
  condition: "",
  ...opts,
});
const catalog = [
  make("自訂模組", "Box", 0, [["輸入", "Any"]], [["輸出", "Any"]]),
  make("觸發事件", "Zap", 3, [], [["事件", "JSON"]]),
  make(
    "AI 助理",
    "Bot",
    0,
    [["提示詞"], ["背景資料", "Text", true]],
    [["回答"], ["錯誤"]],
  ),
  make(
    "條件分支",
    "GitBranch",
    3,
    [["資料", "Any"]],
    [
      ["符合", "Any"],
      ["不符合", "Any"],
    ],
  ),
  make(
    "合併資料",
    "Merge",
    1,
    [
      ["來源 A", "Any", false, true],
      ["來源 B", "Any"],
    ],
    [["合併結果", "Any"]],
  ),
  make("資料轉換", "Braces", 1, [["原始資料", "Any"]], [["轉換結果", "Any"]]),
  make("資料庫", "Database", 2, [["查詢"]], [["資料", "JSON"]]),
  make("傳送訊息", "Send", 1, [["內容"]], [["狀態", "Boolean"]]),
  make("人工處理", "Headset", 3, [["案件", "Any"]], [["處理結果"]]),
  make(
    "分接點",
    "Split",
    5,
    [["輸入", "Any"]],
    [
      ["分支 A", "Any"],
      ["分支 B", "Any"],
    ],
  ),
];
let graph,
  sel = [],
  eid = "",
  pid = "",
  tab = "io",
  visible = !narrow(),
  z = 1,
  tx = 0,
  ty = 0,
  drag = null,
  undo = [],
  redo = [],
  hand = false,
  space = false,
  timer,
  context = {},
  pending = null,
  templates = [],
  mode = "",
  focusPath = false;

const node = (id) => graph.nodes.find((n) => n.id === id),
  owner = (id) => graph.nodes.find((n) => n.ports.some((p) => p.id === id)),
  getp = (id) => owner(id)?.ports.find((p) => p.id === id),
  cur = () => node(sel[0]),
  ce = () => graph.edges.find((e) => e.id === eid),
  links = (id) => graph.edges.filter((e) => e.a === id || e.b === id),
  ports = (n, right) => n.ports.filter((p) => (p.dir === "out") === right),
  rows = (n) => Math.max(1, ports(n, true).length, ports(n, false).length);
const width = (n) => n.w ?? 232,
  minH = (n) =>
    70 +
    n.ports.reduce(
      (h, p) => Math.max(h, Math.ceil(1.3 * fontSize(p.font?.size, 13)) + 18),
      36,
    ) *
      rows(n),
  height = (n) => Math.max(minH(n), n.h ?? 70 + 44 * rows(n)),
  pitch = (n) => (height(n) - 70) / rows(n);
const fontFamilies = {
  sans: '-apple-system,BlinkMacSystemFont,"PingFang TC","Microsoft JhengHei",sans-serif',
  serif: 'Georgia,"Songti TC","PMingLiU",serif',
  mono: 'Menlo,Consolas,"Noto Sans Mono CJK TC",monospace',
  rounded:
    'ui-rounded,"Hiragino Maru Gothic ProN","Arial Rounded MT Bold",sans-serif',
  kai: 'BiauKai,"Kaiti TC",DFKai-SB,KaiTi,cursive',
};
const familyNames = {
  sans: "黑體",
  serif: "明體",
  mono: "等寬",
  rounded: "圓體",
  kai: "楷體",
};
const weightNames = {
  400: "標準",
  500: "中等",
  600: "半粗",
  700: "粗體",
  800: "特粗",
};
const fontSize = (size, fallback) =>
  Number.isFinite(size)
    ? Math.min(32, Math.max(10, Math.round(size)))
    : fallback;
function cleanFont(f = {}, size = 16, weight = 700, color = "#252639") {
  return {
    family: Object.hasOwn(fontFamilies, f?.family) ? f.family : "sans",
    size: fontSize(f?.size, size),
    weight: Object.hasOwn(weightNames, f?.weight) ? Number(f.weight) : weight,
    color:
      typeof f?.color === "string" && /^#[0-9a-f]{6}$/i.test(f.color)
        ? f.color
        : color,
    italic: f?.italic === true,
  };
}
function typeCSS(font) {
  if (!font) return "";
  const f = cleanFont(font);
  return (
    "font-family:" +
    fontFamilies[f.family] +
    ";font-size:" +
    f.size +
    "px;font-weight:" +
    f.weight +
    ";font-style:" +
    (f.italic ? "italic" : "normal") +
    ";color:" +
    f.color +
    ";line-height:1.3;"
  );
}
function currentFont(o) {
  return o === ce()
    ? cleanFont(o.font, 12, 500, o.c)
    : o === getp(pid)
      ? cleanFont(o.font, 13, 500)
      : cleanFont(o.font);
}
function typography(o, title) {
  const f = currentFont(o);
  const options = (key, values) =>
    '<select data-font="' +
    key +
    '">' +
    Object.entries(values)
      .map(
        ([v, s]) =>
          '<option value="' +
          v +
          '" ' +
          (String(f[key]) === v ? "selected" : "") +
          ">" +
          s +
          "</option>",
      )
      .join("") +
    "</select>";
  return sec(
    ttl(title, btn("fontReset", "RotateCcw", "重設字型", "tiny accent")) +
      '<div class="typeGrid"><label>字型' +
      options("family", familyNames) +
      "</label>" +
      '<label>字級 (px)<input data-font="size" type="number" min="10" max="32" step="1" value="' +
      f.size +
      '"></label>' +
      "<label>字重" +
      options("weight", weightNames) +
      "</label>" +
      '<div class="typeExtras"><label>字色<input type="color" data-font="color" value="' +
      esc(f.color) +
      '"></label>' +
      '<label>斜體<input type="checkbox" data-font="italic" ' +
      (f.italic ? "checked" : "") +
      "></label></div></div>",
  );
}
function grips(n) {
  if (sel.length !== 1 || sel[0] !== n.id || hand) return "";
  return ["n", "s", "e", "w", "nw", "ne", "sw", "se"]
    .map(
      (dir) =>
        '<div class="grip ' +
        dir +
        '" data-resize="' +
        dir +
        '" title="拖曳調整大小"></div>',
    )
    .join("");
}
function dimensions(n) {
  return sec(
    ttl(
      "模組大小 <small>px</small>",
      btn("natural", "RotateCcw", "預設大小", "tiny accent"),
    ) +
      row(
        '<label class="grow">寬度<input type="number" min="184" max="2400" data-key="w" value="' +
          width(n) +
          '"></label><label class="grow">高度<input type="number" min="' +
          minH(n) +
          '" max="' +
          Math.max(2400, minH(n)) +
          '" data-key="h" value="' +
          height(n) +
          '"></label>',
      ) +
      small("也可以拖曳模組的邊框或四角。"),
  );
}
function pt(id) {
  const n = owner(id),
    r = getp(id).dir === "out";
  return {
    x: n.x + (r ? width(n) : 0),
    y: n.y + 62 + pitch(n) * (0.5 + ports(n, r).findIndex((p) => p.id === id)),
    side: r ? "r" : "l",
  };
}
function at(ev) {
  const r = desk.getBoundingClientRect();
  return {
    x: (ev.clientX - r.left - tx) / z,
    y: (ev.clientY - r.top - ty) / z,
  };
}
function tip(s) {
  $("#tip").innerHTML = icon("Cable") + s;
}
function toast(msg) {
  $("#notice").textContent = msg;
  clearTimeout(timer);
  timer = setTimeout(() => ($("#notice").textContent = ""), 2750);
}
function save() {
  undo.push(copy(graph));
  if (undo.length > 80) undo.shift();
  redo = [];
}
function clean() {
  sel = sel.filter(node);
  if (!ce()) eid = "";
  if (!getp(pid)) pid = "";
  focusPath = false;
}
function pick(id = "", e = "", p = "") {
  let was = side.clientWidth;
  sel = id ? [id] : [];
  eid = e;
  pid = p;
  tab = "io";
  visible = !!(id || e);
  focusPath = false;
  mode = "";
  render();
  if (!was && side.clientWidth && !narrow()) fit();
}
function historyMove(a, b) {
  if (!a.length) return;
  b.push(graph);
  graph = a.pop();
  clean();
  render();
}
function transform() {
  world.style.transform =
    "translate(" + tx + "px," + ty + "px) scale(" + z + ")";
  desk.style.backgroundPosition = tx + "px " + ty + "px";
  desk.style.backgroundSize = 20 * z + "px " + 20 * z + "px";
  $("#percent").textContent = Math.round(z * 100) + "%";
}
function fit() {
  let ns = graph.nodes;
  if (!ns.length) return;
  let x = Math.min(...ns.map((n) => n.x)),
    y = Math.min(...ns.map((n) => n.y)),
    w = Math.max(...ns.map((n) => n.x + width(n))) - x,
    h = Math.max(...ns.map((n) => n.y + height(n))) - y;
  z = Math.max(
    0.18,
    Math.min(1.22, (desk.clientWidth - 86) / w, (desk.clientHeight - 155) / h),
  );
  tx = (desk.clientWidth - w * z) / 2 - x * z;
  ty = (desk.clientHeight - h * z) / 2 - y * z;
  transform();
}
function scale(k, x = desk.clientWidth / 2, y = desk.clientHeight / 2) {
  let nz = Math.max(0.18, Math.min(2.5, z * k));
  tx = x - ((x - tx) * nz) / z;
  ty = y - ((y - ty) * nz) / z;
  z = nz;
  transform();
}
function reveal(n) {
  let x = n.x * z + tx,
    y = n.y * z + ty;
  tx += Math.max(30 - x, Math.min(0, desk.clientWidth - 30 - x - width(n) * z));
  ty += Math.max(
    72 - y,
    Math.min(0, desk.clientHeight - 75 - y - height(n) * z),
  );
  transform();
}
function header() {
  $("#head").innerHTML =
    ib("exit", "X", "離開模組編輯器") +
    '<b class="doc cut">' +
    esc(source.title) +
    "</b>" +
    flex +
    ib("undo", "Undo2", "復原 ⌘Z") +
    ib("redo", "Redo2", "重做 ⇧⌘Z") +
    ib("help", "CircleHelp", "操作說明", "extra") +
    ib("download", "Download", "匯出模組 PNG") +
    btn("library", "Plus", narrow() ? "模組" : "新增模組", "border") +
    btn("apply", "Check", "套用", "primary", "套用並儲存至流程圖");
  syncHistory();
  $("#tools").innerHTML =
    ib("cursor", "MousePointer2", "選取", hand ? "" : "on") +
    ib("hand", "Hand", "平移", hand ? "on" : "") +
    sep +
    ib("minus", "Minus", "縮小") +
    '<span id="percent"></span>' +
    ib("plus", "Plus", "放大") +
    ib("fit", "Maximize2", "顯示全圖") +
    sep +
    ib("overview", "Layers", "流程概覽");
  tip(
    hand
      ? "拖曳畫布平移 · V 切回選取"
      : eid
        ? "拖曳方形端點改接 · 雙擊線段加轉折點"
        : sel.length > 1
          ? "已選取 " + sel.length + " 個模組 · 可一起移動或封裝"
          : "從圓點拖出連線，放到空白處可新增模組",
  );
  transform();
}
function portHtml(p, n, right) {
  if (!p) return "<div></div>";
  let re = ce() && [ce().a, ce().b].includes(p.id);
  return (
    '<div class="port ' +
    (right ? "right" : "") +
    '" data-pname="' +
    p.id +
    '"><div class="cut" title="' +
    esc(p.name) +
    '" style="' +
    esc(typeCSS(p.font)) +
    '">' +
    (p.dir === "both" ? "↔ " : "") +
    esc(p.name) +
    "</div><small>" +
    p.type +
    '</small><div class="dot ' +
    (p.opt ? "optional " : "") +
    (re ? "rewire" : "") +
    '" data-port="' +
    p.id +
    '" title="' +
    esc(
      n.name +
        " · " +
        p.name +
        " (" +
        p.type +
        ") " +
        (p.opt ? "選填 " : "") +
        (re ? "拖曳改接" : "拖曳連線"),
    ) +
    '"></div></div>'
  );
}
function drawNodes() {
  $("#nodes").innerHTML = graph.nodes
    .map((n) => {
      let l = ports(n, false),
        r = ports(n, true);
      return (
        '<div class="node ' +
        (sel.includes(n.id) ? "active" : "") +
        '" data-id="' +
        n.id +
        '" style="left:' +
        n.x +
        "px;top:" +
        n.y +
        "px;width:" +
        width(n) +
        "px;--pitch:" +
        pitch(n) +
        "px;--c:" +
        n.c +
        ";height:" +
        height(n) +
        'px"><div class="nh"><span class="avatar">' +
        icon(n.ico) +
        '</span><strong class="grow cut" style="' +
        esc(typeCSS(n.font)) +
        '" title="' +
        esc(n.name) +
        ' · 雙擊改名">' +
        esc(n.name) +
        "</strong>" +
        ib("menu:" + n.id, "Ellipsis", "模組操作", "soft") +
        "</div>" +
        Array.from(
          { length: Math.max(1, l.length, r.length) },
          (_, i) =>
            '<div class="pr">' +
            portHtml(l[i], n, false) +
            portHtml(r[i], n, true) +
            "</div>",
        ).join("") +
        grips(n) +
        "</div>"
      );
    })
    .join("");
}
function drawEdges() {
  const boxes = graph.nodes.map((n) => ({
    x: n.x,
    y: n.y,
    w: width(n),
    h: height(n),
  }));
  let defs = "",
    html = "",
    labels = "";
  for (let e of graph.edges) {
    let a = pt(e.a),
      b = pt(e.b),
      d = route(a, b, boxes, e.style, e.via),
      c = e.c,
      id = "m" + e.id,
      mark = "url(#" + id + ")",
      dash = e.dash === "dots" ? "1 7" : e.dash === "dash" ? "7 6" : "none";
    defs +=
      '<marker id="' +
      id +
      '" viewBox="0 0 10 10" markerWidth="10" markerHeight="10" refX="22" refY="5" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0 0L10 5L0 10L2 5Z" fill="' +
      c +
      '"/></marker>';
    html +=
      '<g data-e="' +
      e.id +
      '"><path class="hit" d="' +
      d +
      '"/><path class="wire" d="' +
      d +
      '" stroke="' +
      (eid === e.id ? "#ddd2ff" : "#f8f9fd") +
      '" stroke-width="' +
      (+e.width + 6) +
      '"/><path class="wire line" d="' +
      d +
      '" stroke="' +
      c +
      '" stroke-width="' +
      e.width +
      '" stroke-linecap="round" stroke-dasharray="' +
      dash +
      '" marker-start="' +
      (["both", "back"].includes(e.dir) ? mark : "none") +
      '" marker-end="' +
      (["both", "forward"].includes(e.dir) ? mark : "none") +
      '"/></g>';
  }
  wires.innerHTML = "<defs>" + defs + "</defs>" + html;
  for (let e of graph.edges) {
    let path = $('[data-e="' + e.id + '"] .line'),
      length = path.getTotalLength(),
      m = path.getPointAtLength((length * e.at) / 100),
      caption = [e.name, e.condition, e.optional ? "選填" : ""]
        .filter((v, i, l) => v && l.indexOf(v) === i)
        .join(" · ");
    // Reserve the marker and the drag handle at each end of short wires.
    const nearEnd =
      caption &&
      (length * Math.min(e.at, 100 - e.at)) / 100 <
        Math.min(105, (caption.length * (e.font?.size ?? 12)) / 2 + 11) + 28;
    if (nearEnd) {
      const before = path.getPointAtLength(
        Math.max(0, (length * e.at) / 100 - 3),
      );
      if (Math.abs(m.y - before.y) < Math.abs(m.x - before.x))
        m.y -= 17 + (e.font?.size ?? 12) * 0.65;
      else
        m.x += Math.min(114, (caption.length * (e.font?.size ?? 12)) / 2 + 20);
    }
    if (caption)
      labels +=
        '<button class="edgeLabel" data-e="' +
        e.id +
        '" style="left:' +
        m.x +
        "px;top:" +
        m.y +
        "px;--c:" +
        e.c +
        ";" +
        esc(typeCSS(e.font)) +
        '" title="' +
        esc(caption) +
        '">' +
        esc(caption) +
        "</button>";
    if (eid === e.id) {
      let h = path.getPointAtLength(
        length * (caption ? (e.at > 50 ? 0.25 : 0.75) : 0.5),
      );
      labels +=
        '<button class="way add accent" data-act="insert" title="插入模組" style="left:' +
        h.x +
        "px;top:" +
        (h.y + (nearEnd ? 28 : -28)) +
        'px">' +
        icon("Plus") +
        "</button>";
      e.via.forEach(
        (v, i) =>
          (labels +=
            '<div class="way" data-way="' +
            i +
            '" title="拖曳轉折點，雙擊移除" style="left:' +
            v.x +
            "px;top:" +
            v.y +
            'px"></div>'),
      );
    }
  }
  $("#labels").innerHTML = labels;
}
function draw() {
  drawNodes();
  drawEdges();
  if (focusPath && cur()) trace(cur().id);
}
function trace(id) {
  let set = new Set([id]);
  for (let rev of [false, true]) {
    let q = [id],
      seen = new Set(q);
    while (q.length) {
      let i = q.pop();
      for (let e of graph.edges) {
        let a = owner(e.a).id,
          b = owner(e.b).id;
        if ((e.dir === "back") !== rev) [a, b] = [b, a];
        if (["both", "none"].includes(e.dir) && b === i) [a, b] = [b, a];
        if (i === a && !seen.has(b)) {
          q.push(b);
          seen.add(b);
          set.add(b);
        }
      }
    }
  }
  all(".node").forEach((el) =>
    el.classList.toggle("dim", !set.has(el.dataset.id)),
  );
  all("[data-e]").forEach((el) => {
    let e = graph.edges.find((t) => t.id === el.dataset.e);
    el.classList.toggle(
      "dim",
      !set.has(owner(e.a).id) || !set.has(owner(e.b).id),
    );
  });
}
function render() {
  cleanSelection();
  header();
  draw();
  panel();
  transform();
}
function cleanSelection() {
  sel = sel.filter(node);
  if (!ce()) eid = "";
  if (!getp(pid)) pid = "";
}

function input(k, v) {
  return '<input data-key="' + k + '" value="' + esc(v) + '" maxlength="60">';
}
function select(k, v, opts) {
  return (
    '<select data-key="' +
    k +
    '">' +
    Object.entries(opts)
      .map(
        ([key, s]) =>
          '<option value="' +
          key +
          '" ' +
          (key == v ? "selected" : "") +
          ">" +
          esc(s) +
          "</option>",
      )
      .join("") +
    "</select>"
  );
}
const check = (k, v, s) =>
    '<label class="row"><input type="checkbox" data-key="' +
    k +
    '" ' +
    (v ? "checked" : "") +
    ">" +
    s +
    "</label>",
  seg = (v, opts) =>
    '<div class="seg">' +
    Object.entries(opts)
      .map(([k, s]) => btn(k, "", s, k === v ? "on" : ""))
      .join("") +
    "</div>",
  swatch = (c) =>
    '<div class="swatches">' +
    colors
      .map(
        (v, i) =>
          '<button data-act="color:' +
          i +
          '" title="' +
          v +
          '" style="--c:' +
          v +
          '" class="' +
          (c === v ? "on" : "") +
          '"></button>',
      )
      .join("") +
    "</div>",
  closeBtn = ib("close", "X", "關閉面板", "soft");
function portRow(p, n) {
  return (
    '<div class="item" data-act="port:' +
    p.id +
    '" style="--c:' +
    n.c +
    '"><span class="mini ' +
    (p.opt ? "open" : "") +
    '"></span><span class="grow cut">' +
    (p.dir === "both" ? "↔ " : "") +
    esc(p.name) +
    "</span>" +
    (p.opt ? "<small>選填</small>" : "") +
    "<small>" +
    p.type +
    "</small>" +
    icon("ChevronRight") +
    "</div>"
  );
}
function panel() {
  let n = cur(),
    e = ce(),
    p = getp(pid),
    html = "",
    old = side.dataset.path,
    path = [sel.join(), eid, pid, tab, mode].join("|"),
    scroll = side.scrollTop;
  if (!visible) {
    side.innerHTML = "";
    return;
  }
  if (mode === "overview" || (!n && !e)) {
    html =
      sec(
        ttl("流程概覽", closeBtn) +
          small(
            graph.nodes.length + " 個模組 · " + graph.edges.length + " 條連線",
          ),
      ) +
      sec(
        graph.nodes
          .map(
            (n) =>
              '<button class="lib" data-act="go:' +
              n.id +
              '">' +
              avatar(n) +
              '<span class="grow cut">' +
              esc(n.name) +
              "</span>" +
              icon("ChevronRight") +
              "</button>",
          )
          .join("") + btn("all", "BoxSelect", "全選模組", "wide border"),
      ) +
      sec(
        small("按住 Shift 點選多個模組，即可封裝成子流程。") +
          btn("help", "CircleHelp", "操作說明", "wide border"),
      );
  } else if (e) {
    let end = (id) => esc(owner(id).name + " · " + getp(id).name);
    html =
      sec(
        ttl("連線設定", closeBtn) +
          small(
            end(e.a) +
              " " +
              { forward: "→", both: "↔", back: "←", none: "—" }[e.dir] +
              " " +
              end(e.b),
          ) +
          seg("direction:" + e.dir, {
            "direction:forward": "→ 單向",
            "direction:both": "↔ 雙向",
            "direction:back": "← 反向",
            "direction:none": "無向",
          }) +
          check("optional", e.optional, "選填連線") +
          label("條件") +
          input("condition", e.condition) +
          label("線上文字") +
          input("name", e.name) +
          label("文字位置") +
          '<input type="range" min="12" max="88" data-key="at" value="' +
          e.at +
          '">',
      ) +
      typography(e, "連線文字") +
      sec(
        ttl("線條樣式") +
          seg("style:" + e.style, {
            "style:curve": "曲線",
            "style:step": "直角",
            "style:straight": "直線",
          }) +
          swatch(e.c) +
          row(
            select("dash", e.dash, {
              solid: "實線",
              dash: "虛線",
              dots: "點線",
            }) +
              select("width", e.width, {
                1.5: "細線",
                2.6: "標準",
                4: "粗線",
                6: "特粗",
              }),
          ) +
          small("選填連線預設用虛線。雙擊線段可加轉折點。") +
          row(
            btn("via", "Route", "加轉折點", "border grow") +
              btn("clearvia", "", "自動走線", "border grow"),
          ),
      ) +
      sec(
        row(
          btn("insert", "Plus", "插入模組", "border grow") +
            btn("split", "Split", "分接", "border grow"),
        ) + btn("delete", "Unplug", "斷開連線", "danger wide"),
      );
  } else if (sel.length > 1) {
    html =
      sec(
        ttl("已選 " + sel.length + " 個模組", closeBtn) +
          small(sel.map((id) => esc(node(id).name)).join("、")) +
          btn("group", "Group", "封裝成模組", "primary"),
      ) + sec(btn("delete", "Trash2", "刪除選取項目", "danger wide"));
  } else if (p) {
    const group = ports(n, p.dir === "out");
    html =
      sec(
        ttl("編輯接點", closeBtn) +
          btn("back", "CornerDownRight", "返回 " + n.name, "accent tiny") +
          label("接點名稱") +
          input("name", p.name) +
          label("方向") +
          select("dir", p.dir, {
            in: "輸入 Input",
            out: "輸出 Output",
            both: "雙向 I/O",
          }) +
          label("資料型別") +
          select("type", p.type, Object.fromEntries(types.map((t) => [t, t]))) +
          check("opt", p.opt, "選填接點") +
          check("multi", p.multi, "允許多條連線") +
          row(
            btn("up", "ArrowUp", "上移", "border grow") +
              btn("down", "ArrowDown", "下移", "border grow"),
          ),
      ) +
      typography(p, "接點文字") +
      sec(
        ttl("已連接 · " + links(pid).length) +
          links(pid)
            .map((l) => {
              let other = l.a === pid ? l.b : l.a;
              return btn(
                "edge:" + l.id,
                "Cable",
                owner(other).name + " · " + getp(other).name,
                "wide",
              );
            })
            .join("") +
          btn("deletePort", "Trash2", "移除接點", "danger wide"),
      ) +
      sec(btn("back", "Check", "完成", "primary"));
  } else {
    html = sec(
      ttl("模組設定", ib("duplicate", "Copy", "複製模組") + closeBtn) +
        '<div class="row" style="margin:14px 0 18px">' +
        avatar(n) +
        input("name", n.name) +
        "</div>" +
        seg(tab, { io: "接點 I/O", look: "外觀", more: "進階" }),
    );
    if (tab === "io") {
      for (let right of [false, true])
        html += sec(
          ttl(
            right ? "輸出 <small>Output</small>" : "輸入 <small>Input</small>",
            n.inner
              ? ""
              : btn(right ? "out" : "in", "Plus", "新增", "tiny accent"),
          ) +
            ports(n, right)
              .map((q) => portRow(q, n))
              .join("") +
            (!ports(n, right).length ? small("尚無接點") : ""),
        );
      html += sec(
        row(
          '<span class="mini" style="--c:var(--p)"></span><small>必填</small>　<span class="mini open" style="--c:var(--p)"></span><small>選填</small>',
        ) +
          "<br>" +
          btn(
            "trace",
            "Route",
            focusPath ? "取消追蹤" : "追蹤上下游",
            "wide border " + (focusPath ? "on" : ""),
          ) +
          (n.inner
            ? btn("expand", "Ungroup", "展開子流程", "wide accent")
            : "") +
          small("點選接點名稱可編輯型別、方向與連線數量。"),
      );
    } else if (tab === "look")
      html +=
        dimensions(n) +
        typography(n, "模組標題") +
        sec(
          ttl("主題色") +
            swatch(n.c) +
            ttl("模組圖示") +
            '<div class="row" style="flex-wrap:wrap">' +
            glyphs
              .map((k) => ib("glyph:" + k, k, k, n.ico === k ? "on" : "border"))
              .join("") +
            "</div>",
        );
    else html += sec(actions(n));
  }
  side.innerHTML = html;
  side.dataset.path = path;
  side.scrollTop = old === path ? scroll : 0;
}
function actions(n) {
  return (
    (n.inner ? btn("expand", "Ungroup", "展開子流程") : "") +
    btn("duplicate", "Copy", "複製模組") +
    btn("template", "BookMarked", "存為範本") +
    btn("replace", "Replace", "替換模組") +
    btn("heal", "Cable", "刪除並接回前後") +
    btn("delete", "Trash2", "刪除模組", "danger")
  );
}
function avatar(n) {
  return (
    '<span class="avatar" style="--c:' + n.c + '">' + icon(n.ico) + "</span>"
  );
}
function pop(html, x, y) {
  popup.innerHTML = html;
  popup.hidden = false;
  popup.scrollTop = 0;
  popup.style.left =
    Math.max(6, Math.min(innerWidth - popup.offsetWidth - 10, x)) + "px";
  popup.style.top =
    Math.max(6, Math.min(innerHeight - popup.offsetHeight - 10, y)) + "px";
}
function hide() {
  popup.hidden = true;
  pending = null;
}
function ask(title, body, ok, fn) {
  modal.innerHTML =
    ttl("<h3>" + title + "</h3>", ib("cancel", "X", "關閉")) +
    "<p>" +
    body +
    "</p>" +
    row(flex + btn("cancel", "", "取消") + btn("confirm", "", ok, "primary"));
  modal.showModal();
  modal.querySelector("[data-act=confirm]").onclick = () => {
    modal.close();
    fn();
  };
}
function library(kind = "new", xy, client) {
  let list = [...templates, ...catalog],
    title = {
      new: "新增模組",
      replace: "替換模組",
      insert: "插入模組",
      attach: "連接新模組",
    }[kind];
  pop(
    ttl(title, ib("dismiss", "X", "關閉")) +
      list
        .map(
          (n, i) =>
            '<div class="row"><button class="lib grow" data-act="make:' +
            i +
            '">' +
            avatar(n) +
            '<span class="grow"><b>' +
            esc(n.name) +
            "</b><small>" +
            (i < templates.length ? "我的範本 · " : "") +
            ports(n, false).length +
            " 輸入 · " +
            ports(n, true).length +
            " 輸出</small></span>" +
            icon("Plus") +
            "</button>" +
            (i < templates.length
              ? ib("forget:" + i, "Trash2", "移除範本")
              : "") +
            "</div>",
        )
        .join(""),
    client?.x ?? innerWidth - 295,
    client?.y ?? 56,
  );
  context = { kind, xy, source: pending, list, edge: ce(), old: cur() };
  if (kind === "attach" || kind === "insert")
    list.forEach((n, i) => {
      let ok = (r, p) => ports(n, r).some((q) => compatible(q, p));
      let valid =
        kind === "attach"
          ? ok(getp(pending).dir === "in", getp(pending))
          : ok(false, getp(ce().a)) && ok(true, getp(ce().b));
      if (!valid) {
        let b = popup.querySelector('[data-act="make:' + i + '"]');
        b.disabled = true;
        b.title = "沒有相容的接點";
        b.querySelector("small").textContent = "接點不相容";
      }
    });
}
function cloneModule(source) {
  let n = copy(source),
    ids = new Map();
  function map(id) {
    if (!ids.has(id)) ids.set(id, uid());
    return ids.get(id);
  }
  function walk(m) {
    m.id = uid();
    m.ports.forEach((p) => (p.id = map(p.id)));
    if (m.inner) {
      m.inner.nodes.forEach(walk);
      m.inner.edges.forEach((e) => {
        e.id = uid();
        e.a = map(e.a);
        e.b = map(e.b);
      });
    }
  }
  walk(n);
  return n;
}
const compatible = (p, q) =>
  p.type === "Any" || q.type === "Any" || p.type === q.type;
function reason(a, b, ignore = "") {
  let p = getp(a),
    q = getp(b);
  if (!p || !q || owner(a) === owner(b)) return "請連到另一個模組";
  if (p.dir === q.dir && p.dir !== "both") return "請連接輸入與輸出";
  if (!compatible(p, q)) return "型別不符 · " + p.type + " 與 " + q.type;
  if (links(a).some((e) => e.id !== ignore && [e.a, e.b].includes(b)))
    return "這兩個接點已相連";
  if ([p, q].some((r) => !r.multi && links(r.id).some((e) => e.id !== ignore)))
    return "接點已占用，可開啟「允許多條連線」";
  return "";
}
function order(a, b) {
  return getp(a).dir === "in" || getp(b).dir === "out" ? [b, a] : [a, b];
}
function place(n, skip = "") {
  let x = n.x,
    y = n.y;
  for (let i = 0; i < 100; i++) {
    if (
      !graph.nodes.some(
        (m) =>
          m.id !== skip &&
          n.x < m.x + width(m) + 30 &&
          m.x < n.x + width(n) + 30 &&
          n.y < m.y + height(m) + 32 &&
          n.y + height(n) + 32 > m.y,
      )
    )
      return;
    n.y = y + Math.ceil((i + 1) / 2) * (height(n) + 40) * (i % 2 ? -1 : 1);
  }
}
function create(i) {
  let { kind, xy, source, list, edge: l, old } = context,
    n = cloneModule(list[i]);
  hide();
  let insert = [],
    cut = [],
    replace = false;
  n.x = xy?.x ?? (desk.clientWidth / 2 - tx) / z - width(n) / 2;
  n.y = xy?.y ?? (desk.clientHeight / 2 - ty) / z - height(n) / 2;
  function find(r, p) {
    return ports(n, r).find((q) => compatible(q, p));
  }
  if (kind === "attach") {
    let p = getp(source),
      q = find(p.dir === "in", p);
    if (!q) return toast("找不到相容接點，請選其他模組");
    insert.push(edge(...(p.dir === "in" ? [q.id, p.id] : [p.id, q.id]), n.c));
    if (p.dir === "in") n.x -= width(n);
    n.y -= 62 + pitch(n) / 2;
  }
  if (kind === "insert") {
    let a = find(false, getp(l.a)),
      b = find(true, getp(l.b));
    if (!a || !b) return toast("插入的模組需要相容的輸入和輸出");
    cut = [l];
    insert = [
      { ...l, b: a.id, via: [] },
      edge(b.id, l.b, l.c, "", { dir: l.dir }),
    ];
    let m = pt(l.a),
      t = pt(l.b);
    n.x = (m.x + t.x) / 2 - width(n) / 2;
    n.y = (m.y + t.y) / 2 - 62 - pitch(n) / 2;
  }
  if (kind === "replace") {
    n.x = old.x;
    n.y = old.y;
    n.id = old.id;
    n.classic = old.classic;
    n.origin = old.origin;
    replace = true;
    let used = new Set(),
      remap = {};
    for (let p of old.ports.filter((p) => links(p.id).length)) {
      let q = n.ports
        .filter(
          (q) =>
            q.dir === p.dir &&
            !used.has(q.id) &&
            (q.multi || links(p.id).length === 1) &&
            links(p.id).every((e) =>
              compatible(q, getp(e.a === p.id ? e.b : e.a)),
            ),
        )
        .sort(
          (a, b) => Number(b.name === p.name) - Number(a.name === p.name),
        )[0];
      if (!q) return toast("無法保留所有連線，請先調整接點");
      used.add(q.id);
      remap[p.id] = q.id;
    }
    save();
    graph.edges.forEach((e) => {
      e.a = remap[e.a] || e.a;
      e.b = remap[e.b] || e.b;
    });
    graph.nodes = graph.nodes.filter((m) => m !== old);
  }
  if (!replace) {
    save();
    if (kind === "insert") {
      let left = owner(l.a),
        right = owner(l.b);
      if (right.x > left.x) {
        let gap = right.x - left.x,
          dx = Math.max(0, width(left) + width(n) + 214 - gap);
        graph.nodes.filter((m) => m.x >= right.x).forEach((m) => (m.x += dx));
        n.x = left.x + width(left) + 107;
      }
    }
    place(n);
  }
  graph.nodes.push(n);
  graph.edges = graph.edges.filter((e) => !cut.includes(e)).concat(insert);
  pick(n.id);
  if (kind === "insert") fit();
  else reveal(n);
  if (kind === "new" && !n.inner && !narrow()) rename(n);
}
function remove(heal = false) {
  if (ce()) {
    save();
    graph.edges = graph.edges.filter((e) => e.id !== eid);
    pick();
    return;
  }
  if (!sel.length) return;
  let es = graph.edges.filter(
      (e) => sel.includes(owner(e.a).id) || sel.includes(owner(e.b).id),
    ),
    add = [];
  if (heal) {
    let a = es.filter((e) => owner(e.b) === cur()),
      b = es.filter((e) => owner(e.a) === cur());
    if (
      a.length !== 1 ||
      !b.length ||
      b.some(
        (e) =>
          !compatible(getp(a[0].a), getp(e.b)) || owner(a[0].a) === owner(e.b),
      ) ||
      (!getp(a[0].a).multi && b.length > 1)
    )
      return toast("需要單一上游與相容的下游接點");
    add = b.map((e) => ({ ...e, a: a[0].a, via: [] }));
  }
  save();
  graph.nodes = graph.nodes.filter((n) => !sel.includes(n.id));
  graph.edges = graph.edges.filter((e) => !es.includes(e)).concat(add);
  pick();
  toast("已移除，可按 ⌘Z 復原");
}
function group() {
  let ns = sel.map(node),
    has = (id) => ns.includes(owner(id)),
    es = graph.edges.filter((e) => has(e.a) && has(e.b)),
    n = make(
      "子流程",
      "Layers",
      0,
      [],
      [],
      Math.min(...ns.map((m) => m.x)),
      Math.min(...ns.map((m) => m.y)),
    );
  save();
  for (let m of ns)
    for (let p of m.ports)
      if (!links(p.id).length || links(p.id).some((e) => !es.includes(e)))
        n.ports.push({ ...p, name: m.name + " · " + p.name });
  graph.edges = graph.edges.filter((e) => !es.includes(e));
  graph.nodes = graph.nodes.filter((n) => !ns.includes(n));
  n.inner = { nodes: ns, edges: es, x: n.x, y: n.y };
  graph.nodes.push(n);
  pick(n.id);
  fit();
}
function expand() {
  let n = cur(),
    g = n.inner;
  save();
  graph.nodes = graph.nodes.filter((m) => m !== n);
  let dx = n.x - g.x,
    dy = n.y - g.y;
  g.nodes.forEach((m) => {
    m.x += dx;
    m.y += dy;
    graph.nodes.push(m);
  });
  g.edges.forEach((e) => {
    e.via.forEach((v) => {
      v.x += dx;
      v.y += dy;
    });
    graph.edges.push(e);
  });
  pick(g.nodes[0].id);
  fit();
}

function rename(n) {
  let el = $('[data-id="' + n.id + '"] strong');
  if (!el) return;
  let field = document.createElement("input");
  field.className = "inline grow";
  field.value = n.name;
  field.maxLength = 50;
  el.replaceWith(field);
  field.focus();
  field.select();
  field.onkeydown = (e) => {
    if (e.isComposing) return;
    if (e.key === "Escape") {
      e.stopPropagation();
      field.value = n.name;
      field.blur();
    } else if (e.key === "Enter") field.blur();
  };
  field.onblur = () => {
    if (field.value.trim() && field.value.trim() !== n.name) {
      save();
      n.name = field.value.trim();
    }
    render();
  };
}
function viaAt(e, point) {
  let path = $('g[data-e="' + e.id + '"] .line'),
    len = path.getTotalLength(),
    pos = (q) => {
      let best = Infinity,
        res = 0;
      for (let i = 0; i <= 150; i++) {
        let m = path.getPointAtLength((len * i) / 150),
          d = Math.hypot(m.x - q.x, m.y - q.y);
        if (d < best) {
          best = d;
          res = i;
        }
      }
      return res;
    },
    mid = point || path.getPointAtLength(len / 2),
    k = pos(mid),
    idx = e.via.filter((q) => pos(q) < k).length;
  save();
  e.via.splice(idx, 0, { x: mid.x, y: mid.y });
  render();
}
function act(action, ev) {
  if (drag) return;
  let [a, v] = action.split(":"),
    n = cur(),
    e = ce(),
    p = getp(pid);
  popup.hidden = true;
  switch (a) {
    case "confirm":
      return;
    case "cancel":
      modal.close();
      return;
    case "dismiss":
      hide();
      return;
    case "help":
      ask(
        "試試這幾個操作",
        "<b>接線</b>　從圓點拖向另一個亮起的接點。放到空白處可接新模組。也能先點起點，再點終點。<br><br><b>改線</b>　點線後拖曳方形端點。雙擊線段加轉折點，雙擊轉折點移除。拖動模組到線上可插入。<br><br><b>模組</b>　拖曳四角調整大小，雙擊標題改名，點接點文字編輯 I/O。按住 Shift 多選後可封裝。<br><br><b>畫布</b>　拖曳空白處平移，滾輪縮放。⌘ / Ctrl + Z 復原，Esc 取消。<br><br>按「套用」回到流程圖並儲存。群組與圖例保留在流程圖畫布。",
        "知道了",
        () => {},
      );
      return;
    case "download":
      return exportModules(source.title).catch(() => toast("PNG 匯出失敗"));
    case "exit":
      if (changed())
        ask(
          "捨棄未套用的修改？",
          "流程圖將保留進入模組編輯器前的內容。",
          "捨棄",
          () => finish(),
        );
      else finish();
      return;
    case "apply":
      try {
        finish(changed() ? toClassic() : null);
      } catch (err) {
        toast(err.message);
      }
      return;
    case "library":
      return library();
    case "replace":
      return library("replace");
    case "insert":
      return library("insert");
    case "split":
      context = { kind: "insert", list: catalog, edge: e };
      return create(9);
    case "make":
      return create(+v);
    case "forget":
      templates.splice(+v, 1);
      return library();
    case "menu":
      pick(v);
      pop(actions(node(v)), ev.clientX, ev.clientY);
      return;
    case "undo":
      return historyMove(undo, redo);
    case "redo":
      return historyMove(redo, undo);
    case "fit":
      return fit();
    case "minus":
      return scale(1 / 1.15);
    case "plus":
      return scale(1.15);
    case "cursor":
    case "hand":
      hand = a === "hand";
      desk.style.cursor = hand ? "grab" : "";
      break;
    case "close":
      visible = false;
      break;
    case "overview":
      visible = true;
      mode = "overview";
      break;
    case "go":
      pick(v);
      return reveal(cur());
    case "edge":
      return pick("", v);
    case "port":
      return pick(owner(v).id, "", v);
    case "back":
      return pick(n.id);
    case "io":
    case "more":
    case "look":
      tab = a;
      break;
    case "group":
      return group();
    case "expand":
      return expand();
    case "all":
      sel = graph.nodes.map((m) => m.id);
      mode = "";
      eid = pid = "";
      break;
    case "duplicate": {
      let m = cloneModule(n);
      save();
      m.name += " 副本";
      m.x += 36;
      m.y += height(n) + 38;
      place(m);
      graph.nodes.push(m);
      pick(m.id);
      reveal(m);
      return;
    }
    case "template":
      templates.unshift(copy(n));
      toast("已存入「新增模組」選單");
      return;
    case "heal":
      return remove(true);
    case "delete":
      return remove();
    case "trace":
      focusPath = !focusPath;
      break;
    case "in":
    case "out": {
      let q = port(a === "in" ? "新輸入" : "新輸出", a, "Any");
      save();
      n.ports.push(q);
      pick(n.id, "", q.id);
      let f = $("#side input");
      f.focus();
      f.select();
      return;
    }
    case "deletePort":
      if (n.inner) return toast("請展開子流程後修改");
      save();
      n.ports = n.ports.filter((q) => q !== p);
      graph.edges = graph.edges.filter((l) => ![l.a, l.b].includes(pid));
      pick(n.id);
      toast("已移除接點及連線，可復原");
      return;
    case "up":
    case "down": {
      let list = ports(n, p.dir === "out"),
        other = list[list.indexOf(p) + (a === "up" ? -1 : 1)];
      if (!other) return;
      save();
      let i = n.ports.indexOf(p),
        j = n.ports.indexOf(other);
      [n.ports[i], n.ports[j]] = [other, p];
      break;
    }
    case "direction":
      save();
      e.dir = v;
      break;
    case "style":
      save();
      e.style = v;
      break;
    case "fontReset": {
      const obj = p || e || n;
      if (!obj.font) return;
      save();
      delete obj.font;
      break;
    }
    case "natural":
      save();
      delete n.w;
      delete n.h;
      break;
    case "color":
      save();
      (e || n).c = colors[v];
      break;
    case "glyph":
      save();
      n.ico = v;
      break;
    case "via":
      return viaAt(e);
    case "clearvia":
      save();
      e.via = [];
      break;
    default:
      return;
  }
  render();
}
root.addEventListener("click", (ev) => {
  let b = ev.target.closest("[data-act]");
  if (b) act(b.dataset.act, ev);
});
side.addEventListener("change", (ev) => {
  let f = ev.target,
    k = f.dataset.key;
  if (f.dataset.font) {
    const obj = getp(pid) || ce() || cur(),
      font = currentFont(obj),
      key = f.dataset.font;
    let value = f.type === "checkbox" ? f.checked : f.value;
    if (key === "size") f.value = value = fontSize(f.valueAsNumber, font.size);
    if (key === "weight") value = Number(value);
    if (font[key] === value) return;
    save();
    obj.font = cleanFont({ ...font, [key]: value });
    syncHistory();
    draw();
    return;
  }
  if (!k) return;
  let p = getp(pid),
    o = p || ce() || cur(),
    v = f.type === "checkbox" ? f.checked : f.value.trim();
  if (k === "w" || k === "h") {
    let old = k === "w" ? width(o) : height(o);
    let value = v ? Math.min(+f.max, Math.max(+f.min, Math.round(+v))) : old;
    f.value = value;
    if (value !== old) {
      save();
      o[k] = value;
      syncHistory();
      draw();
    }
    return;
  }
  if (k === "name" && !v && !ce()) {
    f.value = o.name;
    return;
  }
  if (p) {
    let error = "";
    if (cur().inner && k !== "name") error = "請展開子流程後修改";
    if (k === "multi" && !v && links(pid).length > 1)
      error = "請先移除多餘連線";
    if (
      k === "type" &&
      links(pid).some(
        (e) => !compatible({ type: v }, getp(e.a === pid ? e.b : e.a)),
      )
    )
      error = "目前連線的資料型別不相容";
    if (
      k === "dir" &&
      v !== "both" &&
      links(pid).some((e) => (e.a === pid) !== (v === "out"))
    )
      error = "請先斷開方向衝突的連線";
    if (error) {
      toast(error);
      panel();
      return;
    }
  }
  if (v === o[k]) return;
  save();
  o[k] = v;
  if (k === "optional") o.dash = v ? "dash" : "solid";
  syncHistory();
  draw();
  if (k === "type" || k === "dir" || k === "dash" || k === "optional") panel();
});
function wireStart(id, ev) {
  let old = ce() && [ce().a, ce().b].includes(id) ? ce() : null,
    source = old ? (old.a === id ? old.b : old.a) : id;
  drag = {
    type: "wire",
    source,
    old,
    origin: id,
    x: ev.clientX,
    y: ev.clientY,
    pt: pt(source),
  };
  if (old) $('g[data-e="' + old.id + '"]').style.opacity = 0.18;
  all(".dot").forEach((el) => {
    if (el.dataset.port !== source)
      el.classList.add(
        reason(source, el.dataset.port, old?.id) ? "bad" : "good",
      );
  });
  tip(
    old
      ? "拖到相容接點改接 · Esc 取消"
      : "放到亮起的接點，或拖到空白處新增模組",
  );
}
function preview(d, q) {
  let a = d.pt,
    path = $("#draft");
  if (!path) {
    path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.id = "draft";
    path.setAttribute("stroke", colors[0]);
    path.setAttribute("stroke-width", 3);
    path.setAttribute("stroke-dasharray", "7 4");
    path.setAttribute("fill", "none");
    wires.append(path);
  }
  let h = (a.side === "l" ? -1 : 1) * Math.max(38, Math.abs(q.x - a.x) * 0.48);
  path.setAttribute(
    "d",
    "M" +
      a.x +
      " " +
      a.y +
      " C" +
      (a.x + h) +
      " " +
      a.y +
      " " +
      (q.x - h) +
      " " +
      q.y +
      " " +
      q.x +
      " " +
      q.y,
  );
}
function nearest(ev) {
  let b = at(ev),
    dist = 23 / z,
    id = "";
  for (let n of graph.nodes)
    for (let p of n.ports) {
      let q = pt(p.id),
        k = Math.hypot(q.x - b.x, q.y - b.y);
      if (k < dist) {
        dist = k;
        id = p.id;
      }
    }
  return id;
}
function finishWire(d, target, ev) {
  pending = null;
  let msg = reason(d.source, target, d.old?.id);
  if (msg) {
    render();
    toast(msg);
    return;
  }
  let [a, b] = order(d.source, target);
  save();
  let e = d.old || edge(a, b, owner(a).c);
  if (d.old) {
    if (getp(a).dir === "both" && getp(b).dir === "both" && d.old.b === a)
      [a, b] = [b, a];
    e.a = a;
    e.b = b;
    e.via = [];
  } else graph.edges.push(e);
  pick("", e.id);
  toast(d.old ? "已改接" : "已連線");
}
function cancelDrag() {
  if (drag?.type === "size") desk.style.cursor = "";
  if (drag?.snapshot) graph = drag.snapshot;
  if (drag?.type === "pan") {
    tx = drag.tx;
    ty = drag.ty;
  }
  drag = null;
  pending = null;
  hide();
  render();
}
root.addEventListener(
  "pointerdown",
  (ev) => {
    if (!popup.contains(ev.target) && !popup.hidden) hide();
    if (pending && !desk.contains(ev.target)) {
      pending = null;
      draw();
    }
  },
  true,
);
let prevPress;
function twice(id, ev) {
  let now = performance.now(),
    last = prevPress;
  prevPress = { id, now, x: ev.clientX, y: ev.clientY };
  if (
    last &&
    last.id === id &&
    now - last.now < 420 &&
    Math.hypot(ev.clientX - last.x, ev.clientY - last.y) < 6
  ) {
    prevPress = null;
    return true;
  }
  return false;
}
desk.addEventListener("pointerdown", (ev) => {
  if (ev.button > 1 || ev.target.closest("[data-act],input,#tools,#tip"))
    return;
  let t = ev.target,
    p = t.closest("[data-port]"),
    m = t.closest("[data-id]"),
    l = t.closest("[data-e]"),
    way = t.closest("[data-way]"),
    q = at(ev),
    base = { x: ev.clientX, y: ev.clientY, start: q };
  if (ev.pointerType === "touch" && t.hasPointerCapture(ev.pointerId))
    t.releasePointerCapture(ev.pointerId);
  if (hand || space || ev.button === 1) {
    drag = { ...base, type: "pan", tx, ty };
    return;
  }
  if (pending) {
    let d = pending;
    pending = null;
    if (p) return finishWire(d, p.dataset.port, ev);
    render();
    return;
  }
  if (t.dataset.resize) {
    ev.preventDefault();
    desk.setPointerCapture(ev.pointerId);
    drag = {
      ...base,
      type: "size",
      dir: t.dataset.resize,
      n: node(m.dataset.id),
      snapshot: copy(graph),
    };
    desk.style.cursor = t.dataset.resize + "-resize";
    return;
  }
  if (p) return wireStart(p.dataset.port, ev);
  if (way) {
    if (twice("way" + way.dataset.way, ev)) {
      save();
      ce().via.splice(+way.dataset.way, 1);
      render();
      return;
    }
    drag = { ...base, type: "via", i: +way.dataset.way, snapshot: copy(graph) };
    return;
  }
  if (l) {
    let id = l.dataset.e;
    if (twice(id, ev) && l.tagName !== "BUTTON")
      return viaAt(
        graph.edges.find((e) => e.id === id),
        q,
      );
    if (eid !== id) pick("", id);
    else {
      visible = true;
      panel();
    }
    return;
  }
  if (m) {
    let n = node(m.dataset.id);
    if (ev.shiftKey || ev.metaKey) {
      sel = sel.includes(n.id)
        ? sel.filter((id) => id !== n.id)
        : sel.concat(n.id);
      eid = pid = mode = "";
      visible = true;
      render();
      return;
    }
    if (t.closest(".nh") && twice(n.id, ev)) {
      ev.preventDefault();
      rename(n);
      return;
    }
    let pn = t.closest("[data-pname]");
    drag = {
      ...base,
      type: "move",
      n,
      port: pn?.dataset.pname,
      ids: sel.includes(n.id) ? sel.slice() : [n.id],
      snapshot: copy(graph),
    };
    return;
  }
  drag = { ...base, type: "pan", tx, ty };
});
function nearEdge(n) {
  let best = 30,
    match;
  for (let l of graph.edges) {
    if ([owner(l.a), owner(l.b)].includes(n)) continue;
    let path = $('g[data-e="' + l.id + '"] .line'),
      len = path.getTotalLength();
    for (let i = 1; i < 30; i++) {
      let m = path.getPointAtLength((len * i) / 30),
        r = Math.hypot(m.x - n.x - width(n) / 2, m.y - n.y - height(n) / 2);
      if (r < best) {
        best = r;
        match = l;
      }
    }
  }
  return match;
}
root.addEventListener("pointermove", (ev) => {
  if (pending) {
    preview(pending, at(ev));
    return;
  }
  let d = drag;
  if (!d) return;
  let q = at(ev);
  if (!d.moved && Math.hypot(ev.clientX - d.x, ev.clientY - d.y) < 4) return;
  d.moved = true;
  if (d.type === "pan") {
    tx = d.tx + ev.clientX - d.x;
    ty = d.ty + ev.clientY - d.y;
    transform();
  }
  if (d.type === "wire") {
    let target = nearest(ev);
    preview(d, target ? pt(target) : q);
    if (target && target !== d.origin) {
      let p = getp(target);
      tip(
        esc(
          reason(d.source, target, d.old?.id) ||
            "放開以連接 " + owner(target).name + " · " + p.name,
        ),
      );
    } else
      tip(
        d.old
          ? "拖到相容接點改接 · 放空取消"
          : "放到亮起的接點，或拖到空白處新增模組",
      );
  }
  if (d.type === "size") {
    const { dir, n } = d,
      old = d.snapshot.nodes.find((m) => m.id === n.id);
    if (/[we]/.test(dir)) {
      n.w = Math.max(
        184,
        Math.min(
          2400,
          Math.round(
            width(old) + (q.x - d.start.x) * (dir.includes("w") ? -1 : 1),
          ),
        ),
      );
      if (dir.includes("w")) n.x = old.x + width(old) - n.w;
    }
    if (/[ns]/.test(dir)) {
      n.h = Math.max(
        minH(n),
        Math.min(
          2400,
          Math.round(
            height(old) + (q.y - d.start.y) * (dir.includes("n") ? -1 : 1),
          ),
        ),
      );
      if (dir.includes("n")) n.y = old.y + height(old) - n.h;
    }
    draw();
    tip(width(n) + " × " + height(n) + " px · Esc 取消");
    for (let k of ["w", "h"]) {
      let f = side.querySelector("[data-key=" + k + "]");
      if (f) f.value = k === "w" ? width(n) : height(n);
    }
    return;
  }
  if (d.type === "via") {
    ce().via[d.i] = q;
    drawEdges();
  }
  if (d.type === "move") {
    for (let id of d.ids) {
      let n = node(id),
        s = d.snapshot.nodes.find((m) => m.id === id);
      n.x = Math.round((s.x + q.x - d.start.x) / 4) * 4;
      n.y = Math.round((s.y + q.y - d.start.y) / 4) * 4;
      if (d.ids.length === 1) {
        for (let m of graph.nodes)
          if (m !== n) {
            if (Math.abs(m.x - n.x) < 7 / z) n.x = m.x;
            if (Math.abs(m.y - n.y) < 7 / z) n.y = m.y;
          }
      }
      let el = $('[data-id="' + id + '"]');
      el.style.left = n.x + "px";
      el.style.top = n.y + "px";
    }
    d.match = d.ids.length === 1 ? nearEdge(d.n) : null;
    drawEdges();
    if (d.match) {
      $('g[data-e="' + d.match.id + '"] .line').style.strokeWidth = "6";
      tip("放開以插入連線，Esc 取消");
    } else tip("將模組中心拖到線上即可插入");
  }
});
root.addEventListener("pointerup", (ev) => {
  let d = drag;
  if (!d) return;
  drag = null;
  if (d.type === "size") desk.style.cursor = "";
  if (d.type === "pan") {
    if (!d.moved && !hand && !space) {
      sel = [];
      eid = pid = "";
      focusPath = false;
      mode = "overview";
      visible = !narrow();
      render();
    }
    return;
  }
  if (d.type === "wire") {
    if (!d.moved) {
      pending = d;
      tip("點選另一個接點完成連線 · Esc 取消");
      return;
    }
    let target = nearest(ev);
    if (target && target !== d.origin) return finishWire(d, target, ev);
    render();
    if (
      !d.old &&
      !target &&
      desk.contains(ev.target) &&
      !ev.target.closest(".node")
    ) {
      if (!getp(d.source).multi && links(d.source).length)
        return toast("此接點已占用");
      pending = d.source;
      library("attach", at(ev), { x: ev.clientX, y: ev.clientY });
      pending = null;
    }
    return;
  }
  if (!d.moved) {
    if (d.type === "move") pick(d.n.id, "", d.port || "");
    return;
  }
  if (d.match) {
    let e = d.match,
      n = d.n,
      a = ports(n, false).find(
        (p) => compatible(p, getp(e.a)) && (p.multi || !links(p.id).length),
      ),
      b = ports(n, true).find(
        (p) => compatible(p, getp(e.b)) && (p.multi || !links(p.id).length),
      );
    if (!a || !b) {
      graph = d.snapshot;
      render();
      return toast("需要可用且型別相容的輸入與輸出");
    }
    let left = owner(e.a),
      right = owner(e.b);
    if (right.x > left.x && right.x - left.x < width(left) + width(n) + 214) {
      let dx = width(left) + width(n) + 214 - (right.x - left.x);
      graph.nodes
        .filter((m) => m.x >= right.x && m !== n)
        .forEach((m) => (m.x += dx));
      n.x = left.x + width(left) + 107;
    }
    graph.edges.push(edge(b.id, e.b, e.c, "", { dir: e.dir }));
    e.b = a.id;
    e.via = [];
  }
  undo.push(d.snapshot);
  redo = [];
  if (d.type === "move") {
    sel = d.ids;
    eid = pid = mode = "";
    visible = !narrow();
    tab = "io";
    focusPath = false;
  }
  render();
  if (d.match) fit();
});
root.addEventListener("pointercancel", () => {
  if (drag) cancelDrag();
});
desk.addEventListener(
  "wheel",
  (ev) => {
    ev.preventDefault();
    let r = desk.getBoundingClientRect();
    scale(
      Math.exp(-ev.deltaY * 0.0015),
      ev.clientX - r.left,
      ev.clientY - r.top,
    );
  },
  { passive: false },
);
root.addEventListener("keydown", (ev) => {
  if (modal.open || ev.isComposing) return;
  let k = ev.key.toLowerCase(),
    cmd = ev.ctrlKey || ev.metaKey;
  if (ev.target.matches("input,select,textarea")) {
    if (k === "escape") {
      if (ev.target.dataset.font) {
        if (ev.target.dataset.font === "size")
          ev.target.value = currentFont(getp(pid) || ce() || cur()).size;
        ev.target.blur();
      } else if (ev.target.dataset.key) {
        ev.target.value =
          ev.target.dataset.key === "w"
            ? width(cur())
            : ev.target.dataset.key === "h"
              ? height(cur())
              : (getp(pid) || ce() || cur())[ev.target.dataset.key];
        ev.target.blur();
      }
    } else if (k === "enter") ev.target.blur();
    return;
  }
  if (k === "escape") {
    ev.preventDefault();
    if (drag || pending || !popup.hidden) cancelDrag();
    else {
      visible = false;
      eid = pid = "";
      sel = [];
      render();
    }
    return;
  }
  if (drag || pending) return;
  if (cmd && k === "z") {
    ev.preventDefault();
    act(ev.shiftKey ? "redo" : "undo");
    return;
  }
  if (cmd && k === "d" && cur()) {
    ev.preventDefault();
    act("duplicate");
    return;
  }
  if (cmd && k === "a") {
    ev.preventDefault();
    visible = true;
    act("all");
    return;
  }
  if (k === " ") {
    space = true;
    ev.preventDefault();
  }
  if (k === "v") act("cursor");
  if (k === "h") act("hand");
  if (k === "delete" || k === "backspace") {
    ev.preventDefault();
    remove();
  }
  if (k === "enter" && cur() && !ev.target.closest("button")) rename(cur());
});
root.addEventListener("keyup", (ev) => {
  if (ev.key === " ") space = false;
});
window.addEventListener(
  "blur",
  () => {
    space = false;
    if (drag) cancelDrag();
  },
  { signal },
);
window.addEventListener(
  "resize",
  () => {
    if (narrow()) visible = false;
    render();
    fit();
  },
  { signal },
);
loadModel();
const initial = JSON.stringify([graph, templates]);
const changed = () => initial !== JSON.stringify([graph, templates]);
render();
fit();

desk.addEventListener("pointerover", (ev) => {
  if (drag || pending || focusPath) return;
  let target = ev.target.closest("[data-e]"),
    port = ev.target.closest("[data-port]");
  let ids = target
    ? [target.dataset.e]
    : port
      ? links(port.dataset.port).map((l) => l.id)
      : [];
  if (!ids.length) return;
  all("[data-e]").forEach((el) =>
    el.classList.toggle("faded", !ids.includes(el.dataset.e)),
  );
  for (let l of graph.edges.filter((l) => ids.includes(l.id)))
    for (let id of [l.a, l.b])
      $('[data-port="' + id + '"]').classList.add("highlight");
});
desk.addEventListener("pointerout", (ev) => {
  if (ev.target.closest("[data-e],[data-port]"))
    all(".faded,.highlight").forEach((el) =>
      el.classList.remove("faded", "highlight"),
    );
});

return changed;

function syncHistory() {
  $("[data-act=undo]").disabled = !undo.length;
  $("[data-act=redo]").disabled = !redo.length;
}
