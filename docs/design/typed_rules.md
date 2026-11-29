# Luật lệ có kiểu: tầng ngữ nghĩa mới (bản thử trên lát 8 Điều)

Tài liệu thiết kế. Viết 28/11/2026. Thay thế, trong phạm vi lát thử, tầng ngữ nghĩa cũ (1.6A, 1.6B, 1.7, 1.8, 1.9). Chưa có kết quả đo nào: mọi mục "Kết quả" ở mục 4 đang để trống. Khuôn mô tả một bước theo `docs/design/pipeline_design.md` mục 6. Hợp đồng biểu diễn chi tiết (cú pháp, cổng) nằm trong mục 2 và 3 dưới đây; module `src/typed_rules.py` có lệnh `kiem <thu_muc>` (chạy cổng) và `hoi <thu_muc_luat> <facts.json>` (hỏi đáp).

## 1. Vì sao đổi, giữ gì, bỏ gì

**Vì sao.** Báo cáo A63 (`docs/run_reports_tach2/a63/bao_cao_a63.md`) cho thấy KB `tach2` đúng trung bình 14,7/34 câu (13/17/14), `ckey` 15,3/34 (15/18/13), `tach` 13,0/34. Nguyên nhân gốc nằm ở cách biểu diễn, không ở một khâu riêng lẻ:
- Vị từ một ngôi, tên tự do. LLM đặt tên hai lần (1.6B lúc dựng KB, 1.9 lúc hỏi) mà máy đòi khớp tên tuyệt đối. Báo cáo đo: 2.441 cụm chữ cho ra 2.111 tên, chỉ 12% lần LLM chọn dùng lại tên cũ.
- Chủ thể không nằm trong vị từ; được, phải, cấm nằm trong tên; con số chôn trong tên. Vì vậy 601/2.026 luật lệ (30%) chỉ còn chủ thể, và máy không phân biệt được "luật vốn viết vậy" với "điều kiện bị rơi".
- Bộ mẫu câu 1.6A-v2 lớn dần để đỡ cách biểu diễn này. Bộ mẫu gắn với tiếng Việt và với một bộ luật, nên không mở rộng được sang luật hay ngôn ngữ khác.
- Ca D175.K1.b: luật gốc cấm công ty đơn phương chấm dứt hợp đồng "vì lý do" người lao động hoạt động trong tổ chức đại diện. Luật lệ chép ra mất vế "vì lý do", thành "cấm mọi công ty". Cạnh ngoại lệ Điều 37 chặn Điều 36 mỗi khi suy ra "cấm", nên cả Điều 36 bị chặn; B17 và B24 sai cả 3 lần chỉ vì vậy (cùng báo cáo, mục 4). Không cổng nào bắt được vì không cổng nào đối chiếu luật lệ với chữ luật.

Đã chốt với chủ đề tài ngày 28/11/2026: đổi biểu diễn, và hai quyết định ở mục 2.4 (cấm thắng được) và mục 4 (thử trước trên lát nhỏ, gold do LLM viết, một LLM khác duyệt).

**Giữ nguyên:**
- 1.1 đến 1.5: đơn vị, dẫn chiếu, điều khoản giao, loại Điều, ngoại lệ ghi rõ (chữ đơn vị đọc từ `data/processed_tach2/parse/parse_triples_BLLD_45-2019.jsonl`).
- 2.2 đến 2.4: nối văn bản, phiên bản, ngày hiệu lực.
- s(CASP) làm bộ suy luận; bốn nhãn trả lời; nguyên tắc mọi đầu ra LLM phải qua cổng kiểm bằng máy, không dùng LLM kiểm LLM.

**Bỏ (trong tầng mới):** 1.6A-v2 cắt câu và gạch ranh giới; 1.6B đặt tên tự do; vị từ một ngôi; chọn 100-150 tên theo trùng chữ ở 1.9.

## 2. Biểu diễn

