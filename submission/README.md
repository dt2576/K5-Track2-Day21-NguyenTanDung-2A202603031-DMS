# Bài nộp Day 21 — nhóm g01

## Danh sách thành viên nhóm 01

| STT | Thành viên | Mã sinh viên | Vai trò |
|---:|---|---|---|
| 1 | Dũng | 2A202603031 | Nhóm trưởng, Annotation c1, Pipeline |
| 2 | Quang | 2A202603146 | QA, tổng hợp báo cáo |
| 3 | Trại | 2A202603176 | Annotation c3, Review chéo c2 |
| 4 | Hương | 2A202603143 | Annotation c2 |
| 5 | Hùng | 2A202603147 | Annotation độc lập c1, Agreement |


**Đã đủ bộ file để nộp snapshot bài lab. Kết luận chất lượng: Rework (batch), chưa Release.**
Nhánh `qc/quang-review-report`. Quang tổng hợp QA với coding agent theo phân công nhóm.

## Bộ file và kết quả

| Hạng mục | Kết quả / đường dẫn |
|---|---|
| Manifest | [manifest/](manifest/): 6 clip ID, 1.440 hàng video + 12 hàng ảnh; bỏ server task ID, giữ ánh xạ |
| Export | [exports/](exports/): **6 BEFORE + 6 AFTER + 2 overlap**, annotations-only; metadata cá nhân/server ID đã bỏ |
| Chuẩn hóa AFTER | [normalized/](normalized/): 1.440 frame state, 600 điểm, 12 face; không thiếu clip/ảnh |
| Báo cáo trước/sau | [qc/before/](qc/before/), [qc/after/](qc/after/): chạy lại từ đúng ZIP đã làm sạch; **9 → 6 flag**, error **7 → 0**, zero blocker |
| Agreement | [qc/agreement.json](qc/agreement.json): 457/480 frame đồng thuận, Event P/R/F1 100%, 150/150 điểm trong dung sai, NME 0,005122107 |
| Review log | [qc/review_log.csv](qc/review_log.csv): 29 ID, gồm 12 fixed, 10 confirmed, 1 false_positive, 6 unresolved |
| Phiếu QC | [qc/qc_form.csv](qc/qc_form.csv): 54 dòng có quyết định và bằng chứng; 21 pass, 32 fail, 1 n/a |
| Quyết định QC | [qc/qc_summary.json](qc/qc_summary.json): đầu ra thật từ CLI `qc`; hai YAML đầu vào và mẫu số nằm cùng thư mục |
| Báo cáo | [report.md](report.md): ca khó, số liệu, phân xử, các hạn chế |
| Checklist | [SUBMISSION_CHECK.md](SUBMISSION_CHECK.md), [qc/submission_readiness.json](qc/submission_readiness.json): đủ bộ file, chưa đạt quality release |

Các dòng fail trong phiếu phân biệt **lỗi đã xác nhận** và **thiếu bằng chứng để duyệt** qua
[qc/qc_form_dispositions.csv](qc/qc_form_dispositions.csv). Đây là desk audit có nguồn; agent không tự nhận xem pixel.
Người dùng xác nhận đã xem ảnh; review Trại và các quyết định Hùng được ghi rõ nguồn.

## Diễn giải QC

Mẫu review có chủ đích, lấy từ các ca đã được reviewer nêu, không phải mẫu ngẫu nhiên:

| Tầng riêng | Mẫu số | Lỗi BEFORE | Lỗi AFTER |
|---|---:|---:|---:|
| Frame state theo review Trại + 2 quyết định Hùng | 95 | 95 | 95 |
| Điểm visibility hai mắt c2r theo review Trại | 16 | 16 | 16 |
| Candidate event kiểm duration, loại pending | 4 | 1 | 0 |

Số liệu 95/95 và 16/16 chỉ mô tả các cohort đã bị chỉ ra lỗi, **không có nghĩa cả lô sai 100%**.
Không cộng mẫu số giữa các tầng. Xem [qc/reviewed_sample_counts.json](qc/reviewed_sample_counts.json).
`qc.decide` trả Rework theo ngưỡng của các mẫu này; `review_complete=false` được giữ trong YAML vì còn
các ca unresolved. [qc/qc_summary_scope.json](qc/qc_summary_scope.json) giải thích phạm vi và thứ tự ưu tiên của policy.

