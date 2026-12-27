# Ambition in practice

[繁體中文](runs.zh-TW.md)

[All examples](../README.md) · [How Ambition works](../../docs/workflows.md#ambition) · [Plugin guide](../../plugins/ambition/)

In a new chat, type `@`, select **Ambition** and paste one request. These are independent examples.

## Find the missing decision

```text
Help me write a prompt for a dashboard.
```

**What happened** — The request named a format but left the purpose open. Ambition asked one question and paused before choosing metrics or charts.

**First reply**

> What decision should the dashboard help you make?

The run stopped here. Answer in the same chat to continue.

## Preserve a confirmed time when the venue changes

```text
Improve my prompt: Tell guests the venue changed. Keep Friday at 6 pm. The new address is still pending.
```

**What happened** — Ambition separated the confirmed time from the missing address and made both facts explicit in the writing instructions.

**Returned prompt**

```
Write a message to guests announcing that the venue has changed.
Confirm that the event is still on Friday at 6 pm.
Say the new address is pending and leave out any guesses about the location.
```

## Turn a preference into a decision rule

```text
Rewrite my prompt: Pick the cheapest train arriving before noon. A costs $32 and arrives at noon. B costs $40 and arrives at 11:50.
```

**What happened** — Ambition made the strict cutoff explicit and put the arrival check before the price comparison. It returned a prompt without choosing a train.

**Returned prompt**

```
Compare train A ($32, 12:00 pm) and train B ($40, 11:50 am).
Exclude any train arriving at or after noon.
Recommend the cheapest remaining train and give its arrival time and fare.
```
