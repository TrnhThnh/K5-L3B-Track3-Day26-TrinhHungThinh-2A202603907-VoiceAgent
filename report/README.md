# Báo cáo Trợ giảng Voice Lab

## Người nộp

- Họ tên: Trịnh Hùng Thịnh (suy ra từ tên repo, cần chủ repo xác nhận cách viết có dấu).
- MSSV: 2A202603907.
- Lớp: L3B.
- Hình thức: cá nhân.
- Domain: trợ giảng lab Voice Agent Day 26.

## Sản phẩm và kiểm chứng

- Knowledge base tự biên soạn: 26 mục, mỗi mục có nguồn nội bộ.
- Bộ đánh giá: 32 câu, gồm 6 câu ngoài phạm vi.
- Retrieval: 32/32 ở ngưỡng 0.35.
- Benchmark ba ngưỡng lưu tại offline-results.json, có metadata và kết quả từng cấu hình.
- Bonus B: tool giờ Việt Nam, schema, handler, audit transcript và test.
- Bonus C: observer latency, dedup, bỏ lời chào, thống kê trung bình/p90 và test.
- UI runner: kiểm tra /client HTTP 200 bằng script smoke, không gọi dịch vụ AI.
- Key OpenAI: check --online đã thành công; chưa dùng kết quả này thay kiểm thử sinh nội dung.
- Smoke test API thật: đã thử lại với key mới, key hợp lệ nhưng request LLM đầu tiên vẫn
  bị HTTP 429 credit_balance_exhausted. TTS/STT được bỏ qua để tránh gọi tiếp khi hết quota.
  Chi tiết lần OpenAI cuối ở openai-smoke-failed.json; đây là bằng chứng trước khi chuyển provider.
- OpenRouter: key hợp lệ, ba ca LLM/tool đã có câu trả lời thực tế; CP2 trả lời đúng tối
  thiểu 15 mục, câu giá vàng bị từ chối và câu hỏi giờ gọi get_current_time.
- Gemini TTS qua OpenRouter tạo được 133006 byte PCM16 mono 24 kHz; thời gian đến chunk
  audio đầu tiên (gồm kết nối) là 3.872 giây. Đây không phải latency end-to-end bằng micro.
- Sau khi tăng hạn mức, TTS/STT đều thành công: 127246 byte PCM; audio đầu sau 4.372 giây;
  STT mất 2.047 giây và trả “Chào mình, mình là trợ giảng VoiceChat.”. Tên Voice Lab bị
  nhận dạng sai, chưa đánh giá được lỗi đến từ giọng đọc hay STT vì chưa nghe kiểm chứng.
  Xem online-speech-smoke.json. Đây là audio tổng hợp, không tính thành phiên micro thật.
- Ruff đạt; pytest đạt 71 test, gồm HTTP mock STT/TTS và kiểm tra che thông tin trong lỗi API.

## Video demo

Chưa có video hoặc link Google Drive. Không tạo link giả để vượt submission-check.
Quy trình quay và câu hỏi: [docs/DEMO.md](../docs/DEMO.md).
Video cần dài 1–2 phút, có tiếng, trả lời đúng, từ chối ngoài phạm vi và ngắt lời.
Sau khi tải lên Drive, đặt quyền xem bằng liên kết, kiểm tra ở cửa sổ ẩn danh rồi ghi link
thật vào mục này.

## Việc cần bằng chứng thực tế trước khi nộp

- OPENROUTER_API_KEY đã hợp lệ; LLM, TTS và STT đã có kết quả API thật.
- Hỏi bằng micro đủ bộ 32 câu, điền voice-evaluation.csv và docs/EVALUATION.md.
- Đo cùng năm câu cho ba profile, ghi latency và chất lượng ở ARCHITECTURE.md.
- Demo bonus hỏi giờ và đối chiếu metric theo transcript thực.
- Quay/tải video, điền link; chạy submission-check; kiểm tra CI GitHub và tự nộp LMS.

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| OpenAI Codex trong ChatGPT | Đọc repo; biên soạn FAQ và câu eval từ tài liệu nguồn; viết tool giờ, observer latency, benchmark, profile, test, sửa Unicode runner và hoàn thiện tài liệu |

Kết quả kiểm thử/benchmark là từ lệnh thực thi trong môi trường làm việc. Không dùng AI để
tạo số liệu latency giọng nói, transcript người dùng hoặc video. Chủ repo cần đọc và giải
thích được mã trước khi nộp.
