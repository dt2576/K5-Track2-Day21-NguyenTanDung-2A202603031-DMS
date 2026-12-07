# BÁO CÁO KIỂM SOÁT CHẤT LƯỢNG DỮ LIỆU DMS – DAY 21

## Danh sách thành viên nhóm 01

| STT | Thành viên | Mã sinh viên | Vai trò |
|---:|---|---|---|
| 1 | Dũng | 2A202603031 | Nhóm trưởng, Annotation c1, Pipeline |
| 2 | Quang | 2A202603146 | QA, tổng hợp báo cáo |
| 3 | Trại | 2A202603176 | Annotation c3, Review chéo c2 |
| 4 | Hương | 2A202603143 | Annotation c2 |
| 5 | Hùng | 2A202603147 | Annotation độc lập c1, Agreement |


**Nhóm:** g01
**Quyết định QC cuối cùng:** Rework (batch) – Cần chỉnh sửa theo lô, chưa đủ điều kiện Release.

## 1. Mục tiêu và quy trình thực hiện

Trong bài lab Day 21, nhóm thực hiện gán nhãn dữ liệu cho hệ thống giám sát người lái (DMS), bao gồm trạng thái người lái theo từng frame (State), các sự kiện theo thời gian (Event) và các điểm đặc trưng trên khuôn mặt (Landmark). Sau khi gán nhãn, nhóm tiến hành kiểm tra tự động, review chéo và đối chiếu kết quả gán nhãn độc lập để đánh giá chất lượng dữ liệu.

Nhóm thu thập đủ 14 tệp ZIP chứa annotation, gồm 6 tệp BEFORE, 6 tệp AFTER và 2 tệp OVERLAP. Trước khi tổng hợp, nhóm loại bỏ metadata cá nhân và ID của máy chủ trên bản sao của các tệp export, đồng thời kiểm tra để bảo đảm nội dung nhãn không bị thay đổi trong quá trình làm sạch. Các tệp export gốc được giữ cục bộ và không bị chỉnh sửa; quá trình tổng hợp QC không thực hiện thao tác ghi dữ liệu lên CVAT.

Quy trình tổng hợp gồm chuẩn hóa dữ liệu (Normalize) theo manifest gốc của nhóm g01, chạy AutoQC trên hai phiên bản BEFORE và AFTER, so sánh phần dữ liệu được gán nhãn độc lập bằng `compare --intersect`, sau đó sử dụng lệnh `qc` để đưa ra quyết định chất lượng. Quang tổng hợp hồ sơ QA với sự hỗ trợ của công cụ lập trình; nhóm trưởng chịu trách nhiệm kiểm tra và chốt phiên bản nộp bài.

## 2. Kết quả kiểm tra BEFORE và AFTER

| Chỉ tiêu | BEFORE | AFTER |
|---|---:|---:|
| Video | 3 | 3 |
| Ảnh landmark | 12 | 12 |
| Frame state | 1.440 | 1.440 |
| Điểm landmark | 600 | 600 |
| Face landmark | 9 | 12 |
| Event | 5 | 4 |
| Event pending | 1 | 1 |
| Tổng số flag | 9 | 6 |
| Error | 7 | 0 |
| Review | 2 | 6 |
| Blocker | 0 | 0 |

Sau khi chỉnh sửa, tổng số cảnh báo giảm từ 9 xuống 6, tương đương 33,33%. Toàn bộ 7 cảnh báo mức Error đã được xử lý theo kết quả AutoQC, không còn cảnh báo mức Blocker và số face landmark tăng từ 9 lên 12.

Khi đối chiếu theo ID cảnh báo, có 8 flag không còn xuất hiện, 5 flag mới và 1 flag giữ nguyên. Cần lưu ý rằng việc thay đổi `face_uid` có thể làm thay đổi ID của flag, do đó không thể xem mỗi ID biến mất hoặc xuất hiện là một lỗi riêng biệt đã sửa hoặc mới phát sinh.

Kết quả trên cho thấy chất lượng dữ liệu đã cải thiện xét theo các quy tắc mà AutoQC kiểm tra được. Tuy nhiên, việc không còn Error tự động không chứng minh rằng toàn bộ nhãn đã chính xác hoặc độ chính xác (Accuracy) đã tăng, vì công cụ không phát hiện được tất cả lỗi liên quan đến nội dung hình ảnh.

Kết quả chuẩn hóa và kiểm tra được lưu tại [normalized/](normalized/) và [qc/](qc/), bao gồm báo cáo [BEFORE](qc/before/) và [AFTER](qc/after/).

## 3. Review và xử lý các trường hợp khó

### 3.1. Những vấn đề đã được xử lý

