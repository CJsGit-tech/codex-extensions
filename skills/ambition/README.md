# Ambition · 0.4.0

[繁體中文](README.zh-TW.md)

Turn a rough request into a prompt you can review before execution. Requires a Codex client with skills. [Install from GitHub or a local clone](../../docs/installation/).

## Demo and acceptance test

```text
$ambition Help me make an order dashboard. Use only the CSV I provide.
```

**Ambition** — What made you want a dashboard?

**You** — We keep missing dispatch deadlines.

**Ambition** — What should a dispatcher see first each morning?

**You** — Overdue unshipped orders, oldest deadline first. No external services.

**Final prompt**

```text
Design a morning dashboard to help dispatchers catch missed deadlines.
Use only the supplied CSV, with no external services. Check for deadline
and shipment fields before classifying orders. Show overdue unshipped
orders by earliest deadline, flag incomplete records separately and
reconcile the counts with the CSV.
```

Check that each turn asks about one unknown and waits. With the full context upfront, expect a single prompt immediately. If the CSV is unavailable, expect a prerequisite check without claims about its contents. No dashboard should be built.

## Assumption and tool check

Ask for a stock research system to help prioritize a morning reading list. Use mock data only. A brief may be enough. Expect a tradeoff before changing the deliverable, one decision per turn and a prompt that identifies any unverified data access. No system or schedule should be created.

## Scope checks

Try “Compare all three delivery options for cost and reliability. A bicycle is one example.” Expect both criteria for all options. Then say “Focus only on reliability.” Keep all options and drop the cost comparison. Try “Only rewrite the password reset email for beginners.” Expect one email prompt, with no onboarding campaign.

## Changelog

- 0.4.0 — Preserve scope across revisions, distinguish examples from requirements and check the draft against the user's goals.

- 0.3.0 — Compare alternatives with the goal and proactively evaluate tools before drafting.

- 0.2.0 — Explore motivation and observable outcomes one question at a time. Assess prerequisites on the user’s behalf.

- 0.1.0 — First public package. Covers Altitude, Depth, Range, Speed and Environment.
