# Test results (run for real, 2026-11-30)

Machine: macOS 26 (Darwin 25.5, Apple Silicon). CVAT Community 2.75.1 (Docker, localhost:8080). No GPU.

## Kiểm lại sau khi sửa xác thực và rubric ngày 06/12/2026

| Phần kiểm | Kết quả |
|---|---|
| Setup trên bản clone sạch | Windows PowerShell, Python 3.11.9, CVAT Community v2.75.0. Chuẩn bị gói g03 rồi chạy preflight bằng PAT lưu trong `.env`, đạt 29 kiểm tra, 0 FAIL, 0 WARN. Token cũ và tài khoản CVAT local cũng xác thực thành công. |
| Bài nộp từ CVAT local | Tạo 8 task, nhập nhãn mô phỏng qua API, xuất 6 ZIP before, 6 ZIP after và 2 ZIP overlap. Chạy `normalize`, `check`, `compare --intersect` và `qc`. Gom bài theo hướng dẫn PowerShell, cấu hình Git trong bản clone và push vào Git local. Coach clone đúng tag `day21-submission` và chấm 96/96 điểm tự động, 0 cờ. |
| Kiểm rubric và bài lỗi | Bảng đóng góp tiếng Việt đạt 2/2. Lặp tên vai nhận 0/2 điểm đóng góp, ghi từ `guideline` mà thiếu số phiên bản nhận 0/2 điểm phiên bản. Bài thiếu `qc_summary.json` nhận 94/96 và `review`. ZIP hỏng nhận `error` và để trống điểm. |
| Test tự động | Student đạt 84 test, bỏ qua một test live. Coach đạt 31 test, bỏ qua một test symlink trên Windows. Diễn tập offline đạt. |

Lượt QA dùng nhãn mô phỏng và Git local. Thao tác gán tay và nộp trên LMS chưa được kiểm trong lượt này.

## CVAT local trên Windows ngày 06/12/2026

| Phần kiểm | Kết quả |
|---|---|
| CVAT Community v2.75.0 | Chạy Docker Compose trên localhost. Hai tài khoản QA thường đều đạt `preflight --cvat on` với 29 kiểm tra, 0 FAIL, 0 WARN. Mỗi gói tạo đủ 8 task. |
| Chạy lại tạo task | Khi chạy đồng thời, một lượt gặp HTTP 429, lượt còn lại timeout lúc kiểm frame. Thử lại tuần tự thì cả hai dùng đúng task ID cũ. |
| Xuất và kiểm nhãn | Đưa nhãn mô phỏng vào CVAT, xuất 6 ZIP lượt đầu, 6 ZIP sau sửa và 2 ZIP overlap cho mỗi bài. Làm sạch metadata tài khoản rồi chạy `normalize`, `check`, `compare --intersect` và `qc`. |
| Nộp và chấm | Gom bài bằng PowerShell, push vào repo Git local thử và clone lại đúng tag `day21-submission`. Cả hai bài đạt 96/96 điểm tự động, không có cờ. |
| Batch có bài lỗi | Bài hợp lệ 96/96. Bài thiếu báo cáo QC có `review`, 91/96. ZIP hỏng có `error` và không có điểm. Batch trả mã 1 và giữ các kết quả đã chấm. |

Nhãn dùng trong lượt kiểm là nhãn mô phỏng đưa vào CVAT qua API. Luồng tạo task, xử lý video và xuất nhãn chạy trên CVAT thật. Repo nhận bài là Git local.

## Kiểm lại trên Windows ngày 06/12/2026

