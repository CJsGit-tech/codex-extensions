# Data visualization

Start with the decision. What does one row represent? What should one mark represent? Check units, population, time window and baseline. Roll daily sales up to the monthly target’s level. Drilling into orders reveals actuals. Allocating the target to orders requires a separate rule.

Look for a report answering a similar question, even in another industry. What makes its chart work? Before sketching, compare plausible views on real values when available. What would each hide? A number or table may suffice.

## When the question or data changes

Use these published examples as starting points.

| Starting point | What changes the choice? |
| --- | --- |
| [Clinic arrivals](https://www.tableau.com/sites/default/files/whitepapers/advanced_analytics_whitepaper_0.pdf#page=4) by weekday and hour reveal peaks in a heatmap. | Compare wait times with raw dots for small groups, histograms for shape or box plots across clinics. Averages hide the tails. |
| [Supplier downtime](https://learn.microsoft.com/en-us/power-bi/create-reports/sample-supplier-quality) in a treemap shows concentration. | How many suppliers account for 80%? Try a [Pareto chart](https://help.tableau.com/current/pro/desktop/en-us/pareto.htm) with descending minutes and cumulative share of all eligible suppliers. |
| [Delivery locations](https://www.tableau.com/solutions/workbook/visualize-historic-data-estimate-cost-impact) on a map reveal geographic patterns. | To spot long, heavy routes, try a scatterplot of distance vs tonnage per route. For precise ranking use sorted bars. |
| [Procurement](https://learn.microsoft.com/en-us/power-bi/create-reports/sample-procurement#discount-by-month) compares monthly invoice totals and discount rates. | Do larger invoices get better discounts? Plot one point per invoice. Monthly totals cannot answer. |
| [Budget variance](https://learn.microsoft.com/en-us/power-bi/create-reports/sample-corporate-spend#learn-about-the-decomposition-tree) branches by region and department in a decomposition tree. | To reconcile plan to actual, bridge nonoverlapping signed amounts in a waterfall. Compare variance rates around zero instead of adding them. |

## Check what the records support

- **Events and snapshots.** Sum receipts by period in columns. Plot [stock balances](https://learn.microsoft.com/en-us/fabric/data-warehouse/dimensional-modeling-fact-tables) over time using comparable closing dates. Balances alone cannot recover gross inflows.
- **Intervals.** Start and end times support a [Gantt view](https://help.tableau.com/current/pro/desktop/en-us/buildexamples_gantt.htm) of overlapping work.
- **Journeys.** A hiring snapshot shows current queues. Conversion needs [stage history](https://support.greenhouse.io/hc/en-us/articles/204636795-Pipeline-history-and-pass-through-rates-report) and eligible entrants. Account for skipped and pending stages. For retention, try a heatmap by entry cohort and time since entry. Exclude cohorts too young for the interval and mark those cells as pending.
- **Rates.** Recompute from totals. 15/43 leads on count, 4/4 on share. Show eligibility beside a rate when nearby totals imply a different base. Distinguish percent change from percentage points.
- **Targets.** Try a bullet chart against a real target or a trend when none exists. A full track can imply 100% even if it only marks the largest value.

## Same data, different questions

Illustrative store revenue in thousands, complete months.

| Store | April | May | Change |
| --- | ---: | ---: | ---: |
| A | 100 | 110 | +10 |
| B | 50 | 70 | +20 |
| C | 45 | 30 | -15 |
| D | 5 | 10 | +5 |
| Total | 200 | 220 | +20 |

- May sales rank A, B, C, D. Exclude the total. C alone fell, by 15.
- B added most. The waterfall reconciles 200 + 10 + 20 − 15 + 5 = 220.
- D grew fastest at 100% from just 5. Growth from zero is undefined.
- Two endpoints support a slope chart. Finer history is needed to locate the start of C’s decline.

## Changing data

Keep selection and scales stable where meaningful. Animate only comparable marks with matching identities. Replace unrelated series directly. Never imply intermediate observations. For rapid updates, keep values readable and avoid repeated flashes.

## Verify the answer

1. Order by the decision. Can readers spot the largest shortfall or compare one column across groups? Keep a shared scale for absolute comparisons. Offer a focused view if subtle differences vanish.
2. Recompute independently. Trace a selection through marks, tooltips and details, then reset. Reconcile denominators, totals and displayed signs, including rounded zero. Try ties, missing periods and small groups.
3. Anchor magnitude bars at zero. Prefer consistent scales and separate panels for unlike units. Show uncertainty. Check labels against lines, reference marks and each other after filtering and resizing. Keep essential comparisons accessible without hover or color alone.
4. Try the last row and farthest column on mobile. Preserve identifying labels and a clear path to hidden records. Keep context when drilling down or resetting.
5. Report data, render and interaction checks separately. Disclose gaps. Never infer real results from mock data.

[Tableau chart selection](https://help.tableau.com/current/pro/desktop/en-us/what_chart_example.htm) · [Power BI visualization guide](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-decision-guide)
