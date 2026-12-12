"""Bonus B: tra giờ Việt Nam trực tiếp thay vì đoán từ tài liệu tĩnh."""

from datetime import UTC, datetime, timedelta, timezone

CURRENT_TIME = "get_current_time"
VIETNAM_TZ = timezone(timedelta(hours=7))


def get_current_time(now: datetime | None = None) -> dict[str, str]:
    instant = now if now is not None else datetime.now(UTC)
    if instant.tzinfo is None:
        raise ValueError("now phải có múi giờ")
    local = instant.astimezone(VIETNAM_TZ)
    return {
        "datetime": local.isoformat(timespec="seconds"),
        "date": local.date().isoformat(),
        "time": local.strftime("%H:%M:%S"),
        "timezone": "Asia/Ho_Chi_Minh (UTC+07:00)",
        "note": "Không có ngày deadline cụ thể; không suy ra hạn nộp từ ngày hiện tại.",
    }


def current_time_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=CURRENT_TIME,
        description="Xem ngày giờ hiện tại ở Việt Nam. Dùng khi hỏi mấy giờ hoặc ngày hôm nay.",
        properties={},
        required=[],
    )


async def current_time_handler(params) -> None:
    await params.result_callback(get_current_time())


def make_clock_handler(audit):
    async def handler(params) -> None:
        result = get_current_time()
        audit("tool", CURRENT_TIME, result=result)
        await params.result_callback(result)

    return handler