### 2.1 Vai, đối tượng, khái niệm
Vị từ có nhiều ngôi, đối số có kiểu. Vai cơ bản: `nld(A)` người lao động, `nsdld(C)` người sử dụng lao động, `hop_dong(H, A, C)`. Mỗi khái niệm có `loai` thuộc: vai, doi_tuong, hanh_vi, thuoc_tinh, quan_he, so_do, ket_luan. Kiểu đối số là id của vai hay đối tượng, `so`, hoặc `hanh_vi`. Vì sao: chủ thể ở trong vị từ nên không thể rơi mà không để lại dấu; kiểu đối số cho cổng G2 kiểm số ngôi.

### 2.2 Toán tử
`duoc(Ai, hành_vi)`, `phai(Ai, hành_vi)`, `cam(Ai, hành_vi)` do máy cấp, không khai trong bộ khái niệm. Hành vi là hạng ghép của một khái niệm loai hanh_vi. Kết luận khác (trạng thái, thuộc diện) dùng khái niệm loai ket_luan, phủ định bằng "-". Vì sao: tách phương thức khỏi tên thì "được" và "cấm" cùng một hành vi gặp nhau được ở một chỗ.

### 2.3 Con số là giá trị
Số là đối số kiểu `so`, so sánh bằng `#>=`, `#>`, `#<`, `#=<`, `#=`, `#\=` ("05" viết thành 5). Vì sao: "tự ý bỏ việc 4 ngày" và "5 ngày" phải khác nhau do máy tính, không do tên.

### 2.4 Ngoại lệ và phủ định
- Ngoại lệ "trừ trường hợp quy định tại X": thêm vào thân `not ap_dung(x)`, với x là mã đơn vị viết thường, dấu chấm đổi thành gạch dưới, bỏ tiền tố văn bản.
- Quyết định (a), chủ đề tài duyệt 28/11: cấm thắng được nếu không có ngoại lệ ghi rõ. Máy thêm vào luật lệ đầu `duoc(A, X)` điều kiện `not cam(A, X)`, và tiên đề `-duoc(A, X) :- cam(A, X)`. Vì sao: Điều 37 cấm thì Điều 36 hết quyền, mà không cần ai viết cạnh ngoại lệ ngầm từng cặp.
- `ap_dung(x)` được định nghĩa bằng thân gốc (trước khi thêm `not cam`) của mọi luật lệ của đơn vị x và đơn vị con của x.

### 2.5 Ví dụ (chữ lấy từ `parse_triples_BLLD_45-2019.jsonl`; tên khái niệm là minh hoạ, bộ khái niệm gold chốt tên thật)

**D36.K1.e.** Câu dẫn D36.K1: "Người sử dụng lao động có quyền đơn phương chấm dứt hợp đồng lao động trong trường hợp sau đây:". Điểm e: "Người lao động tự ý bỏ việc mà không có lý do chính đáng từ 05 ngày làm việc liên tục trở lên;". Luật lệ (trong hợp đồng): đầu `duoc(C, don_phuong_cham_dut(H))`, thân `hop_dong(H, A, C)`, `tu_y_bo_viec(A, N)`, `N #>= 5`, `not co_ly_do_chinh_dang(A)`. Chủ thể và quyền lấy từ câu dẫn, điều kiện từ điểm, số 5 là hằng. Máy thêm `not cam(C, don_phuong_cham_dut(H))`.

**D37.K1.** Tiêu đề D37: "Trường hợp người sử dụng lao động không được thực hiện quyền đơn phương chấm dứt hợp đồng lao động". Khoản 1: "Người lao động ốm đau hoặc bị tai nạn, bệnh nghề nghiệp đang điều trị, ... , trừ trường hợp quy định tại điểm b khoản 1 Điều 36 của Bộ luật này." Dạng luật lệ: `cam(C, don_phuong_cham_dut(H))` với thân `hop_dong(H, A, C)`, khái niệm "đang điều trị" của A, và `not ap_dung(d36_k1_b)`. Chủ thể (người sử dụng lao động) đến từ tiêu đề, nên trich phải được phép trích tiêu đề Điều.

