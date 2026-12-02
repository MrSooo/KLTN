# Thẻ bước 1.9: biên dịch sang s(CASP) (ĐÓNG BĂNG 02/12, A83; thẻ do advisor soát theo ủy quyền)

**Trạng thái:** chủ đề tài ủy quyền (02/12: "cái gì cần quyết định thì kêu advisor tư vấn", "nhờ advisor kiểm tra thẻ 1.9 rồi run luôn"); advisor đã soát bản này (hai vòng, đổi: loại ngoại lệ tự chặn, đích ngoại lệ không có mệnh đề, mẫu số ngưỡng dừng, bỏ khẳng định chưa kiểm về `phai`/`-phai`, các lỗi G1 dự đoán) rồi mới viết mã. Mọi điểm agent tự quyết đánh dấu `[THÊM]`, kèm cái giá; chủ đề tài đọc lại sau.

**Việc làm.** Máy, không LLM. Đọc luật lệ trung gian của 1.8 (`data/processed/rule_assembly/rule_assembly_rules_<doc>.jsonl`, 572 luật BLLĐ, đã đóng băng A82) và ngoại lệ của 1.5, dựng một chương trình s(CASP) chạy được cùng hai bảng truy vết. Chưa gọi LLM nên không có prompt hay cache. Chỉ chạy trên BLLĐ (1.6 đến 1.8 mới chạy BLLĐ). Không nối `run_all` (như 1.6 đến 1.8).

**Đầu vào.**
- Luật 1.8: `ma_luat`, `don_vi`, `mau`, `loai`, `o` (vai ra danh sách khái niệm là chữ tiếng Việt chuẩn hóa), `so`, `Z_cau_dan`, `dinh_nghia_text`.
- Ngoại lệ 1.5 chung: `data/processed/exceptions_general/exceptions_general_{edges,conditions}_<doc>.jsonl` (66 cạnh `exception_of`: 23 cạnh `*_ref` có `s` đã là đơn vị; 43 cạnh nút điều kiện `Xhash`, `kind` `cu_the` 34, `tuy_nghi` 7, `dan_chieu_mo` 2) và cạnh `refers_to` của `data/processed/graph/graph_edges.jsonl` (dò bằng chữ dẫn chiếu). `[ĐÃ CHẠY]` dò thử: 23 cạnh nối thẳng + 15 cạnh nút điều kiện nối được qua `refers_to` = 38/66; 28 cạnh không nối được. Ngoại lệ tường minh 1.5: file cạnh rỗng cho BLLĐ.
- Hiệu lực đơn vị: trường `intervals` của `data/processed/graph/graph_nodes.jsonl`.

**Đầu ra.**
- `data/processed/scasp_compile/scasp_<doc>.pl`: chương trình s(CASP). Mỗi mệnh đề có dòng chú thích `% <ma_luat>`.
- `scasp_atoms_<doc>.jsonl`: bảng khái niệm (chữ chuẩn hóa) sang atom.
- `scasp_clauses_<doc>.jsonl`: mỗi mệnh đề: `ma_luat`, `don_vi`, đầu, các khái niệm dùng, `hieu_luc` (khoảng hiệu lực của đơn vị nguồn).
- Báo cáo `docs/run_reports/scasp_compile/scasp_compile_report_<doc>.txt`. Lệnh: `python -X utf8 -I src/scasp_compile.py chay [--doc <doc>]`.

## Quy tắc biên dịch