| Phần kiểm | Kết quả |
|---|---|
| Setup PowerShell với Python 3.11.9 | Hai bản clone sạch cài thư viện từ `requirements.txt`, tạo `.env`, giải nén g03/g01 và chạy `prepare`. Mỗi gói đạt preflight offline với 0 FAIL, 0 WARN. Preflight `--cvat on` khi thiếu thông tin đăng nhập trả mã 1. |
| Test Student và tập dượt | `pytest` đạt 81 test, bỏ qua một test live. `demo rehearse --mode offline` đạt. |
| Bài nộp g03/g01 | Mỗi bài dùng 14 ZIP annotations-only mô phỏng. Chạy `normalize`, `check`, `compare`, `qc` và gom bài bằng lệnh PowerShell trong `SUBMISSION.md`. Coach clone lại tag `day21-submission` của mỗi repo mô phỏng local và chấm 96/96 điểm tự động, không có cờ. |
| Grader Coach | 28 test đạt, một test symlink bỏ qua do quyền trên Windows. Batch gồm bài hợp lệ (96/96), bài sai báo cáo QC (91/96, `review`) và ZIP hỏng (`error`). Batch trả mã 1 và giữ kết quả từng bài. |

Lượt này dùng export mô phỏng và repo nhận bài trên local. Giao diện CVAT thật và thao tác nộp trên LMS chưa được chạy.

## Unit / fixture tests

| Environment | Command | Result |
|---|---|---|
| Python 3.12.13 (conda env) | `python -m pytest -q` | **74 passed, 1 skipped** (skipped = live test; v1.2 added tests/test_acquire.py 18 + tests/test_real_media.py 6) |
| Python 3.13.5, fresh `git clone` + fresh venv from `requirements.txt` (numpy 2.5.5, opencv-python-headless 5.1.0.95, PyYAML 6.0.4, defusedxml 0.7.1, requests 2.34.2, pytest 9.2.0) | `python -m pytest -q` | **50 passed, 1 skipped** |
| Python 3.12, live CVAT | `DMS_LIVE=1 python -m pytest -q tests/test_demo_offline.py` | **4 passed** |

Covered plan cases: T01–T05, T09–T17, T20, T21, T24, T25 (offline writer + live round-trip via rehearse), T26, plus eye
aggregation table, gaze-down-not-phone, missed event, unknown-without-reason, partial status, XSS escaping, stable IDs,
extension interface, public fixture expectations. T06–T08, T18, T19, T22, T23 are bonus cases tested in the coach repo.

## Demo gates (instructor package)

| Gate | Command | Result |
|---|---|---|
| Preflight live | `python -m dms_lab demo preflight --mode live` | 35 checks, 0 FAIL, 0 WARN |
| D02 isolation (auto part) | `demo rehearse --mode live` | PASS — re-provision reused the same task IDs; only `day21-demo-*` |
| D03 round-trip | `demo rehearse --mode live` | PASS — CVAT 1.1 import → export → normalized states/events/landmarks/unknown identical |
| D05 temporal | `pytest tests/test_temporal.py` | PASS (T09–T15) |
| D06 QC live | `demo rehearse --mode live` | PASS — QC-01 `EVENT_DURATION` at 150–164 with job/frame URL; after fix: gone, no new flags |
| D06 via real UI | `scripts/ui_smoke_qc01.py` (headless Chrome, Playwright 1.65) | PASS — deep link `?frame=165`, attribute edit on keyframe, Save, export → events 150–240 confirmed, flags = expected |
| D07 reset | `demo rehearse --mode live` | PASS — dry-run unchanged, apply ×2 equivalent, foreign task refused |
| D08 offline | `demo rehearse --mode offline` | PASS (also in the fresh clone on Python 3.13) |
| D01 real media | — | BLOCKED (synthetic media only; see BLOCKERS.md B1) |
| D04 manual UI rows 1–5, D02 student accounts | — | MANUAL (BLOCKERS.md B3, B4) |

Live rehearse time: ~52–71 s. Determinism: `demo prepare` in the fresh clone (Python 3.13, OpenCV 5.1) reproduced
byte-identical snapshots and expected flags.

## Student workflow from a fresh clone (Python 3.13)

`preflight` (0 FAIL) → `prepare` on a coach group package (3 × 480 frames, CFR verified from per-frame PTS) →
`create-tasks --dry-run` → `--apply --prefix day21-g02` (6 tasks) → second `--apply` reused all tasks after media
verification → `export` → `normalize` → `check` (exit 2 with `MISSING_DRIVER` blockers on empty tasks, as designed).
Test projects were deleted afterwards.

## Real-media demo (plan v1.2, private root `../instructor_private/demo`, 2026-11-30)

