import csv
import json

from voice_agent.evaluation import EvalCase
from voice_agent.evidence import tuning_evidence, voice_evidence


def test_voice_sheet_requires_measured_data_and_finite_latency(tmp_path):
    path = tmp_path / "voice.csv"
    row = dict(
        question="test",
        expected_heading="OUT_OF_SCOPE",
        status="pending",
        session="session1",
        stt_text="test",
        bot_answer="refusal",
        correct="true",
        latency_seconds="1.2",
    )

    def write():
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(row))
            writer.writeheader()
            writer.writerow(row)

    write()
    assert not voice_evidence(path, [EvalCase("test", None)])[0]
    row["status"] = "measured"
    write()
    assert voice_evidence(path, [EvalCase("test", None)])[0]
    row["latency_seconds"] = "nan"
    write()
    assert not voice_evidence(path, [EvalCase("test", None)])[0]


def test_tuning_requires_three_distinct_profiles_not_duplicates(tmp_path):
    path = tmp_path / "tuning.json"
    row = dict(
        profile="baseline",
        status="measured",
        session="s1",
        samples=5,
        mean_seconds=1.2,
        p90_seconds=1.4,
        correct=4,
        interruptions=1,
    )
    path.write_text(json.dumps([row] * 3), encoding="utf-8")
    assert not tuning_evidence(path)[0]
    rows = [{**row, "profile": p} for p in ("baseline", "balanced", "patient")]
    path.write_text(json.dumps(rows), encoding="utf-8")
    assert tuning_evidence(path)[0]
    rows[0]["samples"] = 4
    path.write_text(json.dumps(rows), encoding="utf-8")
    assert not tuning_evidence(path)[0]