1. **Hình dạng.** Mọi vị từ có đối số đầu là tình huống `S` (B1 sẽ nêu dữ kiện của một tình huống `s1`; Q6 viết `ap_dung(w, <biến tình huống>)`). Dữ kiện đầu vào: `dk(S, khai_niem)` (điều kiện khái niệm đúng trong tình huống), `thuc_hien(S, A, X)` (A đã làm X), `ap_gia_dinh(S, don_vi)` (giả định áp dụng, xem quy tắc 4). Khái niệm trong luật là hằng, không có đối số (do 1.7 chọn khái niệm là chuỗi chữ, không có tham số). Không luật nào kết luận `dk/2`, và đầu `trang_thai`, `muc`, `khoang` không xuất hiện trong thân luật nào: **KB một bước, không suy diễn bắc cầu**; B1 phải nêu mọi điều kiện.
2. **Atom.** [THÊM] Mã khái niệm sang atom ASCII: bỏ dấu, thường, ký tự ngoài `[a-z0-9]` thành `_`, cắt còn tối đa 40 ký tự; khi bị cắt hoặc va chạm thì thêm `_` và 6 hex đầu của sha1 chuỗi đầy đủ. Bảng atoms ghi ánh xạ hai chiều. Vì sao: chữ có dấu trong atom có nháy dễ vỡ ở s(CASP) và khi in giải thích; cái giá: atom khó đọc, phải tra bảng. Mã đơn vị: dạng cũ (`ma_don_vi`: `BLLD_45-2019.D36.K1.b` thành `d36_k1_b`).
3. **Mẫu sang mệnh đề** (`tinh_huong(S)` luôn là literal dương đầu thân, [THÊM] để mọi biến an toàn khi thân trống):
   - Q1 `duoc`: `duoc(S,A,X) :- tinh_huong(S), dk(S,z)..., not cam(S,A,X), not cam(S,moi_chu_the,X), not ap_dung(S,w)...`.
   - Q2 `phai`: `phai(S,A,Y) :- tinh_huong(S), [thuc_hien(S,A,X),] dk(S,z)... , not ap_dung(S,w)...` (ô X chỉ có thì có `thuc_hien`).
   - Q4 `khong_phai`: `-phai(S,A,Y) :- tinh_huong(S), dk(S,z)...`.
   - Q5 `cam`: `cam(S,A,X) :- tinh_huong(S), dk(S,z)..., [not dk(S,chi_khi)...,] not ap_dung(S,w)...`. [THÊM] khi 1.8 không có ô A (40/73 luật `cam`), A là hằng `moi_chu_the` ("mọi chủ thể") và luật `duoc` thêm cả `not cam(S,moi_chu_the,X)`. Cái giá: `moi_chu_the` chỉ khớp theo đúng hành vi X, không theo chủ thể; tiên đề `-duoc(S,A,X) :- cam(S,A,X)` (quy tắc 6) chỉ phủ dạng A đã có, không phủ `moi_chu_the` (A sẽ không an toàn).
   - Q10 `trang_thai`: `trang_thai(S,D,St) :- tinh_huong(S), dk(S,e)...`.
   - Q11 `muc`: `muc(S,X,Op,N,DonVi,T) :- tinh_huong(S), dk(S,z)...` với `N` số nguyên (bỏ số 0 đầu, "08" thành 8), `Op` ∈ {`<=`, `>=`, `=`} là atom nháy, `DonVi` và `T` là atom theo quy tắc 2 (`T` trống là `khong`). `N` không đọc được thành số nguyên: không biên dịch, ghi vào danh sách bỏ.
   - Q12 `khoang`: `khoang(S,X,N,M,DonVi,Kieu)` tương tự (`Kieu` `dong` hoặc `nua_mo`).
   - Q8 `dinh_nghia`: không sinh mệnh đề; chỉ ghi vào bảng atoms và đếm (QUY_UOC: khái niệm loại `ket_luan`, không logic).
   - Ô Z nhiều khoảng đã bị cô lập ở 1.8 nên mỗi luật có đủ một khoảng Z; `Z_cau_dan` thêm `dk` vào thân (AND).
