# Báo cáo QC trước/sau — nhóm g01

**Quang tổng hợp với coding agent. Đủ bộ file bài lab; chất lượng: Rework (batch), chưa Release.**

## Quy trình và coverage

Đã làm sạch metadata cá nhân/server ID trên bản sao của đủ 14 ZIP, kiểm payload annotation không đổi,
normalize bằng manifest gốc g01, chạy check trước/sau, compare --intersect và qc CLI.
Raw export được giữ cục bộ, không sửa; không có thao tác ghi CVAT. Nhóm trưởng chốt bản nộp sau review.

| Chỉ tiêu | BEFORE | AFTER |
|---|---:|---:|
| Video / ảnh landmark | 3 / 12 | 3 / 12 |
| Frame state / điểm landmark | 1.440 / 600 | 1.440 / 600 |
| Face landmark | 9 | 12 |
| Event / pending | 5 / 1 | 4 / 1 |
| Tổng flag | 9 | 6 |
| Error / review / blocker | 7 / 2 / 0 | 0 / 6 / 0 |

Đầu ra tái lập đầy đủ ở normalized/ và qc/. Giảm 33,33% flag và hết error tự động không chứng minh accuracy tăng:
checker không bắt được toàn bộ lỗi hình ảnh. Theo ID có 8 flag biến mất, 5 mới và 1 còn lại; face_uid đổi có thể làm ID đổi.

## Ca khó và review/fix

Phone c2 BEFORE true tại 267–295 chỉ 29 frame, dưới ngưỡng 30; AFTER đã false.
Bốn ảnh c2 được thêm face/group đúng. C1r đưa matphai từ group 0 về group face: BAD_GROUP và
MISSING_POINT_ID cùng một lỗi gốc, không cộng hai lỗi. Các lỗi face_uid có backtick và reason thiếu của c2r đã sửa.

Partial eyes-closed c1 468–479 có 12 frame chạm biên. Export đã có can_review=true, reason=partial_event:
giữ pending, loại khỏi positive; log ghi false_positive theo nghĩa không xác nhận lỗi nhãn, flag review vẫn hợp lý.

Đã đối chiếu lại 20 review nguồn của Trại với AFTER: hướng đầu c2 ở 55–79, 162–180, 211–228 vẫn front;
đoạn mất mặt 118–125 vẫn visible; mắt 311–330 và 334–336 vẫn half. Các quyết định nguồn tương ứng là
down/right, outside, open/closed. Hai quyết định Hùng cho c1 146–147 yêu cầu eyes_closed_event=unknown,
nhưng AFTER vẫn false. Tổng cohort 95 frame cụ thể đều chưa theo các quyết định nguồn.

Hai mắt c2r sau kính tối vẫn có 16 điểm occluded. Chấp nhận review Trại mô tả không thấy đường mí:
cần outside + sunglasses. Reason sunglasses đã được thêm nhưng visibility chưa đổi. Ba cụm lông mày,
gaze target c2 và vị trí môi vẫn chưa đủ quan sát/reference riêng để chốt. Người dùng xác nhận đã xem ảnh;
agent thực hiện desk audit từ XML, manifest và các review được cung cấp, không tự nhận kiểm pixel.

Log có 29 ID: 12 fixed, 10 confirmed, 1 false_positive và 6 unresolved. Một số ID cùng root nên không cộng trùng.
Phiếu có 54 kết quả: 21 pass, 32 fail, 1 n/a; fail phân biệt lỗi đã xác nhận với thiếu bằng chứng để duyệt.
Đây là kết quả kiểm hồ sơ có nguồn, không phải ký duyệt trực quan mọi frame/điểm.

## Agreement và mẫu số QC

Agreement giữa Dũng/Hùng trên phần giao nhau: 457/480 frame đồng thuận, 23 frame bất đồng (4,7917%).
Event TP=2, FP=FN=0 nên P/R/F1=100%; một end lệch 1 frame, không vượt dung sai 3; một pending bị loại mỗi phía.
Landmark 150/150 điểm trong dung sai, không missing/status error, NME=0,005122107 (0,5122107%) theo
đường chéo box face của Dũng. Đây là agreement, không phải accuracy so gold; đồng thuận visibility không chứng minh đúng ảnh.
CSV Hùng trước đó có 46 quyết định trên 23 frame, 44 chọn Dũng và 2 chọn Hùng; 44/46 không phải accuracy.

| Cohort review có chủ đích | Mẫu số | Lỗi BEFORE | Lỗi AFTER |
|---|---:|---:|---:|
| Frame state theo review nguồn | 95 | 95 | 95 |
| Điểm visibility hai mắt c2r | 16 | 16 | 16 |
| Candidate event kiểm threshold, loại pending | 4 | 1 | 0 |

Ba mẫu số độc lập. Các cohort được chọn từ ca đã bị nêu lỗi; tỉ lệ 100% trong cohort **không** suy rộng thành
100% lô sai. Bốn candidate gồm ba run hợp lệ và phone ngắn đã được bỏ ở AFTER; không đánh giá missed event bằng bảng này.
Reference là review/adjudication được cung cấp, không phải gold của giảng viên. Số liệu/căn cứ từng ca ở reviewed_sample_counts.json.

## Kết luận và hạn chế

qc CLI trả Rework (batch) cho cả hai lượt vì các cohort có tỉ lệ lỗi trên 10%.
review_complete=false được giữ: policy ưu tiên Rework đã đo được trước gate review chưa hoàn tất;
không có kết luận Release. Cần chủ task xử lý các mục confirmed, phân xử unresolved, Save và export lại nếu muốn phát hành.
Bài nộp hiện đủ file và tái lập; nhãn được nộp như snapshot kèm phát hiện QC trung thực, không giả là mọi lỗi đã sửa.
Manifest có quyền/giấy phép reference; tài liệu quyền gốc, media và phiên bản CVAT chưa được kiểm độc lập.
Preflight media cục bộ còn thiếu ảnh; test/rehearsal offline chỉ chứng minh toolkit/pipeline, không chứng minh accuracy.
