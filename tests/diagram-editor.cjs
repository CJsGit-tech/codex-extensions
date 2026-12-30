const { chromium } = require("playwright"),
  assert = require("node:assert/strict"),
  fs = require("node:fs"),
  path = require("node:path"),
  os = require("node:os");
const { spawn } = require("node:child_process");
const home = fs.mkdtempSync(path.join(os.tmpdir(), "diagram-test-"));
const server = spawn("python3", ["-B", "server.py"], {
  cwd: path.resolve(__dirname, "../plugins/diagram-studio"),
  env: { ...process.env, CODEX_HOME: home, CODEX_THREAD_ID: "test" },
});
const pending = new Map();
let seq = 0;
server.stderr.pipe(process.stderr);
require("node:readline")
  .createInterface({ input: server.stdout })
  .on("line", (line) => {
    const { id, result, error } = JSON.parse(line);
    assert.ifError(error);
    pending.get(id)(result);
    pending.delete(id);
  });
function rpc(method, params) {
  const id = ++seq;
  return new Promise((resolve) => {
    pending.set(id, resolve);
    server.stdin.write(
      JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n",
    );
  });
}
async function call(action, graph, revision, id = "sample") {
  const result = await rpc("tools/call", {
    name: "diagram",
    arguments: { chat: "test", id, action, graph, revision },
  });
  assert(!result.isError, result.content[0].text);
  return JSON.parse(result.content[0].text);
}

// Mock only the parent host. The iframe, resource and all storage use the plugin.
async function mount(
  parent,
  view,
  toolName = "show_diagram",
  saveDelay = 0,
  holdPreview = false,
) {
  const { tools } = await rpc("tools/list", {});
  const show = tools.find((tool) => tool.name === toolName);
  const uri = show._meta.ui.resourceUri;
  const { contents } = await rpc("resources/read", { uri });
  const displayMode = toolName === "preview_diagram" ? "inline" : "fullscreen";
  assert.equal(
    contents[0]._meta["openai/ui"].preferredDisplayMode,
    displayMode,
  );
  const result = await rpc("tools/call", { name: show.name, arguments: view });
  assert(!result.isError);
  await parent.exposeFunction("appTool", async (params) => {
    if (saveDelay && params.name === "diagram_save")
      await new Promise((resolve) => setTimeout(resolve, saveDelay));
    return rpc("tools/call", params);
  });
  // A synthetic secure origin supplies Web Crypto without any network access.
  await parent.context().setOffline(true);
  await parent.route("**/*", (route) =>
    route.request().url() === "https://host.invalid/"
      ? route.fulfill({
          contentType: "text/html",
          body: "<body style='margin:0'></body>",
        })
      : route.abort(),
  );
  await parent.goto("https://host.invalid/");
  await parent.evaluate(
    ({ html, result, displayMode, holdPreview }) => {
      window.modeRequests = [];
      const frame = document.createElement("iframe");
      frame.style = "border:none;width:100vw;height:100vh;display:block";
      addEventListener("message", async ({ source, data }) => {
        if (source !== frame.contentWindow || data?.jsonrpc !== "2.0") return;
        const send = (msg) =>
          source.postMessage({ jsonrpc: "2.0", ...msg }, location.origin);
        const { method, params, id } = data;
        if (method === "ui/initialize")
          send({
            id,
            result: {
              hostContext: {
                displayMode,
                availableDisplayModes: ["inline", "fullscreen"],
              },
            },
          });
        if (method === "ui/request-display-mode") {
          window.modeRequests.push(params.mode);
          send({ id, result: { mode: params.mode } });
        }
        if (method === "ui/notifications/initialized")
          send({ method: "ui/notifications/tool-result", params: result });
        if (method === "tools/call") {
          if (holdPreview && params.name === "diagram_read") {
            holdPreview = false;
            await new Promise((resolve) => {
              window.releasePreview = resolve;
            });
          }
          send({ id, result: await window.appTool(params) });
        }
      });
      frame.srcdoc = html;
      document.body.append(frame);
    },
    { html: contents[0].text, result, displayMode, holdPreview },
  );
  return parent.frames()[1];
}
const cardSelector = "#workflowList .workflowCard";

