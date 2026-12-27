# DeepResearch in practice

[繁體中文](runs.zh-TW.md)

[All examples](../README.md) · [How DeepResearch works](../../docs/workflows.md#deepresearch) · [Plugin guide](../../plugins/deep-research/)

Type `@`, choose **DeepResearch** and paste one request. These short English runs use only the fictional data in each prompt. Each follow-up shows how the evidence changed the initial question.

## Check a return rate

```text
January had 4 returns on 100 shipments, February 6 on 200. Did quality slip? Reply briefly in English.
```

**Outline** · Compare counts, then test whether shipment volume reverses the trend.

**Follow-up** · Shipments doubled while returns rose by half. Do the return counts cover the same amount of time after shipment for both months?

**Answer**

> The observed ratio fell one percentage point, from 4/100 (4%) to 6/200 (3%). These figures alone cannot establish a change in quality. Compare returns within the same window, such as 30 days after each shipment.

## Reconcile two survey headlines

```text
A poll of 100 got 60 yes, 20 no and 20 skips. Is support 60% or 75%? Explain in English in two lines.
```

**Outline** · Check that the responses add up and identify which denominator produces each headline.

**Follow-up** · All 100 people are accounted for. What happens if the 20 people who skipped the question are excluded?

**Answer**

> 60% of everyone polled said yes (60/100).
>
> 75% of people who answered the question said yes (60/80).

## Find a shared dependency

```text
Shop needs Pay and Search. Pay needs Auth. Chat needs Auth. If Auth fails, what breaks? Map it briefly in English.
```

**Outline** · Trace direct dependencies, then check whether a second hop changes the list of affected services.

**Follow-up** · Pay and Chat both depend on Auth. Which service would lose a required dependency if Pay went down?

**Answer**

> Each arrow means “requires.” Using the supplied snapshot and assuming no fallback, **Pay and Chat** fail directly. **Shop** fails through Pay. The prompt gives no reason to predict a Search outage.

```plain
Shop → Pay → Auth
Shop → Search
Chat → Auth
```

The first fact to check in a real outage is whether Pay can keep processing requests while Auth is unavailable. That would change the prediction for Shop.
