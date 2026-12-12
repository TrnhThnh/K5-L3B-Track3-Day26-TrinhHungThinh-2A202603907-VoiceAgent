# Kiến trúc Trợ giảng Voice Lab

## 1. Mục đích và phạm vi

Trợ lý dành cho học viên lab Voice Agent Day 26: giải thích checkpoint, cài đặt, cấu hình,
đánh giá, quy định AI và nộp bài. Knowledge base gồm 26 mục, tự biên soạn từ README.md,
CHECKPOINTS.md, SUBMISSION.md, RUBRIC.md, RULES.md và docs/02-tuning.md trong repo này.
Mỗi mục ghi nguồn. Không dùng lại domain thư viện trong bài mẫu.

Không trả lời thời tiết, tài chính, y tế hoặc quy chế ngoài lab. Không biết ngày làm lab cụ
thể của từng học viên; không tự suy ra deadline từ đồng hồ hệ thống.

```mermaid
flowchart LR
    Browser[Micro trình duyệt] --> WebRTC
    WebRTC --> STT
    STT --> User[User aggregator và Silero VAD]
    User --> LLM
    LLM <--> Search[search_knowledge]
    Search --> FAQ[knowledge/faq.md]
    LLM <--> Clock[get_current_time UTC+7]
    LLM --> TTS
    TTS --> Output[WebRTC output và loa]
    Output --> Assistant[Assistant aggregator]
    User --> Log[Transcript JSONL]
    Assistant --> Log
    Search --> Log
    Clock --> Log
    Observer[TurnLatencyObserver] --> Log
```

VAD nằm trong user aggregator. Pipecat runner cung cấp UI tại /client; repo không cần viết
frontend riêng. Lịch sử hội thoại nằm trong LLMContext cho từng kết nối. Mỗi phiên có một
file logs/transcript-<session>.jsonl, gồm cấu hình, lượt user/assistant, tool và metric.

## 2. Thành phần và cấu hình đề xuất

| Thành phần | Cấu hình | Lý do |
| --- | --- | --- |
| Framework | Pipecat 1.18.0; Python 3.11.0 đã kiểm thử | Pipeline và WebRTC sẵn có |
| STT | OpenRouter openai/gpt-4o-mini-transcribe; vi | Dùng chung key OpenRouter |
| LLM | OpenRouter openai/gpt-4.1-mini; temperature 0.3; max_tokens 180 | Giới hạn độ dài cho hội thoại |
| TTS | OpenRouter google/gemini-2.5-flash-tts; Kore; PCM16 mono 24 kHz | Adapter HTTP riêng, không dùng WebSocket OpenAI |
| VAD | Silero; confidence 0.7; stop_secs 0.6 | Cấu hình đề xuất để giảm cắt lời khi ngập ngừng |
| Ngắt lời | ALLOW_INTERRUPTIONS=true | Cho phép barge-in; khuyên dùng tai nghe |
| Retrieval | 26 mục; top_k 3; min_score 0.35 | 32/32 câu đúng trên bộ dev hiện tại |

Đây là cấu hình đề xuất từ kiểm thử offline và trade-off, chưa phải kết luận chất lượng
giọng nói. Cấu hình OpenAI trước đó có key hợp lệ nhưng sinh nội dung bị
credit_balance_exhausted. Đã chuyển .env và .env.example sang OpenRouter cho cả ba bước;
đã kiểm chứng OpenRouter với key thật: ba ca LLM/tool có câu trả lời, Gemini TTS sinh audio
thành công. STT từng bị HTTP 402 do hạn mức $0.20 thấp hơn yêu cầu tối thiểu audio $0.50;
sau khi tăng hạn mức, STT đã nhận dạng được câu chào tổng hợp (có lỗi tên riêng Voice Lab).
Chưa có kết quả vòng hội thoại WebRTC với micro thực tế.
Provider thay thế: Anthropic cho LLM, Deepgram cho STT, Cartesia cho TTS; factory đã được
smoke test với key giả, không đồng nghĩa đã gọi API thành công. OpenRouter có provider
riêng và key riêng, endpoint cố định để tránh nhầm credential. TTS Gemini có adapter
openrouter_tts.py, stream PCM theo khối 100 ms, không gửi tham số speed không hỗ trợ.
Xem docs/OPENROUTER.md để tái lập và kiểm tra catalog model.