async function checkCard(page, card, graph) {
  await card.locator(".cardHeading strong").waitFor();
  assert.equal(
    await card.locator(".cardHeading strong").textContent(),
    graph.title,
  );
  const preview = card.locator(".preview svg");
  await preview.waitFor();
  assert.equal(
    await preview.locator("[data-preview-node]").count(),
    graph.nodes.length,
  );
  assert.equal(await preview.locator("[data-node]").count(), 0);
  assert.equal(await page.locator("#canvas").isVisible(), false);
}

async function chooseOnlyDiagram(page, graph) {
  await page.locator("#picker").waitFor();
  const card = page.locator(cardSelector);
  await checkCard(page, card, graph);
  await card.click();
  await page.locator("#picker").waitFor({ state: "hidden" });
}

async function testWorkflows(browser, errors) {
  const read = (id) => call("read", undefined, undefined, id);
  const original = await read("sample");
  // Matching node IDs make accidental edits across canvases observable.
  const create = (key) =>
    call(
      "create",
      {
        title: "Flow " + key,
        document: "Design doc",
        batch: "new-answer",
        nodes: [
          {
            id: "entry",
            label: "Start " + key,
            x: 120,
            y: 60,
            color: "blue",
            shape: "rect",
          },
        ],
        edges: [],
      },
      undefined,
      key,
    );
  const b = await create("B");
  const c = await create("C");
  const parent = await browser.newPage({
    viewport: { width: 420, height: 880 },
  });
  parent.on("pageerror", (e) => errors.push(e));
  parent.setDefaultTimeout(4500);
  const page = await mount(parent, b.showDiagram, "show_diagram", 350);
  const picker = page.locator("#picker");
  const search = page.locator("#workflowSearch");
  const choices = page.locator(cardSelector);
  const node = page.locator("[data-node]").first();
  async function choose(key, label) {
    await picker.waitFor();
    await search.fill("Flow " + key);
    const card = choices.filter({ hasText: "Flow " + key });
    await checkCard(page, card, key === "B" ? b.graph : c.graph);
    assert.equal(
      await card.locator("[data-preview-node]").textContent(),
      label,
    );
    await card.click();
    await picker.waitFor({ state: "hidden" });
    await page.getByText(label, { exact: true }).waitFor();
    assert.equal(await node.textContent(), label);
    assert.equal(await page.inputValue("#title"), "Flow " + key);
  }
  await picker.waitFor();
  await choices.nth(1).waitFor();
  assert.equal(await choices.count(), 2);
  await checkCard(page, choices.filter({ hasText: "Flow B" }), b.graph);
  await checkCard(page, choices.filter({ hasText: "Flow C" }), c.graph);
  if (process.env.DIAGRAM_PICKER)
    await parent.screenshot({ path: process.env.DIAGRAM_PICKER });
  assert.equal(await choices.filter({ hasText: "Flow B" }).count(), 1);
  assert.equal(await choices.filter({ hasText: "Flow C" }).count(), 1);
  await page.click("#allWorkflows");
  await choices.nth(2).waitFor();
  assert.equal(await choices.count(), 3);
  await search.fill("Flow B");
  await choices.nth(1).waitFor({ state: "hidden" });
  await choose("B", "Start B");
  await node.click();
  await page.fill("#label", "Edited B");
  // Try switching while the first save is still crossing the host boundary.
  await page.click("#workflows");
  await choose("C", "Start C");
  assert(await page.isDisabled("#undo"));
  const updated = await read("B");
  b.graph.nodes[0].label = "Edited B";
  assert.deepEqual(updated.graph, b.graph);
  assert(updated.revision > b.revision);
  const untouched = await read("C");
  assert.deepEqual(untouched.graph, c.graph);
  assert.equal(untouched.revision, c.revision);
  await page.click("#workflows");
  await choose("B", "Edited B");
  const after = await read("sample");
  assert.deepEqual(after.graph, original.graph);
  assert.equal(after.revision, original.revision);
  console.log(
    "workflow picker, search, pending save, independent history and switch back OK",
  );
}

