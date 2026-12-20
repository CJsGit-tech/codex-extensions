"""Compile storyboard durations to contiguous Remotion cuts and optionally probe a cut."""
import argparse
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys

from check_storyboard import HEADER, read_fields, validate


def build(text, fps, seconds, *, timing_only=False):
    if fps < 1:
        raise ValueError("fps 必須大於零")
    _, errors, warnings = validate(text, timing_only=timing_only)
    if errors:
        raise ValueError(" / ".join(errors))
    shots, start, total = [], 0, Decimal(0)
    for part in re.split(r"(?m)^###[ \t]+(?=分鏡)", text)[1:]:
        title, _, body = part.partition("\n")
        number, name, duration = HEADER.fullmatch(title.strip()).groups()
        total += Decimal(duration)
        # Round cumulative boundaries so fractional frames never accumulate drift.
        end = int((total * fps).to_integral_value(rounding=ROUND_HALF_UP))
        if end <= start:
            raise ValueError(f"分鏡 {number} 不足一幀")
        fields = read_fields(body)
        shots.append({"id": number, "name": name, "from": start,
                      "durationInFrames": end-start, "notes": fields})
        start = end
    if seconds is not None:
        if not re.fullmatch(r"\d+(?:\.\d+)?", seconds) or not Decimal(seconds):
            raise ValueError("目標秒數須大於零")
        if Decimal(seconds) * fps != start:
            raise ValueError(f"實際 {start} 幀, 目標 {seconds} 秒 × {fps} fps")
    return dict(fps=fps, durationInFrames=start, shots=shots, warnings=warnings)


def probe(path, plan):
    raw = subprocess.run([
        "ffprobe", "-v", "error", "-count_frames", "-show_entries",
        "stream=codec_type,avg_frame_rate,nb_read_frames,duration", "-of", "json",
        str(path.resolve(strict=True))], capture_output=True, text=True, timeout=300)
    if raw.returncode or raw.stderr.strip():
        raise ValueError(raw.stderr.strip() or "ffprobe 無法解碼")
    streams = json.loads(raw.stdout)["streams"]
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    fps, frames = plan["fps"], plan["durationInFrames"]
    if not v or int(v["nb_read_frames"]) != frames or Fraction(v["avg_frame_rate"]) != fps:
        raise ValueError(f"影像與時間軸不符, 預期 {frames} 幀 / {fps} fps")
    for s in streams:
        if s["codec_type"] in ("video", "audio") and abs(Fraction(s["duration"])*fps-frames) > 1:
            raise ValueError(f"{s['codec_type']} 時長相差超過一幀")
    return {"frames": frames, "audioTracks": sum(s["codec_type"] == "audio" for s in streams)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--seconds", help="精確目標秒數, 需對齊整幀")
    parser.add_argument("--timing-only", action="store_true", help="可在畫面未定時編譯時間軸")
    parser.add_argument("--video", type=Path, help="用 ffprobe 核對固定幀率 MP4")
    args = parser.parse_args()
    try:
        plan = build(args.file.read_text(encoding="utf-8"), args.fps, args.seconds, timing_only=args.timing_only)
        if args.video:
            plan["media"] = probe(args.video, plan)
    except (ValueError, KeyError, ZeroDivisionError, OSError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))
    json.dump(plan, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
