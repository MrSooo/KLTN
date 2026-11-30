# Quy ước mã hoá luật

**Phiên bản: v1, ĐÓNG BĂNG (chủ đề tài 30/11; `docs/decisions.md` A67).** Agent không được sửa file này trừ khi chủ đề tài cho phép từng lần. Agent chỉ được đề xuất thêm mẫu câu ở mục 4, và đề xuất đó chỉ có hiệu lực sau khi chủ đề tài duyệt. Không thêm mẫu cho tới khi có kết quả thử trên Chương III; sau đó sửa đúng một đợt.

**Tập mã LLM được chọn (v1):** Q1, Q2, Q4, Q5 (gồm mặt chữ "chỉ được X khi Y": ô `chi_khi` là Y, `cam(A, X) :- Z, not chi_khi`; A78), Q8, và hai mẫu ở mục 4: **Q10** (sự kiện dẫn tới trạng thái) và **Q11** (mức số, thay Q3; mã cũ `TT`, `MS` trong bản đánh mẫu A70 là Q10, Q11); cộng `khong_quy_tac` (đơn vị không đặt quy tắc: câu dẫn chỉ giới thiệu danh sách, tức Q9 cũ, chính sách, giao Chính phủ quy định, liệt kê nội dung, cơ cấu tổ chức) và `khac` (có quy tắc nhưng không mẫu nào đúng; kèm ghi chú). Q6 và Q7 KHÔNG nằm trong tập này: máy lấy từ bước 1.5 (ngoại lệ "trừ trường hợp") và 1.3 (điều khoản giao) lúc biên dịch. Đơn vị có tiêu đề "Quyền và nghĩa vụ ..." mà chữ là động từ trần (D57, D178) thì vào `khac`.

## 1. Nguyên tắc
1. **Mã hoá theo chữ.** Mỗi đơn vị chỉ mã hoá điều chính chữ của nó nói, kể cả câu dẫn và tiêu đề Điều của nó.
2. Hệ quả nằm ở Điều khác thì mã hoá ở Điều đó. Ví dụ "chấm dứt trái pháp luật" thuộc Điều 39, không nhồi vào luật lệ của Điều 35.
3. Con số là giá trị so sánh được, không nằm trong tên khái niệm hay trong hạng.
4. Ngoại lệ mang biến của tình huống, để gắn với đúng người, đúng hợp đồng.
5. Gặp mẫu câu không có trong bảng thì đánh dấu `chua_co_quy_uoc` và báo, không tự mã hoá.

## 2. Bảng mẫu câu

| Mã | Mẫu câu | Dạng logic | Ví dụ |
|---|---|---|---|
| Q1 | "A có quyền X [khi Z]" | `duoc(A, X) :- Z` | D35.K1: `duoc(A, don_phuong_cham_dut(H)) :- hop_dong(H, A, C)` |
| Q2 | "… nhưng phải Y" / "A phải Y [khi Z]" | `phai(A, Y) :- thuc_hien(A, X), Z` | D35.K1: `phai(A, bao_truoc(H)) :- thuc_hien(A, don_phuong_cham_dut(H))` (chữ K1 không nhắc K2; quan hệ với K2 do máy xử lý lúc biên dịch, xem mục 3) |
| Q3 | "Ít nhất N <đơn vị> nếu Z" (nằm dưới câu dẫn kiểu Q2) | Mức tối thiểu của nghĩa vụ, số ở dạng so sánh được | D35.K1.a: `bao_truoc_toi_thieu(H, 45, ngay) :- hop_dong_khong_xac_dinh_thoi_han(H)` |
| Q4 | "… không cần Y trong trường hợp Z" | `-phai(A, Y) :- Z` | D35.K2.d: `-phai(A, bao_truoc(H)) :- bi_quay_roi_tinh_duc(A)` |
| Q5 | "A không được X" / "cấm X" | `cam(A, X) :- Z` | D37 |
| Q6 | "trừ trường hợp quy định tại W" | `not ap_dung(w, <biến tình huống>)` | D35.K2.a |
| Q7 | "Đối với [nhóm riêng] thì … theo quy định của Chính phủ" | Điều khoản giao: các luật lệ chung thêm `not <nhóm riêng>`; nội dung lấy từ văn bản lấp | D35.K1.d: thêm `not nganh_nghe_dac_thu(H)` vào K1.a–c |
| Q8 | Định nghĩa ("X là …") | Khái niệm loại `ket_luan`, hoặc `khong_quy_tac` | D3 |
| Q9 | Câu dẫn thuần, chỉ giới thiệu danh sách | `khong_quy_tac`; nội dung của nó đi vào luật lệ của các điểm con. Từ A78 là chú thích: LLM chỉ chọn `khong_quy_tac` | |

## 3. Câu hỏi còn mở (chủ đề tài quyết, ghi kết quả vào `QUYET_DINH.md`)
- "Cụ thể thắng chung": làm thành tiên đề máy, hay mã hoá tay bằng `not ap_dung(...)` như Q6/Q7?
- Ưu tiên giữa `phai`, `-phai`, `cam` khi cùng một hành vi.
- Có giữ tiên đề "cấm thắng được" (`not cam` gắn vào luật lệ `duoc`) không? Nếu giữ thì phạm vi ra sao?
- Dạng chính xác của Q3: cách nối mức tối thiểu với nghĩa vụ ở Q2 để kiểm được câu "báo trước 30 ngày có đủ không".

