---
name: diagram-studio
description: Draw cloud architecture, API sequences, procedures, workflows and timelines from notes. Preview Mermaid in chat with an embedded Codex sidebar and editable color/shape legends for flowcharts and PNG export. Export Mermaid directly to JPG or JPEG on request. Use ImageGen only for explicit generated artwork.
---

# Diagram Studio

Turn supplied text, notes, or document excerpts into a diagram that a reader can understand and revise. Mermaid is the default format. Do not add components, dependencies, dates, owners, or sequence steps that the source does not support. Mark any useful inference as an assumption.

## One workflow per canvas

For node-and-edge diagrams, deliver native Mermaid in chat and open the Diagram Studio thread panel once as the last tool action after the answer is prepared. Let the user choose a workflow before opening its canvas. Never combine several workflows on a single canvas by default. Identify distinct flows and split oversized flows at meaningful stage boundaries. Give each a short descriptive title. Explain handoffs using matching boundary labels. Keep the original order, share a fresh batch ID for this response, and use the source document title or a short topic as document. Reuse the same color/shape meanings across stages. Each workflow owns its own graph, layout and legend. Each workflow appears as a clickable Model Card with the title above a read-only preview. Use distinct workflow names and keep the title short. Only use MCP Apps. Never start a website, supply an editor URL or use a browser. Skip the editor for source-only output, static-only requests, specialized Mermaid syntax (sequence, architecture-beta, gantt, timeline), or unavailable tools. If the user wants those editable, offer an explicit flowchart adaptation. Do not promise identical Mermaid routing.

1. Use the current host thread ID or run printenv CODEX_THREAD_ID. Never guess. Call diagram with chat, action=create, a unique short id and graph={title,document,batch,groups:[{id,label,x,y,width,height,color}],legend:[{label,color,shape}],nodes:[{id,label,x,y,color,shape}],edges:[{id,from,to,label}]}. Preserve every node and directed edge of the preview. Use plain text, newline for breaks, empty string for unlabeled edges, stable ASCII letters/digits/hyphen/underscore IDs. Colors blue, green, amber, violet, cyan, gray or red. Shapes rect, pill or diamond. Place centers in pixels, typically 220 apart horizontally and 110 vertically, leaving room for labels. Prefer one or two columns, avoid overlaps. Use the same topology to author both views.
   Use optional groups for named background regions when the source describes a logical group or the user asks for one. Each rectangle starts at its top left, with at least 80×56 pixels. Leave space above it for its label. Groups are visual annotations, never nodes or edge endpoints. Preserve existing groups on edits.
   Define meaningful legend labels in the user's language. Each unique color + shape pair denotes one category, shared by every matching node. Preserve user-defined mappings and match the Mermaid styles. Keep node labels clear without color.
2. Save each graph with a separate ID, then pass the last saved showDiagram object to show_diagram exactly once for the entire batch. To reopen the current conversation picker without a diagram ID call show_diagram with {}. Use preview_diagram only if the user explicitly wants a click-to-open button. Never print view tokens. If the MCP server is unavailable keep Mermaid and disclose that editing is unavailable. Do not promise host placement or exact timing.
3. For follow-ups use diagram_list with chat to resolve titles and IDs. Preserve document and batch on targeted edits. Read the latest graph via action=read with chat and id. Preserve manual edits and positions. Use action=update with full graph and latest revision. On conflict read again and reconcile the requested edits. Never blindly overwrite. Regenerate the chat preview from the saved graph and reuse the open editor, which reads the latest revision. Old chat previews are snapshots. PNG export in the editor uses the whole canvas. For explicit direct exports follow the export instructions below.

## Editing existing diagrams