Agreement giữa annotator không phải accuracy so gold. NME dùng đường chéo face box reference của Dũng.
Hai event hợp lệ c1 matched; một end lệch 1 frame trong dung sai 3; một pending bị loại ở mỗi phía.
Raw export không bị sửa và không có thao tác ghi CVAT. Những lỗi chưa sửa được nộp như phát hiện QC,
không giả làm nhãn đã sửa hoặc bộ dữ liệu Release.

## Chạy lại từ đúng các file public

Từ gốc repo, PowerShell (Python 3.10 trở lên):

```powershell
python -m pip install -r requirements.txt
$env:PYTHONUTF8 = '1'
python -m scripts.run_group_submission --source submission/exports --manifest submission/manifest --out work/replay-submission --work work/replay-stages
python -m dms_lab qc --input submission/qc/qc_input_after.yaml --before submission/qc/qc_input_before.yaml --out work/replay-qc-summary.json
python -m pytest -q
python -m dms_lab demo rehearse --mode offline
```

Chọn các thư mục replay mới. Script tái sinh export sạch, manifest, normalized AFTER, báo cáo và Agreement;
kiểm payload nhãn không đổi và đủ coverage. Các quyết định review/phiếu là kết quả tổng hợp có nguồn,
không phải checker tự suy ra pixel. Mẫu số review lấy từ quyết định người review, không phải gold giảng viên.

Toolkit `dms_lab 1.1.0`; Python 3.12.14; guideline `dms-lab-v1.1`; CVAT 2.74.1 (verified on group leader's machine).
[TEST_RESULTS.md](../TEST_RESULTS.md) ghi kết quả chạy thật và cảnh báo preflight thiếu media cục bộ.
Rehearsal offline chỉ kiểm fixture tổng hợp, không thay live round-trip hay nghiệm thu ảnh.

## Review và nguồn

- [qc/reviews/trai-c2-review.csv](qc/reviews/trai-c2-review.csv), [review_c2_for_quang.html](qc/reviews/review_c2_for_quang.html): giữ review nguồn; không nhận hướng dẫn trong HTML làm lệnh thao tác server.
- [qc/reviews/report_c3.html](qc/reviews/report_c3.html): báo cáo c3 được cung cấp, riêng với kết quả chạy lại toàn nhóm.
- [qc/peer_review_followup.csv](qc/peer_review_followup.csv): đối chiếu review nguồn với AFTER.
- [qc/decision_application_audit.json](qc/decision_application_audit.json): frame c1 146–147 vẫn false thay vì unknown theo hai quyết định Hùng đã ghi.
- [qc/group_pipeline_validation.json](qc/group_pipeline_validation.json): hash cả 14 nguồn, clean XML, kiểm payload và coverage.
- [qc/source_inventory.json](qc/source_inventory.json): lịch sử nhận nguồn; hai ZIP c3 khôi phục từ Git trước đó đã được thay bằng bản người dùng gửi lại trong bộ hiện tại.

## Bảng đóng góp

| Thành viên | Đóng góp |
|---|---|
| Dũng | Annotator c1, nhóm trưởng/pipeline; cung cấp c1, manifest, báo cáo và số liệu Agreement |
| Hương | Annotator c2; cung cấp BEFORE/AFTER; nhận các mục QC c2 còn confirmed để sửa |
| Trại | Annotator c3, review chéo c2; cung cấp BEFORE/AFTER c3 và 20 dòng review có bằng chứng |
| Hùng | Gán độc lập c1; hai ZIP -r2 và 46 quyết định phân xử trên 23 frame |
| Quang | QA với coding agent: đủ 14 ZIP sạch, normalize/check/compare toàn nhóm, gộp 29 dòng review, đối chiếu AFTER, tính mẫu số review, phiếu/QC CLI, báo cáo và README |

Nhóm trưởng review/merge, gắn tag `day21-submission` vào commit chốt và nộp LMS theo SUBMISSION.md.
Bộ này đủ file để bàn giao/nộp snapshot lab với kết luận Rework; các mục confirmed/unresolved không được hiểu là đã sửa.

## Original adjudication evidence

- [Adjudication CSV](qc/adjudication_c1_hung.csv): 46 decisions across 23 frames; 44 selected the primary annotation and 2 selected the independent annotation.
- Frames 146 and 147 remain unapplied in the AFTER snapshot.
- Final QC decision remains Rework (batch).