No media, gold, task IDs or previews are committed; numbers below come from `reports/real_validation.json` there.

| Step / gate | Command | Result |
|---|---|---|
| Inventory over HTTP Range | `demo acquire --source driveact --list-members` | 4 archives indexed with ~13–33 KB each (no media bytes) |
| R01 acquisition | `demo acquire ... --apply` (twice) | Drive&Act activity labels (8.8 MB, whole GET) + 1 NIR video member (52.7 MB via Range from a 2.5 GB zip; 58.7 MB transferred); 2nd run = cache hits, 0 new requests; VinUni sample imported as approved_local (2759 files, 0 bytes downloaded); NITYMED/YawDD/DMD → `BLOCKED_ACCESS` (form/login); 18 mock tests (budget, Range ignored, HTML login page, unsafe zip members, expired approval, root in git) pass |
| R02 media / frame map | `demo inspect-media`, `demo prepare` | Source CFR 30 by per-frame PTS (27 319 frames), clip 480 frames (14720–15199, 16.0 s) CFR30, no resampling; pixel check of task→source mapping on 13 frames: mapped frame always the closest of k−1/k/k+1; 3 calibration stills byte-identical to source |
| R03 installed code | `verify-real --apply` | CLI help OK, FFmpeg 9.1, CVAT 2.75.1, full pytest 74 passed |
| R04 real tasks | `demo provision --apply` | `day21-demo-real-state-real-vid01` (480 frames) + `day21-demo-real-landmark-images` (11 images); media verified frame-by-frame; re-provision reused IDs |
| D02/D03/D06/D07 on real tasks | `demo rehearse --mode live` | PASS (77 s): QC-01 `EVENT_DURATION` at [216, 240] with job/frame URL; import→export identical |
| R05 gold & export | `verify-real --apply` | Technical part PASS (export of clean task == reference for states/events/landmarks/unknown, 0 flags); **PENDING_MANUAL**: reviewer sign-off of the agent-drafted reference / MediaPipe pre-labels |
| R06 seeded defect on replica | `verify-real --apply` | PASS: flags == expected (2, same root cause), negative window (talking on phone, 0–205) not flagged |
| R07 correction in real UI | `scripts/ui_smoke_qc01.py --root ...` | PASS: Playwright opens job at `?frame=241`, `phone_event` false→true, Save, export → event 216–275 confirmed, 0 flags, media hash unchanged |
| R08 repeatability + offline | `verify-real --apply` | PASS: reset ×2 equivalent with backups, rerun flags identical, offline rehearsal with in-process external-network block (0 attempts) |
| R09 teaching readiness | — | **PENDING_MANUAL** (60-min instructor rehearsal, student permission check) |

Real-media status: **PENDING_MANUAL** (not LIVE_READY). Synthetic demo regression after the v1.2 changes: `demo prepare`
byte-identical, offline and live rehearse PASS (56 s). Coach repo hidden tests: 13 passed.

## Show-style demo (2026-12-01, CVAT 2.75.1)

The demo is now shown, not annotated live. The class starts at checkpoint `review_ready` (`demo.class_start_checkpoint`);
hands-on UI work moved to student exploration E1–E7 (`STUDENT_LAB.md` §5.1).

| Check | Result |
|---|---|
| `python -m pytest -q` | 76 passed, 1 skipped (new: start checkpoint default/validation, D04 from UI show run) |
| `demo prepare` (synthetic) | byte-identical to the committed `demo/` |
| `scripts/ui_show_check.py` (synthetic) | PASS: 12 landmark + 11 state deep links show the right frame; track present; `eyes_closed_event` at 165 = false (review_ready) → true (corrected) |
| `scripts/ui_show_check.py --root ../instructor_private/demo` | PASS: 11 landmark + 8 state deep links; `phone_event` at 241 = false → true; landmark frame 8 (`real-vid01_f00288.png`) has no annotation (pre-label missed, shown as such) |
| `demo verify-real --apply` | R01–R04, R06–R08 PASS; R05, R09 PENDING_MANUAL; D04 PASS (was PENDING); D01, D02, D09 PENDING_MANUAL; overall PENDING_MANUAL |

