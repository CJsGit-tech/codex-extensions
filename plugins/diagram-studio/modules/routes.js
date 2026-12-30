// Canvas coordinates. The renderer paints a background stroke for line crossings.
function route(a, b, boxes = [], style = "curve", via = [], prior = []) {
  const xy = (p) => p.x + " " + p.y,
    move = "M" + xy(a);
  if (style === "straight")
    return move + [...via, b].map((p) => "L" + xy(p)).join("");
  const obstacles = boxes.map(({ x, y, w, h }) => [
    x - 14,
    y - 14,
    x + w + 14,
    y + h + 14,
  ]);
  const sign = (p) => (p.side === "l" ? -1 : 1);
  const lead = (p) => ({ x: p.x + sign(p) * 22, y: p.y });
  const s = lead(a),
    t = lead(b);
  const inside = (p, [l, u, r, d]) => p.x > l && p.x < r && p.y > u && p.y < d;
  const clear = (p, q) =>
    !obstacles.some(
      ([l, u, r, d]) =>
        Math.max(p.x, q.x) > l &&
        Math.min(p.x, q.x) < r &&
        Math.max(p.y, q.y) > u &&
        Math.min(p.y, q.y) < d,
    );
  const forward = sign(a) !== sign(b) && (b.x - a.x) * sign(a) >= 44;

  // Monotone Bézier. Each sampled interval is conservatively bounded by its endpoints.
  if (style === "curve" && forward && !via.length) {
    const dx = b.x - a.x,
      dy = b.y - a.y,
      k = dx * 0.48;
    const middle = obstacles.filter((o) => !inside(a, o) && !inside(b, o));
    let prev = a,
      ok = true;
    for (let i = 1; middle.length && ok && i <= 24; i++) {
      const f = i / 24,
        g = 1 - f,
        u = f * f * (3 - 2 * f);
      const p = { x: a.x + dx * u + 3 * f * g * (g - f) * k, y: a.y + dy * u };
      ok = !middle.some(
        ([l, top, r, bot]) =>
          Math.max(prev.x, p.x) > l &&
          Math.min(prev.x, p.x) < r &&
          Math.max(prev.y, p.y) > top &&
          Math.min(prev.y, p.y) < bot,
      );
      prev = p;
    }
    if (ok)
      return (
        move +
        "C" +
        (a.x + k) +
        " " +
        a.y +
        " " +
        (b.x - k) +
        " " +
        b.y +
        " " +
        xy(b)
      );
  }

  // Search only on obstacle boundaries and port axes. Keep separate costs for
  // arriving horizontally and vertically, so a shorter zigzag need not win.
  function walk(p, q) {
    const mid = (p.x + q.x) / 2,
      m = { x: mid, y: p.y },
      n = { x: mid, y: q.y };
    if (
      (p !== s || (mid - p.x) * sign(a) >= 0) &&
      (q !== t || (mid - q.x) * sign(b) >= 0) &&
      clear(p, m) &&
      clear(m, n) &&
      clear(n, q)
    )
      return [m, n, q];
    const axis = (coord, i) =>
      [
        ...new Set([
          p[coord],
          q[coord],
          ...obstacles.flatMap((o) => [o[i], o[i + 2]]),
        ]),
      ].sort((x, y) => x - y);
    const X = axis("x", 0),
      Y = axis("y", 1);
    const start = {
      i: X.indexOf(p.x),
      j: Y.indexOf(p.y),
      pt: p,
      dir: 0,
      cost: 0,
      rank: 0,
    };
    const queue = [start],
      best = new Map();
    while (queue.length) {
      let idx = 0;
      for (let i = 1; i < queue.length; i++)
        if (queue[i].rank < queue[idx].rank) idx = i;
      const cur = queue.splice(idx, 1)[0];
      if (cur.cost > best.get(cur.key)) continue;
      if (cur.pt.x === q.x && cur.pt.y === q.y) {
        const path = [q];
        for (let v = cur.prev; v && v.prev; v = v.prev) path.push(v.pt);
        return path.reverse();
      }
      for (const [di, dj] of [
        [1, 0],
        [-1, 0],
        [0, 1],
        [0, -1],
      ]) {
        const i = cur.i + di,
          j = cur.j + dj,
          dir = di ? 0 : 1;
        if (X[i] === undefined || Y[j] === undefined) continue;
        if (!cur.prev && p === s && di === -sign(a)) continue;
        if (q === t && X[i] === q.x && Y[j] === q.y && di === sign(b)) continue;
        const pt = { x: X[i], y: Y[j] },
          key = (i * Y.length + j) * 2 + dir;
        const cost =
          cur.cost +
          Math.abs(pt.x - cur.pt.x) +
          Math.abs(pt.y - cur.pt.y) +
          (dir === cur.dir ? 0 : 32);
        if (cost >= (best.get(key) ?? Infinity) || !clear(cur.pt, pt)) continue;
        best.set(key, cost);
        queue.push({
          i,
          j,
          pt,
          dir,
          key,
          prev: cur,
          cost,
          rank: cost + Math.abs(pt.x - q.x) + Math.abs(pt.y - q.y),
        });
      }
    }
    return [m, n, q]; // Overlapping modules or a waypoint deliberately inside a module.
  }

  const points = [];
  function append(p) {
    const v = points.at(-1),
      u = points.at(-2);
    if (v && p.x === v.x && p.y === v.y) return;
    if (
      u &&
      !via.includes(v) &&
      ((p.x === v.x && u.x === v.x && (p.y - v.y) * (v.y - u.y) > 0) ||
        (p.y === v.y && u.y === v.y && (p.x - v.x) * (v.x - u.x) > 0))
    )
      points.pop();
    points.push(p);
  }
  append(a);
  append(s);
  for (const dest of [...via, t]) walk(points.at(-1), dest).forEach(append);
  append(b);
  let d = move;
  for (let i = 1; i < points.length - 1; i++) {
    const u = points[i - 1],
      v = points[i],
      w = points[i + 1];
    const r = via.includes(v)
      ? 0
      : Math.min(
          style === "step" ? 9 : 24,
          Math.hypot(u.x - v.x, u.y - v.y) / 2,
          Math.hypot(w.x - v.x, w.y - v.y) / 2,
        );
    const toward = (p) =>
      xy({
        x: v.x + Math.sign(p.x - v.x) * r,
        y: v.y + Math.sign(p.y - v.y) * r,
      });
    d += r ? "L" + toward(u) + "Q" + xy(v) + " " + toward(w) : "L" + xy(v);
  }
  return d + "L" + xy(b);
}
