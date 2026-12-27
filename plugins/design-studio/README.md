# Design Studio · 0.8.0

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

## Try a design proposal

> 為海邊的寵物 App 做完整四份設計提案。

Design Studio asks GPT-6.3 Astra at high reasoning effort to research real sites and components first. It relates the findings to your brief before sketching wireframes or making previews. The host handles browsing and delegation. The optional local inspector below only reads project files.

Expect **01 Creative Directions** only, normally three visual proposals with trade-offs and a recommendation. Try “我喜歡 C” to express interest, or ask to preview a blend. The agent should wait for a clear choice. Reply “就用 C” to continue with **02 User Flow**, **03 Experience Storyboard** and **04 Design System**. Building the app requires separate authorization.

For a focused review, try “檢查篩選選單展開前後的對齊、留白和選取狀態，先不要修改。” For BI, try “比較各店營收排名和成長貢獻，應該怎麼選圖？” Review and Verify are read-only. For approved product edits the agent can update affected design documentation and decision history. Keep experimental drafts separate.

## Verify from the repository root

```sh
python3 -B -m unittest discover -s tests/design-studio
python3 -B plugins/design-studio/skills/design-studio/scripts/studio.py inspect plugins/design-studio --brief '找一些海岸生活的靈感'
```

Expect passing tests, Explore as the suggested stage and only 01 before approval. The helper reads the selected directory and reports local paths. Use non-sensitive briefs. The sync writer requires an explicit plan and --apply to write. Review plans and targets first. Stage suggestions are heuristic. Style approval is an agent instruction, with no file lock or background service.

## Release and terms

0.8.0 considers [interaction patterns](skills/design-studio/INTERACTION.md) and [motion](skills/design-studio/MOTION.md) for key actions even when the brief omits them. Try “Design a watchlist for my phone.” Look for a clear result, a recovery path and transitions that suit the task.

0.7.0 adds research before wireframes, visual review at page and component scales, and [BI chart selection](skills/design-studio/VISUALIZATION.md). The style approval step stays in place. [Source and instructions](skills/design-studio/SKILL.md) · [Tests](../../tests/design-studio/test_signoff.py). No separate redistribution license is included.
