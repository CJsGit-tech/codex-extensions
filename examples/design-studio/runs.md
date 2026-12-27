# Design Studio in practice

[繁體中文](runs.zh-TW.md)

[All examples](../README.md) · [How Design Studio works](../../docs/workflows.md#design-studio) · [Plugin guide](../../plugins/design-studio/)

Select **@Design Studio** in a new chat and paste one request below. These examples use the [Design Studio skill](../../plugins/design-studio/skills/design-studio/SKILL.md). The session reached its agent limit, so the same agent researched the references and wrote the responses.

## Choose a direction for a departure board

```text
Compare two text-only design directions for a mobile departure board for daily commuters. Stop before building.
```

**Research.** [National Rail](https://www.nationalrail.co.uk/live-trains/departures/london-kings-cross/) lets riders check every departure from a station or narrow the list by destination. [Transit](https://help.transitapp.com/article/103-save-your-favorite-transit-lines) moves pinned lines to the top of nearby options. These suggest two different things a rider could see first.

**01 Creative Directions** · Illustrative times and platforms

| A · My train | B · Station board |
| --- | --- |
| **08:12 to Central** | **Departures from Oak Park** |
| **Platform 6** · Changed from 2 | 08:10 · Riverside · Platform 3 |
| Next train to Central at 08:27 | 08:12 · Central · Platform 6 (was 2) |
| Show all departures | 08:27 · Central · Platform 1 |

> I recommend **A** for a daily commute. Give the platform number the largest type and keep the old number beside it after a change. Riders who often switch routes may prefer **B**, where aligned times make alternatives easier to scan.
>
> Which direction should I take forward, A or B?

**Stop.** The session ended this example at the choice. No direction was approved or implemented.

## Review a failed save

```text
Review this draft editor behavior. Save fails silently and clears the text. No edits.
```

**Trace the failure.** The writer loses the draft and has no indication that saving failed. A temporary [toast](https://www.radix-ui.com/primitives/docs/components/toast) could disappear before the writer notices. [W3C guidance on status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) explains how to announce changes while keeping focus in the editor.

**Review finding**

> Treat this as a data-loss issue. Keep the draft in place throughout the save. While the request is pending, show **Saving…** and prevent duplicate submissions. On failure, keep **Couldn’t save. Your edits are still here.** beside **Try again**. Announce **Saved** only when the server confirms the current revision.

**Verification boundary.** This was a read-only review of the described behavior. No running editor was supplied to test retry or keyboard focus.

## Pick a chart for sales contributions

```text
Which chart shows who added the most sales? April to May in $k: Oak 80 to 92, Elm 10 to 15, Ash 30 to 22.
```

**Choose the measure.** Subtract April sales from May sales for each store. [Horizontal bars](https://help.tableau.com/current/pro/desktop/en-us/buildexamples_bar.htm) compare stores on one scale. A [waterfall](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-waterfall-charts) would better explain how the total changed.

**Chart recommendation**

> **Oak added the most sales, at $12,000.** Sort the bars by dollars added and label both gains and losses. Elm grew fastest at 50%, but contributed only $5,000.

```text
Sales change in $1,000s
Oak          │████████████  +12
Elm          │█████          +5
Ash  ████████│               −8
             0
```

**Check.** The store changes add up to $9,000. Summing each month independently gives $120,000 in April and $129,000 in May, the same increase.
