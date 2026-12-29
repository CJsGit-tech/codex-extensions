# 00 Design Narrative

## When to write

- `@Design Studio narrative`, `narrative`, 設計敘事 and 文字初稿 request 00 alone. Use the current brief, project and existing frames. If the target is unclear, ask which product and pages to cover. Stop after linking the saved Markdown. Do not create frames, mockups, 01–04, code or decision history.
- For page designs, redesigns and wireframe requests, write 00 after research and before drawing. Share it for concept confirmation. Reuse an explicitly confirmed, unchanged brief. A request to proceed directly through wireframes still requires the file. The style decision at 01 stays separate.
- When revising existing screens, update only affected sections. Keep unrelated pages, user edits and language intact. Pure inspiration, questions, Review and Verify do not write files.

## What the user receives

Keep one UTF-8 Markdown file per project. Reuse its existing narrative or default to `design/00-design-narrative.md`. Use the project's language. Write one short concrete paragraph per heading per page. Use observations for existing behavior and mark proposals or unknowns clearly.

| Heading | What the reader should be able to picture |
| --- | --- |
| 視覺方向 · Visual direction | The feeling and focal point, with specific choices of type, color, contrast or imagery that create them. |
| 版面構想 · Layout composition | Where the important elements sit, what belongs together and the order the eye follows. Include narrow-screen changes when relevant. |
| 互動方式 · Interaction design | What the user does, what responds, what stays in place and how to return or recover. |

Avoid generic adjectives and lists of widgets. Do not require the user to fill out a template. Read the file back, check page coverage and return a Markdown link to the file. If writing fails, preserve the draft in chat and disclose the missing file.

Describe a relevant alignment intention within the existing visual or layout paragraph. For a text-only draft, report **視覺對齊待驗** alongside the file link. Keep the [render check](REVIEW.md#optical-alignment) out of the three paragraphs.

## Keep frames and prose together

1. Assign permanent IDs like P01 and P02. Keep IDs through renames and reordering. Give materially different layouts their own IDs. Keep a stable anchor such as `<a id="p01"></a>` above `## P01 · 首頁`.
2. Before drawing, mark the frame as pending. Never link a nonexistent file. When creating the frame, include P01 in its name and link back to `00-design-narrative.md#p01` using the correct relative path. For images or tools without links use the frame caption or index. Link the corresponding section of 00 to the actual frame file or named artboard.
3. On either edit, compare the three paragraphs against the frame. Update both within the requested scope. If only prose was requested, flag a mismatched frame as pending revision and leave it intact. Confirm ambiguous discrepancies with the user. Check both link directions and preserve unaffected IDs. This is a turn-by-turn check, with no background watcher.

## Optional local helper

Write the Markdown directly or use the bundled Python helper with authored page text. Run from the skill directory. The helper previews by default. Add `--apply` to save. It only writes 00. For subsequent prose edits, edit the relevant section in place.

```sh
python3 -B scripts/studio.py narrative /path/to/project --apply < /path/to/pages.json
```

```json
{
  "language": "zh-TW",
  "pages": [
    {
      "id": "P01", "title": "自選清單",
      "visual": "用低彩度背景襯托當前報價，漲跌另以正負號標示。",
      "layout": "清單上方放搜尋欄，左側是公司名，右側直排對齊報價。",
      "interaction": "點一列展開走勢，收起後清單保留原本的捲動位置。"
    }
  ]
}
```

For existing frames add `"wireframe": "design/frames/P01.md"` to the page. To bind a pending entry later, supply `{"links":{"P01":"design/frames/P01.md"}}` instead of pages. Paths are project-relative. Use `path` for an existing project convention or `language: en` for English headings. Copy the generated `backlinks` entry into the matching frame or index when authoring it. Verify both destinations. Never use the helper to replace changed prose.
