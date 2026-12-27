# Task Progress · Three checkout tests

[繁體中文](README.zh-TW.md)

Run from the repository root with Python 3.10+.

```sh
python3 -B examples/task-progress/test_examples.py
```

Each test copies the plugin to a temporary directory and uses a fresh MCP process for every request. The command tests the local state and panel data. It cannot display the Desktop card.

| Example | Input | Expected result |
| --- | --- | --- |
| Order total | Two items at 120 TWD and one at 180 TWD | 420 TWD and three completed steps |
| Stock reservation | Need 3, have 2, request recheck twice, replenish to 5 | Failed check, one queued request, then a pass and an empty queue |
| Session isolation | Open a second chat identity, then resume the first | Empty second chat and the original checklist still on Verify |

For a live trial, select **@Task Progress** in Desktop and ask it to run these tests one at a time with an embedded checklist. Confirm the same view updates as each test finishes and shows three completed steps. Run the same request without a mention in a fresh chat to test automatic activation separately.

## Panel layout

Local render with sample data. The right column lists distinct check types. Expand a task for details.

![Checkout plan with check types](compact.png)
