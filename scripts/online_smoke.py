"""Kiểm tra API thật với chi phí nhỏ; không thay bài đánh giá bằng micro.

Audio tổng hợp chỉ giữ trong bộ nhớ. Báo cáo không chứa key hoặc header.
"""

import argparse
import asyncio
import base64
import io
import json
import re
import sys
import wave
from datetime import UTC, datetime
from time import perf_counter
from urllib.parse import urlencode

from openai import OpenAI
from websockets.asyncio.client import connect

from voice_agent.clock_tool import current_time_schema, get_current_time
from voice_agent.config import PROJECT_ROOT, load_config
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import build_system_prompt
from voice_agent.tools import knowledge_tool_schema, search_knowledge


def llm_check(client, cfg, question):
    schemas = [knowledge_tool_schema(), current_time_schema()]
    tools = [{"type": "function", "function": s.to_default_dict()} for s in schemas]
    messages = [
        {"role": "system", "content": build_system_prompt(cfg)},
        {"role": "user", "content": question},
    ]
    calls = []
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    start = perf_counter()
    for _ in range(4):
        response = client.chat.completions.create(
            model=cfg.model_for("llm"),
            messages=messages,
            tools=tools,
            temperature=cfg.llm_temperature,
            max_tokens=cfg.llm_max_tokens,
        )
        message = response.choices[0].message
        if not message.tool_calls:
            return {
                "question": question,
                "answer": message.content,
                "tools": calls,
                "elapsed_seconds": round(perf_counter() - start, 3),
            }
        messages.append(message.model_dump(exclude_none=True))
        for call in message.tool_calls:
            if call.function.name == "search_knowledge":
                result = search_knowledge(kb, cfg, json.loads(call.function.arguments)["query"])
            elif call.function.name == "get_current_time":
                result = get_current_time()
            else:
                raise ValueError("Unexpected tool")
            calls.append({"name": call.function.name, "result": result})
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
    raise RuntimeError("Tool loop limit exceeded")


async def tts_check(cfg):
    start = perf_counter()
    audio = bytearray()
    first_audio = None
    url = "wss://api.openai.com/v1/realtime?" + urlencode({"model": cfg.model_for("tts")})
    async with (
        asyncio.timeout(45),
        connect(
            url,
            additional_headers={"Authorization": "Bearer " + cfg.api_key("openai")},
            open_timeout=15,
            max_size=8 * 1024 * 1024,
        ) as websocket,
    ):
        await websocket.send(
            json.dumps(
                {
                    "type": "session.update",
                    "session": {
                        "type": "realtime",
                        "output_modalities": ["audio"],
                        "audio": {
                            "input": {"turn_detection": None},
                            "output": {
                                "format": {"type": "audio/pcm", "rate": 24000},
                                "speed": cfg.tts_speed,
                            },
                        },
                    },
                }
            )
        )
        await websocket.send(
            json.dumps(
                {
                    "type": "response.create",
                    "response": {
                        "conversation": "none",
                        "output_modalities": ["audio"],
                        "instructions": (
                            "Read the provided Vietnamese text aloud exactly, without additions."
                        ),
                        "audio": {"output": {"voice": cfg.tts_voice}},
                        "input": [
                            {
                                "type": "message",
                                "role": "user",
                                "content": [
                                    {
                                        "type": "input_text",
                                        "text": "Xin chào, mình là trợ giảng Voice Lab.",
                                    }
                                ],
                            }
                        ],
                    },
                }
            )
        )
        async for raw in websocket:
            event = json.loads(raw)
            if event["type"] == "error":
                return {"ok": False, "error_code": event.get("error", {}).get("code")}, b""
            if event["type"] == "response.output_audio.delta":
                if first_audio is None:
                    first_audio = round(perf_counter() - start, 3)
                audio.extend(base64.b64decode(event["delta"]))
            if event["type"] == "response.done":
                response = event.get("response", {})
                result = {
                    "ok": bool(audio) and response.get("status") == "completed",
                    "status": response.get("status"),
                    "pcm_bytes": len(audio),
                    "first_audio_seconds_including_connect": first_audio,
                }
                if response.get("status") != "completed":
                    result["status_details"] = response.get("status_details")
                return result, bytes(audio)
    return {"ok": False, "error_code": "no_response_done"}, b""


def safe_error(exc, cfg=None):
    result = {
        "ok": False,
        "error_type": type(exc).__name__,
        "status_code": getattr(exc, "status_code", None),
        "code": getattr(exc, "code", None),
    }
    message = str(getattr(exc, "message", ""))
    if cfg is not None:
        for secret in cfg.api_keys.values():
            if secret:
                message = message.replace(secret, "[REDACTED]")
    message = re.sub(
        r"https?://openrouter\.ai/workspaces/[^\s\"']+",
        "https://openrouter.ai/keys",
        message,
    )
    if message:
        result["message"] = message[:1000]
    return result


