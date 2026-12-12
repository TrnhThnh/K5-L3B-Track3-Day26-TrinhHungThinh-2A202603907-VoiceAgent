from voice_agent.latency import TurnLatencyTracker, latency_summary


def test_greeting_duplicate_and_interrupted_turn_are_excluded():
    rows = []
    tracker = TurnLatencyTracker(lambda *args, **kwargs: rows.append(kwargs))
    tracker.observe(1, "bot_start", 1.0)  # lời chào
    tracker.observe(2, "user_stop", 2.0)
    tracker.observe(2, "user_stop", 2.9)  # frame đi qua processor khác
    tracker.observe(3, "bot_start", 3.25)
    tracker.observe(3, "bot_start", 3.9)
    tracker.observe(4, "user_stop", 4.0)
    tracker.observe(5, "user_start", 4.2)  # người dùng nói tiếp
    tracker.observe(6, "bot_start", 4.5)
    assert [row["latency_seconds"] for row in rows] == [1.25]


def test_summary_uses_nearest_rank_p90_and_ignores_invalid_records():
    rows = [
        {"role": "metric", "text": "turn_latency", "latency_seconds": n / 10} for n in range(1, 11)
    ]
    rows += [{"role": "user", "text": "turn_latency", "latency_seconds": 99}]
    rows += [
        {"role": "metric", "text": "turn_latency", "latency_seconds": v}
        for v in [None, -1, True, float("nan"), float("inf")]
    ]
    assert latency_summary(rows) == {"count": 10, "mean_seconds": 0.55, "p90_seconds": 0.9}
    assert latency_summary([]) == {"count": 0, "mean_seconds": None, "p90_seconds": None}


def test_dedup_memory_is_bounded():
    tracker = TurnLatencyTracker(lambda *args, **kwargs: None)
    for index in range(5000):
        tracker.observe(index, "user_start", float(index))
    assert len(tracker._seen) == 2048
