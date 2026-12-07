# Checklist bài nộp Day 21 — nhóm g01

**Đủ file để nộp snapshot lab. Kết luận chất lượng: Rework (batch), không phải Release.**

| Yêu cầu SUBMISSION.md | Kết quả |
|---|---|
| README, report, bảng đóng góp | Có, 5 thành viên |
| clips.csv và frame_map.csv | Có, đúng g01, không server task ID |
| 6 ZIP BEFORE | Có, 3 state + 3 landmark |
| 6 ZIP AFTER | Có, 3 state + 3 landmark |
| 2 ZIP overlap -r2 | Có, state c1 + 3 ảnh tổng hợp |
| normalized AFTER đầy đủ | Có, 1.440 frame/600 điểm/12 face, không thiếu export |
| Báo cáo trước/sau CSV/JSON/HTML | Có, tái sinh từ đúng ZIP sạch, 9 → 6 flag |
| Review log | 29 ID có quyết định/căn cứ, không cộng trùng root |
| Agreement | Có, CLI compare --intersect |
| Phiếu QC | 54 dòng có kết quả, bằng chứng, reviewer/time; phân biệt fail vì lỗi và vì thiếu căn cứ |
| QC summary và YAML trước/sau | Có, CLI qc thật, mẫu số review tách từng tầng |
| Media, credentials, task/job ID server | Không đưa vào bộ public |

Đủ file không đồng nghĩa nhãn đạt Release. Các mục confirmed cần chủ task sửa và các unresolved cần chốt nếu muốn
nghiệm thu chất lượng. Không thay đổi nhãn hoặc giả chữ ký review để làm mất các phát hiện.

Nhóm trưởng review/merge, gắn tag day21-submission vào commit chốt rồi nộp link fork qua LMS theo SUBMISSION.md.
Agent chỉ cập nhật nhánh Quang; không tự merge thay nhóm trưởng hoặc gửi LMS.
