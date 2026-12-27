# Diagram Studio in practice

[繁體中文](runs.zh-TW.md)

[All examples](../README.md) · [How Diagram Studio works](../../docs/workflows.md#diagram-studio) · [Plugin guide](../../plugins/diagram-studio/)

Select **@Diagram Studio** in a new chat. Paste one request below. Each result is editable Mermaid. You can change a rule in the chat and ask for a revised diagram.

## Decide whether to borrow a book or place a hold

```text
Map library checkout. Borrow the book if available, otherwise place a hold.
```

**Stages** — Identify the availability check, turn it into a decision and label both exits.

```mermaid
flowchart TD
    A["Start checkout"]:::input --> B{"Book available?"}:::decision
    B -->|Yes| C(["Borrow the book"]):::action
    B -->|No| D(["Place a hold"]):::action
    classDef input fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef decision fill:#f1f4f8,stroke:#475569,color:#172536
    classDef action fill:#e6f6ec,stroke:#246342,color:#123b28
```

Blue marks the start, gray marks the decision and green marks the two possible actions. Only the **No** branch places a hold.

## Trace one upload retry

```text
Show an app uploading to an API, getting 503, retrying once and getting 201.
```

**Stages** — Put the app and API in call order, pair each request with its response and limit the retry to one attempt.

```mermaid
sequenceDiagram
    participant App
    participant API
    App->>API: Upload
    API-->>App: 503 Service Unavailable
    loop One retry
        App->>API: Upload again
        API-->>App: 201 Created
    end
```

Solid arrows are requests. Dashed arrows are replies. The second upload succeeds.

## Put a release on a timeline

```text
Draw a release timeline. Monday freeze, Tuesday QA, Friday launch.
```

**Stages** — Extract the three weekdays, match each to its milestone and arrange the milestones in weekday order.

```mermaid
timeline
    title Release week
    Monday : Freeze
    Tuesday : QA
    Friday : Launch
```

Read left to right. The spacing shows event order. The prompt leaves the duration of QA open.
