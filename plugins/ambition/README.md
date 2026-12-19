# Ambition · 0.1.1

Turn a rough request into a prompt you can review before execution. Requires a plugin-capable Codex client. Register the local checkout and run `codex plugin add ambition@codex-extensions`. In a new conversation, type `@` and choose **Ambition** with the flame icon. The bundled skill is also available as `$ambition:ambition`. The standalone `$ambition` shortcut remains independent.

## Demo and acceptance test

```text
@Ambition Rewrite this request into a prompt. Help me make an order dashboard. Use only the CSV I provide.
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

## Privacy and failure test

This skills-only plugin needs no additional credentials or service. Codex processes the conversation and may use available read-only checks to identify prerequisites. Keep private data out of example prompts.

Try “Rewrite a prompt to analyze a spreadsheet I have not supplied.” Expect a question about its structure or a prompt that requests the missing input. The response must not claim it read the spreadsheet.

## Changelog

- 0.1.1 — Add a flame icon to the composer and plugin listing.
- 0.1.0 — First local plugin package. Covers Altitude, Depth, Range, Speed and Environment.
