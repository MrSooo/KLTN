# Hướng dẫn đọc mẫu câu v1 (Chương III, 227 đơn vị, thứ tự đã xáo)

Mở `sample_units_BLLD_45-2019_CIII.tsv`. Đi từ dòng `stt` = 1 xuống, đọc `chu` (có `tieu_de_dieu` và `cau_dan` để hiểu ngữ cảnh). Điền ba cột cuối:
- `co_quy_tac`: `c` nếu đơn vị đặt một quy tắc (quyền, nghĩa vụ, cấm, mức số, định nghĩa có kết luận...); `k` nếu không (chính sách, giao Chính phủ quy định, liệt kê nội dung, cơ cấu tổ chức, câu dẫn thuần).
- `mau`: chỉ điền khi `c`; mã mẫu ở bảng dưới. Khớp nhiều mẫu thì nối bằng `+` (ví dụ `Q1+MS`). Có phần không mẫu nào chứa thì ghi `KH` (kèm lý do ở `ghi_chu`).
- `ghi_chu`: tuỳ ý.
Dừng khi đủ 60 đơn vị có quy tắc (`c`); không cần đọc hết 227 dòng. Không bỏ dòng, không đọc nhảy.

| Mã | Mẫu (`.claude/QUY_UOC.md`) |
|---|---|
| Q1 | A có quyền X [khi Z] |
| Q2 | ... nhưng phải Y / A phải Y [khi Z] |
| Q4 | ... không cần Y trong trường hợp Z |
| Q5 | A không được X / cấm X / "chỉ được X khi Y" |
| Q8 | Định nghĩa ("X là ...") |
| Q9 | Câu dẫn thuần, chỉ giới thiệu danh sách |
| TT | Sự kiện dẫn tới trạng thái (mục 4 QUY_UOC) |
| MS | Mức số: không quá / tối đa / ít nhất / đúng N <đơn vị> (mục 4 QUY_UOC) |
| KH | Khác: có quy tắc nhưng không mẫu nào đúng |

Q6 (trừ trường hợp) và Q7 (điều khoản giao) do máy lấy, người đọc không ghi.
Luật tính (`python -I utils/sample_units_score.py <tsv đã điền>`): lấy 60 đơn vị `c` đầu tiên; "khớp" khi `mau` không rỗng, mọi mã thuộc {Q1,Q2,Q4,Q5,Q8,Q9,TT,MS}, không có KH. X = khớp/60. Ngưỡng 80% và việc chọn (a)/(b) là của chủ đề tài (A67, A70).