async function testGroups(browser, errors) {
  const id = "group-test";
  const graph = {
    title: "Group test",
    batch: "group-test",
    nodes: ["A", "B"].map((label, i) => ({
      id: label,
      label,
      x: 120,
      y: 60 + 130 * i,
      color: "blue",
      shape: "rect",
    })),
    edges: [{ id: "edge", from: "A", to: "B", label: "" }],
  };
  const { showDiagram } = await call("create", graph, undefined, id);
  const parent = await browser.newPage({
    viewport: { width: 480, height: 840 },
  });
  parent.on("pageerror", (e) => errors.push(e));
  parent.setDefaultTimeout(4500);
  const page = await mount(parent, showDiagram);
  await chooseOnlyDiagram(page, graph);
  const group = page.locator("#canvas g[data-group]");
  async function readSaved() {
    await page.getByText("已儲存在本機").waitFor();
    return (await call("read", undefined, undefined, id)).graph;
  }

  await page.click("#group");
  const { x, y, width, height } = await page.locator("#canvas").boundingBox();
  await parent.mouse.move(x + 32, y + 85);
  await parent.mouse.down();
  await parent.mouse.move(x + width - 32, y + height - 85, { steps: 6 });
  await parent.mouse.up();
  await page.fill("#groupName", "Design inputs");
  await page.click("#groupSave");
  const created = await readSaved();
  assert.equal(created.groups.length, 1);
  assert.equal(await group.count(), 1);
  const label = group.locator("text").filter({ hasText: "Design inputs" });
  await label.waitFor();
  const order = await page
    .locator("#canvas g:is([data-group],[data-node],[data-edge])")
    .evaluateAll((elements) => elements.map((e) => Object.keys(e.dataset)[0]));
  assert.deepEqual(order, ["group", "edge", "node", "node"]);
  if (process.env.DIAGRAM_GROUP)
    await parent.screenshot({ path: process.env.DIAGRAM_GROUP });

  await label.click();
  await page.click("#remove");
  const removed = await readSaved();
  assert.equal(await group.count(), 0);
  assert.equal(removed.groups?.length || 0, 0);
  assert.deepEqual(removed.nodes, graph.nodes);
  assert.deepEqual(removed.edges, graph.edges);
  await page.click("#undo");
  const restored = await readSaved();
  assert.deepEqual(restored, created);
  await label.waitFor();
  await label.click();
  await page.click("#editGroup");
  await page.fill("#groupName", "Input region");
  await page.selectOption("#groupColor", "cyan");
  await page.click("#groupSave");
  const renamed = await readSaved();
  assert.equal(renamed.groups[0].label, "Input region");
  assert.equal(renamed.groups[0].color, "cyan");
  const groupHandle = await group.locator("[data-resize]").boundingBox();
  await parent.mouse.move(groupHandle.x + 6, groupHandle.y + 6);
  await parent.mouse.down();
  await parent.mouse.move(groupHandle.x - 24, groupHandle.y - 18, { steps: 4 });
  await parent.mouse.up();
  const resized = await readSaved();
  assert(resized.groups[0].width < renamed.groups[0].width);
  assert.deepEqual(resized.nodes, graph.nodes);
  const [png] = await Promise.all([
    parent.waitForEvent("download"),
    page.click("#png"),
  ]);
  const bytes = fs.readFileSync(await png.path());
  assert.equal(bytes.subarray(1, 4).toString(), "PNG");
  assert(
    bytes.readUInt32BE(16) >= Math.floor((resized.groups[0].width + 64) * 3),
  );
  if (process.env.GROUP_PNG) fs.writeFileSync(process.env.GROUP_PNG, bytes);
  await page.click("#workflows");
  await page
    .locator(".preview [data-preview-group]")
    .filter({ hasText: "Input region" })
    .waitFor();
  console.log(
    "group draw, layering, delete, undo, rename, resize, PNG and preview OK",
  );
  await parent.close();
}

