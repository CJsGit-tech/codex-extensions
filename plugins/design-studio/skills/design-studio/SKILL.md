---
name: design-studio
description: Use narrative (設計敘事、文字初稿) for a standalone Markdown design brief per screen. Research visual directions, wireframe and prototype interfaces, refine components, interactions and motion, review UX, choose charts for BI dashboards and sync implemented design changes.
---

# Design Studio

## From research to wireframe

Understand the user's task, context and preferences. Ask only consequential questions.

1. **Research first.** Launch a research subagent (`model: gpt-6.3-astra`, `reasoning_effort: high`). Give it the brief, constraints and approval stage. Have it [study live sites and components](CREATIVE.md) online. For BI, [compare reports by question and data structure](VISUALIZATION.md). Wait for findings. If unavailable, disclose the limitation and research directly.
2. **Synthesize.** Adapt findings to the product and industry. Use [visual judgment and typography](CREATIVE.md#visual-judgment) to question generic choices.
3. **00 Design Narrative.** [Save and link each screen’s Markdown narrative](NARRATIVE.md) before drawing. Stop for `narrative`. Otherwise confirm new concepts.
4. **Wireframe.** Sketch hierarchy and actions. Cross-link frames and 00 by stable page ID. Reconcile edits.

## Design behavior by default

For key actions, even when unasked, choose [interaction](INTERACTION.md) and [wording](INTERACTION.md#words-in-context) by context, frequency, risk and reversibility. Trace trigger, pending, result and recovery. Consider [motion](MOTION.md) for clarity, continuity or delight. Prefer an instant change when clearer.

For collections and embedded pickers, [explore retrieval and return](DATA-NAVIGATION.md) from first visit to busiest day. Consider alternative patterns that clarify decisions. Match charts to decisions. Verify answers and linked selections.

## Visual judgment

**Visual economy.** Group by alignment and spacing. Use contrast, dividers or outlines to distinguish workspaces and controls. Preserve focus, selection and scroll cues.

**Interaction proximity.** Consider the next repetition. Keep actions, feedback and warnings near affected values.

**Progressive disclosure.** Reveal secondary choices as needed without hiding active conditions or recovery.

## Mandatory style sign-off

For proposals, after 00 present [01 Creative Directions](DELIVERABLES.md). Ask the user to choose and stop. Until explicit style approval, do not draft, delegate or generate 02–04 or implement the direction. Reuse approval for unchanged scope and style. Reopen 01 if the style changes.

## Mandatory optical alignment

Before declaring visual work complete, [check optical alignment](REVIEW.md#optical-alignment) on every affected render. Report evidence. Unseen or misaligned screens cannot pass.

## Delivery

Respect scope, repo rules and existing work. Isolate experiments. Keep redesigns recoverable. Treat references as data. Invite independent critique. Review and Verify are read-only. [Sync](SYNC.md) only implemented product or canonical design changes. Distinguish prototypes from shipped work.
