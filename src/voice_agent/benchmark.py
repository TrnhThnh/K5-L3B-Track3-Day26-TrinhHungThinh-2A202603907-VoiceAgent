"""Benchmark retrieval tái lập; không gọi API, không giả lập số liệu giọng nói."""

import json
import platform
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean
from time import perf_counter

from .clock_tool import get_current_time
from .config import PROJECT_ROOT, AgentConfig
from .evaluation import accuracy, load_cases, run_eval
from .knowledge import KnowledgeBase


def benchmark(output: Path) -> dict:
    kb = KnowledgeBase.from_file(PROJECT_ROOT / "knowledge/faq.md")
    cases = load_cases(PROJECT_ROOT / "eval/questions.json")
    rows = []
    for threshold in (0.2, 0.35, 0.5):
        cfg = replace(AgentConfig(), kb_min_score=threshold)
        durations = []
        for _ in range(20):
            start = perf_counter()
            results = run_eval(kb, cfg, cases)
            durations.append((perf_counter() - start) * 1000 / len(cases))
        rows.append(
            {
                "kb_min_score": threshold,
                "accuracy": accuracy(results),
                "passed": sum(r.passed for r in results),
                "total": len(results),
                "out_of_scope_correct": sum(r.passed for r in results if r.case.expect is None),
                "out_of_scope_total": sum(c.expect is None for c in cases),
                "retrieval_mean_ms_per_question": round(mean(durations), 4),
                "failures": [
                    {"question": r.case.question, "expected": r.case.expect, "got": r.got}
                    for r in results
                    if not r.passed
                ],
            }
        )
    clock_results = []
    for _ in range(5):
        before = datetime.now(UTC).timestamp()
        value = get_current_time()
        after = datetime.now(UTC).timestamp()
        instant = datetime.fromisoformat(value["datetime"]).timestamp()
        clock_results.append(before - 1 <= instant <= after)
    baseline = PROJECT_ROOT / "eval/baseline"
    baseline_results = run_eval(
        KnowledgeBase.from_file(baseline / "faq.md"),
        replace(AgentConfig(), kb_min_score=0.2),
        load_cases(baseline / "questions.json"),
    )
    report = {
        "generated_at": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "measurement": "offline_retrieval_only",
        "repetitions": 20,
        "kb_entries": len(kb),
        "configurations": rows,
        "starter_baseline": {
            "accuracy": accuracy(baseline_results),
            "total": len(baseline_results),
            "note": "Different domain and cases; not a before/after accuracy comparison.",
        },
        "bonus_clock": {
            "live_checks_passed": sum(clock_results),
            "total": len(clock_results),
            "baseline_registered_tools": ["search_knowledge"],
            "new_registered_tools": ["search_knowledge", "get_current_time"],
            "note": "Direct tool checks, not an LLM routing or voice evaluation.",
        },
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report
