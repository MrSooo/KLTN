# Hướng dẫn cho công cụ AI hỗ trợ lập trình

Dự án: cơ sở tri thức Bộ luật Lao động thích nghi theo ngày hiệu lực. Đọc trước khi làm việc: `README.md`, `CONTRIBUTING.md`, `docs/status.md`, rồi `docs/design/pipeline_design.md` và `docs/decisions.md` khi đụng tới một bước.

Luật làm việc bổ sung (nhận ở A65, `docs/decisions.md`): đọc `.claude/AGENT_RULES.md` và `.claude/PIPELINE_REVIEW.md` trước khi làm việc; sổ quyết định chỉ có một, là `docs/decisions.md` (Phần 0 là quyết định hiện hành của chủ đề tài; các mục cũ chỉ là lịch sử, phải kiểm lại trên mã và đĩa trước khi dựa vào). `QUYET_DINH.md` nhắc trong các file đó nghĩa là Phần 0 (A65). Lệch với `CLAUDE.local.md` thì theo `CLAUDE.local.md`.

Quy tắc cần giữ (chi tiết ở `CONTRIBUTING.md`):
- Chỉ dùng thư viện chuẩn của Python. Chạy script bằng `python -I src/<module>.py`; chạy cả chuỗi và test bằng `python -I src/run_all.py --viewer --tests`, cả `--llm off` lẫn `--llm replay` (lần cuối là `replay`).
- Không chạy `--llm live` (tốn hạn mức hoặc tiền), không commit hay đẩy lên remote, không xoá hoặc ghi đè file dữ liệu khi chưa được yêu cầu.
- Không nới quy tắc để bắt thêm ca; chỗ đặc tả im lặng thì dừng và báo, không đoán. Chỗ lệch hay quyết định mới ghi vào `docs/decisions.md`.
- Mọi đầu ra LLM phải qua cổng kiểm bằng máy; không dùng một LLM để kiểm LLM khác. Sửa chữ lời nhắc đã dùng để chạy là làm vỡ cache: phải nâng `PROMPT_VERSION`.
- Khoá API chỉ nằm trong biến môi trường. Không đọc, không ghi nội dung hay đường dẫn của nhóm văn bản dùng để đo (heldout).
- Đặt tên file và thư mục theo `CONTRIBUTING.md` mục 1. Không tạo thêm tài liệu trùng vai với các tài liệu hiện có.
- Commit message và mô tả PR KHÔNG có dòng `Co-Authored-By` hay bất kỳ dòng ghi công nào (chủ đề tài dặn 30/11; lời dặn này thắng khuôn mặc định của công cụ).
- Báo cáo trung thực: nói cái gì đã chạy, cái gì chưa kiểm; không ghi "xong" khi chưa chạy test.