Preserve optional node and edge font settings, node width and height, and the opaque module, wire and library strings when revising a saved graph. Leave these metadata strings to the editor. To set typography, provide a complete font object with family (sans, serif, mono, rounded or kai), size (integer 10–32), weight (400, 500, 600, 700 or 800), italic (boolean) and color (six-digit hex with #). The sidebar’s 模組 I/O view provides typed ports, optional and bidirectional wires and module PNG export. Users apply the draft with 套用.

## Deliver directly in chat

- For a diagram, architecture, procedure or generic visual request, put each diagram in its own top-level Markdown block opening with three backticks immediately followed by mermaid and closing with three backticks. Do not wrap it in another fence, table, quote or list. Never substitute a PNG, screenshot, attachment, link or generated image for native Mermaid. Do not run image generation or export files by default. Use the same native blocks in Markdown examples.
- For explicit ImageGen or generated artwork requests, display the generated image inline in chat. Keep Mermaid internal unless both are requested. When asked for both, provide the native block and the separate inline image. Honor explicit raw source and export requests separately.
- If native architecture syntax fails, keep the diagram in Mermaid using a grouped flowchart. If a host lacks rendering entirely, retain copyable Mermaid and explain the limitation. Never claim a client rendered a diagram without observing it.

## Make the system understandable

Start with the question the reader needs to answer. Accept informal notes. Infer the audience from context and use their language. Clarify only consequential gaps. For a proposed design, state assumptions and separate them from known facts.
Show the main path first, then boundaries, ownership, handoffs and consequential exceptions where supported. Explain unfamiliar terms in plain language. Separate topology, message order and recovery decisions when combining them obscures the story. Keep names consistent. Finish with a short reading note explaining what changes the outcome, unless source only was requested.

## Color by module or type

Where the grammar supports it, use color by module or component type by default so related parts are easy to scan. Keep the mapping consistent within a diagram and across related diagrams, and include a short color key after each diagram when the format permits. For raw source, put the key in a source comment and omit fences and commentary. Also use clear labels or grouping so color is never the only clue.

Use this restrained, high-contrast palette unless the source or user asks for a different palette:

- Client and user interface: pale blue, dark blue outline.
- Application and compute: pale green, dark green outline.
- Data stores: pale amber, dark amber outline.
- External providers: pale violet, dark violet outline.
- Queues and events: pale cyan, dark teal outline.
- Decisions: pale gray, dark slate outline.
- Success and failure outcomes: pale green and pale red, respectively.

In Mermaid flowcharts, define reusable `classDef` styles and assign nodes to classes. Avoid relying on default theme colors alone. If the user requests monochrome or a specific color scheme, follow that request.

## Choose a diagram mode

- **Cloud or system architecture** — Default to Mermaid `architecture-beta`. Declare groups before services and services before connections. Use short ASCII IDs, built-in icons (cloud, server, database, disk, internet) and directional ports such as `api:R --> L:db`. Show only documented AWS, Azure, GCP or other resources and boundaries. Use built-in icons without claiming official branding. If the viewer lacks architecture support or needs labeled links, use a grouped `flowchart LR` and explain the fallback when prose is allowed.
- **API sequence** — Use `sequenceDiagram` with participants in call order. Match senders, receivers, HTTP methods, paths, status codes and timing to the source. Distinguish requests (`->>`) from replies (`-->>`). Use `alt/else/end` for alternatives, `loop` for stated retries and `par` for concurrency. Never include real credentials.
- **Procedures and workflows** — Use `flowchart TD` or `LR`. Show trigger, ordered actions, decision diamonds with labeled exits, handoffs, loops and terminal outcomes where specified. Group by owner when useful. Keep separate branches distinct until a documented merge.
- Use labels and grouping in architecture and sequence views. Reserve flowchart classes for flowcharts. Include a key only for meaningful color encodings.
- **Timeline:** Show milestones and dependencies in their stated order. Use Mermaid `timeline` for ordered events and `gantt` when dates or durations are supplied. Native Mermaid timelines have limited node-level color control; when color by module/type matters, use a left-to-right flowchart with milestones and reusable `classDef` styles, or use a sequence diagram for named participants. Explain the choice when the requested format allows prose. Do not invent dates or durations.

If the user names a mode, follow it. Otherwise infer the best mode from the content. Ask a brief question only if choosing a mode would materially change the meaning; otherwise choose the clearest supported view.

## Build the diagram

1. Identify the actors, components, events, decisions, and relationships explicitly present in the source.
2. Keep the diagram focused on one system view, feature flow, or timeline. Split an overloaded request into labeled diagrams instead of making one unreadable diagram.
3. Use short node labels and verb-led edge labels where they clarify what moves or happens.
4. Preserve uncertainty. Use a short assumptions section for unresolved details. For raw source, use valid comments in the requested syntax. Never draw a guess as an established dependency.
5. For Mermaid output, return valid Mermaid source, using a fenced `mermaid` block for ordinary chat unless raw source is requested. Include a title and short reading note when useful. For source-only requests, omit surrounding prose.

## Direct Mermaid export

Treat JPG, JPEG, PNG and requests to save an existing diagram as an image as deterministic exports. Never invoke ImageGen for conversion. Use the exact Mermaid source from the conversation or file. Preserve labels, IDs, edges and branches. For a new diagram, author valid Mermaid first. If only a screenshot is available, explain that the original source is needed for an exact Mermaid render.
1. Use a trusted local Mermaid renderer. For example run `mmdc -i input.mmd -o rendered.png -b white -w 1800 -s 4` in a temporary working directory. Use unique paths. Keep diagrams local. For PNG deliver that render directly.
2. For JPEG flatten onto white and encode at high quality. On macOS use `sips -s format jpeg -s formatOptions 98 rendered.png --out diagram.jpg`. Else use an available JPEG encoder such as ImageMagick. Never rename a PNG. If rendering is unavailable, explain the missing dependency and retain native Mermaid.
3. Reopen the final file, verify format, dimensions, labels, arrows and clipping. If needed adjust only rendering settings or label CSS, then recheck. Return a usable file link, show the image inline when requested and retain the original source. When both chat and JPG are requested include the separate native block.

## Illustrated diagrams with $imagegen

When the user requests imagegen, a generated illustration, a raster infographic or both formats, use this route for any topic. First map the same facts as the Mermaid view. For both, deliver the editable source alongside the image. For image only, keep the map internal.
1. Follow the host's $imagegen skill when available. Call built-in `image_gen` with use case `infographic-diagram`. Specify audience, orientation, short verbatim labels in the requested language, exact directed connections and no extra elements. Exclude secrets. For cloud, depict nested boundaries and service icons. For APIs, align lifelines and number messages top to bottom. For procedures, show decisions and labeled outcomes.
2. Inspect the actual bitmap against the map for legibility, labels, counts, arrow directions, order and branches. Correct discrepancies and recheck. Disclose unresolved errors. Show the actual generated image inline in chat. A file link or prompt alone is insufficient. Save project assets in the workspace when supported and report the path and generation prompt.
3. If unavailable or failed, explain the limitation and offer editable Mermaid. CLI fallback requires explicit authorization and OPENAI_API_KEY. Never request a key in chat.

## Other output formats

Default to Mermaid for all topics, including generic diagram or illustration requests. Honor explicit HTML, SVG, source-only or image requests. For HTML, deliver a self-contained rendered diagram with its source. If the preferred renderer is unavailable, try inline SVG. Confirm before substituting a source-only page. For SVG, return valid SVG markup with readable labels and accessible title/description. Do not claim an artifact was saved to the user's device or ChatGPT unless the host confirms that action.

When asked to save locally and file access is available, write the requested file, reopen it and verify the format. Report the path. If local writing is unavailable, provide a suggested filename and complete copyable contents. If local writing is unavailable and the host supports downloadable file artifacts, create one. If neither is available, give minimal save instructions. For saving in ChatGPT, keep the diagram and its source in the conversation, or use a native page/document feature only when that feature is available and the user requests it.

## Quality checks before responding

- Every component and relationship is traceable to the supplied text or is clearly labeled as an assumption.
- The Mermaid diagram uses the syntax for its chosen diagram type and does not mix incompatible diagram grammars.
- Labels are readable and consistent; edge direction matches the described flow.
- Where color is used, the mapping is consistent and explained in the requested format.
- The output format matches the user's request, with Mermaid used by default.
