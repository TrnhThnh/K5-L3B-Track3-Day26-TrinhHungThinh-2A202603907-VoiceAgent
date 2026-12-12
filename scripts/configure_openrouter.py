"""Chuyển cấu hình .env sang OpenRouter, giữ nguyên các credential đã có."""

import re

from voice_agent.config import PROJECT_ROOT

path = PROJECT_ROOT / ".env"
text = path.read_text(encoding="utf-8") if path.exists() else ""
values = {
    "LLM_PROVIDER": "openrouter",
    "LLM_MODEL": "openai/gpt-4.1-mini",
    "LLM_BASE_URL": "https://openrouter.ai/api/v1",
    "STT_PROVIDER": "openrouter",
    "STT_MODEL": "openai/gpt-4o-mini-transcribe",
    "TTS_PROVIDER": "openrouter",
    "TTS_MODEL": "google/gemini-2.5-flash-tts",
    "TTS_VOICE": "Kore",
    "TTS_SPEED": "1.0",
}
if not re.search(r"^OPENROUTER_API_KEY=", text, re.M):
    values["OPENROUTER_API_KEY"] = "sk-replace_me"
for name, value in values.items():
    pattern = rf"^{name}=.*$"
    if re.search(pattern, text, re.M):
        text = re.sub(pattern, lambda match, n=name, v=value: n + "=" + v, text, flags=re.M)
    else:
        text = text.rstrip() + "\n" + name + "=" + value + "\n"
path.write_text(text, encoding="utf-8")
print("Configured OpenRouter LLM/STT/TTS. Existing credentials preserved; no key printed.")
