# Diagram Studio · 0.7.0

[繁體中文](README.zh-TW.md)

Use a plugin-enabled host. Select @Diagram Studio and describe what you want to understand. Mermaid is the default chat format. ImageGen needs the host image tool. Keep secrets out of inputs.

**Typography and size** — Select a node or edge and choose 字型 to change font family, size (10–32 px), weight, italics and color. Nodes also have width and height settings. The system supplies fonts and fallback glyphs.

**Module I/O** — Open a workflow and choose 模組 I/O. Drag ports together, drop a wire on blank space to add a module, or select a wire and drag either square end to reconnect. Set direction, optionality, condition, routing and label style independently. Drag card corners or use 外觀 for dimensions and title typography. Click a port name to edit its type, typography and connection limits. Shift-select cards to collapse a subflow. Templates belong to the current diagram.

Choose 套用 to save the draft to the original workflow. The classic view retains background groups and legends. Use the module view’s download button for a PNG with ports and detailed routing. This is a diagram editor and does not execute automations.

Flowcharts start with a Mermaid preview. After generating all diagrams, the plugin requests its own thread panel. Each Model Card shows a workflow name above its diagram preview. Click a card to enter its canvas. Search by document or title, or browse earlier workflows in this conversation. Switching waits for pending saves. Each workflow has its own canvas, legend and revision. Requires python3 and a Codex host with MCP Apps. The host controls placement. No web server is required. Diagrams are stored per chat in diagram-studio/diagrams.sqlite under your Codex home. Chat previews are snapshots. Specialized sequences, timelines and architecture syntax stay in Mermaid.

Drag nodes, double-click labels, Shift-select and copy/paste with Cmd/Ctrl+C and V. Select a source, click Connect and pick a target. Select edges to rename, reverse or delete. Open Legend to name a color and shape pair. Editing it updates matching nodes. Removing the entry preserves their styling. Click a legend entry to select the group.

Select Group and drag a rectangle, then name it and choose a color. Select the label or outline to edit the group. Drag its border to move it or the lower right handle to resize. Moving or deleting the background annotation leaves the nodes and edges intact. Groups appear in card previews and in exported PNGs with the legend.

[Add the marketplace](../../docs/installation/), then run `codex plugin add diagram-studio@codex-extensions`. Start a new chat.

