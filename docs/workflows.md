# Plugin workflows

[繁體中文](workflows.zh-TW.md)

[Plugin catalog](../README.md) · [Installation and troubleshooting](installation/)

Each diagram follows one request. Read from the top and follow the labeled branches. A loop means Codex revisits an earlier step. You can use any plugin on its own.

[Ambition](workflows.md#ambition) · [DeepResearch](workflows.md#deepresearch) · [Design Studio](workflows.md#design-studio) · [Diagram Studio](workflows.md#diagram-studio) · [ImageGen Studio](workflows.md#imagegen-studio) · [Task Progress](workflows.md#task-progress) · [Video Scripts](workflows.md#video-scripts)

## Ambition

**When will Codex ask a question?**

```mermaid
flowchart TD
    A["Describe the task"]:::user --> B["Check the goal, scope and success criteria"]
    B --> C{"Would a missing detail change the prompt?"}:::choice
    C -->|Yes| D["Answer one question"]:::user
    D --> B
    C -->|No| E["Check relevant tools and access"]
    E --> F["Compare the draft with your constraints"]
    F --> G(["One reusable prompt"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_Blue marks user input, gray marks decisions and green marks work or results._

Ask for a draft at any time. Ambition flags material gaps outside the prompt and stops before carrying out the task.

[Try Ambition](../plugins/ambition/) · [Execution rules](../plugins/ambition/skills/ambition/SKILL.md)

## DeepResearch

**What makes the research change direction?**

```mermaid
flowchart TD
    A["Ask a research question"]:::user --> B["Save an outline and identify counterevidence"]
    B --> C["Trace claims to sources and check the numbers"]
    C --> D{"Could a follow-up change the conclusion?"}:::choice
    D -->|Yes| E["Revise the question and record why"]
    E --> C
    D -->|No| F(["Cited findings and remaining uncertainties"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_Blue marks user input, gray marks decisions and green marks work or results._

For example, a higher return count can hide a lower return rate. Checking shipment volumes changes the comparison. If you ask to approve the outline first, research pauses there.

[Try DeepResearch](../plugins/deep-research/) · [Execution rules](../plugins/deep-research/skills/deep-research/SKILL.md)

## Design Studio

**When can a full design proposal move past visual exploration?**

```mermaid
flowchart TD
    A["Share the task and your preferences"]:::user --> B["Research live examples"]
    B --> N["Save 00 Design Narrative as Markdown"]
    N --> P{"Narrative confirmed?"}:::choice
    P -->|Revise| N
    P -->|Yes| W["Link wireframes to 00 by page ID"]
    W --> D["Present 01 Creative Directions"]
    D --> C{"Style approved?"}:::choice
    C -->|Revise| D
    C -->|Yes| F["Develop the flow, storyboard and design system"]
    F --> G(["Reviewed design package"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_Blue marks user input, gray marks decisions and green marks work or results._

Use `@Design Studio narrative` to stop at 00. In a full proposal, confirming 00 allows wireframing. An explicit style choice in 01 unlocks documents 02–04. A change in style reopens 01. Building the product requires separate authorization. Review and Verify stay read-only.

[Try Design Studio](../plugins/design-studio/) · [Execution rules](../plugins/design-studio/skills/design-studio/SKILL.md)

## Diagram Studio

**How do notes become a diagram or an image file?**

```mermaid
flowchart TD
    A["Supply notes or an existing diagram"]:::user --> B{"Requested output?"}:::choice
    B -->|Default| C["Choose a diagram type and check relationships"]
    C --> D(["Mermaid preview in chat"])
    D -->|Edit flowchart| I["Choose a workflow in the sidebar"]
    I --> L["Open its own canvas"]
    L --> J["Edit nodes, edges and legend"]
    J --> K(["Export PNG with legend"])
    B -->|JPG or PNG| E["Render the original or newly written Mermaid"]
    E --> F["Reopen and check labels, arrows and edges"]
    F --> G(["Verified image file"])
    B -->|Generated artwork| H(["ImageGen illustration"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_Blue marks user input, gray marks decisions and green marks work or results._

For an exact export, provide the Mermaid source. A screenshot alone cannot establish every connection. Ask for both Mermaid and JPG to keep an editable copy alongside the image.

[Try Diagram Studio](../plugins/diagram-studio/) · [Execution rules](../plugins/diagram-studio/skills/diagram-studio/SKILL.md)

## ImageGen Studio

**When does an image request use the generation tool?**

```mermaid
flowchart TD
    A["Describe the subject and supply references"]:::user --> B["Separate fixed features from creative choices"]
    B --> C{"Generate an image?"}:::choice
    C -->|No| D(["Prompts, critique or plan"])
    C -->|Yes| E["Render with the built-in image tool"]
    E --> F["Check details against the brief"]
    F --> G{"Material defect and budget for a fix?"}:::choice
    G -->|Yes| H["Correct once and inspect again"]
    H --> I(["Selected images and any remaining issues"])
    G -->|No| I
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_Blue marks user input, gray marks decisions and green marks work or results._

For a modeling sheet, review compares landmarks across the front, side and rear views. If image generation is unavailable, Codex explains the blocker and supplies a ready-to-use prompt.

[Try ImageGen Studio](../plugins/imagegen-studio/) · [Execution rules](../plugins/imagegen-studio/skills/imagegen-studio/SKILL.md)

## Task Progress

**What makes a step count as verified?**

```mermaid
flowchart TD
    A["Request a multi-step task"]:::user --> B["Create or revise the checklist"]
    B --> C["Mark the step running and gather evidence"]
    C --> D{"Evidence recorded and all required checks passed?"}:::choice
    D -->|Yes| E(["Verified step"])
    D -->|No| F["Keep the step unverified"]:::pending
    F -->|After a fix or a safe recheck request| C
    E -->|More steps| C
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
    classDef pending fill:#ffe9e7,stroke:#993d38,color:#662521
```

_Blue marks user input, gray marks decisions and green marks work or results. Red marks an unverified step._

Expand a row to see the evidence. A rerun request queues a check. Only a person can confirm a manual check in the terminal. Asking for status alone leaves the plan unchanged.

[Try Task Progress](../plugins/task-progress/) · [Execution rules](../plugins/task-progress/skills/progress/SKILL.md)

## Video Scripts

**Where does production stop?**

```mermaid
flowchart TD
    A["Describe the audience and desired result"]:::user --> B{"What should Codex deliver?"}:::choice
    B -->|Writing only| C(["Script or narration"])
    B -->|New visuals| D{"Style settled or delegated?"}:::choice
    D -->|No| E["Choose a visual direction"]:::user
    E --> F["Plan shots and prepare assets"]
    D -->|Yes| F
    F -->|Storyboard review| G(["Storyboard for feedback"])
    F -->|Video| H["Render and review playback"]
    H --> I(["Requested demo or final cut"])
    classDef default fill:#e6f6ec,stroke:#246342,color:#123b28
    classDef user fill:#e6f1ff,stroke:#225796,color:#12345b
    classDef choice fill:#f1f4f8,stroke:#475569,color:#172536
```

_Blue marks user input, gray marks decisions and green marks work or results._

Educational and cinematic projects can start from an existing script, recording or shot. If you ask for a demo first, Codex stops there. A playable cut requires a renderer or video tool.

[Try Video Scripts](../plugins/video-scripts/) · [Execution rules](../plugins/video-scripts/skills/video-scripts/SKILL.md)
