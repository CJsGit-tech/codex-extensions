# Diagram Studio · 0.2.1

Convert notes into Mermaid architecture diagrams, workflows or timelines. You can request SVG or HTML. Requires Codex with plugin support. A Mermaid viewer is useful for previewing the source.

[Register this marketplace](../../docs/installation/), then run `codex plugin add diagram-studio@codex-extensions`. Start a new chat.

## Demo and acceptance test

```text
$diagram-studio Draw a Mermaid workflow. A shopper orders an item.
If it is in stock, reserve it. Otherwise create a backorder.
```

Example output:

```mermaid
flowchart LR
    A[Shopper orders item] --> B{In stock?}
    B -->|Yes| C[Reserve item]
    B -->|No| D[Create backorder]
    classDef client fill:#dbeafe,stroke:#1e40af,color:#111827
    classDef decision fill:#f1f5f9,stroke:#334155,color:#111827
    classDef action fill:#dcfce7,stroke:#166534,color:#111827
    class A client
    class B decision
    class C,D action
```

Blue = customer action. Gray = decision. Green = fulfillment action.

Verify both branches, a readable key and no invented payment service. Repeat with “raw Mermaid only” and check that the result has no Markdown fences or surrounding prose.

## Changelog

- 0.2.1 — Packages the author's local refinements for raw output, inline keys and rendered HTML fallback.
- 0.2.0 — Architecture, workflow and timeline modes in the original personal plugin.
