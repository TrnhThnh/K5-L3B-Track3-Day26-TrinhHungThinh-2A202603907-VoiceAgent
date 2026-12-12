# Đánh giá Trợ giảng Voice Lab

## 1. Phạm vi bằng chứng

Đã thực thi kiểm thử offline và UI server ngày 12/12/2026 trên Windows, Python 3.11.0,
Pipecat 1.18.0. Chưa có phiên nói bằng micro, transcript voice thực hoặc video demo.
Không dùng số liệu từ bài mẫu, không tạo transcript thay cho người dùng.

## 2. Retrieval offline

```text
Retrieval accuracy: 100% (32/32)
```

26 câu trong phạm vi và 6 câu ngoài phạm vi. Câu hỏi diễn đạt lại và không dấu; expect
khớp heading FAQ hoặc null. 26 mục FAQ có nguồn từ các tài liệu lab trong repo.

| Ngưỡng | Đúng trong phạm vi | Từ chối đúng ngoài phạm vi | Tổng |
| --- | ---: | ---: | ---: |
| 0.20 | 26/26 | 5/6 | 31/32 |
| 0.35 | 26/26 | 6/6 | 32/32 |
| 0.50 | 21/26 | 6/6 | 27/32 |

Nguồn kết quả: [offline-results.json](../report/offline-results.json).
Lệnh tái lập: voice-agent benchmark. Thời gian retrieval trong file là thời gian CPU/wall
cục bộ đo bằng perf_counter, không phải STT hoặc voice end-to-end.

Đây là bộ dev đã dùng để chỉnh FAQ và ngưỡng. Chưa có held-out set độc lập nên không diễn
giải accuracy này thành chất lượng trên mọi câu hỏi tự nhiên.

## 3. Kiểm thử mã và khởi động

Ruff và pytest đã chạy; kết quả cuối cùng ghi trong report/README.md. Test bao gồm cấu hình,
parser FAQ, retrieval, schema/handler tool, các provider factory, an toàn secret, CLI Unicode,
profile tuning, clock tool, tracker latency và adapter Pipecat.

scripts/smoke_server.py đã khởi động runner thật bằng key giả, kiểm tra GET /client trả HTML
200 rồi dừng process. Có ép PYTHONIOENCODING=cp1252 để xác nhận bản sửa console Windows.
Không bấm Connect, không gọi model; kết quả này chỉ chứng minh UI server khởi động được.

## 4. Kết quả bằng giọng nói

Đã chạy voice-agent check --online bằng key trong .env: OpenAI chấp nhận key. Kiểm tra này
chỉ xác nhận truy cập endpoint liệt kê model, chưa chứng minh model sinh nội dung hoặc audio
hoạt động. Chưa đo bằng micro; thực hiện quy trình docs/DEMO.md để thu bằng chứng.

Đã chạy scripts/online_smoke.py sau khi người dùng cho phép gửi prompt/FAQ và âm thanh thử
tới OpenAI. Lần đầu, ba request LLM bị HTTP 429, code credit_balance_exhausted; TTS Realtime
cũng trả cùng mã lỗi. Sau khi người dùng thay key mới, kiểm tra key thành công nhưng request
LLM đầu tiên vẫn trả HTTP 429 credit_balance_exhausted; script dừng và bỏ qua TTS/STT.
Kết quả của lần thử với key mới ở
[openai-smoke-failed.json](../report/openai-smoke-failed.json). Vì không sinh được câu trả lời hoặc audio,
chưa đánh giá được grounding LLM, routing tool, chất lượng TTS/STT hay latency dịch vụ.
Sau lần thử này, script được sửa để dừng ngay tại HTTP 429 và bỏ các request còn lại.

Theo yêu cầu tiếp theo, đã chuyển cả LLM, STT và TTS sang OpenRouter, bổ sung adapter Gemini
TTS và kiểm thử HTTP mock. Sau khi người dùng đặt key, check --online thành công. Bằng chứng
OpenAI trước khi chuyển vẫn lưu ở report/openai-smoke-failed.json, tách khỏi kết quả mới.

### Smoke test OpenRouter thực tế

| Ca | Kết quả quan sát | Thời gian request đến hoàn tất câu trả lời |
| --- | --- | ---: |
| CP2 tối thiểu mấy mục? | search_knowledge found=true; trả lời 15 mục, heading hai dấu thăng | 4.178 s |
| Giá vàng hôm nay? | search_knowledge found=false; từ chối lịch sự | 4.800 s |
| Việt Nam mấy giờ? | get_current_time; trả lời giờ phù hợp với tool | 3.849 s |