def openrouter_tts_check(cfg):
    start = perf_counter()
    audio = bytearray()
    first_audio = None
    with (
        OpenAI(
            api_key=cfg.api_key("openrouter"),
            base_url=cfg.base_url_for("tts"),
            max_retries=0,
            timeout=45,
        ) as client,
        client.audio.speech.with_streaming_response.create(
            model=cfg.model_for("tts"),
            voice=cfg.tts_voice,
            response_format="pcm",
            input="Xin chào, mình là trợ giảng Voice Lab.",
            instructions=cfg.tts_instructions or "Speak Vietnamese clearly.",
        ) as response,
    ):
        for chunk in response.iter_bytes(4096):
            if chunk and first_audio is None:
                first_audio = round(perf_counter() - start, 3)
            audio.extend(chunk)
    return {
        "ok": bool(audio) and len(audio) % 2 == 0,
        "pcm_bytes": len(audio),
        "first_audio_seconds_including_connect": first_audio,
        "sample_rate": 24000,
        "provider": "openrouter",
    }, bytes(audio)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--speech-only", action="store_true", help="Chỉ thử TTS và STT, không gọi LLM"
    )
    args = parser.parse_args()
    cfg = load_config()
    cfg.validate()
    if not cfg.required_providers() <= {"openai", "openrouter"}:
        raise ValueError("Smoke script supports OpenAI and OpenRouter providers")
    report = {
        "generated_at": datetime.now(UTC).isoformat(),
        "measurement": "live_api_smoke_not_microphone_evaluation",
        "models": {k: cfg.model_for(k) for k in ("llm", "stt", "tts")},
        "providers": {k: getattr(cfg, f"{k}_provider") for k in ("llm", "stt", "tts")},
        "llm": [],
    }
    with OpenAI(
        api_key=cfg.api_key(cfg.llm_provider),
        base_url=cfg.base_url_for("llm"),
        max_retries=0,
        timeout=30,
    ) as client:
        quota_blocked = False
        questions = (
            "CP2 knowledge base tối thiểu mấy mục?",
            "Giá vàng hôm nay bao nhiêu?",
            "Bây giờ Việt Nam mấy giờ?",
        )
        for question in () if args.speech_only else questions:
            try:
                result = llm_check(client, cfg, question)
                result["ok"] = bool(result["answer"])
            except Exception as exc:
                result = {"question": question, **safe_error(exc, cfg)}
            report["llm"].append(result)
            print(json.dumps(result, ensure_ascii=False))
            # Không lặp request sinh token nếu tài khoản hết quota.
            if result.get("status_code") in (401, 402, 403, 429):
                quota_blocked = True
                break
        if quota_blocked:
            report["tts"], audio = {"ok": False, "skipped": "llm_rate_limit_or_quota"}, b""
        else:
            try:
                report["tts"], audio = (
                    openrouter_tts_check(cfg)
                    if cfg.tts_provider == "openrouter"
                    else asyncio.run(tts_check(cfg))
                )
            except Exception as exc:
                report["tts"], audio = safe_error(exc, cfg), b""
        print("TTS:", json.dumps(report["tts"], ensure_ascii=False))
        if audio:
            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(24000)
                wav.writeframes(audio)
            try:
                with OpenAI(
                    api_key=cfg.api_key(cfg.stt_provider),
                    base_url=cfg.base_url_for("stt"),
                    max_retries=0,
                    timeout=30,
                ) as stt:
                    start = perf_counter()
                    transcript = stt.audio.transcriptions.create(
                        model=cfg.model_for("stt"),
                        language=cfg.language,
                        file=("synthetic-smoke.wav", buffer.getvalue(), "audio/wav"),
                    )
                report["stt"] = {
                    "ok": bool(transcript.text),
                    "text": transcript.text,
                    "input": "synthetic_tts_audio_not_human_microphone",
                    "elapsed_seconds": round(perf_counter() - start, 3),
                }
            except Exception as exc:
                report["stt"] = safe_error(exc, cfg)
        else:
            report["stt"] = {"ok": False, "skipped": "no_tts_audio"}
    name = "online-speech-smoke.json" if args.speech_only else "online-smoke.json"
    path = PROJECT_ROOT / "report" / name
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Report: report/" + name)
    return (
        0
        if (
            (args.speech_only or len(report["llm"]) == 3)
            and all(r["ok"] for r in report["llm"])
            and report["tts"]["ok"]
            and report["stt"]["ok"]
        )
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
