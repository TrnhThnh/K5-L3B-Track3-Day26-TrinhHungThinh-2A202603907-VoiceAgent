from datetime import UTC, datetime

import pytest

from voice_agent.clock_tool import current_time_handler, get_current_time


def test_vietnam_date_rolls_over_at_utc_17():
    result = get_current_time(datetime(2026, 12, 12, 18, 30, tzinfo=UTC))
    assert result["date"] == "2026-12-13"
    assert result["time"] == "01:30:00"
    assert result["datetime"].endswith("+07:00")


def test_naive_datetime_rejected():
    with pytest.raises(ValueError, match="múi giờ"):
        get_current_time(datetime(2026, 12, 12))


async def test_clock_handler_returns_live_time():
    captured = {}

    class Params:
        @staticmethod
        async def result_callback(result):
            captured.update(result)

    before = datetime.now(UTC)
    await current_time_handler(Params())
    after = datetime.now(UTC)
    actual = datetime.fromisoformat(captured["datetime"])
    assert before.timestamp() - 1 <= actual.timestamp() <= after.timestamp()


def test_clock_schema_registers_on_llm(base_env):
    from voice_agent.clock_tool import CURRENT_TIME, current_time_schema
    from voice_agent.config import load_config
    from voice_agent.services import build_llm

    llm = build_llm(load_config(base_env), "test")
    llm.register_function(CURRENT_TIME, current_time_handler)
    assert llm.has_function(CURRENT_TIME)
    assert current_time_schema().name == CURRENT_TIME
