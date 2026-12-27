# DeepResearch 2.4.0

[繁體中文](README.zh-TW.md)

<img src="assets/icon.png" alt="DeepResearch" width="96">

DeepResearch turns a question into a cited research report. Codex proposes an initial outline, follows evidence that might change the answer and records why it revised the questions. The report can use a different reading order.

[Try three prompts](../../examples/deep-research/runs.md) · [View the execution flow](../../docs/workflows.md#deepresearch) · [Plugin catalog](../../README.md)

[![Three starter prompts for DeepResearch](../../examples/deep-research/prompts.png)](../../examples/deep-research/runs.md)

## Install and remove

Add the [catalog](../../README.md) once. In Codex Desktop, select DeepResearch in Codex Extensions, or run `codex plugin add deep-research@codex-extensions`. Start a new chat and select DeepResearch. The plugin includes its own skill. Remove it with `codex plugin remove deep-research@codex-extensions`.

## Try it

> 只用這組示範資料研究產品退貨率. 一月出貨 100 件、退貨 4 件, 二月出貨 200 件、退貨 6 件. 先列大綱, 自主追問, 做一份有圖表的 PDF, 交代還缺哪些資料.

Expect the report to distinguish the increase in returns from the drop in the rate from 4% to 3%. Check whether each return belongs to the same shipment month before inferring that quality improved.

## Try a knowledge graph

> 只用以下虛構資料製作 PDF 與互動 HTML。甲公司公告已供貨給星河。媒體推測乙公司也供貨給星河，乙公司尚未確認。請畫出雙方與星河的關係，附來源、查核日期和限制，指出最值得補查的證據。

Expect two arrows into 星河, one confirmed and one reported. Select 星河 in the HTML to see both. Follow each source to the supplied excerpt. Neither arrow establishes a contract between 甲 and 乙. For a follow-up, supply a dated denial from 乙 and ask what changed. Keep the same note ID, recheck the evidence and compare snapshots.

## Requirements and data

- Codex performs the research with tools available in your session. Default prose is Traditional Chinese. Ask for another language as needed. No hooks, MCP server or separate API key are bundled.
- The [local tools](skills/deep-research/TOOLS.md) use Python 3.10+. PDF rendering uses Chrome and the Node/Playwright runtime supplied by Codex Desktop. Set `DR_RUNTIME` to the runtime dependencies directory and `DR_CHROME` to a Chrome executable to override discovery. Tested on macOS. Install fonts for the report language.
- HTML is optional. Editable slides additionally require the Codex Presentations tools, Artifact Tool and openpyxl. Dependencies are supplied separately under their own terms.
- Research files, notes, snapshots and outputs stay in the chosen workspace. Web searches send queries to the enabled provider. Review sensitive material before sharing. Only use trusted print styles. The ledger checks structure and review status. Verify factual support and inspect the rendered pages separately.

## Verify

From the repository root run `python3 -B tests/check.py` and `python3 -B tests/test_deep_research.py`. Add `--pdf` to the second command to verify PDF-only output, then render the graph in PDF and HTML and test offline navigation at mobile and desktop widths.

## Release and rights

2.4.0 adds directed knowledge graphs with dated sources in PDF and offline HTML, entity selection, shared connections, follow-up leads and snapshot comparisons. Graphs are optional. Existing manuscripts and slide rendering are unchanged. The new code uses the Python standard library and existing renderer.

2.3.1 adds light and dark SVG icons for the marketplace and composer, plus a 512 px PNG.

2.3.0 is the first catalog release. It includes revision history, evidence review, adaptive print layout and optional HTML and slides. Source is in [the bundled skill](skills/deep-research/SKILL.md). The research approach draws on [Co-STORM](https://arxiv.org/abs/2408.15232). No upstream framework is bundled. No separate redistribution license is granted here.