## Real demo made class-ready (2026-12-06, CVAT 2.75.1)

| Check | Result |
|---|---|
| R05 sign-off | instructor checked task 72 at `corrected`; recorded in private `reference/review.yaml` (state_reference: approved) |
| Bug found by running the class commands on the private root | `export`/`normalize` used the student `data/manifests` (FileNotFoundError). Fixed in `load_config`: a config inside a `DEMO_ROOT` defaults `paths.manifests`/`paths.prepared` to that root; test added |
| Class command sequence (`demo/REAL_CLASS_SCRIPT.md` §2) on live CVAT | before 2 flags (EVENT_DURATION 216–240, EVENT_STATE_CONFLICT 241–275), after 0; compare 2 → 0, Rework (batch) → Release |
| `scripts/ui_smoke_qc01.py --root` / `scripts/ui_show_check.py --root` | PASS / PASS (re-run after `demo prepare`) |
| `demo verify-real --apply` | R01–R08 PASS; D01, D03–D08, D10 PASS; R09/D09, D02 PENDING_MANUAL; overall PENDING_MANUAL |
| `python -m pytest -q` | 77 passed, 1 skipped |

## Renderer moved to the coach repo (2026-12-06)

Students do not need to know how inputs are generated, and knowing the renderer lets one recover the truth from pixels.
`dms_lab/synth.py`, `demo/timelines/` and `scripts/build_fixtures.py` moved to the coach repo (`coach/synth.py`,
`coach/demo_timelines/`, `coach/build_fixtures.py`). The student repo keeps only `dms_lab/truth.py` (data structure),
a static SVG layout for the CVAT skeleton, and `tests/data/face_truths.json` (3 reference faces for unit tests).

| Check | Result |
|---|---|
| `python -m coach.demo_build` vs. previous `demo prepare` | byte-identical mp4, 12 anchors, 4 overlays, all snapshot payloads, offline fixtures, expected flags; only `clips.csv` (source = rendered mp4 + sha256) and `snapshots/index.json` (manifest hash) changed |
| `python -m coach.build_fixtures` | `fixtures/public` byte-identical |
| CVAT skeleton labels | identical (hash of `skeleton_labels`) |
| `python -m pytest -q` | 76 passed, 1 skipped (T25 moved to coach hidden tests) |
| `demo prepare`, `demo preflight --mode offline/live`, `demo rehearse --mode offline/live` | OK / 0 FAIL / PASS (live 58 s) |
| Bug fixed | `demo rehearse --mode live` reported FAIL after the show-style change because D04 was not a recognised non-blocking value; D04 is now `external` (checked by `scripts/ui_show_check.py`) |
| Student `prepare` on a generated group package (g01) | 3 clips CFR 30, 4 anchors per clip (12); a `synth:` source is refused |
| Real demo `demo prepare --root`, `rehearse --mode offline` | OK / PASS |

## Smaller group workload (2026-12-06)

Target: about 1 hour of annotation per member and 2.5–3 hours for the whole group (parallel work).
Each group now has 12 landmark images (4 per clip, all hard cases) instead of 36, and the landmark task is split into one
CVAT job per clip (`assignment.landmark_job_size`). The overlap replica covers clip c1 and its 4 images.

| Check | Result |
|---|---|
| `python -m pytest -q` | 76 passed, 1 skipped |
| `python -m dms_lab demo rehearse --mode offline` | PASS |
| Student `prepare` on regenerated g01 package | 3 clips CFR 30, 4 anchors per clip |
| Coach: hard-case coverage, same seed | 6/6 groups OK |
| Coach: hidden tests | 20 passed |
| Coach: grader on simulated submissions (g01) | good 96/96 auto, sloppy 57.93/96 |
| Coach: `provision --groups g01` dry-run | 6 tasks; landmark task 12 images, `-r2` 4 images |

Time estimates in `STUDENT_LAB.md` §3 are estimates, not measured on students.

## Real faces with ground truth: LaPa (2026-12-06)