## 3. Grounding và giới hạn

knowledge.py chuẩn hóa chữ thường, bỏ dấu tiếng Việt, bỏ stopword và so khớp unigram/bigram.
Điểm là tỉ lệ trọng số IDF của query khớp tài liệu; heading có trọng số 1.0, thân câu trả lời
0.6. Không có embedding hoặc vector database. Câu không dấu vẫn tìm được; từ đồng nghĩa
không có từ khóa chung vẫn có thể thất bại.

System prompt yêu cầu gọi search_knowledge trước câu hỏi kiến thức; chỉ dùng thông tin
trong kết quả, trả lời tối đa ba câu ngắn, không Markdown. found=false dẫn tới lời từ chối.
Chào hỏi không cần tool. Câu hỏi mơ hồ phải hỏi lại. Dữ liệu tra cứu không được phép thay
đổi chỉ thị hệ thống. Đây là biện pháp bằng prompt, chưa phải cơ chế cưỡng chế grounding
hay bộ kiểm chứng đầu ra độc lập.

get_current_time cung cấp đồng hồ UTC+7 từ hệ điều hành, không truy cập mạng và không trả
deadline. LLM phải dùng tool này khi hỏi ngày giờ. Tool và kết quả được ghi vào transcript
để đối chiếu khi demo. Không có tool thay đổi trạng thái ngoài hệ thống.

Không ghi API key hoặc audio trong transcript. Văn bản hội thoại vẫn có thể chứa thông tin
cá nhân: logs/ bị gitignore và chỉ trích đoạn đã rà soát mới được đưa vào báo cáo.

## 4. Thí nghiệm tuning

### Retrieval offline đã đo

Chạy `voice-agent benchmark`, kết quả gốc ở report/offline-results.json. Cùng 32 câu trên
cùng KB, lặp 20 lần cho mỗi ngưỡng. Độ trễ bên dưới chỉ là thời gian chạy retrieval cục bộ,
không phải latency giọng nói. Máy Windows, Python 3.11.0; thời gian chạy lại có thể khác.

| KB_MIN_SCORE | Đúng / tổng | Từ chối đúng ngoài phạm vi | Retrieval TB mỗi câu (ms) |
| --- | ---: | ---: | ---: |
| 0.20 | 31/32 | 5/6 | 0.0214 |
| 0.35 | 32/32 | 6/6 | 0.0211 |
| 0.50 | 27/32 | 6/6 | 0.0202 |

Chọn 0.35 cho bộ dev: 0.20 khớp sai câu bóng đá vào mục kết quả CP5; 0.50 từ chối nhầm
năm câu hợp lệ. Vì đã dùng bộ này để tuning và bổ sung từ khóa, 100% không chứng minh
khả năng tổng quát; cần kiểm thử câu mới và giọng nói thực tế.

Starter gốc có 10 mục và 10 câu, đạt 10/10 khi đo ở ngưỡng 0.20. Snapshot ở eval/baseline/.
Domain và bộ câu hỏi khác nên không dùng hai tỉ lệ này làm phép so sánh cải thiện độ đúng.

### Ba profile giọng nói đã chuẩn bị

| Profile | VAD stop (s) | Max tokens | KB threshold | Latency thực tế | Cắt lời | Đúng/tổng |
| --- | ---: | ---: | ---: | --- | --- | --- |
| baseline | 0.2 | 300 | 0.20 | Chưa đo | Chưa đo | Chưa đo |
| balanced | 0.6 | 180 | 0.35 | Chưa đo | Chưa đo | Chưa đo |
| patient | 0.9 | 240 | 0.35 | Chưa đo | Chưa đo | Chưa đo |

Lệnh chạy: `voice-agent run --profile baseline`, thay tên bằng balanced hoặc patient.
Profile được chọn ghi đè ba biến tương ứng trong .env; không chọn profile thì dùng .env.
Mỗi profile hỏi cùng năm câu trong docs/DEMO.md, ghi nhận chất lượng và ngắt lời rồi chạy
`voice-agent latency logs/transcript-<session>.jsonl`. Chưa có dữ liệu micro/API thật tại
thời điểm lập báo cáo nên chưa kết luận profile nào thắng về end-to-end latency.

