# Quy ước mã hoá luật

**Phiên bản: v2, ĐÓNG BĂNG (v1 đóng băng 30/11, `docs/decisions.md` A67; v2 cùng ngày: chủ đề tài giao một lượt rà toàn kho và cho thêm mẫu khoảng số Q12; đóng băng lại cho tới đợt chỉnh cuối sau khi có KB).** Agent không được sửa file này trừ khi chủ đề tài cho phép từng lần. Agent chỉ được đề xuất thêm mẫu câu ở mục 4, và đề xuất đó chỉ có hiệu lực sau khi chủ đề tài duyệt. Không thêm mẫu cho tới khi có kết quả thử trên Chương III; sau đó sửa đúng một đợt.

**Tập mã LLM được chọn (v2, thêm Q12 khoảng số):** Q1, Q2, Q4, Q5 (gồm mặt chữ "chỉ được X khi Y": ô `chi_khi` là Y, `cam(A, X) :- Z, not chi_khi`; A78), Q8, và hai mẫu ở mục 4: **Q10** (sự kiện dẫn tới trạng thái) và **Q11** (mức số, thay Q3; mã cũ `TT`, `MS` trong bản đánh mẫu A70 là Q10, Q11); cộng `khong_quy_tac` (đơn vị không đặt quy tắc: câu dẫn chỉ giới thiệu danh sách, tức Q9 cũ, chính sách, giao Chính phủ quy định, liệt kê nội dung, cơ cấu tổ chức) và `khac` (có quy tắc nhưng không mẫu nào đúng; kèm ghi chú). Q6 và Q7 KHÔNG nằm trong tập này: máy lấy từ bước 1.5 (ngoại lệ "trừ trường hợp") và 1.3 (điều khoản giao) lúc biên dịch. Đơn vị có tiêu đề "Quyền và nghĩa vụ ..." mà chữ là động từ trần (D57, D178) thì vào `khac`.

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
| 2026-11-30 | agent | Khoảng số: "từ N đến M <đơn vị>", "từ N đến dưới M" (khung tiền phạt, tuổi, thời gian) | `khoang(X, N, M, don_vi, kieu) :- Z`, kieu ∈ {`[]` đóng hai đầu, `[)` nửa mở khi "đến dưới / đến chưa đủ"}; ô M bắt buộc; cụm so sánh gồm các chữ "từ", "đến" (và "đủ", "dưới", "chưa đủ") thuộc danh sách đóng, máy suy `kieu` | ND_283 D43.K2.b, ND_12 D7.K1 (khung phạt tiền ở câu dẫn); rà toàn kho 30/11: khoảng 300 đơn vị "từ … đến" ngoài từ điển Q11 (regex, cận trên) | duyệt (chủ đề tài 30/11 "thêm mẫu này luôn"); mã **Q12** |

## 4b. Làm rõ (A78, 30/11, chủ đề tài "vá A"; KHÔNG thêm mẫu)
1. **Câu dẫn và đơn vị con.** Câu dẫn là đơn vị có chữ kết thúc bằng ":". Câu dẫn chỉ nhận một mẫu khi RIÊNG chữ của nó điền đủ mọi ô bắt buộc của mẫu (D35.K1: Q1+Q2); không thì `khong_quy_tac` và nội dung do các đơn vị con mang (D49.K1, D42.K1). Đơn vị không phải câu dẫn chỉ phát một mục khi ít nhất một ô BẮT BUỘC lấy từ chữ của chính nó; các ô khác được mượn từ tiêu đề Điều hay câu dẫn. Nguyên tắc 1 ("kể cả câu dẫn và tiêu đề Điều của nó") đọc theo đây: câu dẫn và tiêu đề là nguồn của ô, không là nơi nhân bản luật lệ.
2. **Q5 và "chỉ được".** "chỉ được X khi Y": X là hành vi, Y vào ô `chi_khi`, dạng `cam(A, X) :- Z, not chi_khi`. Ô Z là điều kiện của lệnh cấm thông thường.
3. **"được".** "được" chỉ quyền hưởng ("được trả lương") là Q1. "Không được" kèm động từ bị động mô tả tình huống ("không được bố trí đúng công việc") là điều kiện (ô Z của mẫu khác), không là Q5. "Không được quá N" là Q11.
4. **Từ điển Q11 (đồng nghĩa của toán tử có sẵn):** `<=`: không quá, không được quá, không vượt quá, không được vượt quá, tối đa, tối đa là, tối đa không quá, nhiều nhất (là), trở xuống; `>=`: ít nhất, ít nhất là, tối thiểu, không thấp hơn, không được thấp hơn, không ít hơn, trở lên, "từ (đủ) … trở lên"; `=`: đúng. Khoảng "từ N đến M" là mẫu **Q12** (v2). "dưới/trên N", mức tương đối không kèm con số cố định, tần suất, hạn chót ("trong thời hạn", "chậm nhất"), công thức: vào `khac`. [v3, 04/12: "N%" so với một mức quy định ("ít nhất bằng 200%") là Q11 với don_vi "%"; "ít nhất bằng" vào từ điển; xem 4d.]
5. **`khac`** nhận `ghi_chu` tuỳ chọn (tối đa 20 từ), chỉ để người duyệt, không dùng để lắp luật.
6. Đợt làm rõ này không tính vào "một đợt" thêm mẫu; đợt đó tính sau khi có KB (A78).