Each landmark job now holds 3 synthetic hard cases and 1 real LaPa face (WFLW, chosen first, was withdrawn by its
authors). Real faces are graded on position only (within 0.08 × inter-ocular distance); the dataset has no per-point
visibility.

| Check | Result |
|---|---|
| `python -m pytest -q` | 76 passed, 1 skipped |
| `python -m dms_lab demo rehearse --mode offline` | PASS |
| Student `prepare` + `preflight --cvat off` on regenerated g01 package | 3 clips CFR 30, 3 anchors per clip; 3 real-face stills present; 0 FAIL |
| Coach: LaPa 106 → 50 mapping, 2,000 test faces | every ordering check 99.05–100 % |
| Coach: hard-case coverage, same seed | 6/6 groups OK |
| Coach: hidden tests | 20 passed |
| Coach: grader on simulated g01 | good 96/96 auto (real faces 150/150 points), sloppy 59.56/96 |

## Students create their own CVAT tasks (2026-12-06)

Each student forks into a private group repo, runs CVAT locally and creates the tasks of their own clip.

| What | Command | Result |
|---|---|---|
| Unit tests | `python -m pytest -q` | **80 passed, 1 skipped** (adds per-member plan, `tasks.json` merge on one host / replace on another host with a fake CVAT client, name-first clip mapping) |
| Per-member plan on the g01 package | `create-tasks --clips c1` / `--clips c1 --replica 2` / `--clips all` | c1: state + landmark task (3 synthetic + real `c1r`); r2: state + 3 synthetic images; `--clips c2 --replica 2` and `--clips c9` refused |
| Merge of exports from several machines | coach `simulate` + `normalize` on one member's zips, then on all six | one member: NOTE lists clips c2, c3 and 8 images not exported; merged folder: no note, 0 issues |
| Demo | `demo rehearse --mode offline` | PASS (offline fixture only — not a live round-trip) |
| Preflight | `preflight --cvat off` | 15 checks, 0 FAIL |

Not run: `create-tasks --clips ... --apply` against a real CVAT (dry-run only in this session).

Live check on CVAT 2.75.1 (localhost, 2026-12-06): `create-tasks --clips c1/c2/c3` and `--clips c1 --replica 2` with
`--apply` created 8 tasks and merged `tasks.json`; a re-run reused them (media verified); `export` → `normalize`
(0 issues) → `check` worked with job/frame links. Test projects deleted afterwards. Group repos are public now: only
`submission/` is committed, `data/` stays ignored.

## Self-explaining QC report (2026-12-06)

`report.html` now starts with "Cách đọc báo cáo này" (flag = review request, blocker/error/review, order of work,
review_log statuses, one root cause → several flags, link caveat) and ends with a per-rule table (meaning, what to look
at in CVAT, usual fix) for the rules present. Every rule in `RULES` has help text (unit test). Rendered from
`demo rehearse --mode offline` and checked in headless Chrome; samples in `examples/demo_offline/report_*.html`.
Tests: 81 passed, 1 skipped; demo rehearse offline PASS.

## Quang QA handoff — 2026-12-07 (UTC+7)

Scope: the 12 user-supplied files (two QC report ZIPs, two review CSVs, eight c2/c3 annotation ZIPs).
No CVAT write, media inspection, group normalization or live rehearsal was performed.
Environment: Windows, Python 3.12.14 in a local ignored `.venv`, dependencies installed from `requirements.txt`.

| Check | Result |
|---|---|
| `python -m dms_lab preflight --cvat off` | 15 checks, 0 FAIL, 3 WARN: ffmpeg, ffprobe and original group manifest missing |
| `python -m pytest -q` with `PYTHONUTF8=1` | **78 passed, 7 skipped** |
| `python -m dms_lab demo rehearse --mode offline` with `PYTHONUTF8=1` | **PASS**; offline_before_flags, offline_after_flags and D08_offline passed; synthetic fixture only |
| `python -m scripts.build_quang_handoff --source <supplied-file-folder> --out submission` | Generated QA handoff; XML hashes matched report annotation versions; five c2 flags verified fixed in exported XML |
| Replay into a separate `work/quang-replay` directory | Same QC files as `submission/qc`; original source files unchanged by hash |
| Input ZIP inspection | All eight annotation ZIPs contain only `annotations.xml`; c3 pairs identical by ZIP and XML hash |
| Output audit | 14 unique review rows: 5 fixed by XML comparison, 9 unresolved; 54 QC form rows left unsigned; no task/job IDs or media copied into handoff |

