# Review and verification

Review and Verify use non-mutating inspection only. Report observations and gaps. A finding grants no permission to edit.

For screens, match each frame to its 00 page ID. Check both links, reading order, visual emphasis and interaction against the text. Report missing pages or drift without writing files.

## Optical alignment

Before signing off a wireframe, preview, prototype or UI change, inspect the latest render of each affected screen at the sizes and states in scope. Check shared edges and column guides across the page, then compare visible glyphs, baselines, icon weight and surrounding whitespace at actual size. Equal box coordinates alone cannot establish visual balance. Preserve hit areas when correcting a glyph.

Report **視覺對齊** in the handoff with the page or component, the view inspected and a concrete observation. Group identical results. Use the most restrictive outstanding result for completion.

- **通過 / Passed** — The current renders show balanced alignment across the requested scope.
- **待修 / Needs correction** — Identify the visible offset. When edits are authorized, fix it, render again and recheck affected states. In read-only review, report it and stop.
- **待驗 / Pending** — Identify missing renders, sizes or states. Never infer a pass from prose, code, an earlier revision or style approval.

Only Passed permits a visual completion claim. A text draft or review can be delivered independently. Do not draw new screens to clear a pending check in narrative-only mode.

## Review the interaction as a whole

- **Visual economy.** Imagine removing each outline or container. What meaning or affordance would be lost? Check that quiet controls are still discoverable by touch and keyboard.
- **Interaction proximity.** Repeat the core task from the start, middle and end of the content. Can people see the relevant state, act and continue without hunting or unnecessary travel?
- **Progressive disclosure.** Inspect the closed, open and applied states. Can people predict where to look, see what remains in effect and undo a choice without losing context?

## Look at two scales

- **Whole page.** Zoom out and imagine the frames and shadows removed. Is the focal point still clear? Adjust proportion, spacing and alignment before adding dividers. Compare wide and narrow layouts for hierarchy, cropping and contrast.
- **Components.** At actual size, compare neighboring controls across resting, hover, focus, selected and disabled states as applicable. Align visible shapes, balance icon strokes against type and keep hit areas generous. Watch for jumps, cramped padding and inconsistent corners.
- **Dropdowns.** Compare trigger and menu edges, row spacing, the longest value and the selection indicator. Check placement near the viewport edge, keyboard dismissal and touch.
- **Affordance.** Can people tell decoration from controls? Remove redundant captions and decorative arrows. Name icon controls. Make tooltips available on hover and focus, with a touch equivalent and keyboard dismissal.

## Exercise the design

For collections, [test a real retrieval task at scale](DATA-NAVIGATION.md#try-to-lose-your-place). Check which records actually match, where selection applies and what survives a return. Use the same lens on embedded lists.

Compare samples with applied results under like conditions. Trace a selection through preview, cancellation and completion. Check recovery, keyboard access, motion and [chart accuracy](VISUALIZATION.md#verify-the-answer).

Exercise a key action twice quickly, then interrupt it. Check for duplicate effects, stale feedback, focus loss and jumps. Try failure and retry. With reduced motion, verify the same outcome remains obvious. A still image cannot verify timing or responsiveness.

For blind critique, share the brief and renders only. Withhold the skill, rationale and expected answer. Distinguish visual evidence from untested behavior. Retest authorized changes.

## Read the screen in context

Would a different product fit here unchanged? Revisit [the visual choices and type](CREATIVE.md#visual-judgment) with real content at the intended size. Follow [the wording](INTERACTION.md#words-in-context) from the action to its result. When suggesting changes, explain the effect on the reader and respect deliberate choices in the brief.
