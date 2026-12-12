# Chạy voice agent bằng OpenRouter

Đã bổ sung provider openrouter độc lập cho LLM, STT và TTS. Tất cả dùng OPENROUTER_API_KEY
và https://openrouter.ai/api/v1. Không gửi key OpenAI cũ tới OpenRouter và không lấy key
OpenRouter để gọi endpoint OpenAI trực tiếp.

## Cấu hình

scripts/configure_openrouter.py đã được chạy để đổi provider/model trong .env, giữ nguyên
credential có sẵn. Chỉ cần điền key thật vào OPENROUTER_API_KEY trên máy.

```dotenv
OPENROUTER_API_KEY=sk-replace_me
LLM_PROVIDER=openrouter
LLM_MODEL=openai/gpt-4.1-mini
STT_PROVIDER=openrouter
STT_MODEL=openai/gpt-4o-mini-transcribe
TTS_PROVIDER=openrouter
TTS_MODEL=google/gemini-2.5-flash-tts
TTS_VOICE=Kore
TTS_SPEED=1.0
```

Không cần OPENAI_API_KEY khi cả ba provider đều là openrouter. Các default trong Python
vẫn tương thích cấu hình OpenAI cũ; .env.example và script thiết lập chọn OpenRouter rõ ràng.
Model OpenRouter phải có dạng author/model; không dùng bare slug gpt-4.1-mini.

## Pipeline và giới hạn

LLM dùng OpenAILLMService với base URL và key OpenRouter. STT dùng OpenAISTTService với
endpoint transcription OpenRouter tương thích multipart của SDK. TTS dùng adapter riêng
OpenRouterTTSService để gửi voice Gemini (Kore) và nhận PCM16 mono 24 kHz; không dùng voice
marin hoặc giao thức Realtime WebSocket OpenAI cho Gemini. Gom audio theo khối 100 ms và
giữ đúng biên mẫu PCM16 khi nhận các chunk lẻ.

Adapter TTS hiện giới hạn ở Gemini TTS, giữ speed=1.0 vì không gửi tham số speed cho Gemini.
instructions có thể dùng để hướng dẫn giọng đọc. Model khác có sample rate/voice khác cần
adapter phù hợp, không chỉ đổi slug một cách tùy ý.

## Kiểm chứng

```powershell
voice-agent check --online
python scripts/online_smoke.py
voice-agent run --profile balanced
```

check --online kiểm tra endpoint /key có xác thực (không dùng catalog /models công khai
để kết luận key hợp lệ). HTTP 402 là thiếu credit; key hợp lệ chưa bảo đảm model hoặc quota.
Smoke gửi ba câu hỏi, system prompt và FAQ liên quan tới nhà cung cấp được cấu hình; tạo
audio tổng hợp ngắn rồi chuyển lại STT. Có phí API. Audio chỉ giữ trong bộ nhớ; kết quả ở
report/online-smoke.json. Đã thử key thật: ba ca LLM/tool và Gemini TTS thành công. STT từng
bị HTTP 402 do hạn mức $0.20 dưới mức tối thiểu audio $0.50; sau khi tăng hạn mức, vòng
TTS → STT đã chạy thành công. STT nghe nhầm tên Voice Lab thành VoiceChat; không xem smoke
test này là chứng minh độ chính xác giọng nói. Xem report/online-speech-smoke.json.
Kiểm thử này không thay micro, barge-in hoặc video; dùng docs/DEMO.md cho phần đó.

Đã kiểm thử factory tách key/endpoint, missing key, model slug, tốc độ Gemini, endpoint
kiểm tra key và request TTS với HTTP mock. UI runner khởi động thành công. API thực tế
cần key OpenRouter hợp lệ có quota. Model audio được đối chiếu catalog công khai ngày 12/12/2026.
Lệnh `python scripts/online_smoke.py --speech-only` chỉ thử lại TTS/STT, không lặp các request
LLM đã thành công; ghi riêng report/online-speech-smoke.json.

Nguồn tích hợp: [OpenRouter STT](https://openrouter.ai/docs/guides/overview/multimodal/stt),
[OpenRouter TTS](https://openrouter.ai/docs/guides/overview/multimodal/tts),
[xác thực](https://openrouter.ai/docs/api_reference/authentication).