4. **`ap_dung`** (QUY_UOC Q6, A7). Với mỗi luật và mỗi tiền tố mã đơn vị nguồn (Điều, Khoản, Điểm): `ap_dung(S,u) :- tinh_huong(S), <thân gốc: các dk và thuc_hien, KHÔNG có not>`. Nhiều luật cùng tiền tố là OR. [THÊM] Luật không có điều kiện (thân gốc trống): `ap_dung(S,u) :- tinh_huong(S), ap_gia_dinh(S,u)`, tức bên hỏi phải nêu "đơn vị u áp dụng"; nếu không, ngoại lệ nhắm vào đơn vị không điều kiện sẽ chặn luật chính ở mọi tình huống (đó là kết luận "không áp dụng" không có căn cứ). Cái giá: ngoại lệ trỏ vào đơn vị không điều kiện chỉ có tác dụng khi B1 nêu `ap_gia_dinh`.
5. **Q6 (ngoại lệ)** từ 1.5: mỗi cạnh `exception_of(w, o)` nối được thì mọi luật có `don_vi` bằng `o` hoặc con cháu của `o` nhận `not ap_dung(S,w)`; với cạnh nút điều kiện thì `w` là các đơn vị `refers_to` của `o` có chữ dẫn chiếu nằm trong chữ điều kiện. Số cặp `(w, o)` khác nhau sau khi bỏ trùng: khoảng 23 `[ĐÃ CHẠY]` (cạnh `_ref` và nút điều kiện có thể cho cùng một cặp, vd D14.K1 với D14.K2); 28 cạnh nút điều kiện không nối được thì không thêm gì và ghi vào báo cáo (kết quả có thể rộng hơn nguồn). **Không tự chặn:** luật có đơn vị `u` không nhận `not ap_dung(S,w)` khi `w` là chính `u` hoặc tổ tiên của `u` (không thì luật không bao giờ chạy); số cặp bị loại được đếm. **Đích không có mệnh đề:** đơn vị `w` không có luật nào ra mệnh đề (thuộc `khac`, `khong_quy_tac`, cô lập, hoặc Q8) vẫn nhận `ap_dung(S,w) :- tinh_huong(S), ap_gia_dinh(S,w)`, nếu không `not ap_dung(S,w)` luôn đúng và ngoại lệ không làm gì; báo cáo đếm "đích có luật" và "đích chỉ có `ap_gia_dinh`". [THÊM] Phần chữ ngoại lệ không phải dẫn chiếu (vd "hợp đồng lao động đối với người được thuê làm giám đốc", `general_except_noun`) bị bỏ qua.
6. **Cấm thắng được (A64 (a), chủ đề tài duyệt 28/11 cho lát 8 Điều).** Giữ như A64: luật `duoc` thêm `not cam(...)` (quy tắc 3) và máy thêm tiên đề `-duoc(S,A,X) :- tinh_huong(S), cam(S,A,X)`. QD-014 (phạm vi rộng hơn) vẫn mở; ghi trong báo cáo rằng đây là hành vi áp dụng tạm.
7. **Khai báo.** `:- use_module(library(scasp)).` và `:- dynamic` cho `dk/2`, `thuc_hien/3`, `ap_gia_dinh/2`, `tinh_huong/1` và các vị từ đầu, cộng mệnh đề giả luôn sai cho mỗi vị từ đầu và cực của nó (như `typed_rules.py`) để s(CASP) không báo vị từ không tồn tại.

## Cổng bằng máy

- **G1** swipl nạp chương trình không lỗi, không cảnh báo (`consult`).
- **G2** an toàn biến: mọi biến ở đầu và trong literal `not` xuất hiện trong literal dương của thân (có `tinh_huong(S)`).
- **G3** phân tầng: không có cạnh phụ thuộc phủ định tạo vòng. Theo cấu tạo thì `not` chỉ nhắm vào `cam`, `ap_dung`, `dk`, mà thân của `cam` và `ap_dung` không nhắm ngược vào `duoc`/`phai`; cổng kiểm lại bằng đồ thị phụ thuộc vị từ.
- **G4** truy vết: mỗi mệnh đề có dòng `% <ma_luat>` và có dòng trong `scasp_clauses`; số mệnh đề trong file khớp bảng.
- **G5** thử khói bằng chính s(CASP), MỖI CA MỘT TỆP VÀ MỘT TIẾN TRÌNH swipl (A33 đo lại 02/12: gọi `scasp/2` lần thứ hai trong một tiến trình thất bại; trên chương trình nhỏ, một tình huống xung đột còn làm hỏng truy vấn của tình huống khác trong cùng tệp, nhưng trên chương trình đầy đủ ca kẻ ngoài cuộc vẫn đúng nên chưa biết nguyên nhân hết giờ ở lần chạy 1), chạy song song, hạn giờ 150 giây. Các ca chọn tất định theo `ma_luat`: mỗi loại 2 luật (đủ `tinh_huong(s1)` và `dk` của thân thì kết luận chứng minh được); `cam` chặn `duoc` và suy ra `-duoc`; một luật nhận `not ap_dung` có ca đối chứng (không có `ap_dung`: chứng minh được) và ca bị chặn (có `ap_dung(s1,w)`: không); ca xung đột và một ca kẻ ngoài cuộc. Cái giá: mỗi truy vấn tốn 35 đến 50 giây trên chương trình đầy đủ, nên G5 thử cơ chế ở khoảng 20 ca, không thử nghĩa.