The first pytest run without UTF-8 mode had 1 failure, 77 passed and 7 skipped:
`test_report_html_escapes` read a UTF-8 HTML file using Windows cp1252. Setting `PYTHONUTF8=1` resolved that
environment-specific read error without changing toolkit code or tests. The last recorded run above passed.

Group-specific `normalize`, `check`, `compare` and final `qc` remain pending the original manifests, c1 exports,
independent c1-r2 exports/Agreement and visual review. The handoff `qc_summary.json` explicitly identifies its
producer and keeps unknown rates null; Hold is an evidence-readiness assessment, not a fabricated CLI QC result.
Existing historical live results elsewhere in this file do not describe this handoff session.

## Quang QA — c1/overlap supplement (2026-12-07, UTC+7)

Received six additional annotations-only ZIPs: c1 state/landmark BEFORE, AFTER and independent `-r2`.
Main XML hashes match the supplied BEFORE/AFTER report versions; c1 state is identical in both exports.
The six original ZIPs are retained locally in ignored `exports/received-c1/`; no raw XML, task IDs or coordinates
were copied to the public handoff. The earlier Downloads inputs are no longer present in this update, so their
previously generated outputs and recorded hashes were retained, not presented as newly rerun from original inputs.

| Check | Result |
|---|---|
| `python -m scripts.audit_c1_xml --source exports/received-c1 --out work/c1-audit-replay` | PASS; repeat audit matches saved JSON; explicit task-frame/image-name scope, no inferred source-frame mapping |
| State agreement on 480 explicit task frames | 457 agreeing frames; 23 disagreeing frames; 4.7916667% disagreement |
| Event matching using lab CFR30 config | TP=2, FP=FN=0, P=R=F1=1; zero boundary violations; one pending excluded on each side |
| Landmark agreement by exact shared image names | 150/150 within tolerance; no missing/status errors; NME=0.005122107008280638, normalized by reference face-box diagonal |
| c1r structural inspection | BEFORE matphai is outside the face group (group 0); AFTER one face + seven skeletons in group 11 with all 50 unique IDs. Two flags share this one root cause |
| Decision application check | At task frames 146/147, main export is `eyes_closed_event=false`; earlier report records Hung's decision `unknown`. No label changes made. Full original adjudication CSV was unavailable in this update, so no claim of rerunning all 46 decisions |
| Updated review log | 14 rows: 7 XML-verified fixed flags, 7 unresolved |
| `PYTHONUTF8=1; python -m pytest -q` | **78 passed, 7 skipped** |
| `python -m dms_lab demo rehearse --mode offline` | **PASS**, synthetic offline fixture only |
| `python -m dms_lab preflight --cvat off` | 15 checks, 0 FAIL, 3 WARN: ffmpeg, ffprobe, original manifest missing |

Official manifest-verified normalize/check/compare, data permission checks and visual adjudication remain pending.
The XML agreement audit corroborates Dung's reported metrics but is not named `agreement.json` or claimed as a full
group normalization. Both QC handoff decisions remain Hold.

## Quang QA — independent follow-through and peer-review integration (2026-12-07, UTC+7)

Read the latest GitHub branch/PR inventories: only main and feature/trai-annotation-c3 exist; no g01 manifest
or complete group submission was found. Searched readable D-drive paths and relevant Downloads entries for
clips.csv/frame_map.csv/agreement.json; only demo/fixture manifests were found. Some unrelated protected paths
were unreadable. A read-only unauthenticated localhost:8080 about probe could not connect; no login or CVAT writes.

