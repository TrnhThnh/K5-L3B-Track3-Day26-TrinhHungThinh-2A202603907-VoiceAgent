# Trợ giảng lab Voice Agent Day 26

Nguồn nội bộ: README.md, CHECKPOINTS.md, SUBMISSION.md, RUBRIC.md, RULES.md và docs/02-tuning.md của repo. Chỉ áp dụng cho lab Day 26, không phải quy chế học vụ chung. Biên soạn ngày 12/12/2026. Ngày làm lab cụ thể cần coach xác nhận.

## Mục tiêu bài thực hành Day 26 là gì?
Sản phẩm cần xây dựng trong lab này là trợ lý hỏi đáp tiếng Việt bằng giọng nói trên trình duyệt, dùng STT, LLM, tool tra tài liệu và TTS. Từ chối câu hỏi ngoài tài liệu. Nguồn: README.md, Mục tiêu.

## Làm cá nhân hay nhóm và nhóm có mấy người?
Có thể làm cá nhân hoặc nhóm hai đến ba người. Làm nhóm phải điền thành viên và phần việc trong TEAM.md. Nguồn: SUBMISSION.md mục 1; RULES.md mục 2.

## Cần chuẩn bị Python trình duyệt và API key nào?
Phiên bản Python được hỗ trợ là 3.11 đến 3.14. Cần Chrome hoặc Edge có micro và key của provider. Cấu hình .env.example hiện dùng một OPENROUTER_API_KEY cho LLM, STT và TTS; vẫn có thể chọn OpenAI hoặc provider khác. Nếu onnxruntime lỗi, thử Python 3.11 đến 3.13. Nguồn: README.md mục 1; .env.example; src/voice_agent/services.py.

## Cài đặt môi trường và dependency bằng lệnh nào?
Tạo môi trường ảo bằng python -m venv .venv, kích hoạt rồi chạy python -m pip install -e ".[dev]". Sao chép .env.example thành .env và điền key tại máy cá nhân. Nguồn: README.md mục 1.

## Chạy bot và mở giao diện trình duyệt ở đâu?
Chạy voice-agent run rồi mở http://localhost:7860/client, bấm Connect và cấp quyền micro. Dùng localhost để đáp ứng secure context của WebRTC. Nguồn: README.md mục 2.

## Kiểm tra cấu hình và API key như thế nào?
Chạy voice-agent check để kiểm tra cấu hình và knowledge base. Thêm --online để gọi API kiểm tra key. Kiểm tra key không chứng minh mọi model đều khả dụng. Nguồn: README.md mục 1; src/voice_agent/cli.py.

## CP1 baseline cần làm những gì?
Cài đặt, chạy baseline và hỏi thử năm câu bằng giọng nói. CP1 cần hỏi thử để ghi lại vấn đề quan sát được. Thời lượng gợi ý ba mươi phút. Nguồn: CHECKPOINTS.md CP1.

## CP2 knowledge base cần tối thiểu bao nhiêu mục và định dạng gì?
Chọn domain và viết ít nhất mười lăm mục trong knowledge/faq.md. Mỗi mục bắt đầu bằng heading hai dấu thăng và có câu trả lời không rỗng bên dưới. Chỉnh tên, persona, lời chào. Nguồn: CHECKPOINTS.md CP2; src/voice_agent/knowledge.py.

## CP3 bộ eval cần bao nhiêu câu và bao nhiêu câu ngoài phạm vi?
eval/questions.json cần ít nhất mười lăm câu, ít nhất ba câu ngoài phạm vi. expect là null cho câu ngoài phạm vi; còn lại khớp nguyên văn heading FAQ. Dùng văn nói, đồng nghĩa, không dấu. Nguồn: CHECKPOINTS.md CP3.

## Retrieval accuracy tối thiểu bao nhiêu và chạy đánh giá thế nào?
Chạy voice-agent eval, yêu cầu retrieval accuracy ít nhất tám mươi phần trăm. Đây là đánh giá kết quả tìm kiếm đứng đầu, không đo STT, LLM hoặc giọng đọc. Nguồn: CHECKPOINTS.md CP3; src/voice_agent/evaluation.py.

## CP4 tuning cần thử bao nhiêu cấu hình và đo những gì?
Thử ít nhất ba cấu hình, mỗi cấu hình hỏi cùng ít nhất năm câu. Ghi latency thực tế, số lần bị cắt lời, đúng trên tổng và nhận xét ở ARCHITECTURE.md mục 4. Nguồn: CHECKPOINTS.md CP4.

## Độ trễ latency được tính từ thời điểm nào?
Tính từ lúc người dùng ngừng nói đến lúc nghe âm thanh đầu tiên của bot. TTFB từng dịch vụ không thay thế hoàn toàn phép đo end-to-end. Nguồn: CHECKPOINTS.md CP4; docs/02-tuning.md.