**D175.K1.b.** Tiêu đề D175: "Các hành vi bị nghiêm cấm đối với người sử dụng lao động ...". Câu dẫn khoản 1: "Phân biệt đối xử đối với người lao động, ... vì lý do thành lập, gia nhập hoặc hoạt động tổ chức đại diện người lao động, bao gồm:". Điểm b: "Sa thải, kỷ luật, đơn phương chấm dứt hợp đồng lao động, ...;". Luật lệ đúng có đầu `cam(C, don_phuong_cham_dut(H))` và thân mang điều kiện "vì lý do hoạt động tổ chức đại diện" của A. Cổng G4(b) buộc các âm tiết "vì lý do ..." của câu dẫn nằm trong trich của luật lệ điểm b; luật lệ cũ (cấm mọi công ty) trượt cổng này. Điểm b còn nhiều hành vi (sa thải, kỷ luật, ...): mỗi hành vi một luật lệ, đánh số `#1`, `#2`.

**D34.K1 và D177.K4.** D34.K1: "Hết hạn hợp đồng lao động, trừ trường hợp quy định tại khoản 4 Điều 177 của Bộ luật này." D177.K4: "Phải gia hạn hợp đồng lao động đã giao kết đến hết nhiệm kỳ cho người lao động là thành viên ban lãnh đạo của tổ chức đại diện người lao động tại cơ sở đang trong nhiệm kỳ mà hết hạn hợp đồng lao động." Luật lệ D34.K1: kết luận loai ket_luan "hợp đồng chấm dứt" với thân "hết hạn" và `not ap_dung(d177_k4)`. Luật lệ D177.K4: `phai(C, gia_han_hop_dong(H))` với thân gồm thành viên ban lãnh đạo, đang trong nhiệm kỳ, hết hạn. `ap_dung(d177_k4)` lấy thân của luật lệ này, nên hết hạn mà đúng diện D177.K4 thì D34.K1 không áp dụng.

## 3. Các bước

Quy ước chung: đầu ra mỗi bước nằm trong thư mục gold hoặc thư mục chạy cùng cấu trúc; gold ở `data/eval_dev/typed_rules_gold/{slice_units,concepts,rules,khong_quy_tac,facts}.json`. Mọi lời gọi LLM đi qua `src/llm_client.py`; sửa chữ lời nhắc thì nâng `PROMPT_VERSION`. Không chạy `--llm live` khi chưa được phép.

### T1. Bộ khái niệm
1. **Việc làm:** lập bộ khái niệm đóng cho lát: vai, đối tượng, hành vi, thuộc tính, quan hệ, số đo, kết luận. Mỗi khái niệm một nghĩa, một nơi khai.
2. **Input:** `slice_units.json` (đơn vị của 8 Điều: 34, 35, 36, 37, 99, 154, 175, 177; chữ lấy từ `parse_triples_BLLD_45-2019.jsonl`, trường `s`, `p`, `o`).
3. **Output:** `concepts.json`, mỗi mục có `id`, `loai`, `doi_so`, `nghia`, `trich`, `nguon`.
4. **Ai làm:** LLM đề xuất, đọc theo Điều; máy kiểm. Bản gold do LLM viết rồi một LLM khác, mạnh hơn, duyệt (xem mục 5).
5. **Cổng kiểm:** `id` là ASCII snake_case, duy nhất; `loai` trong 7 giá trị; `doi_so` là id khái niệm vai/đối tượng, `so` hay `hanh_vi`; `trich` là chuỗi con nguyên văn của chữ ít nhất một đơn vị nguồn; không khai lại `duoc`, `phai`, `cam`, `ap_dung`.
6. **Cô lập khi trượt:** khái niệm trượt bị loại; luật lệ dùng nó sẽ trượt G2 ở T3.
7. **Số đo:** số khái niệm; tỉ lệ khái niệm được ít nhất 2 luật lệ dùng (đo tái dùng); số khái niệm trùng nghĩa (đếm tay trên gold).

