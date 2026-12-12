"""Kiểm tra bằng chứng thủ công, không thay thế kiểm duyệt video/transcript."""

import csv
import json
import math
from pathlib import Path

from .evaluation import EvalCase
from .profiles import VOICE_PROFILES


def _nonnegative(value: object) -> bool:
    try:
        number = float(value)
    except (ValueError, TypeError):
        return False
    return not isinstance(value, bool) and math.isfinite(number) and number >= 0


def voice_evidence(path: Path, cases: list[EvalCase]) -> tuple[bool, str]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) != len(cases):
            return False, f"cần {len(cases)} dòng, hiện có {len(rows)}"
        complete = 0
        for row, case in zip(rows, cases, strict=True):
            if (
                row.get("question") == case.question
                and row.get("expected_heading") == (case.expect or "OUT_OF_SCOPE")
                and row.get("status") == "measured"
                and row.get("correct") in ("true", "false")
                and all(
                    isinstance(row.get(k), str) and row[k].strip()
                    for k in ("session", "stt_text", "bot_answer")
                )
                and _nonnegative(row.get("latency_seconds"))
            ):
                complete += 1
        return complete == len(cases) and bool(cases), f"{complete}/{len(cases)} câu đã ghi đủ"
    except (OSError, csv.Error, UnicodeError) as exc:
        return False, f"không đọc được phiếu: {type(exc).__name__}"


def tuning_evidence(path: Path) -> tuple[bool, str]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return False, "cần danh sách cấu hình"
        complete = set()
        for row in raw:
            if not isinstance(row, dict):
                continue
            samples = row.get("samples")
            if (
                isinstance(row.get("profile"), str)
                and row["profile"] in VOICE_PROFILES
                and row.get("status") == "measured"
                and isinstance(row.get("session"), str)
                and row["session"].strip()
                and isinstance(samples, int)
                and not isinstance(samples, bool)
                and samples >= 5
                and _nonnegative(row.get("mean_seconds"))
                and _nonnegative(row.get("p90_seconds"))
                and isinstance(row.get("correct"), int)
                and not isinstance(row["correct"], bool)
                and 0 <= row["correct"] <= samples
                and isinstance(row.get("interruptions"), int)
                and not isinstance(row["interruptions"], bool)
                and row["interruptions"] >= 0
            ):
                complete.add(row["profile"])
        return len(complete) == len(VOICE_PROFILES), f"{len(complete)}/3 profile đã đo đủ"
    except (OSError, ValueError, UnicodeError) as exc:
        return False, f"không đọc được tuning: {type(exc).__name__}"