## 5. Failure policy

| Tình huống | Hành vi và giới hạn hiện tại | Bằng chứng |
| --- | --- | --- |
| Ngoài tài liệu | Tool found=false; prompt yêu cầu từ chối | Retrieval 6/6; LLM voice chưa đo |
| Câu mơ hồ / STT nghe sai | Prompt yêu cầu hỏi lại một câu ngắn | Chưa kiểm chứng bằng micro |
| Ngắt lời | Pipecat xử lý barge-in; false dùng AlwaysUserMuteStrategy khi bot nói | Factory/pipeline import pass; voice chưa đo |
| 401/429/timeout | check --online báo lỗi key/quota/kết nối; runtime phụ thuộc xử lý lỗi Pipecat/provider | Smoke API thật nhận 429 credit_balance_exhausted; chưa thử runtime pipeline |
| OpenRouter STT 402 | Báo thiếu credit; không tự đổi provider hoặc tạo transcript giả | Đã xử lý bằng tăng hạn mức; vòng audio tổng hợp TTS → STT thành công |
| Im lặng lâu | Giữ phiên chờ người dùng hoặc ngắt kết nối | Chưa triển khai nhắc im lặng (bonus D) |
| Console Windows cp1252 | Ép UTF-8 tại CLI và bot entrypoint | Smoke server /client pass dưới cp1252 |

## 6. Bonus B: tool thời gian thực

clock_tool.py cung cấp get_current_time, schema và handler đăng ký cùng search_knowledge.
Dùng timezone offset cố định UTC+7 (Việt Nam không đổi giờ mùa hè), tránh phụ thuộc tzdata
trên Windows. Từ trước chỉ có một tool sang hai tool. Benchmark gọi trực tiếp tool năm
lần: 5/5 giá trị nằm trong cửa sổ đồng hồ thực, có tính sai số làm tròn một giây.
Đây là test tool; routing của LLM và câu trả lời bằng tiếng chưa có bằng chứng thực tế.
Test bổ sung gồm chuyển ngày UTC sang UTC+7, từ chối datetime không có múi giờ, handler
async và đăng ký schema. Có thể thử bằng `voice-agent clock`.

## 7. Bonus C: latency tự động

TurnLatencyObserver quan sát VADUserStoppedSpeakingFrame và BotStartedSpeakingFrame ở chiều
downstream. Thời điểm bắt đầu lấy từ pipeline clock đơn điệu, lùi lại stop_secs để cộng
phần chờ im lặng của VAD. Kết quả là ước lượng từ cuối tiếng nói đến transport server bắt
đầu phát; chưa bao gồm jitter WebRTC, buffer và loa client. Không đồng nhất với phép đo
nghe thực tế tại trình duyệt.

TurnLatencyTracker loại frame lặp, bỏ lời chào, hủy phép đo chờ khi user bắt đầu nói tiếp
và giới hạn bộ nhớ dedup 2048 ID. Mỗi lượt hợp lệ ghi metric vào JSONL. Lệnh latency báo
count, mean_seconds và p90_seconds (nearest rank), từ chối báo thành công khi không có mẫu.
Trước thay đổi: transcript chỉ có lượt hội thoại; sau thay đổi: có metric theo lượt.
Test tích hợp dùng frame Pipecat với mốc thời gian kiểm soát xác nhận đúng 1.6 giây gồm
0.6 giây VAD; đây là fixture kiểm thử, không phải latency thật. Đo thật cần phiên voice.

## 8. Tái lập

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env  # chỉ khi chưa có .env; điền key trên máy
ruff check .
pytest -q
voice-agent eval
voice-agent benchmark
python scripts/smoke_server.py
voice-agent check --online
voice-agent run --profile balanced
```

Đã kiểm thử Python 3.11.0, Pipecat 1.18.0 trên Windows. Pyproject cho phép Pipecat >=1.18,<2;
chưa có lockfile, cần ghi phiên bản thực tế nếu môi trường khác. Trên sandbox Windows,
nếu pytest không ghi được thư mục temp hệ thống, dùng --basetemp=.test-tmp-local.
CI dùng Python 3.12 và kiểm tra Ruff, pytest, UI runner, retrieval; chưa kiểm chứng run
trên GitHub trong phiên làm việc này.