- **G6** (bẫy G1 dự đoán trước): atom đ/Đ ánh xạ riêng (NFD không tách), atom bắt đầu bằng số thì thêm tiền tố, tránh từ khóa (`not`, `is`, `mod`, ...) và atom rỗng; mệnh đề **nhóm theo vị từ** (không xen kẽ) để swipl không cảnh báo "clauses not together"; gọi s(CASP) qua `findall`/`forall`, không `->`/`once` (A33); dùng lại `co_swipl`, `scasp_hoi` của `src/typed_rules.py`. **[THÊM, đo 02/12]** s(CASP) coi atom kết thúc bằng `_<số>` (vd `s_12`, `k_30`) như biến đã đánh số và truy vấn trên nó luôn sai: máy thêm hậu tố `x` (`safe_tail`), có test.
- **Ca xung đột của G5** ghi lại s(CASP) trả gì (không giả định); kết quả đã đo nằm ở báo cáo và A83.

Gate trượt: vẫn ghi đầu ra và báo cáo (để chẩn đoán; sửa 02/12 cho khớp mã), in lỗi, thoát mã 1. Ngưỡng dừng: số luật bị bỏ vì lỗi thật (vd `N` không đọc được) trên số luật cần biên dịch (572 trừ 41 Q8, vì Q8 không ra mệnh đề theo thiết kế) vượt 5% thì thoát mã 1.

## Số đo (in trong báo cáo)

Số luật vào / mệnh đề ra theo loại (Q8 tách riêng); số luật bị bỏ và lý do; số atom, số va chạm; số cạnh Q6 nối được / không nối được, số cặp `(w, o)` khác nhau, số cặp loại vì tự chặn, đích có luật / đích chỉ `ap_gia_dinh`; số luật `duoc` có chung atom X với ít nhất một luật `cam` (đo xem "cấm thắng được" có chạm được không, vì khái niệm bị phân mảnh); số mệnh đề `ap_dung` có `ap_gia_dinh`; thời gian nạp của swipl; kết quả G1 đến G5; băm đầu ra (chạy hai lần phải ra cùng băm).

## Không làm (và cái mất)

- **Q7 (điều khoản giao từ 1.3):** không biên dịch. Cái mất: luật chung không bị loại bởi nhóm riêng ở điều khoản giao (vd D35.K1.d). Ghi trong báo cáo.
- **QD-013 (cụ thể thắng chung, ưu tiên `phai`/`-phai`/`cam`):** không có tiên đề ưu tiên. Đo 02/12: (a) trên chương trình đầy đủ, thêm dữ kiện `-phai(s1,A,Y)` vào tình huống mà luật suy ra `phai(s1,A,Y)` thì cả hai truy vấn đều chứng minh được (B3 có thể đếm cả hai để gán nhãn xung đột); (b) trên chương trình nhỏ, nơi `-phai` đến từ một luật, truy vấn `phai` trả "không" còn `-phai` trả "có" (phủ định cổ điển thắng), và một tình huống xung đột làm hỏng truy vấn `phai` của tình huống khác trong cùng tệp. Hai kết quả khác nhau: chưa kết luận được hành vi chung, B3 không được dựa vào một trong hai.
- **Lọc theo mốc τ (C4):** thuộc cập nhật (2.x). Ở đây chỉ ghi `hieu_luc` vào bảng mệnh đề. QD-015 (ngày mặc định) vẫn mở.
- **Sửa chữ của luật 1.8** (kể cả các lỗi đã ghi L-026, L-027): không. Chúng đi thẳng vào chương trình.
- Hỏi đáp B1 đến B3, nối `run_all`.

## Rủi ro