- **Phone event tại c2:** Trong bản BEFORE, sự kiện được đánh dấu `true` từ frame 267–295, tương ứng 29 frame, chưa đạt ngưỡng tối thiểu 30 frame. Bản AFTER đã chuyển trạng thái sự kiện này thành `false`.
- **Face và Group:** Bốn ảnh của c2 đã được bổ sung face/group phù hợp. Tại ảnh c1r, nhóm điểm `matphai` được chuyển từ group 0 về đúng group của face. Hai cảnh báo `BAD_GROUP` và `MISSING_POINT_ID` bắt nguồn từ cùng một vấn đề nên không được tính thành hai lỗi độc lập.
- **Thuộc tính nhãn:** Các lỗi `face_uid` có ký tự backtick và trường reason bị thiếu tại c2r đã được xử lý.

### 3.2. Sự kiện nhắm mắt bị cắt ở cuối video

Tại c1, đoạn nhắm mắt từ frame 468–479 chỉ có 12 frame và kết thúc tại biên video. Bản export đã có `can_review=true` và `reason=partial_event`. Do không đủ thông tin về toàn bộ thời lượng sự kiện, nhóm giữ trạng thái pending và không tính đoạn này là một sự kiện dương tính (positive event).

Trong review log, trường hợp này được ghi là `false_positive` theo nghĩa không xác nhận có lỗi nhãn. Cảnh báo ở mức Review vẫn hợp lý vì công cụ cần thông báo trường hợp chưa đủ bằng chứng để kết luận.

### 3.3. Những lỗi State đã được xác nhận nhưng chưa sửa

Nhóm đối chiếu 20 mục review của Trại với dữ liệu AFTER. Kết quả cho thấy một số quyết định review chưa được áp dụng vào bản nhãn nộp bài:

| Clip | Frame | Thuộc tính | Nhãn trong AFTER | Quyết định review |
|---|---|---|---|---|
| c2 | 55–79 | Hướng đầu (`head`) | `front` | `down` |
| c2 | 118–125 | Trạng thái hiển thị face | `visible` | `outside` |
| c2 | 162–180 | Hướng đầu (`head`) | `front` | `right` |
| c2 | 211–228 | Hướng đầu (`head`) | `front` | `right` |
| c2 | 311–330 | Trạng thái mắt | `half` | `open` |
| c2 | 334–336 | Trạng thái mắt | `half` | `closed` |
| c1 | 146–147 | `eyes_closed_event` | `false` | `unknown` |

Hai quyết định tại frame 146 và 147 của c1 được ghi trong kết quả phân xử của Hùng. Tổng cộng, 95 frame thuộc phạm vi review nêu trên chưa được cập nhật theo quyết định review. Nhóm giữ nguyên các phát hiện này trong hồ sơ QC để phản ánh đúng trạng thái dữ liệu tại thời điểm nộp bài.

### 3.4. Những vấn đề Landmark và trường hợp chưa đủ bằng chứng

Tại ảnh c2r, 16 điểm thuộc hai mắt bị che bởi kính tối vẫn được gán trạng thái `occluded`. Theo review của Trại, không quan sát được đường mí mắt; quyết định review là chuyển các điểm liên quan sang `outside` với lý do `sunglasses`. Bản AFTER đã bổ sung lý do `sunglasses` nhưng chưa thay đổi trạng thái visibility của các điểm này.

Ngoài ra, ba cụm lông mày, hướng nhìn (`gaze`) tại c2 và vị trí các điểm môi vẫn chưa có đủ bằng chứng quan sát hoặc nhãn tham chiếu riêng để đưa ra quyết định cuối cùng. Các trường hợp này được giữ lại để tiếp tục xác minh thay vì tự thay đổi nhãn.

Nhóm trưởng đã xác nhận việc xem ảnh. Phần tổng hợp bằng công cụ hỗ trợ được thực hiện dựa trên XML, manifest và các kết quả review do thành viên cung cấp; không thay thế việc kiểm tra trực quan từng frame hoặc từng điểm landmark.

### 3.5. Tổng hợp review log và phiếu QC

| Trạng thái trong review log | Số lượng |
|---|---:|
| `fixed` – Đã sửa | 12 |
| `confirmed` – Lỗi đã xác nhận | 10 |
| `false_positive` – Không xác nhận là lỗi nhãn | 1 |
| `unresolved` – Chưa có kết luận | 6 |
| **Tổng số ID** | **29** |

Một số ID có cùng nguyên nhân gốc, vì vậy không được cộng trùng thành các lỗi độc lập.

| Kết quả phiếu QC | Số lượng |
|---|---:|
| Pass | 21 |
| Fail | 32 |
| N/A | 1 |
| **Tổng số mục** | **54** |