| Check | Result |
|---|---|
| Import Trại c2 review from branch a4fce0503a7e0c96650ef0dff4aee4fdd4c45a51 | 20 source rows (18 confirmed, 2 unresolved), server IDs/links removed; source statuses preserved |
| Merge into shared review log by stable issue ID | 5 existing IDs retained; 15 additional findings imported as unresolved for current AFTER disposition; 29 total, 7 fixed / 22 unresolved |
| XML A1 c1 schema check | One face_state track, 480 dense task frames, exactly one attribute per configured state/event field, all values in taxonomy enums; A1 c1 pass with explicit XML-only evidence |
| QC form | 1 of 54 rows completed; 53 intentionally unsigned pending required evidence |
| `PYTHONUTF8=1; python -m pytest -q` | **78 passed, 7 skipped** |
| `python -m dms_lab demo rehearse --mode offline` | **PASS**, fixture only |
| Handoff consistency/privacy | 29 unique review IDs; source peer statuses retained, review job IDs/URLs blank; no media or numeric server task links included |

Manual integration and the A1 check are documented in submission/qc/completion_audit.json and
peer_review_followup.csv. The original AutoQC flag-change totals remain 9 → 6; the added peer findings are not
added to those automatic flag totals. Current AFTER review completion, source mapping/permission and final
QC release cannot be established from the available evidence. No missing information was replaced with a pass.

## Quang QA — manifest-backed c1 pipeline and Git handoff (2026-12-07, UTC+7)

Received the original g01 clips.csv/frame_map.csv. Validation returned no manifest errors: six clip IDs,
1,440 video map rows and 12 image map rows. Original manifests retained in ignored data/manifests/.
Public copies clear only server task IDs; clip IDs, frame indices, timestamps and image names are preserved.

| Check | Result |
|---|---|
| `python -m scripts.run_quang_c1_pipeline --source exports/received-c1 --manifest data/manifests --out work/quang-manifest-v4` | PASS: privacy-clean six ZIP copies; all annotation payloads unchanged; normalize/check/compare completed |
| c1 BEFORE normalize/check | 480 state frames, 200 landmark points, 4 faces; 4 flags (2 error, 2 review), zero blocker |
| c1 AFTER normalize/check | Same coverage; 2 review flags, zero error/blocker |
| c1 overlap normalize/check | 480 frames, 150 points, 3 faces; 1 pending-event review, zero error/blocker |
| CLI compare --intersect from manifest-normalized data | 457/480 state frames agree; event P/R/F1=1; 150/150 points in tolerance; NME=0.005122107008280638; matches independent XML audit |
| Partial-event adjudication | Frames 468–479 already contain can_review=true/review_reason=partial_event; manifest ends at 479. Keep pending, exclude as positive; not a confirmed label error |
| User review statement | User reports having viewed images and authorizes proposed decisions. Recorded separately; no unspecified pixel observations invented |
| Final shared review log | 29 unique IDs: 7 fixed, 1 false_positive (valid partial, not a label error), 21 unresolved; two eye-cluster rework proposals and three eyebrow unresolved cases documented |
| QC form | A1 c1 and B1 c1 pass with XML/manifest evidence; 52 rows still unsigned |
| `PYTHONUTF8=1; python -m pytest -q` | **78 passed, 7 skipped** |
| `python -m dms_lab demo rehearse --mode offline` | **PASS**; synthetic fixture only |
| `python -m dms_lab preflight --cvat off` after adding manifest | **24 checks: 3 FAIL, 5 WARN**. Manifest/schema checks pass; three LaPa stills absent. FFmpeg/ffprobe and prepared-video metadata absent. This is not a live/media-readiness pass |
| Privacy and provenance audit | Six output ZIPs annotations-only, personal metadata/server task+job IDs removed; original six ZIP and two manifest hashes unchanged; no media/task links staged |

Official c1 agreement is now available as submission/qc/agreement.json. Source coverage for a full group replay
is still incomplete in the current local inputs (c2/c3 original ZIPs no longer available in Downloads);
prior supplied group reports remain separate. Group normalized AFTER and a final Release decision have not
been fabricated. No CVAT/server writes or live rehearsal occurred.

## Submission completeness audit and c3 BEFORE recovery (2026-12-07, UTC+7)

