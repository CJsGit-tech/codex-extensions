# Order Systems · ImageGen illustrations

[繁體中文](README.zh-TW.md)

[Native Mermaid diagrams](../README.md) · [Exact generation prompts](prompts.md)

Use these illustrated summaries for onboarding or a team briefing. To create a similar illustration, select @Diagram Studio, describe your system and explicitly request ImageGen in chat.

## 01 · From checkout to dispatch

![Storefront calls the gateway and Orders API. The API contacts the payment provider and records order events. A queue routes work to dispatch or a dead letter queue.](cloud.png)

The arrow leaving Private services represents the **Event relay** publishing to Paid orders. An order can be paid while dispatch is still waiting. Only messages that exhaust retries move to the dead letter queue. [Architecture source](../cloud.mmd)

## 02 · One order, one charge

![An eleven-step message log shows checkout, a timeout, a retry with the same key and three alternative payment callback outcomes.](api.png)

Compare steps 4 and 7. The first request calls the provider. The retry looks up the same customer and key in the database. The three outcomes below step 11 are alternatives. The API acknowledges a first success only after the database commits. [Sequence source](../api.mmd)

## 03 · Can we safely retry dispatch?

![Operations checks the carrier before replaying a failed shipment. Existing shipments close the case and uncertain ones go to carrier support.](workflow.png)

Continue to stage 2 only after confirming that no shipment exists. Continue to stage 3 only after a single replay using the original dispatch key. A timeout goes to carrier support. [Procedure source](../workflow.mmd)
