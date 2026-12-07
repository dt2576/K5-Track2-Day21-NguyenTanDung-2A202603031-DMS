**THỐNG NHẤT QUY TẮC LÀM VIỆC GITHUB – DAY 21 DMS**

**1. Branch**
- Mỗi thành viên làm việc trên nhánh riêng.
- Đặt tên theo mẫu: `type/ten-noi-dung`.
- Ví dụ: `feature/quang-annotation-c1`.
- Không làm việc hoặc push trực tiếp lên main.

**2. Commit**
- Đặt tên theo mẫu: `type(scope): description`.
- Sử dụng tiếng Anh, ngắn gọn, rõ nội dung.
- Ví dụ: `data(c1): complete state annotations`.
- Mỗi commit tập trung vào một nội dung công việc.
- Không sử dụng commit chung chung như update, done, final.

**3. Pull Request**
- Tạo PR vào main sau khi hoàn thành và tự kiểm tra.
- Mô tả rõ công việc, kết quả và vấn đề còn tồn tại.
- Gán nhóm trưởng dt2576 làm reviewer.
- Chỉ nhóm trưởng được merge.
- Khi được yêu cầu sửa, tiếp tục commit vào nhánh hiện tại.

**4. Bảo mật và dữ liệu**
- Không push ảnh, video gốc, dataset thô, token, file .env hoặc môi trường .venv.
- Chỉ commit các file được phép theo SUBMISSION.md và RULES.md.
- Kiểm tra git status trước mỗi lần commit.
- Hạn chế sử dụng git add . để tránh đưa nhầm dữ liệu lên GitHub.

**5. Phối hợp**
- Không chỉnh sửa phần việc của thành viên khác khi chưa trao đổi.
- Không force push, không tự ý xóa nhánh của người khác.
- Báo cáo ngay khi xảy ra conflict hoặc gặp lỗi.
- Nhóm trưởng chịu trách nhiệm kiểm tra, merge và chốt bài nộp cuối cùng.

Mọi thành viên thống nhất thực hiện theo quy tắc trên trong suốt bài lab.
