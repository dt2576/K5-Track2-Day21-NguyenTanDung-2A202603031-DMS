# Báo cáo QA — nhóm g01, Day 21

**Quang tổng hợp với hỗ trợ coding agent. Quyết định bàn giao: Hold, chưa phải nghiệm thu cuối nhóm.**

## Phạm vi và tái lập

Đã nhận 14 ZIP nhãn c1/c2/c3/overlap, hai gói báo cáo nhóm, hai CSV review/phân xử và hai manifest g01.
Manifest hợp lệ: 6 mã clip, 1.440 hàng video và 12 hàng ảnh, có license/permission reference.
Việc có reference trong manifest chưa thay cho kiểm tra tài liệu quyền gốc. Không tải hoặc tạo media.

Ở lần cập nhật hiện tại, 6 ZIP c1 còn được giữ trên máy; nguồn c2/c3 ở Downloads không còn truy cập được.
Do đó đã chạy thực normalize/check/compare cho c1 và overlap bằng manifest, giữ báo cáo nhóm đã được cung cấp
ở thư mục riêng. ZIP public chỉ làm sạch metadata cá nhân/server ID, payload nhãn được kiểm không đổi.
Task frame c1 ánh xạ đúng source frame 0–479; không dùng manifest demo hay đoán ánh xạ.

## Số liệu trước/sau

| Phạm vi và chỉ tiêu | BEFORE | AFTER |
|---|---:|---:|
| Nhóm, báo cáo được cung cấp: tổng flag | 9 | 6 |
| Nhóm: error / review / blocker | 7 / 2 / 0 | 0 / 6 / 0 |
| Nhóm: frame state / điểm landmark | 1.440 / 600 | 1.440 / 600 |
| Nhóm: ảnh / face landmark | 12 / 9 | 12 / 12 |
| Nhóm: event / pending | 5 / 1 | 4 / 1 |
| C1, pipeline chạy lại từ ZIP + manifest: flag | 4 | 2 |
| C1: error / review / blocker | 2 / 2 / 0 | 0 / 2 / 0 |

Nhóm giảm 33,33% flag và hết flag mức error; đây không phải bằng chứng accuracy tăng.
Theo ID có 8 flag biến mất, 5 mới và 1 còn lại. Visibility c1r đổi face_uid nên ID đổi không chứng minh đã sửa.
Mẫu số frame, điểm và event tách riêng; chưa đủ mẫu reference/review để tính tỉ lệ lỗi xác nhận theo tầng.
`events_confirmed` của checker không phải số lỗi được reviewer xác nhận.

## Review và ca khó

Đã đối chiếu 7 flag được xử lý trong XML: phone c2 có 29 frame true được đổi false; 4 ảnh c2 được group đúng;
c1r được đưa matphai từ group 0 vào group face, đủ 7 skeleton/50 ID. Hai flag c1r có cùng lỗi gốc group,
không phải mất tọa độ và không đếm hai lỗi gốc. Việc đúng cấu trúc không chứng minh đúng vị trí theo pixel.

Event nhắm mắt c1 tại 468–479 chỉ có 12 frame nhưng chạm biên clip. XML đã có can_review=true và
review_reason=partial_event. Chọn giữ pending, không tính positive và không coi là lỗi thời lượng nhãn;
log dùng false_positive theo nghĩa không xác nhận lỗi nhãn, còn flag review của checker vẫn hợp lý.

Người dùng xác nhận đã xem ảnh và giao đề xuất quyết định. Dựa trên review nguồn của Trại, đề xuất outside +
sunglasses cho hai cụm mắt c2r vì review mô tả không thấy đường mí sau kính tối. Chưa đánh dấu fixed:
chưa có export xác nhận sửa. Với ba cụm lông mày, chưa có quan sát đường viền cụ thể, giữ unresolved.
Agent không tự nhận đã xem pixel hoặc ký duyệt những mục này.

Đã tích hợp 20 dòng review c2 của Trại (nguồn 18 confirmed/2 unresolved): 5 ID trùng, 15 ID mới.
Bản nguồn giữ nguyên trạng thái; các phát hiện chưa kiểm AFTER đúng phiên bản được giữ unresolved trong log chung.
Log chung 29 mục: 7 fixed bằng XML, 1 false_positive partial, 21 unresolved. Không cộng trùng thiếu face box và group.
Phiếu QC hoàn thành A1 c1 (schema 480 frame) và B1 c1 (event nằm trong clip); 52 mục khác chưa ký.

## Agreement và phân xử

`qc/agreement.json` là kết quả CLI thực từ c1/overlap đã normalize với manifest và compare --intersect:

| Chỉ tiêu | Kết quả |
|---|---:|
| Frame đồng thuận | 457/480 |
| Frame bất đồng | 23/480 = 4,7917% |
| Event TP / FP / FN | 2 / 0 / 0 |
| Event Precision / Recall / F1 | 100% / 100% / 100% |
| Biên vượt dung sai 3 frame | 0; một biên kết thúc lệch 1 frame |
| Pending loại khỏi đánh giá | 1 mỗi bộ |
| Landmark trong dung sai / thiếu / lệch visibility | 150/150 / 0 / 0 |
| NME | 0,005122107 = 0,5122107% |

NME dùng đường chéo box face của Dũng. Đồng thuận visibility không chứng minh visibility đúng theo ảnh;
đây là agreement hai annotator, không phải accuracy so gold.

CSV Hùng trước đó có 46 quyết định trên 23 frame: 44 chọn Dũng, 2 chọn Hùng. Không lấy 44/46 làm accuracy.
Hai quyết định eyes_closed_event=unknown ở frame 146–147 chưa khớp main export vẫn false. Cần chốt áp dụng;
không tự sửa raw export. State c1 BEFORE/AFTER giống nhau; hai cặp c3 đã gửi cũng giống nhau về nội dung.

## Quyết định và giới hạn

Giữ Hold do chưa chốt năm flag visibility, hai quyết định c1 và các phát hiện review nguồn trên AFTER;
chưa có số lỗi xác nhận theo tầng hoặc lần replay toàn nhóm từ đủ 14 ZIP hiện trên máy.
qc_summary.json ghi rõ là đánh giá bàn giao, không giả làm kết quả qc CLI từ YAML đã review đủ.
Không ghi unknown thành 0, không phát hành chỉ vì hết error tự động. CVAT cục bộ không kết nối được;
không có thao tác ghi server. Tests và rehearsal offline được ghi riêng trong TEST_RESULTS.md.

Cập nhật rà bộ nộp: khôi phục thêm 2 ZIP c3 BEFORE từ nhánh Trại, đã chuẩn hóa cùng c1 BEFORE thành 960 frame, 400 điểm/8 face, không có blocker ánh xạ. Đây là nguồn Git được ghi riêng, không thay snapshot AFTER. Bộ hiện có 8/14 ZIP; sáu file thiếu và các đầu ra còn chờ được liệt kê trong SUBMISSION_CHECK.md. Hold không tự làm bài không nộp được; thiếu nguồn để tái lập mới là vấn đề đóng gói hiện tại.
