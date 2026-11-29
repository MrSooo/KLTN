# kltn: cơ sở tri thức Bộ luật Lao động thích nghi theo ngày hiệu lực

Đồ án tốt nghiệp. Hệ thống dựng một cơ sở tri thức (KB) từ Bộ luật Lao động 45/2019 và các văn bản dưới luật (nghị định, thông tư, nghị quyết, bản hợp nhất). KB trả lời câu hỏi có/không theo ngày sự việc kèm căn cứ pháp lý, và cập nhật được khi nạp thêm văn bản: mỗi văn bản là một sự kiện nạp, tạo phiên bản mới của các đơn vị bị sửa và đóng phiên bản cũ theo ngày hiệu lực.

**Trạng thái:** giai đoạn 1 (dựng KB gốc) xong các bước 1.1 đến 1.5, đang làm lại bước 1.6; giai đoạn 2 (cập nhật) có mã cho bước 2.2 đến 2.4. Chi tiết: [docs/status.md](docs/status.md). Kế hoạch: [docs/roadmap.md](docs/roadmap.md).

## Tài liệu
Đọc theo thứ tự này nếu mới vào dự án:

| Tài liệu | Nội dung |
|---|---|
| [docs/overview.md](docs/overview.md) | Toàn bộ pipeline kể bằng một ví dụ xuyên suốt (Điều 35); đọc đầu tiên |
| [docs/status.md](docs/status.md) | Trạng thái từng bước, việc đang dở, nợ kỹ thuật |
| [docs/roadmap.md](docs/roadmap.md) | Lộ trình và phụ thuộc giữa các việc |
| [docs/design/pipeline_design.md](docs/design/pipeline_design.md) | Thiết kế: mô hình dữ liệu, nguyên tắc, bảng các bước |
| [docs/design/steps_1_1_to_1_5.md](docs/design/steps_1_1_to_1_5.md) | Mô tả chi tiết bước 1.1 đến 1.5: dữ liệu vào ra, trường, số đo |
| [docs/decisions.md](docs/decisions.md) | Sổ quyết định (Phần 0 là quyết định hiện hành; A1 đến A69) kèm lý do và số đo |
| [docs/llm_config.md](docs/llm_config.md) | Model, hạn mức, khoá API (file này được mã đọc) |
| [docs/reference/](docs/reference) | Tài liệu tra cứu: phương pháp (`method.md`), 26 loại chỉ thị, khảo sát văn bản |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Quy ước đặt tên, quy trình làm việc, quy tắc về LLM và dữ liệu |

## Yêu cầu
- Python 3.10 trở lên. Mã nguồn chỉ dùng thư viện chuẩn (đã chạy trên 3.13 và 3.14).
- Chuỗi trích tri thức cũ (1.6 đến 1.9, 2.5 đến 2.7) đã gỡ ở A69 (lấy lại được từ tag `chuoi-cu-truoc-khi-go`); bước trích mới đang thiết kế (`docs/status.md` mục 000, `.claude/QUY_UOC.md`).
- Chỉ khi chạy LLM thật (`--llm live`): gói `google-genai` (Gemini) hoặc `anthropic` (Claude) trong một `.venv`, cùng biến môi trường `GEMINI_API_KEY` và `ANTHROPIC_API_KEY`. Xem [docs/llm_config.md](docs/llm_config.md).
- Chỉ cho bước biên dịch và hỏi đáp (và `typed_rules.py`): SWI-Prolog 10 trở lên và pack `scasp` (kiểm bằng `swipl --version` và nạp `library(scasp)`).

## Bắt đầu nhanh
```
git clone <địa chỉ repo> kltn
cd kltn
git switch v4_final

python -I src/run_all.py --viewer --tests
```
Lệnh cuối chạy toàn bộ chuỗi trên cả kho (khoảng 35 giây), dựng `data/processed/` (đầu ra, không nằm trong git), ghi báo cáo vào `docs/run_reports/`, dựng trang xem đồ thị và chạy toàn bộ test. Kết quả mong đợi: dòng cuối `XONG: 12/12 bước`.

Hai chế độ LLM, đều không gọi mạng:
```
python -I src/run_all.py --llm off    --viewer --tests   # mặc định; bước dùng LLM chỉ chạy phần máy
python -I src/run_all.py --llm replay --viewer --tests   # đọc lại phản hồi LLM đã lưu ở data/llm_cache/
```
`--llm live` gọi API thật, tốn hạn mức hoặc tiền, và chỉ chạy khi được cho phép. Trang xem đồ thị sau khi dựng: `data/processed/viewer/graph_viewer.html` (mở bằng trình duyệt, không cần máy chủ).

Chạy riêng một bước: `python -I src/<module>.py` (xem đầu mỗi file để biết tham số). Chạy riêng một bộ test: `python -I tests/test_<module>.py`; dòng cuối phải là `tổng test lỗi: 0`. Trên Windows, một số lệnh cần thêm `-X utf8` (ví dụ `python -X utf8 -I src/links.py ...`).