- Luật 1.8 mang lỗi (ít nhất 21/572 luật hỏng nội dung đã biết, cộng 21 luật lệch mã, A82); chương trình kế thừa nguyên. Khái niệm lệch mã ("các bên có" so với "các bên") làm `dk` của hai luật không khớp ngay cả khi cùng nghĩa.
- Khái niệm là chuỗi chữ không có đối số: chương trình không biểu diễn được "hợp đồng của A với B"; B1 phải chuyển tình huống thành cờ khái niệm. Giới hạn này đã nằm trong thiết kế 1.7.
- Gate G5 chỉ thử cơ chế biên dịch, không thử nghĩa. Chưa có thước đo nghĩa cho 1.9 cho tới khi B1 đến B3 chạy trên gold.
- **s(CASP) chậm trên chương trình đầy đủ:** 35 đến 50 giây mỗi truy vấn (nạp swipl 0,5 giây) với 531 luật và 906 mệnh đề `ap_dung`; một số truy vấn hết hạn 150 giây trong lần chạy 1 khi một tệp chứa 18 tình huống và một tình huống xung đột; lần chạy 2 tách cả hai nên chưa biết nguyên nhân. B2 không thể hỏi chương trình nguyên khối: phải cắt lát theo đơn vị liên quan (đầu vào cho thẻ B).
- Điều kiện Z là một chuỗi chữ dài làm atom dài; atom bị cắt và băm khó đọc.

## Thẻ bản sửa 1.9, vòng 1: điều kiện ngoại lệ không có đích (A93 câu 2 phương án (c), A99; advisor soát 03/12)

Nguồn: SO_LOI L-028 (4); `utils/scasp_compile_exceptions.py` (28 cạnh ngoại lệ 1.5 không nối: 15 "thỏa thuận hay pháp luật quy định khác" (giới hạn của KB, phương án (a), không làm), 8 điều kiện thực chất, 3 danh từ, 1 tham chiếu chương/mục (D3.K1, SO_LOI: lỗi thượng nguồn), 1 sai ranh giới (D48.K1, thượng nguồn)).

**Làm:** với cạnh ngoại lệ không nối thuộc nhóm `dieu_kien_thuc_chat` (8) hay `danh_tu` (3), thêm literal `not dk(S, <atom của chữ điều kiện>)` vào thân MỌI mệnh đề của đơn vị đích `o` và con cháu của `o` (đúng chỗ Q6 đặt `not ap_dung`). Atom lấy từ chữ điều kiện của nút 1.5 (cùng bảng `Atoms`, nên B1b thấy nó qua `conditions()` như mọi `dk` khác). Nhóm hóa bằng hàm `nhom_ngoai_le` chuyển từ `utils/scasp_compile_exceptions.py` vào `src/scasp_compile.py` (công cụ import lại, một nơi duy nhất).
**Ví dụ:** D137.K1.b "không được sử dụng NLĐ ... trừ trường hợp được người lao động đồng ý": luật cấm ở D137.K1.b nhận thêm `not dk(S, duoc_nguoi_lao_dong_dong_y)`: tình huống nêu NLĐ đồng ý thì lệnh cấm không còn bắn.
**[THÊM]:** (a) áp cho mọi mệnh đề của đơn vị đích, kể cả `duoc`/`muc`, như Q6 (không phân biệt); cái giá: ngoại lệ gắn cho cả mệnh đề không liên quan nếu 1.5 đặt cạnh ở đơn vị cha. (b) 3 cạnh danh từ ("trừ lĩnh vực nghệ thuật...") được hiểu là điều kiện của tình huống; cái giá: một "danh từ" không phải điều kiện thật nếu câu hỏi không nêu nó như dữ kiện (khi đó `not dk` mặc định đúng, không đổi so với hiện tại).
**An toàn:** thêm `not dk` chỉ làm mệnh đề khó bắn hơn khi dữ kiện đó được nêu; không có dữ kiện thì chương trình y hệt cũ (kiểm bằng test: cùng tập dữ kiện không chứa atom mới cho cùng đáp án). Không đổi cổng G1..G5; G3 (cạnh phủ định trong vòng) kiểm lại.
**Không làm:** 15 cạnh "thỏa thuận/pháp luật quy định khác" (phương án (a)), D3.K1, D48.K1; không đổi 1.5, 1.8.
**Luật nhận (ghi trước):** (a) test tổng hợp: cạnh `dieu_kien_thuc_chat` thêm đúng một `not dk` vào mọi mệnh đề ở `o` và con cháu, không vào đơn vị khác; cạnh `thoa_thuan_*` không thêm; (b) dựng lại: đúng 11 cạnh được xử lý (`st["ngoai_le_dieu_kien"]` báo số cạnh và số mệnh đề đổi); G1 qua, G3 không cạnh âm trong vòng, G5 19/19 ca kỳ vọng đúng; (c) số luật không đổi; chỉ cột `than` của các mệnh đề ở 11 đơn vị đích đổi.

