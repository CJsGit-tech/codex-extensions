# Ambition · 0.1.0

Turn a rough request into a prompt you can review before execution. Requires a Codex client with skills. [Install from GitHub or a local clone](../../docs/installation/).

## Demo and acceptance test

```text
$ambition Help me make an order dashboard. Use only the CSV I provide.
```

**Example question** — Should the team decide which orders to expedite or how much inventory to buy? I recommend the first if the file contains deadlines but lacks stock history.

**Reply** — Expedite late orders. No external services.

**Illustrative output**

```text
Design a dashboard for dispatchers using only the supplied CSV.
Show overdue, unshipped orders first. Verify deadline and shipment
fields before classifying orders. Flag missing data separately.
Reconcile the displayed counts against the input. Use no external services.
```

In a fresh chat check that questions surface meaningful choices, stay within five per round, and respect the data restriction. The final prompt should stand alone. No dashboard should be built.

## Changelog

- 0.1.0 — First public package. Covers Altitude, Depth, Range, Speed and Environment.
