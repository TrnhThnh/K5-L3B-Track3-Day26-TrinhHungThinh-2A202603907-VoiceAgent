# Hướng dẫn nộp bài — Day 26 Voice Agent

Lab làm **cá nhân** hoặc **nhóm 2–3 người**.

## 1. Đặt tên repo

Fork repo đề bài rồi **đổi tên** repo (trên GitHub: Settings → Repository name):

| Hình thức | Mẫu tên |
| --- | --- |
| Cá nhân | `K5-<L3A/L3B>-Track3-Day26-HoTen-MSSV-VoiceAgent` |
| Nhóm | `K5-<L3A/L3B>-Track3-Day26-TenNhom-VoiceAgent` |

Quy tắc đặt tên:

- `<L3A/L3B>`: thay bằng lớp của bạn, `L3A` hoặc `L3B`.
- `HoTen`, `TenNhom`: viết không dấu, không khoảng trắng.
- Các phần ngăn cách bằng dấu `-`.

Ví dụ bài cá nhân: `K5-L3A-Track3-Day26-NguyenVanAn-2A202600001-VoiceAgent`

Bài nhóm chỉ dùng **một repo** (của trưởng nhóm) và phải điền đủ [`TEAM.md`](TEAM.md).

## 2. Cấu trúc bài nộp

```text
.
├── README.md              # giữ nguyên hoặc bổ sung mô tả domain của bạn
├── ARCHITECTURE.md        # hoàn thiện, không còn TODO
├── TEAM.md                # bắt buộc nếu làm nhóm
├── knowledge/
│   └── faq.md             # tài liệu của domain bạn chọn, ≥ 15 mục
├── eval/
│   └── questions.json     # ≥ 15 câu, ≥ 3 câu ngoài phạm vi
├── docs/
│   └── EVALUATION.md      # hoàn thiện, không còn TODO
└── report/
    └── README.md          # link video demo + khai báo sử dụng AI
```

Source code, test và CI giữ trong repo như cũ.

## 3. Video demo

Quay màn hình có tiếng, dài **1–2 phút**, có đủ 3 tình huống:

1. Một câu hỏi được trả lời đúng theo tài liệu.
2. Một câu ngoài phạm vi bị từ chối.
3. Một lần ngắt lời bot.

Tải video lên **Google Drive**, đặt quyền *Bất kỳ ai có đường liên kết đều xem được*, rồi dán link
vào [`report/README.md`](report/README.md). Link phải có dạng
`https://drive.google.com/file/d/...`. Không commit file video hoặc ghi âm vào repo.

## 4. Nơi nộp

**Mỗi cá nhân tự nộp link repo lên LMS**, kể cả khi làm nhóm. Các thành viên cùng nhóm nộp cùng
một link. Ai không nộp trên LMS thì được tính là chưa nộp bài.

## 5. Deadline

**23h59 ngày làm lab, giờ Việt Nam (GMT+7).** Coach có thể gia hạn tối đa 48 giờ. Quy định nộp
muộn xem [`RULES.md`](RULES.md).

## 6. Checklist trước khi nộp

Bản triển khai này kiểm tra thêm bằng chứng giọng nói trong report/voice-evaluation.csv
và ba cấu hình trong report/voice-tuning.json. Điền từ phiên chạy thật theo docs/DEMO.md.
Không thay trạng thái pending khi chưa đo và không dùng retrieval benchmark thay latency voice.

```bash
ruff check . && pytest -q
voice-agent submission-check
```

`submission-check` kiểm tra: `ARCHITECTURE.md` và `docs/EVALUATION.md` không còn `TODO`,
knowledge base ≥ 15 mục, eval ≥ 15 câu (≥ 3 ngoài phạm vi), retrieval ≥ 80%, `report/README.md`
có link video Google Drive, `.env` không bị commit.

Tự kiểm tra thêm những mục lệnh trên không biết:

- [ ] Tên repo đúng mẫu ở mục 1
- [ ] CI trên GitHub màu xanh
- [ ] Mở link video bằng cửa sổ ẩn danh vẫn xem được
- [ ] Bài nhóm: `TEAM.md` đã điền đủ thành viên
- [ ] Đã điền mục khai báo sử dụng AI trong `report/README.md`
- [ ] Không có `.env`, API key, file ghi âm trong repo
- [ ] Đã nộp link repo lên LMS (từng thành viên)