### T2. Trích luật lệ theo Điều
1. **Việc làm:** với mỗi Điều, LLM thấy cả Điều: tiêu đề, câu dẫn, chữ từng đơn vị, và chữ đơn vị được dẫn chiếu (từ 1.2). Viết luật lệ cho từng đơn vị lá, bằng khái niệm của T1.
2. **Input:** `slice_units.json`, `concepts.json`, cạnh dẫn chiếu 1.2 (`data/processed_tach2/refs/`).
3. **Output:** `rules.json` (mỗi mục: `id` dạng `D36.K1.e#1`, `nguon`, `dau`, `than`, `trich`) và `khong_quy_tac.json` (đơn vị không có luật lệ, kèm lý do).
4. **Ai làm:** LLM.
5. **Cổng kiểm:** T3. Điều có đơn vị trượt được hỏi lại tối đa 2 vòng, lời nhắc sửa chứa nguyên văn lỗi cổng; còn trượt thì cổng cô lập.
6. **Cô lập khi trượt:** theo đơn vị (xem T3). Điều cụt do `max_tokens` (hoặc đầu ra không phải JSON) thì chia theo Khoản (xem mục 5).
7. **Số đo:** số luật lệ; số đơn vị vào `khong_quy_tac`; số lần cụt do `max_tokens`.

### T3. Cổng G1 đến G6 (máy, lệnh `kiem`)
1. **Việc làm:** kiểm mọi đầu ra của T1 và T2, kể cả gold.
2. **Input:** `concepts.json`, `rules.json`, `khong_quy_tac.json` (mỗi mục nhận khoá `unit_id`, `don_vi` hoặc `id`, kèm `ly_do`; nhận cả từ điển id sang lý do), chữ đơn vị, cạnh ngoại lệ đọc từ `data/processed_tach2/exceptions_general/exceptions_general_edges_BLLD_45-2019.jsonl` (file `exceptions_explicit` của BLLĐ rỗng nên không có cạnh nào từ đó).
3. **Output:** báo cáo cổng: đơn vị qua, đơn vị trượt kèm mã cổng và lý do.
4. **Ai làm:** máy.
5. **Cổng:**
   - G1 cú pháp: mỗi literal phân tích được; biến ở đầu, ở literal `not` và ở so sánh phải xuất hiện trong một literal dương của thân.
   - G2 khái niệm: vị từ (trừ `duoc`, `phai`, `cam`, `ap_dung`) có trong `concepts.json`, đúng số đối số.
   - G3 trích: mỗi chuỗi trich là chuỗi con nguyên văn của chữ đơn vị nguồn, của câu dẫn (đi lên mọi cấp), hoặc của tiêu đề Điều.
   - G4 độ phủ: (a) mọi âm tiết mang nội dung của chữ đơn vị (bỏ danh sách hư từ HU_TU) nằm trong hợp các trich của luật lệ của đơn vị đó; (b) với đơn vị con có câu dẫn, mọi âm tiết mang nội dung của câu dẫn nằm trong hợp các trich của luật lệ của đơn vị con. Câu dẫn (dùng cho G4(b) và G5) là chữ đơn vị cha từ đầu tới hết dòng đầu tiên kết thúc bằng ":"; cha không có dòng như vậy thì lấy cả chữ cha. Vì sao: bước 1.1 gán đoạn đuôi của D36.K1.b lên D36.K1, đoạn đó không phải câu dẫn. G3 vẫn nhận trích từ toàn bộ chữ cha. Đơn vị không có luật lệ phải có mặt trong `khong_quy_tac` kèm lý do.
   - G5 con số: mọi số viết bằng chữ số trong chữ đơn vị và trong câu dẫn xuất hiện như hằng số nguyên trong luật lệ của đơn vị đó (05 là 5), trừ số hiệu dẫn chiếu.
   - G6 ngoại lệ: mỗi cạnh `s exception_of o` nằm trọn trong lát (s là đơn vị nêu ngoại lệ, o là đơn vị gốc) phải có `not ap_dung(s)` (s viết dạng mã) ở ít nhất một luật lệ của o hoặc của đơn vị con của o.