## 4c. Rà soát toàn kho một lượt và các thay đổi v2 (30/11, chủ đề tài: "t giao cho bro rà", "thêm mẫu này luôn")
Ba người rà (Opus, chỉ đọc) đọc khoảng 1.400 đơn vị trên cả 18 văn bản; báo cáo tổng hợp ở `docs/run_reports/pattern_selection/rasoat_30_11.md` (số đếm là regex hay đọc mã, xấp xỉ, không phải số đo). Đã sửa ngay, chỉ ở mức hợp đồng ô, từ điển, luật của mẫu đã có và một mẫu Q12:
1. **Luật sở hữu 3b(b):** đơn vị không phải câu dẫn được giữ khi có ít nhất một ô bắt buộc HOẶC ô điều kiện (Z, `chi_khi`) lấy từ chữ của nó. Đơn vị con chỉ nêu điều kiện cho quy tắc ở câu dẫn thì ghi mẫu của câu dẫn, ô Z là chữ của nó. Việc lắp (thẻ A4) phải biên dịch câu dẫn cộng các con như vậy thành điều kiện hợp (hoặc), không để câu dẫn đứng riêng thành quy tắc vô điều kiện.
2. **Từ điển Q11:** thêm các biến thể mặt chữ ở mục 4 điểm 4. Hạn chót "trong thời hạn", "chậm nhất" KHÔNG vào từ điển (khoảng 40% số đơn vị nằm dưới câu dẫn phạt tiền, mô tả vi phạm hay điều kiện: sẽ thành trần giả); vào `khac`.
3. **Hành vi vi phạm dưới câu dẫn phạt tiền** (khoảng 870 đơn vị ở ND_12, ND_28, ND_283, kể cả mở bằng "Không"): `khac`, không Q5 (chữ nói về hành vi bị phạt, không phải điều cấm). Câu dẫn nêu khung tiền: Q12.
4. Q10: ô E là sự kiện cụ thể, không chỉ "sau đây"/"như sau" (cổng loại); trạng thái là danh sách mở. Q5 "chỉ được X" không có "khi" thì `khac`. Q8 nhận mặt chữ "Thuật ngữ: nội dung". Q2 nhận "có trách nhiệm / có nghĩa vụ". Luật 6 mở rộng cho "Trách nhiệm/Nhiệm vụ/Quyền hạn của X". Con là cụm từ/hành vi thuộc nội dung của quyền, nghĩa vụ, điều kiện ở câu dẫn: `khac`, bỏ "liệt kê nội dung" khỏi `khong_quy_tac`. Câu dẫn có thể chọn `khac`; ô chỉ trỏ ("sau đây") không tính là đã điền.
5. Che số ở cổng 3: thêm "Mẫu số …", ngày tháng không có năm, "năm NNNN", số hiệu không có năm, "kỳ họp thứ N". KHÔNG che "thứ N" nói chung (ví dụ "con thứ 3 trở đi" là ngưỡng thật).
6. Phát hiện chưa sửa (đợt chỉnh cuối): xem `rasoat_30_11.md` mục "Để đợt cuối" và thẻ `docs/design/pattern_selection.md` mục "Còn mở".

