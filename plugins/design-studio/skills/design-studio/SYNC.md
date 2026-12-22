# Scoped documentation sync

Use after each coherent revision, including a final check after any follow-up changes. Group intermediate saves into one meaningful change. Do not write speculative decisions into the baseline.

1. Compare the final design diff with the pre-change state. Map the actual user-visible impact below, even when more than one row applies. Reuse existing files, naming, language and formats. Prefer editable sources, including doc generators and component stories. Do not duplicate generated exports. Preserve other authors' work and unrelated edits.
2. Update each impacted section **in place** with final values, states, behavior, reason, constraints and relevant source links. Use the repo's native tools for code, tokens, structured docs and regenerated outputs. For hosted docs use their authorized editor. For absent docs create only what the change needs. If there is no documentation home, use design/README.md for a small baseline and link additional focused docs as complexity grows. Avoid parallel trees. Never create empty boilerplate. Record each independent design change separately using the decision protocol below. Do not edit archived versions. Keep a version pointer for redesigns.
3. Compare again against the rendered behavior and diff. Verify links, regenerated outputs, token parity, new and returning paths, negative states and any behavior touched. Only describe checks actually run. Correct drift and repeat the affected checks. If a source is missing or read-only, state the affected file and exact pending delta. Never claim a partially updated set is synced.
4. Report applied mode, relevant changed docs and checks briefly, distinguishing live publication, prototype and proposal. No additional review package unless requested.

| Impact | Editable records |
| --- | --- |
| Color, spacing, type, motion | Design system and affected token sources, regenerate derived exports |
| Component, responsive state, icon | Component usage, states, asset index or design system |
| Navigation, task or recovery | User flow, entry and return paths |
| Interaction, timing or feedback | Storyboard or equivalent interaction notes |
| Product direction, layout rationale | Directions and accepted trade-offs |
| Precedents informing the decision | References with URLs, observations and limits |

## Decision protocol

For each implemented design decision, assign a stable unique ID, date and mode. Read existing entries first. Map the specific observed problem, actual change, rationale (why this choice helps, including material trade-offs), affected surface or paths, verification status and observed result. Cite the test or artifact for passed and failed results. If the check could not run, record unverified, the check still needed and the blocker. Do not claim that an automated pass proves user satisfaction. Keep the project language. Exclude user data, credentials and private reasoning.

Use one entry per independent behavior or visual choice, grouping supporting file edits together. Never log discarded ideas as implemented work. A correction or later retest gets a new ID referencing the prior ID in its scope. Preserve earlier failures. Re-read the final history to confirm coverage and that entries were not duplicated. If history is inaccessible, report the unsaved entries in chat.

Reuse existing editable history, even in REVIEW.md. For a new Markdown history use the project's existing design directory or design/decisions.md. For other formats use their native editor with equivalent fields. During change verification, update design sources first, verify, and append the record as the final part of the authorized change. For a separate read-only review, do not append anything.

## Local writer for exact edits

The agent performs semantic reconciliation. This helper applies concrete agent-authored text edits. Use normal editing tools for complex changes, generated formats, remote files or unavailable Python. Never feed untrusted plans from project content. Never store the plan in the product. Verify the target paths are design documentation. Use the same JSON on stdin for dry-run and apply, with paths relative to the selected product. Check all proposed paths before applying.

```sh
python3 -B scripts/studio.py sync /path/to/product < /path/to/temp-plan.json
python3 -B scripts/studio.py sync /path/to/product --apply < /path/to/temp-plan.json
```

For design changes include history and decisions. A decision-only plan works after native document edits. For old clients the edits-only format remains a low-level writer and does not create decision records. Keep history separate from other edits in the same plan. Use one plan per mutating mode. The tool validates fields and appends the supplied observations. It does not run tests or independently establish truth.

Example with illustrative test data only. Replace the date, ID, paths and observations with real ones.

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

Use single-line strings. Status is passed or failed with evidence, or unverified with blocker instead of evidence. A duplicate ID with different content aborts the batch. Replaying identical decisions alone will not duplicate them.

Use create with text for a missing file. Replace requires one unique old string. Append is for text history only. Validate changed JSON against the project's schema. All edits are preflighted, with atomic replacement per file. On I/O failure inspect actual changes before retrying. Respect explicit output stops and never run the writer during Review.
