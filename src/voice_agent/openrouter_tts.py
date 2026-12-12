"""Gemini TTS qua endpoint HTTP OpenRouter, PCM16 mono 24 kHz.

Không dùng danh sách voice OpenAI hoặc WebSocket Realtime OpenAI cho Gemini.
"""

from dataclasses import dataclass

from openai import AsyncOpenAI
from pipecat.frames.frames import ErrorFrame, TTSAudioRawFrame
from pipecat.services.settings import TTSSettings
from pipecat.services.tts_service import TTSService


@dataclass
class OpenRouterTTSSettings(TTSSettings):
    instructions: str | None = None


class OpenRouterTTSService(TTSService):
    Settings = OpenRouterTTSSettings

    def __init__(self, *, api_key, base_url, settings, sample_rate=24000):
        if sample_rate != 24000:
            raise ValueError("Gemini TTS requires 24000 Hz")
        super().__init__(
            sample_rate=sample_rate,
            push_start_frame=True,
            push_stop_frames=True,
            settings=settings,
        )
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, max_retries=0, timeout=45)

    def can_generate_metrics(self):
        return True

    async def cleanup(self):
        await super().cleanup()
        await self._client.close()

    async def run_tts(self, text: str, context_id: str):
        params = {
            "model": self._settings.model,
            "input": text,
            "voice": self._settings.voice,
            "response_format": "pcm",
        }
        if self._settings.instructions:
            params["instructions"] = self._settings.instructions
        try:
            async with self._client.audio.speech.with_streaming_response.create(
                **params
            ) as response:
                await self.start_tts_usage_metrics(text)
                pending = b""
                emitted = False
                # 100 ms PCM16; không phụ thuộc sample_rate lifecycle trước StartFrame.
                async for chunk in response.iter_bytes(4800):
                    pending += chunk
                    size = len(pending) - len(pending) % 2
                    if size:
                        emitted = True
                        await self.stop_ttfb_metrics()
                        yield TTSAudioRawFrame(
                            pending[:size],
                            24000,
                            1,
                            context_id=context_id,
                        )
                        pending = pending[size:]
                if pending:
                    yield ErrorFrame(error="OpenRouter TTS returned incomplete PCM16 audio")
                elif not emitted:
                    yield ErrorFrame(error="OpenRouter TTS returned no audio")
        except Exception as exc:
            # Chỉ ghi loại lỗi/status, không ghi header hoặc credential trong exception.
            status = getattr(exc, "status_code", None)
            yield ErrorFrame(error=f"OpenRouter TTS: {type(exc).__name__} (HTTP {status})")
