# ImageGen Studio · 0.1.0

[繁體中文](README.zh-TW.md)

Use the built-in image tool to explore visual directions, edit a reference or create a modeling sheet. This independent skill works alongside the system imagegen skill.

[Try three prompts](../../examples/imagegen-studio/runs.md) · [View the execution flow](../../docs/workflows.md#imagegen-studio) · [Plugin catalog](../../README.md)

[![Three starter prompts for ImageGen Studio](../../examples/imagegen-studio/prompts.png)](../../examples/imagegen-studio/runs.md)

## Install

[Register the marketplace](../../docs/installation/) and run `codex plugin add imagegen-studio@codex-extensions`. Select **ImageGen Studio** with @ in a fresh chat. Remove with `codex plugin remove imagegen-studio@codex-extensions`.

Requires Codex plugin support. Rendering uses host image generation and its usage limits. Reference research may use public web search. Supplied images go to the host tool for rendering. The plugin bundles no server, hooks, credentials or API client. Model selection depends on the host.

## Try it

> 只給我三種海洋探測機設計提示詞, 造型要不同.

Expect three prompts without rendering. For example, a ray with folding wings, a spherical drifting sensor and a six-legged seabed walker.

> 把第二款畫成一張 Blender 建模參考圖, 正側背等比例, 探測器分開畫.

Expect one sheet with aligned views and a separate sensor. Check the silhouette and attachment points before tracing. Generated views can disagree and do not establish physical dimensions.

> 保留球形輪廓和鏡頭位置, 只把外殼換成霧面陶瓷.

Expect a focused edit using the previous image. Compare both outlines and lens placement.

## Release and terms

0.1.0 adds Creative, Reference and Precision modes and visual checks. See the [skill](skills/imagegen-studio/SKILL.md). Run `python3 -B tests/check.py` from the repository root for package and isolated installation checks. Try the prompts above separately to assess visual results. Original instructions and icon. No separate redistribution license is included.