## 4. Đề xuất mẫu câu mới (agent ghi, chủ đề tài duyệt)

| Ngày | Người đề xuất | Mẫu câu | Dạng logic đề xuất | Ví dụ chữ luật (mã đơn vị) | Trạng thái |
|---|---|---|---|---|---|
| | | | | | chờ duyệt / duyệt / bỏ |
| 2026-11-30 | agent | Sự kiện dẫn tới trạng thái pháp lý: "[Đối tượng D] chấm dứt / tạm hoãn / hết hiệu lực / vô hiệu / có hiệu lực trong trường hợp E" (trạng thái thường nằm ở tiêu đề Điều hay câu dẫn) | `trang_thai(D, S) :- E` | D34.K6 (tiêu đề D34: các trường hợp chấm dứt hợp đồng); kiểm kê 30/11: khoảng 45 đơn vị | duyệt (chủ đề tài 30/11); mã **Q10** |
| 2026-11-30 | agent | Mức số: "không quá / tối đa / ít nhất / đúng N <đơn vị> [kể từ mốc T] [khi Z]"; thay Q3 (Q3 là trường hợp riêng, phép so ≥) | `muc(X, Op, N, don_vi) :- Z`, X là khái niệm đại lượng hay hành vi được giới hạn (ví dụ `thoi_gian_thu_viec(H)`), Op ∈ {<=, >=, =}. Gắn với chuẩn qua khái niệm X, không qua liên kết giữa đơn vị; câu hỏi "N ngày có đủ không" so dữ kiện với `muc` | D25.K1 ("Không quá 180 ngày"), D35.K1.a ("Ít nhất 45 ngày"); kiểm kê: khoảng 29 đơn vị | duyệt (chủ đề tài 30/11); mã **Q11** |

## 4b. Làm rõ (A78, 30/11, chủ đề tài "vá A"; KHÔNG thêm mẫu)
1. **Câu dẫn và đơn vị con.** Câu dẫn là đơn vị có chữ kết thúc bằng ":". Câu dẫn chỉ nhận một mẫu khi RIÊNG chữ của nó điền đủ mọi ô bắt buộc của mẫu (D35.K1: Q1+Q2); không thì `khong_quy_tac` và nội dung do các đơn vị con mang (D49.K1, D42.K1). Đơn vị không phải câu dẫn chỉ phát một mục khi ít nhất một ô BẮT BUỘC lấy từ chữ của chính nó; các ô khác được mượn từ tiêu đề Điều hay câu dẫn. Nguyên tắc 1 ("kể cả câu dẫn và tiêu đề Điều của nó") đọc theo đây: câu dẫn và tiêu đề là nguồn của ô, không là nơi nhân bản luật lệ.
2. **Q5 và "chỉ được".** "chỉ được X khi Y": X là hành vi, Y vào ô `chi_khi`, dạng `cam(A, X) :- Z, not chi_khi`. Ô Z là điều kiện của lệnh cấm thông thường.
3. **"được".** "được" chỉ quyền hưởng ("được trả lương") là Q1. "Không được" kèm động từ bị động mô tả tình huống ("không được bố trí đúng công việc") là điều kiện (ô Z của mẫu khác), không là Q5. "Không được quá N" là Q11.
4. **Từ điển Q11 (đồng nghĩa của toán tử có sẵn):** `<=`: không quá, không được quá, không vượt quá, tối đa, trở xuống; `>=`: ít nhất, tối thiểu, không thấp hơn, không ít hơn, trở lên; `=`: đúng. Khoảng "từ N đến M", "dưới/trên N" làm giới hạn riêng của quy tắc, "%", mức phạt, công thức: vào `khac` cho tới đợt thêm mẫu.
5. **`khac`** nhận `ghi_chu` tuỳ chọn (tối đa 20 từ), chỉ để người duyệt, không dùng để lắp luật.
6. Đợt làm rõ này không tính vào "một đợt" thêm mẫu; đợt đó tính sau khi có KB (A78).

## 5. Lịch sử phiên bản
| Phiên bản | Ngày | Thay đổi | Người duyệt |
|---|---|---|---|
| v0 | 2026-11-29 | Bản nháp từ phiên review | chưa duyệt |
| v1 | 2026-11-30 | Thêm 2 mẫu (mục 4); Q3 gộp vào "mức số"; Q6, Q7 do máy; thêm `khong_quy_tac`, `khac`; sửa ví dụ Q2 (bỏ `not ap_dung(d35_k2, …)`); agent sửa theo lời chủ đề tài "cho phép bro sửa quy ước" | chủ đề tài (đóng băng) |
| v1 (đặt mã) | 2026-11-30 | Đặt mã Q10 (sự kiện → trạng thái) và Q11 (mức số) cho hai mẫu mục 4; không đổi nội dung mẫu nào; chủ đề tài: "đặt tên mã mục cho đồng bộ", "Qxx cho đồng bộ" | chủ đề tài |
| v1 (làm rõ) | 2026-11-30 | Mục 4b: lead-in và đơn vị con, Q5 `chi_khi`, "được", từ điển Q11, `khac` có `ghi_chu`, Q9 gộp vào `khong_quy_tac`; không thêm mẫu | chủ đề tài (A78, "vá A") |