Trong 32 mục Fail, nhóm phân biệt rõ những lỗi đã được xác nhận và những mục chưa có đủ bằng chứng để phê duyệt. Kết quả này phản ánh việc kiểm tra hồ sơ có căn cứ, không đồng nghĩa với việc toàn bộ frame và điểm landmark đã được nghiệm thu trực quan.

Chi tiết được lưu trong [review_log.csv](qc/review_log.csv), [qc_form.csv](qc/qc_form.csv) và [qc_form_dispositions.csv](qc/qc_form_dispositions.csv).

## 4. Đánh giá mức độ đồng thuận giữa hai annotator (Agreement)

Dũng và Hùng thực hiện gán nhãn độc lập trên phần dữ liệu c1. Nhóm sử dụng kết quả so sánh để đánh giá mức độ đồng thuận về State, Event và Landmark. Đây là Agreement giữa hai annotator, không phải Accuracy so với bộ nhãn chuẩn (Gold).

### 4.1. State Agreement

| Chỉ tiêu | Kết quả |
|---|---:|
| Tổng số frame so sánh | 480 |
| Frame đồng thuận | 457 |
| Frame bất đồng | 23 |
| Tỷ lệ frame bất đồng | 4,7917% |

Mức độ đồng thuận cao cho thấy hai người gán nhãn tương đối nhất quán trên phạm vi c1. Những frame bất đồng vẫn cần được phân xử theo guideline và dữ liệu thực tế để xác định nhãn phù hợp.

### 4.2. Event Agreement

| Chỉ tiêu | Kết quả |
|---|---:|
| TP | 2 |
| FP | 0 |
| FN | 0 |
| Precision | 100% |
| Recall | 100% |
| F1-score | 100% |
| Dung sai biên sự kiện | 3 frame |

Hai sự kiện hợp lệ được đối sánh thành công. Một sự kiện có thời điểm kết thúc chênh lệch 1 frame, vẫn nằm trong dung sai 3 frame; một sự kiện pending được loại khỏi phép đánh giá ở mỗi bộ nhãn. Do phạm vi đánh giá chỉ có hai sự kiện hợp lệ, kết quả không được suy rộng thành độ chính xác của toàn bộ các loại sự kiện trong lô dữ liệu.

### 4.3. Landmark Agreement

| Chỉ tiêu | Kết quả |
|---|---:|
| Điểm landmark được so sánh | 150 |
| Điểm nằm trong dung sai | 150/150 |
| Điểm bị thiếu (missing) | 0 |
| Lỗi trạng thái điểm (status error) | 0 |
| NME | 0,005122107 (0,5122107%) |

NME được chuẩn hóa theo đường chéo bounding box khuôn mặt trong bộ nhãn tham chiếu của Dũng. Toàn bộ 150 điểm nằm trong dung sai đánh giá. Tuy nhiên, sự đồng thuận về visibility và tọa độ không chứng minh rằng cả hai bộ nhãn đều đúng tuyệt đối so với ảnh thực tế.

Kết quả chi tiết được lưu tại [agreement.json](qc/agreement.json).

### 4.4. Phân xử bất đồng

Hồ sơ phân xử gốc của Hùng gồm 46 quyết định trên 23 frame bất đồng. Trong đó, 44 quyết định chọn nhãn của Dũng và 2 quyết định chọn nhãn của Hùng. Tỷ lệ 44/46 phản ánh kết quả lựa chọn trong quá trình phân xử, không phải Accuracy của annotator.

Khi đối chiếu với dữ liệu AFTER, hai quyết định tại frame 146 và 147 của c1 vẫn chưa được áp dụng: kết quả phân xử yêu cầu `eyes_closed_event=unknown`, trong khi bản nhãn hiện tại vẫn là `false`. Nhóm đã bổ sung CSV phân xử gốc vào hồ sơ nộp bài và ghi rõ hai quyết định còn tồn tại. Quyết định QC cuối cùng vẫn là Rework (batch).

Bằng chứng: [adjudication_c1_hung.csv](qc/adjudication_c1_hung.csv), [adjudication_summary.json](qc/adjudication_summary.json) và [decision_application_audit.json](qc/decision_application_audit.json).

## 5. Đánh giá QC theo từng tầng

Để đưa ra quyết định chất lượng, nhóm tổng hợp số lỗi và số đơn vị được review riêng cho từng tầng dữ liệu.

| Phạm vi review | Mẫu số | Lỗi BEFORE | Lỗi AFTER |
|---|---:|---:|---:|
| Frame State theo kết quả review và phân xử | 95 | 95 | 95 |
| Điểm visibility thuộc hai mắt c2r | 16 | 16 | 16 |
| Candidate Event kiểm tra ngưỡng thời lượng, không tính pending | 4 | 1 | 0 |

