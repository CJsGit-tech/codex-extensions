# Video Scripts · 1.4.0

[繁體中文](README.zh-TW.md)

<img src="assets/icon.svg" width="96" alt="Video Scripts">

Plan an educational video or cinematic scene, write a script or direct a cut. The plugin includes a skill and an optional checker. Rendering requires a separate local renderer or video tool.

[Try three prompts](../../examples/video-scripts/runs.md) · [View the execution flow](../../docs/workflows.md#video-scripts) · [Plugin catalog](../../README.md)

[![Three starter prompts for Video Scripts](../../examples/video-scripts/prompts.png)](../../examples/video-scripts/runs.md)

## Install

[Add the marketplace](../../docs/installation/), then run `codex plugin add video-scripts@codex-extensions`. Start a new chat and select **Video Scripts** with `@`.

## Try it

Try “用一雙筷子寫一場無台詞的重逢, 15 秒” or “用兩個方塊解釋佈局, 附旁白和分鏡, 直接完成”. See the [skill](skills/video-scripts/SKILL.md). The optional Python 3.10+ checker verifies structure and references, leaving creative decisions to the author.

From the repository root run `python3 -B tests/test_video_scripts.py` and `python3 -B tests/check.py` for validation and isolated installation. No third-party footage or voices are bundled. Redistribution requires the author's permission.

## Release notes

### 1.4.0 · Confirm the visual direction before production

Try “Make a calm professional video about urban planning.” Expect a visual style question before production. Select an option by letter and expect that direction to carry through the shots. In fresh chats try “Use watercolor throughout”, “Choose the look yourself” and “Only write the narration”. None needs a style question. An unrelated earlier film does not establish consent for a new style.

### 1.3.0 · Keep the brief through the final cut

Check the promise to the audience against the script and the delivered medium. Preserve requested scope when choosing a hook, changing examples or revising an edit.

Try “Introduce the whole transit network to visitors. A tram stop could open the film.” Expect coverage beyond the tram. Follow with “Too focused on the tram.” Check the body, visuals and ending as well as the opening. In a separate chat ask for a silent portrait of one night driver. Keep that single perspective and silence.

### 1.2.0 · Flexible direction and sound-first drafts

The skill reads the brief and chooses where to start. These parts can work together in any order. A surprising sound, a rough cut or a new fact can change the script.

| Decision | Available support |
| --- | --- |
| What should the viewer experience? | [Direction](skills/video-scripts/SKILL.md), audience, existing footage, desired deliverable |
| What carries the story? | Educational and cinematic approaches, evidence, performance, camera, art and sound |
| How can we make this shot? | [Shot production](skills/video-scripts/references/hybrid.md), source footage, generated assets, 3D, practical work or graphics |
| What needs a new cut? | Rewatch, revise the script or assets as needed, then [check the export](skills/video-scripts/references/production.md) |

Freeform scripts and existing edits need no conversion. For a sound-first draft, use the timed headings with sound notes and pass `--timing-only` to either Python tool. The resulting cut list still needs visuals for the video template. Use a native editing timeline for overlapping tracks. Default delivery is one compressed 540p MP4 per film with no embedded playback progress.

### 1.1.0 · Two ways to tell the same story

| Mode | Example | Editing goal |
| --- | --- | --- |
| [Educational](skills/video-scripts/examples/wafer-educational.md) | 用一滴光阻解釋旋塗, 給第一次進晶圓廠的人看. | Follow the physical cause and its visible effect. |
| [Cinematic](skills/video-scripts/examples/wafer-cinematic.md) | 同一組素材, 剪成電影感的《最後一滴》, 不要旁白. | Build anticipation with a withheld action and sound bridges. |

Use either mode for a script, a short sample or a full video. When you omit the mode, the skill infers it from the audience and purpose. A cinematic lesson can use both. The [production workflow](skills/video-scripts/references/hybrid.md) covers ImageGen environment plates, Blender animation, Remotion editing, and fallback options. No renderer, media or paid service is included.

From the skill directory compile a storyboard with `python3 -B scripts/build_timeline.py examples/wafer-educational.md --seconds 15 > timeline.json`. The [Remotion template](skills/video-scripts/templates/Storyboard.tsx) uses that JSON with your own clips. Add `--video cut.mp4` to check decoded frame count, average frame rate and track durations using ffprobe. This cannot verify scene content or perceptual sync.

### 1.0.0 · From storyboard to final cut

Try “用一顆放大器解釋訊號怎麼放大, 先給我 15 秒分鏡.” See the [worked example](skills/video-scripts/examples/signal.md) and [production notes](skills/video-scripts/references/production.md). The workflow covers narration timing, subtitle correction, animation continuity, compression and playback checks. Remotion and speech services are optional external tools. The plugin itself makes no API calls.

### 0.2.0 · Motion and art direction

Try “做一段 15 秒的動畫樣片, 讓我看懂同時出發為何錯開抵達, 先給我看樣片”. The skill guides art direction, camera, motion, sound and review in your chosen medium. Preview requests stop at the sample. Script requests stay text-only.
