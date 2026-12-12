"""Bonus C: ghép cuối lượt người dùng với đầu lượt âm thanh bot."""

import math
from collections import deque
from collections.abc import Callable
from statistics import mean


class TurnLatencyTracker:
    """Mỗi frame chỉ xử lý một lần dù đi qua nhiều processor.

    Timestamps có cùng đơn vị giây và cùng đồng hồ đơn điệu. Một lượt mới
    hủy phép đo đang chờ; lời chào không có user stop nên không được tính.
    """

    def __init__(self, record: Callable[..., None]):
        self.record = record
        self.pending: float | None = None
        self._seen: set[int] = set()
        self._order: deque[int] = deque()

    def observe(self, frame_id: int, kind: str, timestamp: float) -> None:
        if frame_id in self._seen:
            return
        self._seen.add(frame_id)
        self._order.append(frame_id)
        if len(self._order) > 2048:
            self._seen.discard(self._order.popleft())
        if kind == "user_start":
            self.pending = None
        elif kind == "user_stop":
            self.pending = timestamp
        elif kind == "bot_start" and self.pending is not None:
            elapsed = timestamp - self.pending
            self.pending = None
            if math.isfinite(elapsed) and elapsed >= 0:
                self.record(
                    "metric",
                    "turn_latency",
                    latency_seconds=round(elapsed, 6),
                    measurement="estimated_silence_to_transport_bot_start",
                )


def latency_summary(records: list[dict]) -> dict[str, int | float | None]:
    values = []
    for row in records:
        if row.get("role") != "metric" or row.get("text") != "turn_latency":
            continue
        value = row.get("latency_seconds")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        if math.isfinite(value) and value >= 0:
            values.append(float(value))
    values.sort()
    return {
        "count": len(values),
        "mean_seconds": round(mean(values), 6) if values else None,
        "p90_seconds": round(values[math.ceil(len(values) * 0.9) - 1], 6) if values else None,
    }
