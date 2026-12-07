# Kiểm tra bộ bài nộp

**Chưa đủ bộ file để nộp cuối: hiện có 8/14 ZIP.**

`Hold` là kết luận chất lượng hợp lệ. Trở ngại tái lập hiện tại là sáu export dưới đây chưa có trong bộ nguồn hiện tại, không phải chỉ cần đổi chữ Hold thành Release.

| Lượt | ZIP hiện có | ZIP cần có |
|---|---:|---:|
| before | 4 | 6 |
| after | 2 | 6 |
| overlap | 2 | 2 |

## Sáu file cần gửi lại

- `exports/before/day21-g01-state-g01-c2.zip`
- `exports/before/day21-g01-landmark-g01-c2.zip`
- `exports/after/day21-g01-state-g01-c2.zip`
- `exports/after/day21-g01-landmark-g01-c2.zip`
- `exports/after/day21-g01-state-g01-c3.zip`
- `exports/after/day21-g01-landmark-g01-c3.zip`

Đây là các ZIP annotations-only của chủ task: Hương giữ c2, Trại giữ c3. Có thể gửi đúng các tên Downloads trước đây: c2 không có `(1)` là BEFORE, c2 có `(1)` là AFTER; c3 AFTER có tiền tố `day21-after-...`. Không cần gửi lại manifest hoặc c1/overlap.

Hai ZIP c3 BEFORE được khôi phục từ nhánh `feature/trai-annotation-c3`, commit `a4fce0503a7e0c96650ef0dff4aee4fdd4c45a51`. Metadata hash khác bản Downloads cũ, đã lưu nguồn riêng; không giả làm snapshot AFTER bị thiếu.

## Sau khi có đủ sáu ZIP

1. Làm sạch metadata, giữ nguyên payload nhãn; gom đủ 6 BEFORE + 6 AFTER + 2 overlap.
2. Chạy normalize/check từ hai bộ ZIP đầy đủ và manifest; lưu toàn bộ normalized AFTER vào `submission/normalized/`.
3. Chạy lại compare --intersect và cập nhật log/phiếu/quyết định QC. Giữ Hold nếu lỗi còn thực sự chưa giải quyết.
4. Nhóm trưởng review/merge rồi gắn tag và nộp LMS theo SUBMISSION.md. Không tự merge/tag bộ nguồn thiếu.