Ba phạm vi đánh giá sử dụng các đơn vị và mẫu số độc lập, vì vậy không được cộng chung để tính tỷ lệ lỗi. Các frame State và điểm visibility được lựa chọn có chủ đích từ những trường hợp đã được reviewer chỉ ra lỗi, không phải mẫu ngẫu nhiên đại diện cho toàn bộ dữ liệu. Do đó, tỷ lệ lỗi 100% trong hai nhóm trường hợp này không có nghĩa toàn bộ lô dữ liệu có tỷ lệ lỗi 100%.

Bốn candidate Event gồm ba đoạn sự kiện hợp lệ và một sự kiện phone không đủ thời lượng đã được loại bỏ trong AFTER. Bảng đánh giá này chỉ phản ánh việc tuân thủ ngưỡng thời lượng, không dùng để kết luận về các sự kiện bị bỏ sót (missed event).

Nguồn tham chiếu là kết quả review và phân xử của thành viên, không phải bộ Gold của giảng viên. Căn cứ và mẫu số của từng trường hợp được lưu tại [reviewed_sample_counts.json](qc/reviewed_sample_counts.json).

## 6. Quyết định bàn giao và kết luận

Kết quả chạy lệnh `qc` đưa ra quyết định **Rework (batch)** cho cả BEFORE và AFTER do tỷ lệ lỗi trong các phạm vi review có chủ đích vượt ngưỡng 10%. Tham số `review_complete=false` được giữ nguyên vì còn những trường hợp chưa có kết luận. Theo thứ tự ưu tiên của chính sách QC, kết quả Rework đã được xác định trước khi xét điều kiện review hoàn tất; do đó nhóm không đưa ra quyết định Release.

Qua bài lab, nhóm đã hoàn thành việc gán nhãn, chuẩn hóa dữ liệu, kiểm tra AutoQC, đánh giá Agreement và tổng hợp hồ sơ review. Kết quả AFTER không còn Error hoặc Blocker từ AutoQC, nhưng vẫn còn các lỗi nội dung nhãn đã xác nhận và các trường hợp cần tiếp tục phân xử. Vì vậy, việc kết luận Rework (batch) phản ánh đúng chất lượng của bộ dữ liệu ở thời điểm hiện tại.

Nhóm quyết định nộp phiên bản hiện tại dưới dạng snapshot bài lab, giữ nguyên dữ liệu và các phát hiện QC, không trình bày những lỗi chưa sửa như đã hoàn thành. Nếu tiếp tục phát hành dữ liệu sau bài lab, người phụ trách từng Task cần xử lý các mục `confirmed`, phân xử các mục `unresolved`, lưu và export lại nhãn, sau đó thực hiện kiểm tra và nghiệm thu lại.

Về khả năng tái lập, hồ sơ đã chứa các tệp đầu vào và kết quả cần thiết để chạy lại pipeline. Manifest có thông tin tham chiếu về quyền sử dụng và giấy phép; tài liệu quyền gốc và media chưa được kiểm tra độc lập. CVAT 2.74.1 đã được xác minh trên máy nhóm trưởng, chưa xác minh phiên bản trên tất cả các máy tạo export. Preflight vẫn ghi nhận thiếu ảnh media cục bộ. Các bài test và rehearsal offline chứng minh khả năng hoạt động của toolkit/pipeline trên phạm vi kiểm tra, không chứng minh Accuracy của dữ liệu thực tế.

**Kết luận cuối cùng: Rework (batch) – Chưa Release.**

Chi tiết quyết định: [qc_summary.json](qc/qc_summary.json), [qc_summary_scope.json](qc/qc_summary_scope.json) và [TEST_RESULTS.md](../TEST_RESULTS.md).

## 7. Đóng góp của các thành viên

| Thành viên | Công việc thực hiện |
|---|---|
| Dũng | Nhóm trưởng; gán nhãn c1, tổng hợp pipeline, cung cấp manifest, báo cáo và số liệu Agreement; kiểm tra và chốt bản nộp. |
| Hương | Gán nhãn c2; cung cấp dữ liệu BEFORE/AFTER; tiếp nhận các mục QC c2 còn `confirmed` để xử lý trong đợt chỉnh sửa tiếp theo. |
| Trại | Gán nhãn c3 và review chéo c2; cung cấp dữ liệu BEFORE/AFTER c3 và 20 mục review có bằng chứng. |
| Hùng | Gán nhãn độc lập c1; cung cấp hai ZIP OVERLAP (`-r2`) và 46 quyết định phân xử trên 23 frame. |
| Quang | Tổng hợp QA với công cụ hỗ trợ lập trình; chuẩn bị đủ 14 ZIP sạch; chạy Normalize, Check và Compare toàn nhóm; tổng hợp 29 mục review, đối chiếu AFTER, xác định mẫu số QC, hoàn thiện phiếu QC, kết quả CLI, báo cáo và README. |