## Pipeline và cấu trúc mã

| Bước | Module (`src/`) | Việc | Đầu ra (`data/processed/<thư mục>/`) | Test |
|---|---|---|---|---|
| 1.1 | `parse.py` | tách văn bản thành đơn vị (Chương, Mục, Điều, Khoản, Điểm, phụ lục) | `parse/` | `test_parse.py` |
| 1.2 | `refs.py` | cạnh cha-con, cạnh dẫn chiếu `refers_to`, quan hệ chờ đích | `refs/` | `test_refs.py` |
| 1.3 | `delegation.py` | điều khoản luật giao cho cấp dưới quy định chi tiết | `delegation/` | `test_links_article_type_exceptions.py` |
| 1.4 | `article_type.py` | nhãn loại cho từng Điều | `article_type/` | `test_links_article_type_exceptions.py` |
| 1.5 | `exceptions_explicit.py`, `exceptions_general.py` | cạnh ngoại lệ `exception_of` ("trừ trường hợp ...") | `exceptions_explicit/`, `exceptions_general/` | `test_links_article_type_exceptions.py` |
| 2.2 | `links.py` | nối văn bản dưới luật vào luật gốc (`based_on`, `details`) | `links/` | `test_links_article_type_exceptions.py`, `test_llm_steps.py` |
| 2.3 | `directives.py`, `directives_rare.py` | đọc chỉ thị sửa đổi, bãi bỏ, hiệu lực | `versions/` | `test_versions_directives.py`, `test_directives_rare.py` |
| 2.4 | `versions.py` | kho phiên bản theo ngày hiệu lực | `versions/` | `test_versions_directives.py` |
| — | `checks.py` | kiểm độc lập các bước trên | (chỉ báo cáo) | `test_checks_graph_viewer_llm.py` |
| — | `graph.py` | đồ thị gộp kèm khoảng hiệu lực của nút | `graph/` | `test_checks_graph_viewer_llm.py` |
| — | `utils/viewer/` | trang HTML xem đồ thị theo ngày | `viewer/` | `test_checks_graph_viewer_llm.py` |

Mã dùng chung: `corpus.py` (đọc `manifest.csv`, đường dẫn, bảng văn bản), `llm_client.py` (nơi duy nhất gọi API: cache, hạn mức, giãn nhịp), `textutil.py` (chuẩn hoá chữ), `run_all.py` (chạy cả chuỗi).

```
src/                   mã nguồn, mỗi bước một module; run_all.py chạy cả chuỗi
tests/                 mọi test_*.py và khung _harness.py
utils/                 viewer/ (trang xem), render_report.py (Markdown sang HTML), normalize_text.py
data/raw/labor/        văn bản luật đầu vào (nhóm base và dev) và manifest.csv
data/llm_cache/        phản hồi LLM đã lưu (được theo dõi trong git, dùng cho --llm replay)
data/processed/        đầu ra do code sinh ra (không nằm trong git; dựng lại bằng run_all)
docs/                  tài liệu (bảng ở trên); docs/run_reports/ do code sinh ra, không sửa tay
```

## Quy ước dữ liệu
- `doc_id` là tên file trong `data/raw/labor/` (ví dụ `BLLD_45-2019`, `ND_145-2020`). Số hiệu, ngày ban hành, ngày hiệu lực, số Điều đọc từ `data/raw/labor/manifest.csv` (UTF-8 có BOM, đọc bằng `utf-8-sig`), không chép cứng vào mã.
- Mã đơn vị: `<doc_id>.D154.K8a.b` là Điều 154, khoản 8a, điểm b. Hậu tố chữ (`D2a`, `K8a`) là bình thường; điểm `đ` viết `dd`; phụ lục `<doc_id>.PL1.M2.R15`.
- Mỗi bước nhận đầu ra của bước trước và có số đối chiếu cứng, nên một giả định sai âm thầm sẽ lan xuống các bước sau. Khi đổi một bước, chạy cả `--llm off` và `--llm replay`.

## Phần LLM
Hiện chỉ bước 2.2 dùng LLM trong chuỗi `run_all`. Mọi đề xuất của LLM đi qua cổng kiểm bằng máy (khớp nguyên văn, giá trị trong tập đóng, biên dịch) trước khi dùng; không dùng một LLM để kiểm LLM khác. Phản hồi đã lưu nằm ở `data/llm_cache/` để chạy lại không tốn lượt. Luật gọi LLM của bước trích mới: `.claude/AGENT_RULES.md` mục 4.

## Đóng góp
Đọc [CONTRIBUTING.md](CONTRIBUTING.md) trước khi sửa mã hoặc tài liệu. Quyết định thiết kế mới ghi vào [docs/decisions.md](docs/decisions.md).