6. **Cô lập khi trượt:** lỗi G1 đến G3 cô lập đơn vị nguồn của luật lệ lỗi; lỗi G4 đến G6 cô lập đơn vị có lỗi (G6 tính lỗi cho đơn vị gốc o). Luật lệ của đơn vị bị cô lập không vào chương trình và được báo. Không có đường né cổng (không nới quy tắc để bắt thêm ca).
7. **Số đo:** tỉ lệ đơn vị qua từng cổng; danh sách đơn vị trượt đọc tay. Cái cổng không kiểm được: luật lệ có đúng nghĩa không (G4 chỉ kiểm độ phủ chữ).

### T4. Dịch sang s(CASP)
1. **Việc làm:** dịch luật lệ đã qua cổng sang s(CASP) và thêm phần máy: `not cam(A, X)` vào cuối thân luật lệ đầu `duoc(A, X)`; tiên đề `-duoc(A, X) :- cam(A, X)`; `ap_dung(x)` cho mọi tiền tố mã của đơn vị có luật lệ (kể cả cấp Điều), lấy thân gốc, mỗi mệnh đề mang nguồn nên vào căn cứ. Khai `:- dynamic` cho mọi vị từ. Thiếu đầu duoc/phai/cam nào thì sinh mệnh đề luôn sai cho cả hai cực (`p :- ap_dung(khong_co_dinh_nghia)` và `-p :- ...`) để s(CASP) không báo lỗi vị từ không tồn tại.
2. **Input:** `rules.json` (phần qua cổng), mã đơn vị.
3. **Output:** chương trình s(CASP) kèm bảng căn cứ: mỗi mệnh đề ghi nguồn là `nguon` của luật lệ.
4. **Ai làm:** máy, không LLM.
5. **Cổng kiểm:** chương trình biên dịch được trong s(CASP); `ap_dung(x)` được tham chiếu mà không có định nghĩa thì báo CẢNH BÁO (ngoại lệ đó không bao giờ áp dụng), không loại luật lệ.
6. **Cô lập khi trượt:** luật lệ không biên dịch được bị cô lập và báo.
7. **Số đo:** số mệnh đề; số luật lệ cô lập.

### T5. Ngoại lệ ngầm (chưa thử ở lát này)
1. **Việc làm:** giữ ý của 1.7: ghép cặp luật lệ của hai Điều khác nhau có chung khái niệm (cùng hành vi, cùng vai), LLM đọc chữ hai bên và đề xuất quan hệ ngoại lệ kèm câu bằng chứng nguyên văn. Điểm khác 1.7: ghép theo khái niệm chung (có kiểu, có đối số) thay vì trùng tên tự do. Một phần việc 1.7 cũ đã được quyết định (a) thay, vì cấm thắng được.
2. **Input:** luật lệ đã qua cổng; `concepts.json`.
3. **Output:** cạnh ngoại lệ ngầm, mỗi cạnh có chữ bằng chứng.
4. **Ai làm:** máy ghép cặp, LLM đề xuất; máy kiểm bằng chứng là chuỗi con nguyên văn.
5. **Cổng kiểm:** chứng cứ nguyên văn; cạnh không tự tạo vòng.
6. **Cô lập khi trượt:** cạnh trượt không vào chương trình.
7. **Số đo:** chưa thử ở lát này. Lát 8 Điều không có Điều ngoài lát nên không đo được; làm sau khi mở rộng.

