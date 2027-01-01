# Design Studio · 1.0.0

[繁體中文](README.zh-TW.md)

Explore art direction, prototype, review and refine digital experiences. Start with a blank canvas or existing work. Use Codex with plugin support. Optional local discovery and document updates require Python 3.9+ with the standard library. No hooks, MCP server or credentials are bundled.

[Try three prompts](../../examples/design-studio/runs.md) · [View the execution flow](../../docs/workflows.md#design-studio) · [Plugin catalog](../../README.md)

[![Three starter prompts for Design Studio](../../examples/design-studio/prompts.png)](../../examples/design-studio/runs.md)

## Install

[Add the Codex Extensions marketplace](../../docs/installation/) once, then run:

```sh
codex plugin add design-studio@codex-extensions
```

Start a new chat and select **Design Studio** with @. To uninstall, run `codex plugin remove design-studio@codex-extensions`.

## Write a narrative on its own

> @Design Studio narrative — Describe the beach map and dog profile for a pet travel app.

This request produces only [00 Design Narrative](skills/design-studio/NARRATIVE.md). Design Studio saves an editable Markdown file at `design/00-design-narrative.md` or updates the project's existing narrative. Each screen has a stable ID such as `P01` and three short paragraphs covering **visual direction**, **layout composition** and **interaction design**. Screens without wireframes are marked pending.

## Continue to a full proposal

> Create a full design proposal for the pet travel app.

1. Design Studio asks GPT-6.3 Astra at high reasoning effort to research live examples. It shares the required **00** file for your confirmation before drawing wireframes.
2. Once you confirm the narrative, Design Studio uses the same page IDs in the wireframes and links each screen back to its narrative. When either changes, it checks the affected pair. For a full proposal, **01 Creative Directions** normally offers three visual options, trade-offs and a recommendation.
3. Choose a style explicitly, for example “Use C.” Confirming **00** leaves this choice open. Only after your choice can the proposal continue to **02 User Flow**, **03 Experience Storyboard** and **04 Design System**. Building the app requires separate authorization.

For a focused review, try “檢查篩選選單展開前後的對齊、留白和選取狀態，先不要修改。” For BI, try “比較各店營收排名和成長貢獻，應該怎麼選圖？” Review and Verify are read-only. For approved product edits the agent can update affected design documentation and decision history. Keep experimental drafts separate.

## Optical alignment before completion

Before signing off visual work, [inspect current renders](skills/design-studio/REVIEW.md#optical-alignment) and report the scope, observation and result (Passed, Needs correction or Pending). Only Passed permits visual sign-off. A narrative can be delivered with alignment pending. `inspect` lists the requirement. The agent judges the renders.

## Verify from the repository root

```sh
python3 -B -m unittest discover -s tests/design-studio
python3 -B plugins/design-studio/skills/design-studio/scripts/studio.py inspect plugins/design-studio --brief '找一些海岸生活的靈感'
```

Expect passing tests and Explore as the suggested stage. The helper reads the selected directory and reports local paths. Use non-sensitive briefs. The sync writer requires an explicit plan and --apply to write. Review plans and targets first. Stage suggestions are heuristic. The agent follows the approval steps without a file lock or background service.

## Release and terms

1.0.0 marks the stable release of the design guidance introduced in 0.10.0. The workflow and tools are unchanged.

0.10.0 connects [visual choices and typography](skills/design-studio/CREATIVE.md#visual-judgment) to the industry, with [interface writing](skills/design-studio/INTERACTION.md#words-in-context) and [record navigation](skills/design-studio/DATA-NAVIGATION.md). Try “Review how engineers filter failed runs, locate a fault and return to their selection.”

0.9.1 requires optical alignment checks on current renders before visual sign-off. Try “Review these buttons at actual size and flag any misalignment.”

0.9.0 adds `@Design Studio narrative` and makes the Markdown narrative the first deliverable for screen design.

0.8.0 considers [interaction patterns](skills/design-studio/INTERACTION.md) and [motion](skills/design-studio/MOTION.md) for key actions even when the brief omits them. Try “Design a watchlist for my phone.” Look for a clear result, a recovery path and transitions that suit the task.

0.7.0 adds research before wireframes, visual review at page and component scales, and [BI chart selection](skills/design-studio/VISUALIZATION.md). The style approval step stays in place. [Source and instructions](skills/design-studio/SKILL.md) · [Tests](../../tests/design-studio/test_signoff.py). No separate redistribution license is included.
