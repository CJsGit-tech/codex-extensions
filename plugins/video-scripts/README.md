# Video Scripts · 1.0.0

A local, skills-only Codex plugin for films, explainers and production handoffs. No service, hooks or credentials. From a fresh Codex profile, register the repository root with `codex plugin marketplace add /absolute/path/to/codex-extensions`, then run `codex plugin add video-scripts@codex-extensions`. Start a new chat and select Video Scripts.

Try “用一雙筷子寫一場無台詞的重逢, 15 秒” or “用兩個方塊解釋佈局, 附旁白和分鏡, 直接完成”. See the [skill](skills/video-scripts/SKILL.md). Rendering requires a separate local renderer or video tool. The optional Python 3.10+ checker verifies structure and references, leaving creative decisions to the author.

From the repository root run `python3 -B tests/test_video_scripts.py` and `python3 -B tests/check.py` for validation and isolated installation. No third-party footage or voices are bundled. Redistribution requires the author's permission.

### 1.0.0 · From storyboard to final cut

Try “用一顆放大器解釋訊號怎麼放大, 先給我 15 秒分鏡.” See the [worked example](skills/video-scripts/examples/signal.md) and [production notes](skills/video-scripts/references/production.md). The workflow covers narration timing, subtitle correction, animation continuity, compression and playback checks. Remotion and speech services are optional external tools. The plugin itself makes no API calls.

### 0.2.0 · Motion and art direction

Try “做一段 15 秒的動畫樣片, 讓我看懂同時出發為何錯開抵達, 先給我看樣片”. The skill guides art direction, camera, motion, sound and review in your chosen medium. Preview requests stop at the sample. Script requests stay text-only.
