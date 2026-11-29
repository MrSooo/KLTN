# Phần chọn lọc từ nhánh của anh Ý (chưa tích hợp)

Nguồn: `origin/feat/neuro-symbolic-legal-cot` @ `0797626` (29/11/2026). File được chép nguyên văn, giữ đường dẫn gốc bên dưới thư mục này. Chưa sửa, chưa nối vào `src/run_all.py`, chưa có test. Để ngoài `src/` để không ảnh hưởng chuỗi chạy hiện tại.

## Đã lấy
- CoT có ràng buộc khái niệm và vòng sửa có bộ kiểm ký hiệu:
  - `src/cot_rule_extractor.py`: lời nhắc và bộ phân tích chuỗi chuyển trạng thái pháp lý theo độ sâu ngoại lệ 1 đến 3.
  - `src/symbolic_legal_verifier.py`: phần thưởng tất định, khoảng cách trạng thái, phản hồi chi tiết (kiểu PDDL-INSTRUCT). Không gọi LLM.
  - `src/scasp_feedback_loop.py`: vòng sửa eta lần, dựa trên phản hồi của bộ kiểm.
  - `data/labor/concept_book.json`: sổ khái niệm cho Điều 35/36/37/39/46/169 BLLĐ 2019.
- Phần liên quan khác: `src/knowledge_layer.py` (S_know), `src/inference.py` (biên dịch sang s(CASP), chặn theo has_exception/1), `src/law_registry.py`.
- Văn bản luật tiếng Anh: `data/raw/blds2015_en_p4.md`, `data/sample/blds2015_en_5dieu.md`, `data/dev_amend/en_dev0{1,2,4,6}.md`.

## Không lấy và lý do
- `data/labor/eval_nested_exceptions.jsonl`: bộ dữ liệu dò được thiết kế quá tự tin, không dùng lại được.
- `results/`, `paper/`, `report/`, `data/processed/`: kết quả và đầu ra sinh từ bộ dò trên.
- Các module v2 cũ (`edges.py`, `versioning.py`, `validation.py`, `a*_*.py`, ...), test trùng, script tạm trong `utils/`.

## Phụ thuộc cần xử lý khi tích hợp
- `cot_rule_extractor.py`, `scasp_feedback_loop.py`, `knowledge_layer.py` gọi `llm.py` của nhánh kia. Module này đọc khoá từ `.env`, trái quy tắc chỉ để khoá trong biến môi trường, nên phải chuyển sang `src/llm_client.py`, có cache và `PROMPT_VERSION`.
- `symbolic_legal_verifier.py`, `knowledge_layer.py`, `inference.py` gọi `edges.py` và `versioning.py` (v2). Phải đổi sang các module v3 tương ứng.
- Đầu ra LLM của CoT phải qua cổng kiểm bằng máy. `symbolic_legal_verifier.py` là ứng viên cho cổng này.