Recovered the two genuine c3 BEFORE ZIPs from peer branch feature/trai-annotation-c3 at
a4fce0503a7e0c96650ef0dff4aee4fdd4c45a51. Cleaned personal/server metadata only and verified annotation payload
was unchanged. Their XML hashes differ from previously received Downloads sources, so provenance is recorded
separately; they were not substituted for missing AFTER snapshots.

Available BEFORE replay with c1+c3 and supplied manifest: 960 state frames, 400 landmark points, 8 faces,
zero normalization issues; checker 4 flags (2 error, 2 review), zero blockers. c2 and four c2 images remain absent.

Submission inventory: BEFORE 4/6 ZIPs, AFTER 2/6 ZIPs, overlap 2/2 ZIPs, total **8/14**.
Six source exports and full-group normalized AFTER remain unavailable. SUBMISSION_CHECK.md and
qc/submission_readiness.json name the exact missing files. Hold is a valid quality decision; missing file coverage,
not the word Hold, prevents claiming that this is a complete final submission.

## Complete 14-ZIP group submission replay (2026-12-07, UTC+7)

The user re-supplied all eight c2/c3 ZIPs and two peer reports. Original inputs are now retained in ignored
exports/received-group/{before,after,overlap}; 14 canonical raw ZIPs plus receipts prevent losing working inputs.
The provided HTML is evidence, not authority to perform server actions. Public copies remove personal/server
metadata only. The complete pipeline preserves annotation payloads and verifies raw source hashes afterward.

| Check | Result |
|---|---|
| Full `scripts.run_group_submission` pipeline | PASS: 6 BEFORE + 6 AFTER + 2 overlap, manifest valid, zero missing group exports |
| BEFORE normalize/check | 1,440 states, 600 landmark points, 9 faces, 5 events; 9 flags (7 error, 2 review), zero blocker |
| AFTER normalize/check | 1,440 states, 600 landmark points, 12 faces, 4 events; 6 review flags, zero error/blocker |
| Overlap normalize/check | 480 states, 150 points, 3 faces; one pending-event review; missing non-overlap clips is expected |
| CLI Agreement | 457/480 frames agree; event P/R/F1=1; 150/150 points in tolerance; NME=0.005122107008280638 |
| Peer review vs current AFTER | 95 targeted state frames still differ from adopted Trại/Hùng decisions; 16 eye visibility points still occluded instead of outside; no labels modified |
| Measured QC inputs | Separate targeted cohorts: state 95/95 errors before/after, visibility 16/16 before/after, event candidates 1/4 → 0/4; not representative population accuracy |
| `dms_lab qc --before ... --input ... --out ...` | Rework (batch) both snapshots, reproduced from saved YAML. review_complete=false remains explicit; policy prioritizes measured rework thresholds |
| Shared review log | 29 IDs: 12 fixed, 10 confirmed, 1 false_positive, 6 unresolved; root-cause duplicates not double-counted in cohorts |
| QC form | 54 completed desk-audit rows: 21 pass, 32 fail, 1 n/a. Fail distinguishes confirmed defects from insufficient evidence; no independent pixel sign-off invented |
| `scripts.verify_submission` | PASS: all required files, exact 14 ZIP set, normalized AFTER hashes match actual ZIP XML, valid manifests/forms, CLI QC output equals YAML policy, privacy checks |
| Independent public-input replay | PASS: all five normalized CSVs byte-identical; BEFORE/AFTER summary JSONs identical; Agreement metric objects and QC decision identical |
| Raw-source immutability | All 14 raw ZIP and two original manifest hashes unchanged |
| `PYTHONUTF8=1; python -m pytest -q` | **78 passed, 7 skipped** |
| `python -m dms_lab demo rehearse --mode offline` | **PASS**, fixture pipeline only |
| `python -m dms_lab preflight --cvat off` | **24 checks: 3 FAIL, 5 WARN**. Manifest/schema pass; three LaPa images missing locally, prepared-video metadata and FFmpeg/ffprobe absent |

Submission file coverage is now complete; quality release remains false. This is a reproducible lab snapshot with
documented rework findings, not a claim that every label was fixed or visually validated. Actual media is deliberately
excluded from the public repo. No CVAT write, merge to main, final tag change or LMS submission was performed.
