# Task Progress in practice

[繁體中文](runs.zh-TW.md)

[All examples](../README.md) · [How Task Progress works](../../docs/workflows.md#task-progress) · [Plugin guide](../../plugins/task-progress/)

Open this repository in Codex, select **@Task Progress** and paste one request. Each example uses the [checkout tests](test_examples.py) with Python 3.10+ and a temporary profile. The results below summarize actual MCP server responses. The tests exercise the panel data without opening Codex Desktop or changing a real order.

## Verify an order total

```text
Run the order example and check whether two items at 120 TWD and one at 180 total 420 TWD.
```

1. **Read** the quantities and unit prices.
2. **Verify** the calculation. The test computes `2 × 120 + 1 × 180 = 420` and records `420 TWD` as evidence.
3. **Report** the result. All three steps passed.

```text
Order total
Read    passed
Verify  passed    420 TWD
Report  passed
```

## Recover from a failed stock check

```text
Run the stock example. Queue two rechecks for a shortfall, then restock and check again.
```

The order needs three units. The test requests a recheck twice for the same failed check, then raises the stock count and records fresh evidence.

| Stage | Stock check | Queued requests | Verify step |
| --- | --- | ---: | --- |
| First count | failed · 2 in stock | 0 | failed |
| Two recheck requests | failed · 2 in stock | 1 | failed |
| After restocking | passed · 5 in stock | 0 | running |

The duplicate requests produced one queue entry. The example ends when the individual check passes. The enclosing Verify step still needs its own completion record, and Report remains pending.

## Check what another chat can see

```text
Run the session isolation example. Does a second chat see the first chat’s order?
```

1. Start **Store-only order** in the first test chat and leave Verify running.
2. Read the panel with a second test identity. It returns an empty plan list.
3. Read the original panel again. Its checklist retains all three step states.

```text
Second chat    plans = []
First chat     Store-only order
               Read passed · Verify running · Report pending
```

---

To reproduce all three runs from the repository root, use the following command. Each test passes when the observed behavior matches the scenario, including the deliberate stock failure.

```sh
python3 -B examples/task-progress/test_examples.py
```

```text
test_1_order (__main__.Examples.test_1_order) ... ok
test_2_stock (__main__.Examples.test_2_stock) ... ok
test_3_sessions (__main__.Examples.test_3_sessions) ... ok
```