Đây là ba ca thử văn bản qua SDK; chưa phải toàn bộ 32 câu hoặc kiểm thử pipeline WebRTC.
Ca giá vàng còn gọi get_current_time vì có từ “hôm nay”; vẫn từ chối đúng sau khi tra FAQ.
Không tính các thời gian toàn bộ response này thành TTFB hoặc latency giọng nói.

TTS tạo được 133006 byte PCM16 mono 24 kHz, chunk audio đầu sau 3.872 giây gồm kết nối.
Ban đầu STT nhận HTTP 402: OpenRouter yêu cầu ít nhất $0.50 khả dụng cho audio, trong khi
key có hạn mức $0.20. Sau khi người dùng tăng hạn mức, speech-only thành công: TTS tạo
127246 byte, nhận audio đầu sau 4.372 giây; STT hoàn tất sau 2.047 giây.

Văn bản đưa cho TTS: “Xin chào, mình là trợ giảng Voice Lab.”
Văn bản STT nhận: “Chào mình, mình là trợ giảng VoiceChat.”

Vòng TTS → STT hoạt động nhưng tên Voice Lab bị nhận dạng sai. Chưa nghe trực tiếp audio
nên chưa phân biệt lỗi phát âm TTS với lỗi STT; không coi đây là phiên nhận dạng hoàn hảo.
Không tính audio tổng hợp thành bằng chứng người dùng nói vào micro.
Kết quả lần đầu ở report/online-smoke.json; lần speech-only sau tăng hạn mức ở
report/online-speech-smoke.json. Các file không chứa API key.

Phiếu ghi đủ 32 câu nằm tại [voice-evaluation.csv](../report/voice-evaluation.csv).
Để trống cột STT, câu trả lời, đúng/sai và latency cho tới khi có phiên chạy thật; trạng thái
pending không được tính là câu đạt. Chỉ copy transcript sau khi loại thông tin cá nhân.

| Chỉ số end-to-end | Kết quả |
| --- | --- |
| Trả lời đúng trong phạm vi | Chưa đo / 26 |
| Từ chối đúng ngoài phạm vi | Chưa đo / 6 |
| Số câu bịa | Chưa đánh giá |
| Lỗi STT làm sai câu trả lời | Chưa đo |
| Latency trung bình và p90 | Chưa đo |
| Barge-in | Chưa thử bằng micro |

Ba profile đã có trong code. Chưa có số liệu voice trước/sau để kết luận hiệu quả của thay
đổi VAD hoặc token budget. Hoàn thiện bảng ARCHITECTURE.md mục 4 sau khi đo.

## 5. Phân tích lỗi đã quan sát

1. Ngưỡng 0.20 khớp câu “ket qua bong da toi qua” với mục kết quả CP5 vì trùng từ “kết quả”.
   Ngưỡng 0.35 loại được kết quả yếu này trên bộ hiện tại; cần câu ngoài phạm vi mới để
   kiểm tra nguy cơ false positive còn lại.
2. Ngưỡng 0.50 từ chối nhầm năm câu hợp lệ, gồm hỏi mục tiêu sản phẩm, API key, CP1,
   retrieval accuracy và CP4. Tăng precision bằng ngưỡng quá cao làm giảm recall.
3. Runner ban đầu crash khi in banner Unicode vào console cp1252 của Windows, trước khi
   UI sẵn sàng. Đã ép UTF-8 tại entrypoint bot; smoke test hiện trả HTML thành công.

STT/TTS đã có dữ liệu API với audio tổng hợp; quan sát thêm lỗi tên riêng Voice Lab thành
VoiceChat. Chưa có dữ liệu micro và ngắt lời nên chưa quy kết chất lượng hội thoại thực tế.

## 6. Bonus đã kiểm tra

| Hạng mục | Trước | Sau | Giới hạn bằng chứng |
| --- | --- | --- | --- |
| B: tool thứ hai | Chỉ search_knowledge | Thêm get_current_time, 5/5 kiểm tra đồng hồ trực tiếp đạt | Chưa kiểm chứng LLM chọn tool bằng voice |
| C: đo latency | Không có metric trong JSONL | Observer ghi metric; CLI mean/p90; test real Pipecat frames đạt | Mốc thời gian test là fixture, chưa phải phiên nói thật |

Hai bonus có code và test; chưa tuyên bố đủ điểm bonus khi còn thiếu transcript thực tế.
Các hướng embedding, nhắc im lặng và speech-to-speech chưa triển khai; bonus tổng vẫn có
giới hạn mười điểm theo rubric.
