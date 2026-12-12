import json

import httpx
import pytest

from voice_agent.cli import ping_provider
from voice_agent.config import OPENROUTER_BASE_URL, ConfigError, load_config
from voice_agent.services import build_llm, build_stt, build_tts


def router_config(base_env, **overrides):
    return load_config(
        {
            "KNOWLEDGE_PATH": base_env["KNOWLEDGE_PATH"],
            "LLM_PROVIDER": "openrouter",
            "STT_PROVIDER": "openrouter",
            "TTS_PROVIDER": "openrouter",
            "OPENROUTER_API_KEY": "router-test-key",
            **overrides,
        }
    )


def test_one_router_key_covers_all_services_without_openai_key(base_env):
    cfg = router_config(base_env)
    cfg.validate()
    assert cfg.required_providers() == {"openrouter"}
    assert cfg.tts_voice == "Kore"
    for kind in ("llm", "stt", "tts"):
        assert cfg.base_url_for(kind) == OPENROUTER_BASE_URL
    for service in (build_llm(cfg, "test"), build_stt(cfg), build_tts(cfg)):
        assert str(service._client.base_url).rstrip("/") == OPENROUTER_BASE_URL
        assert service._client.api_key == "router-test-key"


def test_missing_router_key_never_uses_openai_key(base_env):
    cfg = router_config(base_env, OPENROUTER_API_KEY="", OPENAI_API_KEY="openai-test-key")
    with pytest.raises(ConfigError, match="OPENROUTER_API_KEY"):
        cfg.validate()


def test_router_rejects_bare_model_and_incompatible_tts_speed(base_env):
    with pytest.raises(ConfigError, match="author/model"):
        router_config(base_env, LLM_MODEL="gpt-4.1-mini").validate()
    with pytest.raises(ConfigError, match="TTS_SPEED"):
        router_config(base_env, TTS_SPEED="1.2").validate()


def test_key_check_uses_authenticated_endpoint_not_public_models(base_env, monkeypatch):
    def get(url, *, headers, timeout):
        assert url == OPENROUTER_BASE_URL + "/key"
        assert headers["Authorization"] == "Bearer router-test-key"
        return httpx.Response(200)

    monkeypatch.setattr(httpx, "get", get)
    assert ping_provider(router_config(base_env), "openrouter")[0]


async def test_gemini_tts_uses_kore_pcm_and_omits_unsupported_speed(base_env):
    from pipecat.frames.frames import TTSAudioRawFrame

    def respond(request):
        body = json.loads(request.content)
        assert str(request.url) == OPENROUTER_BASE_URL + "/audio/speech"
        assert body["voice"] == "Kore"
        assert body["response_format"] == "pcm"
        assert "speed" not in body
        return httpx.Response(
            200, content=b"\x01\x02\x03\x04", headers={"Content-Type": "audio/pcm"}
        )

    service = build_tts(router_config(base_env))
    await service._client.close()
    from openai import AsyncOpenAI

    async with (
        httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http,
        AsyncOpenAI(
            api_key="router-test-key", base_url=OPENROUTER_BASE_URL, http_client=http
        ) as client,
    ):
        service._client = client
        frames = [frame async for frame in service.run_tts("test", "context")]
    assert all(isinstance(f, TTSAudioRawFrame) for f in frames)
    assert b"".join(f.audio for f in frames) == b"\x01\x02\x03\x04"
    assert all(f.sample_rate == 24000 for f in frames)


async def test_router_stt_sends_multipart_to_router_not_openai(base_env):
    from openai import AsyncOpenAI

    def respond(request):
        assert str(request.url) == OPENROUTER_BASE_URL + "/audio/transcriptions"
        assert "multipart/form-data" in request.headers["content-type"]
        assert b"openai/gpt-4o-mini-transcribe" in request.content
        return httpx.Response(200, json={"text": "xin chào"})

    service = build_stt(router_config(base_env))
    await service._client.close()
    async with (
        httpx.AsyncClient(transport=httpx.MockTransport(respond)) as http,
        AsyncOpenAI(
            api_key="router-test-key", base_url=OPENROUTER_BASE_URL, http_client=http
        ) as client,
    ):
        service._client = client
        result = await service._transcribe(b"test audio")
    assert result.text == "xin chào"
