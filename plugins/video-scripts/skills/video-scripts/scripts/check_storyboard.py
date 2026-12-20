"""Validate a Markdown storyboard. Creative decisions are outside this check."""
import argparse
from decimal import Decimal
from pathlib import Path
import re

HEADER = re.compile(r"分鏡\s*(\d+)\s*[｜|]\s*([^｜|]+?)\s*[｜|]\s*(\d+(?:\.\d+)?)\s*秒")
FIELD = re.compile(r"^-\s*([^：:\n]+?)\s*[：:]\s*(.*)$")
ID = r"(?<![a-zA-Z0-9])[A-Za-z]+\d+(?![a-zA-Z0-9])"
KINDS = r"公司說法|事實|判讀|未公開|舉例|虛構"


def check_source(name, source, ids, errors):
    # Split by category so an example cannot excuse an unreferenced claim.
    parts = re.split(f"({KINDS})", source)
    if len(parts) == 1 or parts[0].strip():
        errors.append(f"{name} 需要標明來源類別")
    for kind, detail in zip(parts[1::2], parts[2::2]):
        refs = set(re.findall(ID, detail))
        if not refs and kind not in ("舉例", "虛構"):
            errors.append(f"{name} {kind}缺少編號")
        for ref in sorted(refs - ids):
            errors.append(f"{name} 事實表找不到 {ref}")


def read_fields(body):
    fields = {}
    for line in body.splitlines():
        if line.startswith("#"):
            break
        field = FIELD.match(line)
        if field:
            key, value = field.groups()
            fields[key] = (fields.get(key, "") + " " + value).strip()
    return fields


def validate(text, seconds=None, facts=None, *, timing_only=False):
    errors, warnings = [], []
    ids, seen = set(), set()
    if facts is not None:
        for ref in re.findall(rf"(?m)^\|[ \t]*({ID})[ \t]*\|", facts):
            if ref in ids:
                errors.append(f"事實表重複編號 {ref}")
            ids.add(ref)
    total = Decimal(0)
    shots = re.split(r"(?m)^###[ \t]+(?=分鏡)", text)[1:]
    if not shots:
        errors.append("找不到分鏡. 請使用 ### 分鏡 01｜標題｜8 秒")
    for shot in shots:
        heading, _, body = shot.partition("\n")
        match = HEADER.fullmatch(heading.strip())
        if not match or not match[2].strip() or not Decimal(match[3]):
            errors.append(f"標題格式或秒數錯誤 {heading}")
            continue
        name, duration = f"分鏡 {match[1]}", Decimal(match[3])
        if int(match[1]) in seen:
            errors.append(f"{name} 重複編號")
        seen.add(int(match[1]))
        total += duration
        fields = read_fields(body)
        if not timing_only and not fields.get("畫面"):
            errors.append(f"{name} 缺少畫面")
        if facts is not None:
            check_source(name, fields.get("來源", ""), ids, errors)
        speech = fields.get("旁白", "") + fields.get("台詞", "")
        words = re.sub(r"\{[^}]*\}", "", speech)
        if len(re.findall(r"[\u4e00-\u9fff\d]|[A-Za-z]+", words)) > 5 * duration:
            warnings.append(f"{name} 語速可能偏快, 建議試讀")
    if seconds is not None and abs(total - seconds) > seconds / Decimal(10):
        errors.append(f"總長 {total} 秒與目標 {seconds} 秒相差超過 10%")
    return f"{len(shots)} 鏡, 共 {total} 秒", errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--seconds", help="目標秒數, 容許 ±10%")
    parser.add_argument("--timing-only", action="store_true", help="允許省略畫面欄, 保留結構與指定的來源檢查")
    parser.add_argument("--facts", type=Path, help="指定事實表後逐鏡核對來源編號")
    args = parser.parse_args()
    if args.seconds is not None:
        if not re.fullmatch(r"\d+(?:\.\d+)?", args.seconds) or not Decimal(args.seconds):
            parser.error("目標秒數須大於零")
        args.seconds = Decimal(args.seconds)
    try:
        result, errors, warnings = validate(
            args.file.read_text(encoding="utf-8"), args.seconds,
            args.facts.read_text(encoding="utf-8") if args.facts else None, timing_only=args.timing_only)
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    print(result)
    for message in warnings:
        print("提醒", message)
    for message in errors:
        print("錯誤", message)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