### T6. Hỏi đáp theo ngày (lệnh `hoi`)
1. **Việc làm:** dịch câu hỏi thành `phi` và `su_kien` bằng bộ khái niệm đóng; chọn luật lệ có phiên bản nguồn hiệu lực tại τ (như Π_τ của `docs/reference/method.md` mục 3.6) và không bị cô lập; chạy s(CASP) với `phi` và `-phi`; phân loại; trả căn cứ.
2. **Input:** `facts.json` (`id`, `phi`, `su_kien`, `trich`), ngày τ; chương trình T4. Hằng đối tượng `a`, `b`, `c`, `h` ...; chỉ nêu điều câu hỏi nói, kể cả phủ định "-p" khi câu nói rõ là không. `phi` null khi ngoài phạm vi.
3. **Output:** nhãn, căn cứ (nguồn các luật lệ đã chạy trong mô hình thắng), lỗi nếu có. Chấm chặt: căn cứ khớp căn cứ chuẩn chỉ khi đúng mã đơn vị, không nhận cha hay con.
4. **Ai làm:** LLM dịch câu hỏi; máy làm phần còn lại. LLM thấy toàn bộ bộ khái niệm (lát nhỏ nên không cần chọn lọc) và không thấy luật lệ.
5. **Cổng kiểm:** mọi vị từ của `phi` và `su_kien` có trong `concepts.json`, đúng số ngôi; `trich` của sự kiện là chuỗi con nguyên văn của câu hỏi.
6. **Cô lập khi trượt:** câu trượt cổng dịch được xếp `khong_tra_loi`, không được đoán.
7. **Phân loại:** `phi` null thì `khong_tra_loi`; chứng minh được `phi` thì `ket_luan_duoc`; chứng minh được `-phi` thì `bi_bac`; cả hai thì `loi`; không bên nào thì `chua_du_can_cu`.
8. **Số đo:** điểm trên 16 câu của lát; tách theo lỗi tầng dịch hay tầng luật lệ (mục 4).

## 4. Kế hoạch thử và luật quyết định (chốt trước khi chạy)

Lát: BLLD_45-2019 Điều 34, 35, 36, 37, 99, 154, 175, 177. 16 câu của `data/eval_dev/blld_questions.json` nằm trọn trong lát: B01, B03, B04, B05, B06, B07, B08, B11, B12, B13, B17, B24, B25, B26, B28, B34; ngày hỏi đều 2024-06-01. Model LLM: `dungcsnd113/gemini-flash-3.8` qua ckey (tuyến tach2 đang dùng). Gold luật lệ và gold dữ kiện do LLM viết, một LLM khác duyệt (giới hạn ở mục 5). Đo tách tầng, vì A63 chưa tách được lỗi luật lệ khỏi lỗi dịch câu hỏi (báo cáo, mục 5):

| Phép đo | Luật lệ | Dữ kiện | Việc đo | Luật quyết định |
|---|---|---|---|---|
| M1 mức trần | gold | gold | điểm 16 câu; ghi từng câu sai | Đạt nếu >= 15/16 và mọi câu sai giải thích được. Không đạt thì sửa biểu diễn, chưa chạy LLM. |
| M2 tầng dịch câu hỏi | gold | LLM dịch (bộ khái niệm gold) | điểm 16 câu so với M1 | Chênh với M1 là lỗi tầng dịch; ghi từng câu lệch. |
| M3 tầng trích | LLM (khái niệm và luật lệ) | gold | độ phủ cổng G1-G6; tỉ lệ đơn vị qua cổng; so với gold | Báo số; đơn vị trượt đọc tay. |
| M4 đầu cuối | LLM | LLM dịch | điểm 16 câu, 3 lần | Chỉ so với `tach2` 14,7/34 trên cùng 16 câu nếu tính được từ `docs/run_reports_tach2/a63/diem_34_cau.txt`; không so thẳng với số 34 câu. |
| M5 cổng G4 trên luật lệ cũ | luật lệ cũ của `tach2` (`data/processed_tach2/rules/`) | | G4 có bắt D175.K1.b, D177.K4, D162.K1, D18.K2 không; báo nhầm bao nhiêu | Báo số bắt và số báo nhầm. Bắt được cả 4 và báo nhầm thấp thì giữ G4 làm cổng chính. |