## 4d. Đợt chỉnh v3 (04/12, chủ đề tài: "làm hướng 2 đi, sửa QUY_UOC"; không thêm mẫu)
Căn cứ: số đếm trên cả kho BLLĐ (954 đơn vị, `[ĐÃ CHẠY]` trên cache), không lấy từ câu dev. Trong 48 mục Q11 của các đơn vị đã "ok", 20 mục có ô X đè lên ô khác và 10 mục có chữ so sánh trong X (19 đơn vị), gồm D35.K1.a/b, D36.K2.a/b, D33.K1, D29.K2, D25.K1-4: mệnh đề sinh ra là rác (X = "Ít nhất"). Hợp đồng ô X đã có trong prompt nhưng không cổng nào ép.
1. **Hợp đồng ô X của Q11/Q12 (cổng 3, tất định):** X là một cụm danh từ (đại lượng bị giới hạn), không đè lên khoảng của cum_so_sanh/N/M/don_vi, không chứa con số (nguyên tắc 3), không bắt đầu hay kết thúc bằng chữ so sánh ("không, ít, nhất, tối, đa, thiểu, quá, trở, lên, xuống, nhiều, đủ, từ, đến, dưới, chưa"), không chứa cụm so sánh trong từ điển. Vi phạm: cổng 3 từ chối cả đơn vị như mọi lỗi cổng 3 khác. Khi chữ chỉ có "Ít nhất N <đơn vị> nếu Z" thì X lấy từ câu dẫn hay tiêu đề (ví dụ 7 của prompt).
2. **Từ điển Q11:** thêm "ít nhất bằng" (`>=`), biến thể mặt chữ của toán tử có sẵn.
3. **"N%":** "ít nhất bằng 200%" là Q11 với N và don_vi cùng khoảng của chữ "200%" (máy lấy `%` làm đơn vị). Trước v3 cả cụm vào `khac`.
4. **Vẫn vào `khac` (chưa làm):** "dưới / trên N" (B2 `compare` và biên dịch s(CASP) chỉ có `<=`, `>=`, `=`; cần đổi cả B2), hạn chót, công thức, tần suất.
5. Prompt: `PROMPT_VERSION` chon-mau-4, băm mới; sửa dòng Q11 và thêm ví dụ 7.

## 5. Lịch sử phiên bản
| Phiên bản | Ngày | Thay đổi | Người duyệt |
|---|---|---|---|
| v0 | 2026-11-29 | Bản nháp từ phiên review | chưa duyệt |
| v1 | 2026-11-30 | Thêm 2 mẫu (mục 4); Q3 gộp vào "mức số"; Q6, Q7 do máy; thêm `khong_quy_tac`, `khac`; sửa ví dụ Q2 (bỏ `not ap_dung(d35_k2, …)`); agent sửa theo lời chủ đề tài "cho phép bro sửa quy ước" | chủ đề tài (đóng băng) |
| v1 (đặt mã) | 2026-11-30 | Đặt mã Q10 (sự kiện → trạng thái) và Q11 (mức số) cho hai mẫu mục 4; không đổi nội dung mẫu nào; chủ đề tài: "đặt tên mã mục cho đồng bộ", "Qxx cho đồng bộ" | chủ đề tài |
| v1 (làm rõ) | 2026-11-30 | Mục 4b: lead-in và đơn vị con, Q5 `chi_khi`, "được", từ điển Q11, `khac` có `ghi_chu`, Q9 gộp vào `khong_quy_tac`; không thêm mẫu | chủ đề tài (A78, "vá A") |
| v2 | 2026-11-30 | Thêm mẫu Q12 (khoảng số); mục 4c: luật sở hữu 3b(b) nhận ô điều kiện, từ điển Q11 thêm biến thể mặt chữ, hành vi vi phạm dưới câu dẫn phạt tiền vào `khac`, che số, Q10 ô E, các làm rõ mặt chữ; hạn chót và chặn chặt (dưới/trên, %) để lại `khac` | chủ đề tài (ủy quyền 30/11: "t giao cho bro rà", "thêm mẫu này luôn"; chưa đọc từng dòng, có thể phủ quyết trước lần chạy ở nhà) |
| v3 | 2026-12-04 | Mục 4d: hợp đồng ô X của Q11/Q12 có cổng kiểm máy, "ít nhất bằng" vào từ điển, "N%" là Q11; prompt chon-mau-4 (ví dụ 7); không thêm mẫu | chủ đề tài ("làm hướng 2 đi, sửa QUY_UOC", 04/12); chưa đọc từng dòng |
