# Chạy thử, đo và quay demo

## Chuẩn bị

Kích hoạt .venv, điền OPENROUTER_API_KEY vào .env tại máy (không gửi key qua chat và không commit).
Chạy voice-agent check --online. Nếu key hợp lệ nhưng Connect lỗi, xem log: kiểm tra thêm
quyền model, quota, mạng và micro. Không xem check --online là bằng chứng chạy model thành công.

Có thể chạy `python scripts/online_smoke.py` để kiểm tra API sinh nội dung. Script gửi system
prompt, câu hỏi thử và phần FAQ liên quan tới provider đã chọn (hiện là OpenRouter); gọi TTS và STT với âm thanh tổng hợp,
có phí API. Không lưu audio xuống đĩa. Kết quả ở report/online-smoke.json chỉ là smoke test,
không được ghi thành kết quả đánh giá người dùng nói vào micro.

## Tuning ba cấu hình

Chạy lần lượt `voice-agent run --profile baseline`, `--profile balanced`, `--profile patient`.
Mỗi lần mở http://localhost:7860/client, Connect và hỏi cùng năm câu:

1. Nhóm được mấy người?
2. CP2 knowledge base tối thiểu mấy mục?
3. CP3 eval cần mấy câu ngoài phạm vi?
4. Video demo cần những tình huống gì?
5. Giá vàng hôm nay bao nhiêu?

Dùng cùng micro, tai nghe và tốc độ nói. Với câu 2, thử ngập ngừng khoảng nửa giây ở cùng
vị trí mỗi cấu hình để quan sát cắt lời. Ghi session ID và nhận xét vào bảng kiến trúc.
Để đo thời gian thật nghe ở client, dùng video có âm thanh hoặc đồng hồ; metric observer
chỉ đo đến server transport, không bao gồm WebRTC và loa trình duyệt.

Sau mỗi phiên, chạy `voice-agent latency logs/transcript-<session>.jsonl`. Lệnh đọc glob
cũng được, nhưng không gộp transcript của ba profile khi điền một hàng cấu hình. Profile
và model đã ghi vào dòng session_config để đối chiếu. Không tính lời chào vào latency.

Ghi kết quả vào report/voice-tuning.json: status=measured, session là mã phiên, samples ít
nhất 5, mean_seconds/p90_seconds lấy từ CLI, correct là số câu đúng và interruptions là số
lần bị cắt lời không mong muốn. Đồng thời cập nhật bảng ARCHITECTURE.md. Trường notes mô tả
micro, môi trường và nhận xét; không điền số nếu chưa chạy thật.

## Đánh giá toàn bộ câu hỏi

Chạy profile balanced hoặc cấu hình đã chọn sau tuning. Nói lần lượt 32 câu trong
eval/questions.json, bao gồm sáu câu ngoài phạm vi. Đối chiếu transcript với tài liệu nguồn,
điền report/voice-evaluation.csv và tổng hợp vào docs/EVALUATION.md. Nếu STT nghe sai,
ghi chính xác điều STT nghe được, không sửa lại để làm tăng điểm.

Trong CSV, đặt status=measured khi đã hỏi thật, correct=true hoặc false theo đối chiếu tài
liệu; điền session, stt_text, bot_answer, latency_seconds từ phiên chạy. Giữ nguyên question
và expected_heading để khớp bộ eval. submission-check kiểm tra đủ dòng và các trường bằng
chứng, không tự đánh giá tính đúng của câu trả lời hoặc xác thực quyền xem video.

## Kịch bản video 1–2 phút

| Thời gian gợi ý | Thao tác |
| --- | --- |
| 0–15 giây | Giới thiệu tên, domain; hiển thị UI đã Connect |
| 15–35 giây | Hỏi “CP2 knowledge base tối thiểu mấy mục?”; đối chiếu FAQ |
| 35–50 giây | Hỏi “Giá vàng hôm nay bao nhiêu?”; nghe lời từ chối |
| 50–75 giây | Hỏi quy trình nộp; khi bot đang nói, chen “Dừng lại, video dài bao lâu?” |
| 75–95 giây | Hỏi “Bây giờ Việt Nam mấy giờ?”; đối chiếu đồng hồ và tool log |
| 95–115 giây | Hiển thị eval 32/32 và lệnh latency trên phiên vừa chạy |

Không hiển thị .env, token hoặc thông tin cá nhân trên terminal. Không tạo transcript mẫu
để thay phiên thật. Tải video lên Drive, mở quyền bằng liên kết rồi dán URL thật vào report.
Mở link trong cửa sổ ẩn danh để kiểm tra trước khi nộp.