async function testModules(browser, errors) {
  const id = "typography",
    graph = {
      title: "字型與模組",
      batch: "typography",
      nodes: ["訂單", "處理"].map((label, i) => ({
        id: "n" + i,
        label,
        x: 100 + 260 * i,
        y: 110,
        color: i ? "violet" : "blue",
        shape: "rect",
      })),
      edges: [{ id: "e", from: "n0", to: "n1", label: "檢查" }],
    };
  const { showDiagram } = await call("create", graph, undefined, id);
  const parent = await browser.newPage({
    viewport: { width: 420, height: 880 },
    acceptDownloads: true,
  });
  parent.on("pageerror", (e) => errors.push(e));
  parent.on("console", (m) => {
    if (m.type() === "error") console.error(m.text());
  });
  parent.setDefaultTimeout(4000);
  const page = await mount(parent, showDiagram);
  const read = async () => {
    await page.waitForFunction(
      () => document.querySelector("#status").textContent === "已儲存在本機",
    );
    return (await call("read", undefined, undefined, id)).graph;
  };
  const act = (a) =>
    page
      .locator('[data-act="' + a + '"]')
      .first()
      .click();
  const shot = async (name) => {
    if (process.env.DIAGRAM_TEST_DIR)
      await parent.screenshot({
        path: path.join(process.env.DIAGRAM_TEST_DIR, name + ".png"),
      });
  };
  const num = async (selector, n) => {
    await page.fill(selector, String(n));
    await page.press(selector, "Enter");
  };
  await chooseOnlyDiagram(page, graph);
  await page.click('[data-node="n0"]');
  await page.click("#format");
  await page.selectOption("#fontFamily", "serif");
  await num("#fontSize", 21);
  await num("#nodeWidth", 201);
  await page.check("#fontItalic");
  const classic = await read();
  assert.equal(classic.nodes[0].font.size, 21);
  assert.equal(classic.nodes[0].width, 201);
  assert.equal(
    await page.getAttribute('[data-node="n0"] text', "font-style"),
    "italic",
  );
  await shot("classic-type");
  await page.click("#done");
  await page.click("#moduleMode");
  await page.locator(".node").first().waitFor();
  await shot("module-narrow");
  await parent.setViewportSize({ width: 1260, height: 820 });
  await page.locator(".node").first().locator("strong").click();
  await act("look");
  await page.selectOption("[data-font=family]", "kai");
  await page.selectOption("[data-font=weight]", "800");
  await num("[data-font=size]", 26);
  await num("[data-key=w]", 280);
  await shot("module-type");
  await act("io");
  await page.locator('[data-act^="port:"]').first().click();
  await num("[data-font=size]", 19);
  await act("back");
  await page.locator(".edgeLabel").click();
  await act("direction:both");
  await num("[data-font=size]", 18);
  await page.check("[data-key=optional]");
  await shot("edge-type");
  const [download] = await Promise.all([
    parent.waitForEvent("download"),
    act("download"),
  ]);
  const bytes = fs.readFileSync(await download.path());
  assert.equal(bytes.toString("ascii", 1, 4), "PNG");
  assert(bytes.length > 3000);
  if (process.env.DIAGRAM_TEST_DIR)
    await download.saveAs(path.join(process.env.DIAGRAM_TEST_DIR, "io.png"));
  await act("apply");
  let stored = await read();
  const module = JSON.parse(stored.nodes[0].module);
  assert.equal(module.w, 280);
  assert.equal(module.ports[0].font.size, 19);
  assert.equal(stored.nodes[0].font.family, "kai");
  assert.equal(stored.nodes[0].font.weight, 800);
  assert.equal(stored.edges[0].font.size, 18);
  assert.equal(JSON.parse(stored.edges[0].wire).dir, "both");
  await page.click("#moduleMode");
  await act("look");
  assert.equal(await page.inputValue("[data-font=size]"), "26");
  await act("io");
  await act("out");
  await page.fill("[data-key=name]", "通知");
  await page.press("[data-key=name]", "Enter");
  await act("back");
  await act("apply");
  stored = await read();
  assert.equal(JSON.parse(stored.nodes[0].module).ports.at(-1).name, "通知");
  await page.click("#moduleMode");
  const output = page.locator(".node").first().locator(".right .dot").last();
  const target = page.locator(".node").last().locator(".dot").first();
  await output.dragTo(target, { steps: 12 });
  assert.equal(await page.locator("#moduleDialog .line").count(), 2);
  await act("undo");
  assert.equal(await page.locator("#moduleDialog .line").count(), 1);
  await act("exit");
  assert.deepEqual(await read(), stored);
  await parent.close();
  console.log(
    "classic and module fonts, size, ports, bidirectional edge, PNG and persistence OK",
  );
}

