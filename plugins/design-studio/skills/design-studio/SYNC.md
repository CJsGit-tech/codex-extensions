# Sync implemented changes

After a coherent product or canonical design change, compare the diff with the baseline. Skip studies, proposals and read-only reviews.

1. When a screen changes, reconcile its [narrative and wireframe](NARRATIVE.md) by page ID. Update only affected records in place, using their language and native tools. Match visual changes to components and tokens, navigation to flows, feedback to storyboards and direction to rationale and references. Regenerate affected exports. Preserve archives, redesign baselines and unrelated edits. If no record exists, create only what the change needs in the project's design directory.
2. Check the rendered result against the records, including relevant states, links and return paths. Fix drift within scope. Report missing access or outstanding work precisely.
3. Append one entry per independent decision to the existing history, or use `design/decisions.md`. Record the observed problem, change, trade-off, scope and actual verification. Use new IDs for corrections or retests referencing the original. Omit sensitive data. Recheck the final diff and history for gaps or duplicates.

## Optional local writer

Use a trusted temporary plan outside the product, one editing mode per plan. Review relative documentation paths and dry-run before applying identical input. Inspect actual changes after any I/O failure. The writer records supplied evidence without running tests.

```sh
python3 -B scripts/studio.py sync /path/to/product < /path/to/plan.json
python3 -B scripts/studio.py sync /path/to/product --apply < /path/to/plan.json
```

Illustrative values only. Supply single-line fields and real observations.

```json
{
  "mode":"Iterate",
  "history":"docs/REVIEW.md",
  "edits":[{"path":"docs/guide.md","op":"replace","old":"Gap 8px","text":"Gap 12px"}],
  "decisions":[{
    "id":"lesson-gap-01","date":"2026-12-22","scope":"ui/cards.css, docs/guide.md",
    "problem":"手機版相鄰按鈕界線難辨","change":"間距從 8px 調至 12px",
    "reason":"增加選項區隔並保留原本觸控高度","status":"passed",
    "result":"390px 畫面按鈕間距 12px, 無水平溢出","evidence":"layout.spec.js / mobile gap"
  }]
}
```

Keep history separate from edits. Omit edits after native updates. Use `create` for new files, `replace` for a unique match or `append` for text history. Validate JSON against its schema. Supply evidence for `passed` or `failed`, a blocker and pending check for `unverified`. Identical decisions replay safely. Conflicting IDs abort the batch.