Theo luật giữ của dự án (kết quả đầu cuối là điểm trên bộ câu hỏi, và phải chứng minh offline trước khi tốn tiền), M1 chạy trước và chạy được offline (`--llm off`). M2 đến M4 chỉ chạy sau khi M1 đạt. Không dựa vào M3 để tuyên bố KB đúng: M3 chỉ đo cổng.

Kết quả (28-29/11, chi tiết và giới hạn ở `docs/run_reports/typed_rules/typed_rules_slice_report.md`):
- M1. 16/16, đúng chặt 14/16: đạt luật quyết định.
- M2. 14/16, 15/16, 13/16 (đúng chặt 12, 14, 12); lỗi là thiếu dữ kiện ngầm hiểu (B07, B08, B13) và 2 lỗi phủ định.
- M3. Lần 1: 34/69 đơn vị khớp nghĩa gold (49%; phân loại bởi LLM, chưa người duyệt); 18 sai kết luận (nội dung nghĩa vụ thành điều kiện), 12 thiếu điều kiện; 6 cổng không bắt được.
- M4. Lần 1: 13/16 (đúng chặt 11). Lần 2 dừng vì tuyến trả 402 `billing_error`; lần 3 chưa chạy.
- M5. G4 trên luật lệ `tach2`: báo 694/759 đơn vị, mẫu 20 có 17 báo nhầm; bắt 2/4 lỗi đã biết (lọt D177.K4).

## 5. Rủi ro và giới hạn đã biết

- **Điều dài và cụt.** LLM làm cả Điều có thể cụt do `max_tokens` hoặc gộp ý (đã gặp ở A54 đến A59). Cách đỡ: Điều cụt thì chia theo Khoản; G4 chặn thiếu chữ nhưng không chặn gộp ý sai nghĩa.
- **Cấm thắng được làm lỗi rơi điều kiện lan rộng hơn.** Một luật lệ `cam` mất điều kiện chặn mọi quyền cùng hành vi (đúng như D175.K1.b trước đây). G4(b) là chốt chặn; nếu G4 hỏng, quyết định (a) khuếch đại lỗi.
- **Xung đột cấm và được trong cùng luật** chưa có thứ tự ưu tiên ngoài quy tắc (a): `cam` thắng `duoc`. Chưa xử lý trường hợp luật đặc biệt cho phép trong khi luật chung cấm mà không ghi ngoại lệ.
- **Lát 8 Điều** không thử được luật lệ của Điều khác chen vào (T5 chưa thử).
- **34 câu là bộ nhắm lỗi**, không phải mẫu đại diện; 16 câu của lát càng nhỏ. Không đo được "chính xác cao". Nhiễu giữa các lần chạy đã thấy: `ckey` dao động 13 đến 18 trên 34 câu (A63).
- **Gold do LLM viết và LLM duyệt.** Model duyệt mạnh hơn model viết, nhưng cả hai đều là LLM; không có người luật duyệt. M1 chứng minh biểu diễn đủ sức diễn đạt gold, không chứng minh gold đúng luật.
- **HU_TU** (danh sách hư từ của G4) và tách âm tiết là phần phụ thuộc ngôn ngữ; sang ngôn ngữ khác phải thay.
- **Khoảng trống đã biết:**
  - Chưa có tiên đề phủ định cho `phai` và `cam`.
  - "Cụ thể thắng chung" giữa `phai` và `-phai` hiện mã hoá riêng từng luật lệ, chưa là tiên đề; chờ chủ đề tài quyết.
  - Trích gắn theo luật lệ, chưa theo từng literal. M5 cho thấy G4 lọt D177.K4 vì vậy.
  - Cổng chưa kiểm được nghĩa: M3 có 18 đơn vị sai kết luận vẫn lọt cổng.
- **Chưa kiểm:** hành vi khi luật lệ của một đơn vị bị cô lập làm `ap_dung(x)` mất định nghĩa ngoài việc báo CẢNH BÁO.
