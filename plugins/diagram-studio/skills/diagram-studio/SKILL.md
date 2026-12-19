---
name: diagram-studio
description: Use when turning product or technical text into a system architecture, feature workflow, or timeline diagram, with Mermaid as the default output.
---

# Diagram Studio

Turn supplied text, notes, or document excerpts into a diagram that a reader can understand and revise. Mermaid is the default format. Do not add components, dependencies, dates, owners, or sequence steps that the source does not support. Mark any useful inference as an assumption.

## Color by module or type

Use color by module or component type by default so related parts are easy to scan. Keep the mapping consistent within a diagram and across related diagrams, and include a short color key after each diagram when the format permits. For raw source, put the key in a source comment and omit fences and commentary. Also use clear labels or grouping so color is never the only clue.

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

- **System architecture:** Show actors, clients, services, data stores, external systems, and the direction of important connections. For AWS-style diagrams, use clear AWS service names and group resources by account, region, VPC, or subnet only when the source supports those boundaries. Mermaid uses labeled shapes rather than the official AWS icon set; do not imply that it is an official AWS visual.
- **Feature workflow:** Show the user or system trigger, the feature/module steps, decisions, integrations, and outcomes. Use a flowchart for branching paths. Use a sequence diagram when the important detail is which participant sends each request or response.
- **Timeline:** Show milestones and dependencies in their stated order. Use Mermaid `timeline` for ordered events and `gantt` when dates or durations are supplied. Native Mermaid timelines have limited node-level color control; when color by module/type matters, use a left-to-right flowchart with milestones and reusable `classDef` styles, or use a sequence diagram for named participants. Explain the choice when the requested format allows prose. Do not invent dates or durations.

If the user names a mode, follow it. Otherwise infer the best mode from the content. Ask a brief question only if choosing a mode would materially change the meaning; otherwise choose the clearest supported view.

## Build the diagram

1. Identify the actors, components, events, decisions, and relationships explicitly present in the source.
2. Keep the diagram focused on one system view, feature flow, or timeline. Split an overloaded request into labeled diagrams instead of making one unreadable diagram.
3. Use short node labels and verb-led edge labels where they clarify what moves or happens.
4. Preserve uncertainty. Use a short assumptions section for unresolved details. For raw source, use valid comments in the requested syntax. Never draw a guess as an established dependency.
5. Return valid Mermaid source, using a fenced `mermaid` block for ordinary chat unless raw source is requested. Include a title and short reading note when useful. For source-only requests, omit surrounding prose.

## Other output formats

Use Mermaid unless the user asks for HTML or SVG. For HTML, deliver a self-contained rendered diagram with its source. If the preferred renderer is unavailable, try inline SVG. Confirm before substituting a source-only page. For SVG, return valid SVG markup with readable labels and accessible title/description. Do not claim an artifact was saved to the user's device or ChatGPT unless the host confirms that action.

When asked to save locally and file access is available, write the requested file, reopen it and verify the format. Report the path. If local writing is unavailable, provide a suggested filename and complete copyable contents. If local writing is unavailable and the host supports downloadable file artifacts, create one. If neither is available, give minimal save instructions. For saving in ChatGPT, keep the diagram and its source in the conversation, or use a native page/document feature only when that feature is available and the user requests it.

## Quality checks before responding

- Every component and relationship is traceable to the supplied text or is clearly labeled as an assumption.
- The Mermaid diagram uses the syntax for its chosen diagram type and does not mix incompatible diagram grammars.
- Labels are readable and consistent; edge direction matches the described flow.
- Where color is used, the mapping is consistent and explained in the requested format.
- The output format matches the user's request, with Mermaid used by default.
