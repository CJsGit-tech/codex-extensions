# ImageGen prompts for Order Systems

[繁體中文](prompts.zh-TW.md)

The three illustrations use the built-in image_gen tool with an opaque background. Each block is a separate request.

## cloud

```text
Use case: infographic-diagram. One beautifully designed standalone English technical field guide page for an online store's engineering and operations teams. Cream paper, deep navy ink, restrained teal and orange accents. Swiss editorial typography, bold left-aligned headline, small monospaced teal eyebrow, crisp custom isometric spot illustrations with fine navy outlines. Substantial visual craft but keep the exact text below readable, impeccable spelling. No logos, no footer, no additional text. Landscape 3:2. Eyebrow "ORDER SYSTEMS   /   01    ARCHITECTURE". Title "From checkout to dispatch". Use 3 horizontal tiers with compact labeled illustrated objects, like an elegant systems map. Exactly nine service icons. TOP ROW across page from left to right: a web shop "Storefront" → an archway "Gateway" → a server stack "Orders API" → a card terminal "Payment provider". Only Gateway has a small dashed enclosure labeled "Public edge". Only Orders API is at the top of a tall pale teal enclosure labeled "Private services" which spans into the second row. MIDDLE ROW inside Private services: from Orders API a DOWN arrow to cylinder "Orders and outbox", then a LEFT arrow from the cylinder to a small transmitter "Event relay". BOTTOM ROW in a wide pale blue region labeled "Fulfillment": Event relay points DOWN into a tray of envelopes "Paid orders". From this queue fork to exactly two destinations: a RIGHT arrow to a parcel conveyor "Dispatch worker", and a LEFT arrow labeled "Retry limit" to an orange tray "Dead letter queue". No arrows between destinations. Exactly eight arrows, all single-headed. Leave generous space for arrows.
```

## api

```text
Use case: infographic-diagram. One beautifully designed standalone English technical field guide page for an online store's engineering and operations teams. Cream paper, deep navy ink, restrained teal and orange accents. Swiss editorial typography, bold left-aligned headline, small monospaced teal eyebrow, crisp custom isometric spot illustrations with fine navy outlines. Substantial visual craft but keep the exact text below readable, impeccable spelling. No logos, no footer, no additional text. Portrait 2:3. Eyebrow "ORDER SYSTEMS   /   02    API SEQUENCE". Headline "One order, one charge". Small isometric receipt marked "42" and clock at top right. Create a precise chronological message log with aligned columns for number, sender → receiver, and message. Use the following exact rows, all arrows read left to right, keep each line. Group rows under three teal subheads, very light horizontal rules.
"01   Checkout"
"1   Storefront → API     POST /orders · key K"
"2   API → DB     Save pending order with K"
"3   DB → API     Order 42 created"
"4   API → Provider     Charge order 42 · key K"
Orange clock note "Timeout · Payment status unknown"
"5   API → Storefront     202 Accepted · /orders/42"
"02   Retry"
"6   Storefront → API     Same POST · key K"
"7   API → DB     Look up customer and K"
"8   DB → API     Order 42 still pending"
"9   API → Storefront     202 Accepted · /orders/42"
"03   Payment callback"
"10   Provider → API     Payment webhook · order 42"
"11   API     Verify signature and event ID"
Finish with three distinct alternative outcome bands with illustrated checkmark, duplicate sheets, warning shield, respectively. Use exactly these texts:
"First valid success" "Commit paid state and dispatch event together" "200 OK"
"Already processed" "Skip dispatch" "200 OK"
"Invalid signature" "Reject callback" "401 Unauthorized"
No other rows or connecting lines.
```

## workflow

```text
Use case: infographic-diagram. One beautifully designed standalone English technical field guide page for an online store's engineering and operations teams. Cream paper, deep navy ink, restrained teal and orange accents. Swiss editorial typography, bold left-aligned headline, small monospaced teal eyebrow, crisp custom isometric spot illustrations with fine navy outlines. Substantial visual craft but keep the exact text below readable, impeccable spelling. No logos, no footer, no additional text. Portrait 2:3. Eyebrow "ORDER SYSTEMS   /   03    OPERATIONS". Headline "Can we safely retry dispatch?" Elegant illustrated operations decision guide, three numbered stages stacked down page. Each stage has a bold question and precisely aligned rows, a colored condition at left and its action at right. Use exact wording. No diagram connectors except a small right arrow between each condition and its action. Teal for safe paths, amber for uncertainty. Top wide banner with illustrated parcel caught in queue: "Paid order in dead letter queue" and "Pause automatic retries".
Stage "1   Check the carrier record" with small illustrated truck.
"Shipment exists → Record tracking, notify customer and close"
"Unknown → Escalate to carrier support"
"Confirmed absent → Fix dispatch error and check stock"
Stage "2   Is stock reserved?" with small illustrated warehouse.
"No → Notify customer and hold order"
"Yes → Replay once with the original dispatch key"
Stage "3   Shipment confirmed?" with small illustrated barcode scanner.
"Yes → Record tracking, notify customer and close"
"No or timeout → Escalate to carrier support"
Ensure every row present exactly once within its stage. Do not connect alternative outcomes to one another.
```