[Try three prompts](../../examples/diagram-studio/runs.md) · [View the execution flow](../../docs/workflows.md#diagram-studio) · [Plugin catalog](../../README.md)

[![Three starter prompts for Diagram Studio](../../examples/diagram-studio/prompts.png)](../../examples/diagram-studio/runs.md)

## From checkout to shipment

A shopper paid, but the store still says “pending.” Should they try again? These three views trace a fictional order across the storefront, payments and shipping teams.

Choose **@Diagram Studio** and paste any prompt below. Use your own team names, statuses and retry rules. A plain-language description is enough. Ask for a proposed design if you want the assistant to fill gaps and label its assumptions.

To try the picker, select **@Diagram Studio** in a new chat and ask “Draw separate workflows for ordering, paying and shipping, and for requesting a return, inspecting it and issuing a refund.” Expect two cards. Move a node on one canvas and verify the other canvas is unchanged.

## 1. Where does checkout end and shipping begin?

> Draw a cloud architecture for our support team. The storefront reaches the private Orders API through a public gateway. The API calls an external payment provider and stores orders with outgoing events in one database. A relay sends paid orders to a queue. A dispatch worker handles delivery. After the retry limit, the queue moves failed messages to a dead letter queue. Show which systems are outside our cloud.

```mermaid
architecture-beta
    group edge(cloud)[Public edge]
    group core(cloud)[Private services]
    group asyncwork(cloud)[Fulfillment]
    service shop(internet)[Storefront]
    service gateway(server)[Gateway] in edge
    service api(server)[Orders API] in core
    service db(database)[Orders and outbox] in core
    service relay(server)[Event relay] in core
    service pay(internet)[Payment provider]
    service queue(disk)[Paid orders] in asyncwork
    service worker(server)[Dispatch worker] in asyncwork
    service review(disk)[Dead letter queue] in asyncwork
    shop:R --> L:gateway
    gateway:R --> L:api
    api:T --> B:pay
    api:B --> T:db
    db:L --> R:relay
    relay:B --> T:queue
    queue:R --> L:worker
    queue:L --> R:review
```

Follow the request from Storefront through Gateway. The API saves the payment result and a message for dispatch together. The relay forwards that message later. This lets the store record payment even while shipping is unavailable. Arrows show the main direction of work. The API sequence below expands the payment callback.

## 2. Does a checkout retry cause a second charge?

> Show the API sequence for order 42. The store submits POST /orders with a unique key K. A payment call times out, so the API returns 202 and a status URL. The store retries the same request. Reuse the pending order. Show a signed payment callback, duplicate delivery and an invalid signature. Queue shipping only once.

```mermaid
sequenceDiagram
    autonumber
    participant C as Storefront
    participant A as Orders API
    participant D as Orders DB
    participant P as Payment provider
    C->>A: POST /orders with key K
    A->>D: Claim K and store pending order
    D-->>A: Created order 42
    A->>P: Charge order 42 with key K
    Note over A,P: Reply times out. Charge status unknown.
    A-->>C: 202 Accepted, location /orders/42
    C->>A: Retry same POST with K
    A->>D: Look up K for this customer
    D-->>A: Existing order 42, pending
    A-->>C: 202 Accepted, same location
    P->>A: Payment webhook for order 42
    A->>A: Verify signature and event ID
    alt First valid success
        A->>D: Commit paid state and dispatch event together
        D-->>A: Committed
        A-->>P: 200 OK
    else Already processed
        A-->>P: 200 OK without another dispatch
    else Invalid signature
        A-->>P: 401 Unauthorized
    end
```

A timeout leaves payment unresolved. The second request finds order 42 by its original key and never calls the provider again. A valid success updates the order and records one event in the same transaction. The example assumes the database enforces uniqueness for each customer and request key and deduplicates callbacks atomically.

## 3. When can operations safely retry dispatch?

> Give the operations team a recovery procedure for a paid order that exhausted automatic retries. Pause retries and look up the carrier record. Reuse an existing shipment, escalate an uncertain result, or fix the error if no shipment exists. Replay once with the original dispatch key only when stock is reserved. Show who needs a notification and when to close the case.

```mermaid
flowchart TD
    Q["Paid order reaches dead letter queue"] --> H["Operations pauses automatic retries"]
    H --> D{"Carrier record for this order?"}
    D -->|Shipment exists| S["Record tracking number"]
    D -->|Unknown| E["Escalate to carrier support"]
    D -->|Confirmed absent| F["Fix dispatch error and check stock"]
    F --> G{"Stock reserved?"}
    G -->|No| B["Notify customer and hold order"]
    G -->|Yes| R["Replay once with original dispatch key"]
    R --> A{"Shipment confirmed?"}
    A -->|Yes| S
    A -->|No or timeout| E
    S --> C["Notify customer and close case"]
    classDef decision fill:#edf2f7,stroke:#475569,color:#0f172a
    classDef action fill:#dbeafe,stroke:#1d4ed8,color:#172554
    classDef hold fill:#fff1d6,stroke:#92400e,color:#78350f
    classDef done fill:#dcfce7,stroke:#166534,color:#14532d
    class D,G,A decision
    class Q,H,F,R,S action
    class E,B hold
    class C done
```

Blue marks work, gray marks decisions, amber marks unresolved cases and green marks closure. Only a confirmed absence and a stock reservation allow a replay. A missing reply goes to carrier support. This example assumes the carrier honors the dispatch key.

## Adapt the example

> Explain [process] to [audience] so they can decide [question]. It starts when [trigger]. [Owner] hands [item] to [next owner]. If [failure], follow [recovery rule]. Show what finishes the process and flag any missing details.

Mermaid appears directly in the conversation on supported clients. For an illustrated briefing, explicitly ask “Use ImageGen to show the dispatch recovery procedure as a training poster in chat.” For both outputs, ask for both. The ImageGen illustration is generated separately.

## Export a Mermaid diagram

Ask “Save this Mermaid diagram as a high-resolution JPG.” Diagram Studio renders the original source locally on white and encodes a JPEG. This requires a Mermaid renderer such as Mermaid CLI and an image encoder such as macOS sips or ImageMagick. Check the file opens and every label and arrow matches the original. Normal chat requests still use native Mermaid.

## Verification

Run each prompt. Expect a native Mermaid block matching the relationships shown above and no bitmap. Repeat with ImageGen only and expect an inline illustration. Check that an unknown shipment never leads directly to a replay.

## Changelog

- 0.7.0 — Edit module ports, reconnect wires, resize cards, and style text. Export either view as PNG.
- 0.6.0 — Add workflow cards in the sidebar, independent canvases, background groups, color and shape legends, local persistence and PNG export.
- 0.5.1 — Add a branching diagram icon for the marketplace and @ menu.
- 0.5.0 — Export native Mermaid to high-resolution JPG without generative redrawing.

- 0.4.0 — Native Mermaid in chat, explicit inline ImageGen and three checkout examples.

- 0.3.0 — Cloud architecture, API sequences, procedures and optional imagegen illustrations.

- 0.2.2 — Align portable and Codex manifests for local testing.

- 0.2.1 — Packages the author's local refinements for raw output, inline keys and rendered HTML fallback.
- 0.2.0 — Architecture, workflow and timeline modes in the original personal plugin.
