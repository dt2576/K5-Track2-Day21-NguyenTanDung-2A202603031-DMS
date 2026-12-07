# Bàn giao QA của Quang — Day 21, nhóm g01

**Nhánh `qc/quang-review-report`. QC hiện tại: Hold; đây là hồ sơ bàn giao để nhóm review, chưa phải bản nộp cuối.**
Vai trò theo [phân công nhóm](https://day21-dms-dung-huong-trai-hung-quang.kh-ng-gian-l-0136.chatgpt.site/):
review log, tổng hợp BEFORE/AFTER, Agreement, phiếu QC, báo cáo và README.

Xem [SUBMISSION_CHECK.md](SUBMISSION_CHECK.md): hiện có **8/14 ZIP**, còn thiếu sáu export. `Hold` không tự ngăn nộp bài, nhưng thiếu nguồn và normalized toàn nhóm thì chưa đạt danh sách file yêu cầu.

## Kết quả đã hoàn thành

- Manifest g01 hợp lệ: 6 mã clip, 1.440 hàng video và 12 hàng ảnh. Bản public đã bỏ server task ID, giữ nguyên ánh xạ.
- Chạy thực `normalize`, `check`, `compare --intersect` từ 6 ZIP c1/overlap và manifest gốc: c1 BEFORE 4 flag → AFTER 2 flag, không còn error.
- Agreement: 457/480 frame đồng thuận; Event P/R/F1 100%; 150/150 điểm trong dung sai; NME 0,005122107.
- Log chung 29 mục: **7 fixed bằng XML, 1 false_positive (partial hợp lệ, không phải lỗi nhãn), 21 unresolved**.
  Hai flag c1r cùng một lỗi gốc group; không cộng hai lỗi gốc.
- Đã nhập 20 review nguồn của Trại: 5 ID trùng, 15 ID bổ sung cần đối chiếu AFTER đúng phiên bản.
- Phiếu QC: A1 c1 (schema) và B1 c1 (event trong phạm vi manifest) pass có bằng chứng; 52 mục chưa ký.
- Người dùng xác nhận đã xem ảnh. Đề xuất xử lý được ghi riêng, không giả định đã sửa nhãn trên CVAT.

## Tệp chính

| Tệp | Mục đích |
|---|---|
| [report.md](report.md) | Phân tích trước/sau, ca khó, hạn chế và quyết định |
| [manifest/](manifest/) | Manifest nhóm, đã xóa server task ID |
| [exports/](exports/) | 6 ZIP c1/overlap và 2 ZIP c3 BEFORE khôi phục từ Git, đã bỏ metadata cá nhân/server ID; còn thiếu 6/14 ZIP |
| [qc/agreement.json](qc/agreement.json) | Kết quả thật từ CLI `compare` trên c1/overlap đã normalize bằng manifest |
| [qc/c1_validation/](qc/c1_validation/) | Báo cáo c1 trước/sau/overlap, validation và provenance |
| [qc/before/](qc/before/) / [qc/after/](qc/after/) | Báo cáo nhóm được cung cấp: 9 → 6 flag; chưa chạy lại toàn nhóm trong lần này |
| [qc/review_log.csv](qc/review_log.csv) | Log chung 29 mục có nguồn và bằng chứng |
| [qc/proposed_decisions.csv](qc/proposed_decisions.csv) | 1 quyết định partial, 2 đề xuất rework cụm mắt c2r, 3 cụm lông mày còn thiếu căn cứ riêng |
| [qc/user_review_statement.json](qc/user_review_statement.json) | Ghi nhận phát biểu người dùng; không thay bằng kết luận pixel của agent |
| [qc/reviews/trai-c2-review.csv](qc/reviews/trai-c2-review.csv) | Review nguồn giữ nguyên 18 confirmed/2 unresolved, đã bỏ server ID |
| [qc/peer_review_followup.csv](qc/peer_review_followup.csv) | Liên kết review nguồn với tình trạng hiện tại |
| [qc/decision_application_audit.json](qc/decision_application_audit.json) | C1 frame 146–147 vẫn false, khác quyết định unknown đã ghi của Hùng |
| [qc/adjudication_summary.json](qc/adjudication_summary.json) | Tổng hợp 46 quyết định/23 frame của Hùng từ lần nhận trước |
| [qc/qc_form.csv](qc/qc_form.csv) / [qc/qc_summary.json](qc/qc_summary.json) | Phiếu và đánh giá Hold; các tỉ lệ chưa biết để null |
| [qc/source_inventory.json](qc/source_inventory.json) | Hash 20 file nguồn đã nhận và 2 nguồn c3 BEFORE khôi phục từ Git |
| [qc/completion_audit.json](qc/completion_audit.json) | Phạm vi thực hiện, các lần bổ sung và giới hạn |

`qc_summary.json` là đánh giá bàn giao, không giả là kết quả CLI `qc` từ YAML đã review đủ.
`agreement_xml_audit.json` giữ phép kiểm XML trước khi nhận manifest; kết quả mới có căn cứ manifest nằm ở `agreement.json`.
NME chuẩn hóa bằng đường chéo face box của Dũng. Đây là đồng thuận annotator, không phải accuracy so với gold.

## Chạy lại phần c1 đã thực hiện

Từ gốc repo, PowerShell:

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -m scripts.run_quang_c1_pipeline --source exports/received-c1 --manifest data/manifests --out work/c1-replay-new
```

Lệnh trên cần thư mục nguồn chứa 6 ZIP có tên đầu vào gốc. Bản ZIP public nằm riêng trong BEFORE/AFTER/overlap,
nên cách trực tiếp từ các bản public đã làm sạch là:

```powershell
.\.venv\Scripts\python.exe -m dms_lab normalize --input submission/exports/before --out work/c1-before-new --manifest submission/manifest
.\.venv\Scripts\python.exe -m dms_lab check --input work/c1-before-new --out reports/c1-before-new
.\.venv\Scripts\python.exe -m dms_lab normalize --input submission/exports/after --out work/c1-after-new --manifest submission/manifest
.\.venv\Scripts\python.exe -m dms_lab check --input work/c1-after-new --out reports/c1-after-new
.\.venv\Scripts\python.exe -m dms_lab normalize --input submission/exports/overlap --out work/c1-overlap-new --manifest submission/manifest
.\.venv\Scripts\python.exe -m dms_lab compare --ref work/c1-after-new --pred work/c1-overlap-new --intersect --out work/c1-agreement-new.json
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m dms_lab demo rehearse --mode offline
```

Trên máy thực hiện, nguồn nguyên bản được giữ tại `exports/received-c1/`, manifest tại `data/manifests/`
(hai thư mục Git ignore). Script làm sạch chỉ bỏ metadata cá nhân và server ID, kiểm payload annotation không đổi;
không sửa export gốc, không kết nối hay ghi CVAT. Muốn chạy script từ nguồn gốc, thay `--source` bằng
`exports/received-c1` và `--manifest` bằng `data/manifests`. Chọn thư mục output mới.

Toolkit `dms_lab 1.1.0`, Python 3.12.14, guideline `dms-lab-v1.1`. Phiên bản server CVAT chưa xác minh.
Chi tiết chạy thật: [TEST_RESULTS.md](../TEST_RESULTS.md). Rehearsal offline chỉ kiểm fixture tổng hợp.

## Mục còn lại trước khi chốt bài nhóm

1. Dũng/Hùng chốt hai quyết định c1 tại source frame 146–147: XML vẫn false, quyết định Hùng trước đó là unknown.
2. Với hai cụm mắt c2r: đề xuất outside + sunglasses theo review Trại; cần chủ task áp dụng nếu chấp nhận và xuất lại.
   Ba cụm lông mày chưa có quan sát đường viền cụ thể để chọn occluded hay outside; giữ unresolved.
3. Gửi lại 2 ZIP c2 BEFORE và 4 ZIP c2/c3 AFTER theo SUBMISSION_CHECK.md. Hai ZIP c3 BEFORE đã khôi phục từ nhánh Trại; bộ nguồn hiện có 8/14 ZIP. Không dựng lại các snapshot còn thiếu.
4. Gom đủ 6 BEFORE + 6 AFTER + 2 overlap, tái sinh normalized AFTER toàn nhóm và các báo cáo; hoàn thiện phiếu và
   số lỗi xác nhận theo từng tầng rồi chạy `qc`. Không đổi unknown thành 0 để tạo quyết định Release.

Nhánh này chỉ bàn giao QA. Dũng review/merge và chốt tag/LMS theo phân công. Không có media hoặc credentials trong bài.

## Bảng đóng góp

| Thành viên | Đóng góp và bằng chứng |
|---|---|
| Dũng | Annotator c1, nhóm trưởng/pipeline; đã cung cấp c1 BEFORE/AFTER, manifest và báo cáo nhóm |
| Hương | Annotator c2; đã nhận hai phiên bản XML c2 ở lần đầu; đề xuất sửa còn cần xác nhận trên export cuối |
| Trại | Annotator c3, review c2; đã nhận XML c3 và tích hợp 20 dòng review nguồn vào log chung |
| Hùng | Gán độc lập c1; hai ZIP -r2 và CSV 46 quyết định đã được cung cấp, hai quyết định cần chốt áp dụng |
| Quang | QA với coding agent: kiểm hash/XML, gộp log, chạy pipeline c1 có manifest và Agreement, đề xuất quyết định, phiếu, báo cáo/README; chưa tự xem media |