let browser;
(async () => {
  const graph = process.argv[2]
    ? JSON.parse(fs.readFileSync(process.argv[2])).graph
    : {
        title: "test",
        nodes: ["a", "b"].map((id, i) => ({
          id,
          label: id,
          x: 120,
          y: 60 + i * 130,
          color: "blue",
          shape: "rect",
        })),
        edges: [{ id: "ab", from: "a", to: "b", label: "" }],
      };
  const { showDiagram } = await call("create", graph);
  browser = await chromium.launch({ channel: "chrome" });
  const parent = await browser.newPage({
    viewport: { width: 420, height: 880 },
  });
  parent.setDefaultTimeout(4500);
  const errors = [];
  parent.on("pageerror", (e) => errors.push(e));
  const page = await mount(parent, showDiagram, "show_diagram", 0, true);
  await parent.waitForFunction(
    () => typeof window.releasePreview === "function",
  );
  assert.equal(await page.locator(cardSelector + " .preview svg").count(), 0);
  await parent.evaluate(() => window.releasePreview());
  await chooseOnlyDiagram(page, graph);
  console.log("picker title and preview after diagram_read OK");
  const node = page.locator("[data-node]").first(),
    saved = () => page.getByText("已儲存在本機").waitFor();
  await saved();
  if (process.env.DIAGRAM_SCREEN)
    await parent.screenshot({ path: process.env.DIAGRAM_SCREEN });
  if (process.env.DIAGRAM_ORIGINAL) {
    const [image] = await Promise.all([
      parent.waitForEvent("download"),
      page.click("#png"),
    ]);
    await image.saveAs(process.env.DIAGRAM_ORIGINAL);
  }
  const last = page.locator("[data-node]").last();
  await last.click();
  const panel = await page.locator("#props").boundingBox();
  assert(panel.y + panel.height < (await last.boundingBox()).y);
  await page.click("#done");
  const box = await node.boundingBox();
  await parent.mouse.move(box.x + 35, box.y + 20);
  await parent.mouse.down();
  await parent.mouse.move(box.x + 60, box.y + 29, { steps: 4 });
  await parent.mouse.up();
  await saved();
  assert.ok((await call("read")).graph.nodes[0].x > graph.nodes[0].x);
  await page.locator("#label").fill("修改標籤");
  await page.click("#done");
  await saved();
  await Promise.all([
    page.waitForNavigation(),
    page.evaluate(() => location.reload()),
  ]);
  await chooseOnlyDiagram(page, graph);
  await saved();
  assert.equal(await node.textContent(), "修改標籤");
  const latest = await call("read");
  latest.graph.nodes[0].label = "同步更新";
  await call("update", latest.graph, latest.revision);
  await page.getByText("同步更新", { exact: true }).waitFor({ timeout: 8000 });
  assert.equal(await node.textContent(), "同步更新");
  console.log("move rename reload live sync OK");
  await node.click();
  await parent.keyboard.press("Meta+c");
  await parent.keyboard.press("Meta+v");
  const count = () => page.locator("[data-node]").count();
  assert.equal(await count(), graph.nodes.length + 1);
  await page.click("#remove");
  assert.equal(await count(), graph.nodes.length);
  await page.click("#undo");
  assert.equal(await count(), graph.nodes.length + 1);
  await page.click("#redo");
  assert.equal(await count(), graph.nodes.length);
  console.log("copy paste delete undo redo OK");
  await page.click("#add");
  await page.fill("#label", "New");
  await page.click("#link");
  await page
    .locator("[data-node]")
    .nth(graph.nodes.length - 1)
    .click();
  assert.equal(
    await page.locator("[data-edge]").count(),
    graph.edges.length + 1,
  );
  await page.fill("#label", "test");
  await page.click("#reverse");
  await page.click("#remove");
  assert.equal(await page.locator("[data-edge]").count(), graph.edges.length);
  await page.click("#plus");
  const [download] = await Promise.all([
    parent.waitForEvent("download"),
    page.click("#png"),
  ]);
  const data = fs.readFileSync(await download.path());
  assert.equal(data.subarray(1, 4).toString(), "PNG");
  assert(data.readUInt32BE(16) > 500);
  console.log(
    "add connect reverse delete export OK",
    data.readUInt32BE(16),
    data.readUInt32BE(20),
  );
  // Remove the temporary node before testing legend changes on the original graph.
  await page.locator("[data-node]").last().click();
  await page.click("#remove");
  await saved();
  assert.equal(await count(), graph.nodes.length);
  await parent.close();
  const chat = await browser.newPage({ viewport: { width: 420, height: 880 } });
  chat.setDefaultTimeout(4500);
  chat.on("pageerror", (e) => errors.push(e));
  const preview = await mount(chat, showDiagram, "preview_diagram");
  await preview.waitForFunction(
    () => !!document.querySelector("#launch")?.onclick,
  );
  assert.deepEqual(await chat.evaluate(() => window.modeRequests), []);
  assert.equal(await preview.locator("#canvas").isVisible(), false);
  await preview.click("#launch");
  await chooseOnlyDiagram(preview, (await call("read")).graph);
  await preview.locator("[data-node]").first().waitFor();
  assert.deepEqual(await chat.evaluate(() => window.modeRequests), [
    "fullscreen",
  ]);
  assert.equal(await preview.locator("#launch").isVisible(), false);
  console.log("inline preview and user-triggered fullscreen request OK");
  await preview.locator("[data-node]").first().click();
  await preview.click("#legendEdit");
  await preview.click("#legendNew");
  await preview.fill("#legendName", "決策");
  await preview.selectOption("#legendColor", "red");
  await preview.selectOption("#legendShape", "diamond");
  await preview.click("#legendSave");
  await preview.click("#legendDone");
  await preview.getByText("已儲存在本機").waitFor();
  const edited = (await call("read")).graph;
  const style = { color: "red", shape: "diamond" };
  assert.deepEqual(
    edited.legend.find((item) => item.label === "決策"),
    { label: "決策", ...style },
  );
  const first = edited.nodes[0];
  assert.deepEqual({ color: first.color, shape: first.shape }, style);
  await preview.click("#legendEdit");
  await preview
    .locator("#legendList button")
    .filter({ hasText: "決策" })
    .click();
  await preview.fill("#legendName", "重新判斷");
  await preview.click("#legendSave");
  await preview.click("#legendDone");
  await preview.getByText("已儲存在本機").waitFor();
  const renamed = (await call("read")).graph;
  assert.equal(renamed.legend.length, edited.legend.length);
  assert.deepEqual(
    renamed.legend.find((item) => item.label === "重新判斷"),
    { label: "重新判斷", ...style },
  );
  assert.equal(
    renamed.legend.some((item) => item.label === "決策"),
    false,
  );
  console.log("legend create, edit and selected node style OK");
  await chat.close();
  await testWorkflows(browser, errors);
  await testGroups(browser, errors);
  await testModules(browser, errors);
  assert.deepEqual(errors, []);
  if (process.env.DIAGRAM_PNG) fs.writeFileSync(process.env.DIAGRAM_PNG, data);
})()
  .catch((e) => {
    console.error(e);
    process.exitCode = 1;
  })
  .finally(async () => {
    await browser?.close();
    server.stdin.end();
    server.on("exit", () => fs.rmSync(home, { recursive: true, force: true }));
  });