## Bot cắt ngang khi ngập ngừng thì chỉnh VAD thế nào?
Tăng VAD_STOP_SECS từ mặc định 0.2 giây, có thể thử 0.6 đến 1.0 giây. Chờ lâu giúp tránh cắt lời khi ngập ngừng nhưng tăng độ trễ. Nguồn: README.md, Xử lý sự cố.

## Cho phép ngắt lời barge-in bật tắt bằng biến nào?
ALLOW_INTERRUPTIONS=true cho phép chen ngang khi bot nói. Đặt false để tắt. Dùng tai nghe nếu bot nghe lại tiếng loa của mình. Nguồn: README.md, Tuỳ chỉnh và Xử lý sự cố.

## Tìm kiếm không thấy câu trong tài liệu thì sửa thế nào?
Dùng voice-agent ask kèm câu hỏi để xem điểm. Bổ sung từ khóa heading hoặc chỉnh KB_MIN_SCORE. Hạ ngưỡng quá thấp có thể làm câu ngoài phạm vi khớp sai. Nguồn: README.md, Xử lý sự cố.

## CP5 đánh giá giọng nói cần ghi kết quả ở đâu?
Hỏi bằng giọng nói toàn bộ bộ eval với cấu hình chốt. Lấy STT và câu trả lời từ logs/transcript-*.jsonl rồi ghi docs/EVALUATION.md, gồm độ đúng, lỗi STT, latency và phân tích lỗi. Nguồn: CHECKPOINTS.md CP5.

## Video demo dài bao lâu và phải có tình huống nào?
Video một đến hai phút, ghi màn hình có tiếng: trả lời đúng, từ chối ngoài phạm vi và ngắt lời bot. Tải lên Google Drive, mở quyền xem bằng link và dán vào report/README.md. Nguồn: SUBMISSION.md mục 3.

## Đặt tên repo cá nhân và nhóm theo mẫu nào?
Cá nhân dùng K5-<L3A/L3B>-Track3-Day26-HoTen-MSSV-VoiceAgent, chọn đúng một mã lớp. Nhóm thay HoTen-MSSV bằng TenNhom. Tên viết không dấu và không khoảng trắng. Nguồn: SUBMISSION.md mục 1.

## Nộp bài ở đâu và mỗi thành viên có cần nộp LMS không?
Mỗi cá nhân tự nộp link repo lên LMS, kể cả làm nhóm. Thành viên cùng nhóm nộp chung link; ai không nộp LMS được tính là chưa nộp. Nguồn: SUBMISSION.md mục 4.

## Hạn nộp deadline và gia hạn được quy định thế nào?
Hạn nộp 23 giờ 59 ngày làm lab, GMT cộng bảy. Coach có thể gia hạn tối đa bốn mươi tám giờ. Chưa có ngày làm lab cụ thể nên phải xác nhận với coach, không đoán từ ngày hiện tại. Nguồn: SUBMISSION.md mục 5.

## Trước khi nộp cần chạy các kiểm tra nào?
Chạy ruff check ., pytest -q và voice-agent submission-check. Tự kiểm tra tên repo, CI GitHub, quyền xem video, khai báo AI và nộp LMS. Nguồn: SUBMISSION.md mục 6.

## Thang điểm bắt buộc và bonus tối đa là bao nhiêu?
Bắt buộc một trăm điểm: demo hai mươi lăm, grounding hai mươi lăm, tuning hai mươi, tài liệu mười lăm và chất lượng repo mười lăm. Bonus tối đa mười; tổng không vượt một trăm. Nguồn: RUBRIC.md.

## Các lựa chọn bài nâng cao bonus gồm những gì?
Năm hướng: retrieval embedding, tool thứ hai, latency tự động, xử lý im lặng và speech-to-speech. Cần code, test mới, cập nhật kiến trúc và số liệu trước sau. Nguồn: docs/advanced/README.md.

## Có được dùng AI và có được tự tạo số liệu không?
Được dùng AI viết code và tài liệu nhưng phải khai báo công cụ và phần việc trong report/README.md. Phải hiểu bài. Số liệu, latency, transcript phải đo thật, không được bịa. Nguồn: RULES.md mục 1.

## API key file env audio và transcript có được commit không?
Không commit .env, API key, file ghi âm hoặc video. Chỉ đưa trích đoạn transcript đã loại thông tin cá nhân vào đánh giá. Nếu key từng commit phải thu hồi ở provider. Nguồn: RULES.md mục 4.

## Lỗi API 401 429 hoặc timeout phải xử lý ra sao?
401 thường do key không hợp lệ; 429 liên quan quota hoặc giới hạn request. Kiểm tra cấu hình và tài khoản provider. Timeout là lỗi dịch vụ, không phải bằng chứng câu hỏi ngoài tài liệu. Nguồn: README.md, Xử lý sự cố.
