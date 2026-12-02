# Thẻ bước B1 đến B3: hỏi đáp trên KB s(CASP) (NHÁP 02/12, chờ advisor soát rồi chủ đề tài duyệt)

**Trạng thái:** bản nháp của agent theo khuôn `AGENT_RULES.md` mục 3. Chưa duyệt thì không viết mã, không viết chữ prompt (prompt do chủ đề tài duyệt dưới dạng diff, AGENT_RULES 1). Mọi điểm agent tự quyết đánh dấu `[THÊM]` kèm cái giá; các điểm của chủ đề tài ở mục "Quyết định còn mở" cuối thẻ. Không cắt lát chương trình (A84).

**Mục đích.** Với một (tình huống, mệnh đề có/không) trả một nhãn kèm căn cứ, bằng cách đổi mệnh đề thành đích s(CASP) rồi hỏi chương trình 1.9 (PIPELINE_REVIEW mục 6B, 7). Đo bằng điểm đầu cuối trên bộ gold giấu (status 3c).

**Đầu vào.**
- `eval_input.jsonl`, mỗi dòng `{"mid","tinh_huong","menh_de","ngay_hoi"}` (PIPELINE_REVIEW 7). `ngay_hoi = null` nghĩa là ngày mặc định. Ngày mặc định = ngày hiện tại lúc chạy, ghi vào trace (chủ đề tài 02/12, A86); hiện không đổi kết quả vì B2 không lọc theo ngày, chỉ dùng cho luật "trước 2021-01-01" của B3.
- Chương trình `data/processed/scasp_compile/scasp_BLLD_45-2019.pl` (băm pl `8ed5fbf69c4f1c1d` sau dựng lại vòng 1, A99; trước đó `6a80dc744c711663`) và hai bảng `scasp_atoms_*.jsonl`, `scasp_clauses_*.jsonl`. Máy kiểm băm trước khi chạy; lệch thì dừng. Không tự dựng lại tên atom.

**Đầu ra.** `eval_pred.jsonl`, mỗi dòng `{"mid","nhan","can_cu","trace"}` (PIPELINE_REVIEW 7) cộng trường `ly_do` ghi lý do của nhãn `khong_tra_loi`/`loi`. Mỗi `mid` một trace `traces/<mid>.json`. Mọi trường được bộ chấm dùng (mục "Bộ chấm").

## B1 (LLM): hai lời gọi nhỏ, mỗi lời một việc (AGENT_RULES 4.1 đến 4.3)

Bản nháp đầu gộp "mệnh đề sang đích" và "tình huống sang dữ kiện" trong một lời gọi (6 trường vào, 5 trường ra). Tách làm hai để giữ ít trường (chủ đề tài dặn 02/12):

| Lời gọi | Việc | Trường thay đổi mỗi lần (vào) | Trường ra | Ghi chú |
|---|---|---|---|---|
| bản nháp cũ, một lời gọi | cả hai việc | 6 (tình huống, mệnh đề, A, X, `dk`, tập `op`) | 5 | bỏ |
| **B1a** | mệnh đề sang đích | 4 (tình huống, mệnh đề, ứng viên A, ứng viên X) | 3 (`op`, `A`, `X`) | tập `op` và chú giải là chữ cố định của prompt, không phải trường |
| **B1b** | tình huống sang dữ kiện | 2 (tình huống, danh sách điều kiện) | 1 (`dung`: danh sách mã) | máy tách danh sách dài thành nhiều lời gọi |

Mã chứ không chép chữ. Nhiệt độ 0 (A78). Hai prompt, hai `PROMPT_VERSION`: `dich-cau-hoi-1` (`src/prompts/question_translation.txt`) và `chon-dieu-kien-1` (`src/prompts/condition_selection.txt`), CHƯA viết; chủ đề tài duyệt diff. Nâng phiên bản khi đổi chữ.

### B1a: (tình huống, mệnh đề) sang (op, A, X)

- **Đầu vào:** tình huống, mệnh đề, K ứng viên A, K ứng viên X. **Không** có đầu luật lệ, mã đơn vị, số Điều (AGENT_RULES 9).
- **Kho ứng viên [THÊM]:** từ bảng atom đã biên dịch, gắn kiểu theo cách `scasp_clauses` dùng atom (vai A, vai X). Cái giá: khái niệm chưa vào chương trình thì không bao giờ được chọn, nên lỗi 1.6 đến 1.7 phân mảnh khái niệm thành lỗi "không thấy ứng viên".
- **Lấy ứng viên [THÊM]:** TF-IDF chỉ dùng thư viện chuẩn: nhập lớp `concept_selection.Lexical(ids)` (hàm `top(text, k, floor)`; `[ĐÃ CHẠY]` import được bằng `python -I` với `sys.path` trỏ `src/`), không sửa `concept_selection.py`; IDF tính trên kho ứng viên đã gắn kiểu; xếp theo chữ tình huống cộng mệnh đề. **Cộng embedding như 1.7 (chủ đề tài chọn 02/12, A85):** hợp của TF-IDF và cosine embedding (`text-embedding-3-small`, 256 chiều). `[ĐỌC MÃ]` `concept_selection.Embeddings(path, fetch)` nhận đường dẫn cache nên chuyển được mà không sửa file đóng băng: vector chữ khái niệm (chữ luật công khai) đọc từ cache có sẵn `data/llm_cache/embeddings/`, vector chữ câu hỏi ghi vào thư mục bộ giấu ngoài repo (xem "An toàn bộ giấu"). Chưa ai đo embedding có tốt hơn TF-IDF ở bài này hay không (`[CHƯA ĐO]`). K mặc định A = 10, X = 15, đặt trước, không chỉnh theo kết quả. **[THÊM, thấy ở lần chạy khô 02/12]** 2 trong 10 chỗ của A dành cho hai chủ thể hay gặp nhất của bảng mệnh đề (người sử dụng lao động 125 mệnh đề, người lao động 90), vì tình huống nói "anh B" thì TF-IDF và embedding không đưa "người lao động" lên danh sách A. Cái giá: 2 chỗ này có thể thừa, và B1a vẫn có thể chọn A là null (khi đó khớp mọi A). Cái cần đo ở lần thử 5 câu: danh sách X có chứa khái niệm đúng không (ở lần chạy khô 3 câu bịa, X đúng đều nằm trong 15 ứng viên khi có embedding; chưa phải số đo).
- **Đầu ra (3 trường):** `op` ∈ {`duoc`, `-duoc`, `phai`, `-phai`, `trang_thai`, `muc`, `khoang`, `khong_co`} (không có `cam`: nó không có phần bù nên không bao giờ ra `bi_bac`; "không được X", "bị cấm X", "cấm X", "không có quyền X" đều là `-duoc`, A trống thì dùng cặp `moi_chu_the` của mệnh đề `cam`; A87); `A` (mã hoặc null); `X` (mã hoặc null). `khong_co` khi mệnh đề không khớp toán tử nào. Cực nằm trong `op`: LLM không viết "Có/Không" (A45), nhãn do máy gán.
- **Số:** máy tách số và đơn vị từ mệnh đề bằng regex; LLM không chép số.
- **Cổng kiểm cực: bỏ ở bản đầu** (chủ đề tài 02/12, A86). Bản dịch ngược tiếng Việt trong trace và lần thử 5 đầu vào sẽ cho thấy lỗi kiểu "mệnh đề nói không được mà B1a chọn `duoc`"; chỉ thêm cổng (kèm bảng dấu hiệu, tránh dò từ "không" trần) nếu thấy lỗi lặp lại.
- **Cổng (hình dạng, AGENT_RULES 2.4):** JSON hợp lệ; `op` trong tập; mã nằm trong tập ứng viên đã đưa; kiểu mã khớp vai; `muc`/`khoang` có số trong mệnh đề; `khong_co` không kèm mã.
- **Bỏ B1b khi không có đầu khớp:** `op = khong_co`, hoặc không mệnh đề nào có đầu (`op`, A, X) (A trống thì khớp mọi A; `cam` tính cả `moi_chu_the`) thì ra `khong_tra_loi` ngay, không gọi B1b.
- **Trần dự kiến** `[CHƯA ĐO]`: vào ≤ 3.000, ra ≤ 100 token; đặt lại bằng lần thử 5 đầu vào. Vượt trần vào thì máy giảm K của X rồi A; cụt ra thì `loi` (`cut`), không hỏi lại quá một lần (AGENT_RULES 4.5).

### B1b: (tình huống, danh sách điều kiện) sang các điều kiện được nêu là đúng

- **Đầu vào:** tình huống và một danh sách điều kiện (chữ khái niệm kèm mã). B1b **không thấy** mệnh đề, `op` hay luật nào có điều kiện đó.
- **Đầu ra (1 trường):** `dung`: danh sách mã điều kiện mà tình huống nêu là đúng. Máy biết mã nào là `dk`, mã nào là `thuc_hien` (việc đã làm của Q2) nên LLM không có trường riêng cho `da_lam`.
- **Nguồn danh sách (chủ đề tài chọn cách A, 02/12, A86):** cấu trúc, do máy lấy từ `scasp_clauses` theo đầu khớp của B1a: các literal thân của (i) mệnh đề cùng đầu, (ii) mệnh đề phía bù (`cam` cho `duoc`; `-phai` cho `phai`; `phai` cho `-phai`) cùng X, (iii) thân `ap_dung(S,w)` cho mỗi `not ap_dung(S,w)` trong các mệnh đề đó. Trộn hai phía vào một danh sách xếp theo mã atom (không nghiêng về phía chứng minh `phi`). Lợi: danh sách ngắn, và ngoại lệ bắn được vì điều kiện của chúng có trong danh sách (với cách TF-IDF thì chỉ bắn khi tình cờ lấy được). Cái giá: nội dung KB (điều kiện của thân luật, không phải đầu) đi vào prompt, gần với rò rỉ đã bỏ ở AGENT_RULES 9; giảm nhẹ vì B1b không thấy mệnh đề, `op` hay phía nào. Cách B đã bỏ (TF-IDF trên kho `dk` xếp theo chữ của riêng tình huống: không đưa KB vào prompt nhưng có thể sót điều kiện cần).
- **Cỡ danh sách `[ĐÃ CHẠY]`** (tính từ `scasp_clauses_BLLD_45-2019.jsonl`, 485 đầu (toán tử, A, X) thuộc `duoc/phai/-phai/cam/trang_thai/muc/khoang`; 270 atom `dk` khác nhau; lệnh `python -X utf8 -I utils/qa_condition_sizes.py`): theo cách cấu trúc, trung vị 1, tối đa 15, 2 đầu trên 10, 0 đầu trên 20, và **182 trên 485 đầu không có điều kiện nào** (không gọi B1b); chỉ tính mệnh đề cùng đầu thì tối đa 10. Nên K = 20 không bao giờ phải chia trên BLLĐ; luật chia vẫn ghi cho an toàn (AGENT_RULES 4.4): danh sách dài hơn K thì máy chia thành nhiều lời gọi B1b độc lập, hợp các kết quả.
- **Cổng:** mã trong danh sách đã đưa, không trùng; danh sách rỗng hợp lệ.
- **Không có `ap_gia_dinh` từ B1** vì B1 không gọi tên đơn vị. Cái giá [ĐÃ CHẠY, báo cáo 1.9]: 7 đích ngoại lệ chỉ đạt qua `ap_gia_dinh`; 260 là số mệnh đề `ap_dung` đi qua `ap_gia_dinh` (không phải số ngoại lệ bị ảnh hưởng); số ngoại lệ thật sự không bắn `[CHƯA ĐO]`.
- **Trần dự kiến** `[CHƯA ĐO]`: vào ≤ 2.000, ra ≤ 150 token.

### Thiếu khái niệm, một thư mục cho một lần chạy, nơi ghi

- **X trống** (mọi `op` trừ `khoang`; `khoang` thì A trống) → `khong_tra_loi`, `ly_do = thieu_X` (`thieu_A`), không gọi B1b: tránh hỏi cả 154 mệnh đề `duoc` của một toán tử.
- **Mỗi lần chạy một thư mục `<W>`** (`xuat-a --lan K`; `K` ghi vào `cau_hinh.json` của hộp cát a và b, `eval_pred.jsonl` và trace). `sandbox_api` bỏ qua lô đã có `out/` và khoá cache có nhãn `#lanK` chỉ khi truyền `--lan K` (lệnh in ra có sẵn): chạy lại cùng `<W>` hay quên `--lan` chỉ phát lại lần 1 (khoảng nhiễu 0). `chay` từ chối nếu `lan` của a và b lệch.
- **Bộ giấu:** `--giau` buộc `<W>` nằm TRONG `$KLTN_HELDOUT_DIR` (một thư mục để chép khi đổi máy); vector embedding của câu hỏi ghi vào `<W>/embeddings/` (không bao giờ vào `data/llm_cache/embeddings/` của repo, file được git theo dõi; có test).
- **Số trong mệnh đề:** chọn con số có đơn vị khớp đơn vị của mệnh đề (`muc`: đơn vị của X; `khoang`: tuổi...); bỏ số dẫn chiếu ("Điều 105") và năm; "5.000.000" là số nguyên; "phần trăm" là `%`; hơn một số khớp thì `chua_du_can_cu` (`nhieu_so`).
- **Bộ chấm** `utils/question_answering_score.py` (agent viết, chủ đề tài chạy; chỉ in số tổng) và trace có `ung_vien_A/X` kèm atom và đơn vị nguồn để quy lỗi về tầng.

### Chạy lặp, khi trượt (cả hai lời gọi)

- **Chạy 3 lần cho mỗi lần đo** (AGENT_RULES 6.2), báo cả ba. Khoá cache (`llm_client.cache_key`) gồm model, tác vụ, phiên bản prompt, đầu vào, `system`, lược đồ và `temperature`: ba lần cùng đầu vào ở `temperature = 0` sẽ trúng cùng một bản ghi, khoảng nhiễu bằng 0 và luật "không tụt quá nhiễu 3 lần" thành vô nghĩa. **Cơ chế bắt buộc:** nhãn lần chạy trong khoá, như `--lan K` của `sandbox_api` (khoá `<tag>#lanK`, chữ gửi đi giữ nguyên; `trial_repeat.md` dùng cách này): `dich-cau-hoi-1#lanK`, `chon-dieu-kien-1#lanK`; replay vẫn tất định. Ở `temperature = 0` máy chủ vẫn không giống nhau từng bit (`trial_repeat.md`: 4/9 đơn vị giống nhau cả ba lần), nên ba lần là ba mẫu thật; nếu ba lần ra y hệt thì khoảng nhiễu ước thấp hơn thực tế và phải ghi rõ.
- **Khi trượt cổng:** ghi `loi` với `ly_do = cong_b1a:<mã>` hay `cong_b1b:<mã>`, không thử lại nguyên lời gọi quá một lần, không chạm các mã khác.

## Ngữ nghĩa từng toán tử (cách B1 đổi sang đích, phần bù, đầu khớp)

| `op` | Đích `phi` (S = `s1`) | Phần bù | Ghi chú |
|---|---|---|---|
| `duoc` | `duoc(s1,A,X)` | `-duoc` (suy ra qua tiên đề `-duoc :- cam`) | |
| `-duoc` | `-duoc(s1,A,X)` | `duoc` | |
| `phai` | `phai(s1,A,Y)`, Y là X của B1 | `-phai` | điều kiện kiểu `thuc_hien` do B1b chọn thành `thuc_hien(s1,A,Xdalam)` (ô X của Q2) |
| `-phai` | `-phai(s1,A,Y)` | `phai` | |
| ~~`cam`~~ | bỏ khỏi tập `op` của B1a (A87) | | mệnh đề `cam` vẫn là đầu khớp của `-duoc` (cả `moi_chu_the`) |
| `trang_thai` | `trang_thai(s1,D,St)`: A của B1 là D, X là St | không có | |
| `muc` | hỏi `muc(s1,X,Op,N,DonVi,T)` để lấy cận (B1a chỉ chọn `muc`; máy phân `muc` một trường hợp với "mức trần" bằng cụm so sánh, xem mục "Câu về số") | không có | số và đơn vị do máy tách từ mệnh đề, so trong Python |
| `khoang` | hỏi `khoang(s1,A,Lo,Hi,DonVi,Bien)` | không có | chỉ xử lý kiểu một trường hợp (xem "Câu về số") |
| `khong_co` | không hỏi | | nhãn `khong_tra_loi` |

- Điều kiện kiểu `thuc_hien` nằm trong danh sách của B1b; máy biết mã nào là `dk` hay `thuc_hien`.
### Câu về số: máy phân `muc` một trường hợp với mức trần (khảo sát 02/12, A87)

`[ĐÃ CHẠY]` `python -X utf8 -I utils/qa_condition_sizes.py` và khảo sát trên `scasp_clauses` (43 mệnh đề `muc`, 3 `khoang`): 22 cận `<=`, 21 cận `>=`; 33 khái niệm X, trong đó 8 có hơn một mệnh đề (vd "thời giờ làm việc bình thường": 8 giờ mỗi ngày và 48 giờ mỗi tuần, khác ô `T`); 17/43 mệnh đề `muc` có điều kiện trong thân (ngoài `tinh_huong`); 3 mệnh đề có đơn vị chính là con số kèm "%" (`k_30x` = "30%", `k_85x`, `k_150x`; SO_LOI L-026). Mọi cụm so sánh trong từ điển Q11 của `pattern_selection.COMPARATORS` (20 cụm) quy về `<=`, `>=` hay `=`; hai dấu đầu đều có mệnh đề, `=` không.

- **Máy quyết, không để LLM quyết** (B1a chỉ chọn `muc`; `muc_tran` không nằm trong tập `op`): mệnh đề có cụm so sánh `<=`/`>=` cạnh con số ("tối đa", "không quá", "ít nhất", "tối thiểu",... lấy từ `pattern_selection.COMPARATORS`, nhập bằng import) thì là câu về MỨC TRẦN (`muc_tran`): so cả dấu lẫn số với các mệnh đề `muc` cùng X (và cùng đơn vị): trùng cả hai là `ket_luan_duoc`; có `muc` cùng X nhưng không trùng là `bi_bac` (vd "tối đa 45 ngày" so với cận `>=45` ra `bi_bac`); không có số hay không có `muc` cùng X là `chua_du_can_cu`. Không có cụm so sánh (hoặc cụm `=`) thì là MỘT TRƯỜNG HỢP: số v thoả cận của một mệnh đề `muc` có X trùng (đủ điều kiện thân, qua dữ kiện B1b) là `ket_luan_duoc`; v vi phạm mọi cận như thế là `bi_bac`; còn lại `chua_du_can_cu`.
- **Ô nhập nhằng duy nhất:** không có cụm so sánh, v nằm hẳn phía được phép ("thời giờ làm việc bình thường là 6 giờ" với cận `<=8`): hai cách đọc cho kết quả ngược nhau. Quy tắc cố định: coi là MỘT TRƯỜNG HỢP (`ket_luan_duoc`) và ghi `ly_do = so_nhap_nhang` vào trace; bộ chấm báo riêng ô này. Đổi quy tắc ở ô này chỉ qua vòng sửa duy nhất.
- **Đơn vị [THÊM]:** khi chữ đơn vị của mệnh đề bắt đầu bằng chính chữ N (vd "30%"), đơn vị là phần còn lại ("%"); sửa trong mã B2, không sửa 1.9 đóng băng (3/43 mệnh đề cần).
- **Ô `T` (khung thời gian, 17 giá trị khác nhau) [THÊM]:** mệnh đề nhắc tới khung thời gian ("ngày", "tuần", "tháng", "năm") thì chỉ so với mệnh đề có `T` chứa khung đó; không nhắc thì so với mọi mệnh đề `muc` cùng X, đơn vị: `ket_luan_duoc` chỉ khi v thoả tất cả, `bi_bac` khi vi phạm bất kỳ cái nào, `ly_do = khung_khong_ro`. Cái giá: có thể bác một câu đúng vì thiếu khung thời gian trong câu.
- **Thân mệnh đề:** B2 chỉ dùng mệnh đề `muc` mà thân được chứng minh bởi dữ kiện của B1b; có mệnh đề nhưng không cái nào thân đủ thì `chua_du_can_cu`.
- **`khoang`** (3 mệnh đề, đều là tuổi hay thời hạn): chỉ xử lý kiểu một trường hợp: v nằm trong khoảng (theo `Bien`: đóng hay nửa mở) là `ket_luan_duoc`, ngoài khoảng là `bi_bac`. Gắn cờ trong báo cáo.
- Kiểm bằng test tất định trên câu BỊA dựng từ 43 mệnh đề (kiểm đường ống, AGENT_RULES 8.5; không báo độ chính xác).

## B2 (máy): chạy s(CASP)

- Mỗi câu hỏi một tình huống, một tệp, một tiến trình swipl (A33, L-029; không cắt lát, A84). Nhập `scasp_compile.swipl_run`, không viết lại. Tệp = chương trình + dữ kiện: `tinh_huong(s1)`, `dk(s1, <atom>)`, `thuc_hien(s1, <A>, <X>)`.
- Hỏi `phi` và `-phi` (hai tiến trình song song), hạn giờ 150 giây; hết giờ cho `loi` (`het_gio`).
- **Con số [THÊM]:** với `muc`/`khoang`, B2 hỏi `muc(s1,X,Op,N,DonVi,T)` để lấy cận rồi máy so số trong Python; nếu không, mọi câu về số tiền, ngày, tuổi rơi vào `chua_du_can_cu`. Cái giá: một chỗ so sánh nằm ngoài s(CASP).
- **`can_cu` [THÊM]** (kèm `ly_do = can_cu_rong` và `nhan = loi` khi s(CASP) nói `ket_luan_duoc` hay `bi_bac` mà bản Python không thấy mệnh đề nào đỡ): `model(M)` chỉ trả tập literal, không cho biết mệnh đề nào đã dùng, mà nhiều mệnh đề có thể chung một đầu và `ma_luat` trong `scasp_clauses` là một danh sách. `[ĐÃ CHẠY]` thử nhỏ trên swipl 11.0.1: `scasp/2` nhận `tree(T)` và trả `goal_origin(Đích, <clause>(…))`, nhưng `clause_property` trên tham chiếu đó không cho file hay dòng, nên không dò ngược về `% <ma_luat>` được. Cách chọn: vì KB một bước, máy khớp bằng Python trên `scasp_clauses`: lấy các mệnh đề có đầu khớp đích mà phần dương của thân nằm trọn trong dữ kiện và các `not` không bị dữ kiện mâu thuẫn; ghi mọi `ma_luat` của chúng, rồi `don_vi` theo dạng `BLLD_45-2019.D<n>[.K<k>[.<điểm>]]` (điểm đ viết `dd`). Cái giá: `can_cu` do mô phỏng của máy, không phải từ cây chứng minh của s(CASP); cần test tất định đối chiếu với kết quả s(CASP) trên mọi ca G5 trước khi thẻ này được coi là đủ.

## B3 (máy): gán nhãn

| Nhãn | Điều kiện |
|---|---|
| `ket_luan_duoc` | `phi` chứng minh được, `-phi` không |
| `bi_bac` | `-phi` chứng minh được, `phi` không |
| `chua_du_can_cu` | chương trình có mệnh đề với đầu (toán tử, A, X) nhưng thân chưa chứng minh được, cả hai chiều |
| `khong_tra_loi` | không mệnh đề nào có đầu đó; hoặc B1 trả `khong_co`; hoặc `ngay_hoi` trước 2021-01-01 (hiệu lực BLLĐ 2019) |
| `loi` | cổng B1 trượt, hết giờ, swipl lỗi, không truy được `can_cu` |
| xung đột (cả `phi` và `-phi` chứng minh được) | **`nhan = loi`, `ly_do = xung_dot`** (chủ đề tài chọn 02/12, A85: "xung đột + lỗi cũng hợp lý"); bộ chấm đếm riêng. Ưu tiên giữa hai phía (QD-013) vẫn chưa làm |

- **Bảng nhãn có thể tới `[ĐÃ CHẠY]`** (`python -X utf8 -I utils/qa_condition_sizes.py`, cuối đầu ra): `duoc` 136 đầu; `bi_bac` tới được khi X có mệnh đề `cam` (kể cả `moi_chu_the`, qua cặp phần bù): 71 X, nhưng chỉ 3 X trong đó cũng có mệnh đề `duoc` (5 đầu `duoc`), nên với phần lớn câu "được X" mà gold nói sai thì ra `chua_du_can_cu`; `-duoc` 197 khái niệm X, `ket_luan_duoc` ở 71 X (có `cam`), `bi_bac` ở 129 X (có `duoc`); `phai` 206 đầu, `bi_bac` ở 6 (mệnh đề `-phai`), `-phai` ngược lại, 1 đầu có cả hai phía; `trang_thai` 25 đầu chỉ `ket_luan_duoc` hay `chua_du_can_cu`; `muc`, `khoang` có `bi_bac` qua so số trong Python. **Hệ quả:** câu gold "sai" dạng "được X" hay "phải X" gần như luôn ra `chua_du_can_cu`; câu "không được X" (qua `-duoc`) thì `bi_bac` tới được. Bộ chấm in riêng ô "gold sai, hệ thống `chua_du_can_cu`".
- Không suy diễn bắc cầu (KB một bước, thẻ 1.9); không lọc mốc τ (QD-015, A83).

## Bộ chấm và quy lỗi về tầng (agent không thấy gold)

- Agent viết `utils/question_answering_score.py`: đọc `eval_pred.jsonl`, `traces/`, **file đáp án do chủ đề tài trỏ tới**, in số tổng hợp, không in từng câu gold. Chủ đề tài tự chạy ở ngoài repo (AGENT_RULES 8.2). Agent chỉ thử bộ chấm trên ví dụ bịa (8.5), không báo độ chính xác trên chúng.
- **Trace mỗi `mid`:** ứng viên A, X đã đưa và danh sách điều kiện của B1b (kèm đơn vị nguồn lấy từ `scasp_clauses`), lựa chọn của B1a và B1b, `phi`, dữ kiện, hai kết quả, `head_has_clause`, các đơn vị có đầu khớp, và **bản dịch ngược tiếng Việt** của đích cùng dữ kiện bằng một khuôn đơn giản (không dùng `rule_assembly.viet_lai`: nó dịch luật, không dịch đích; AGENT_RULES 5.6 và 6.5) để chủ đề tài đọc được bản thử 5 đầu vào.
- **Bộ chấm in:** ma trận nhầm lẫn, độ phủ theo `pham_vi`, phân theo `loai`, đếm theo tầng. Quy tắc tầng (AGENT_RULES 6.4): khái niệm của đơn vị gold không nằm trong ứng viên đã đưa thì "tìm ứng viên"; có trong ứng viên nhưng B1 không chọn thì "dịch câu hỏi"; B1 chọn đúng nhưng đầu không có mệnh đề thì "KB"; có mệnh đề nhưng thân sai thì "KB (luật 1.6 đến 1.8)".

## An toàn bộ giấu (chặn lần chạy trên bộ giấu, không chặn việc viết thẻ)

- `data/llm_cache/sandbox_api/` được git theo dõi và mỗi bản ghi chứa nguyên chữ prompt: chạy B1 trên bộ giấu vào đó là đưa câu hỏi giấu vào repo. Mã B phải nhận thư mục làm việc, thư mục cache, thư mục trace **bằng tham số**, và **từ chối** đường dẫn nằm trong gốc repo (kể cả sau `resolve`). Thư mục lấy từ MỘT biến môi trường `KLTN_HELDOUT_DIR` (cùng kiểu `KLTN_DOC`) do chủ đề tài đặt, ngoài repo; chưa đặt hoặc trỏ vào trong repo thì mã từ chối chạy; agent không đọc thư mục đó. **Khi đổi máy phải chép cả thư mục này sang** (cache không nằm trong git); thiếu nó thì B1 gọi lại ckey, mà ở `temperature = 0` đầu ra vẫn có thể khác (`trial_repeat.md`), kết quả không dựng lại được.
- **Mọi đường ghi** (`[ĐỌC MÃ]` `src/llm_client.py:36,195-210,226-230,299-300`, `src/sandbox_api.py:167-177`) đều phải nằm ngoài repo và qua kiểm trên: (a) thư mục làm việc của hộp cát: `lo/`, `out/`, `out_sai/`, file nhật ký; (b) bản ghi cache `<cache>/<tác vụ>/<khoá>.json`; (c) `_rejected/` cạnh cache; (d) bộ đếm lượt `_usage.json` (mặc định `data/llm_cache/_usage.json`, **file này được git theo dõi**: chạy bộ giấu vào đó sẽ đổi file trong repo); (e) `traces/` của B và đầu ra `eval_pred.jsonl`. `llm_client.Client` đã nhận `cache_dir` và `usage_path`; `sandbox_api` đang tạo `Client` với giá trị mặc định nên cần thêm tham số cache và usage (mặc định không đổi) và test chứng minh replay 1.6 không đổi. Đây là sửa mã chung, ghi vào báo cáo; lần chạy 1.6 đóng băng không bị đụng nếu mặc định giữ nguyên (băm kiểm lại sau khi sửa).
- **Tuyến gọi B1:** theo mẫu `xuat`/`sandbox_api`/`nhap` qua hộp cát ckey (memory: gọi ckey cứ chạy, báo giá sau); thử 5 đầu vào bịa và lần chạy bộ giấu đều qua tuyến này; `--llm live` vẫn cấm (CLAUDE.md dự án). Chạy lại bằng replay thì tất định.
- **Chạy hàng loạt phải qua thử nhỏ trước** (AGENT_RULES 4.10): 5 đầu vào **bịa** (kiểu "Anh B kết hôn"), in trace, chờ chủ đề tài đọc và đồng ý. Không báo độ chính xác.
- Chủ đề tài tự chạy bộ giấu; agent không chạy `--llm live` (CLAUDE.md dự án).

## Số đo và luật nhận hay bỏ

- Số đo chính: điểm đầu cuối trên gold, do chủ đề tài chạy và báo lại (AGENT_RULES 8.3: không dùng để sửa chữ prompt). Số phụ: tỉ lệ trượt cổng B1, tỉ lệ `loi`/`het_gio`, bảng nhãn có thể tới, đếm theo tầng.
- **Luật nhận hay bỏ và ngưỡng: [ĐIỀN, chủ đề tài, trước khi chạy].** Đề xuất: bản sửa chỉ giữ khi điểm đầu cuối không tụt quá khoảng nhiễu của 3 lần chạy B1; chênh trong nhiễu ghi "không phân biệt được" (AGENT_RULES 6.3). Ngưỡng dừng cổng: trượt cổng B1 > 20% hoặc cụt > 10% thì dừng và hỏi (AGENT_RULES 10).
- Ngân sách chạy bộ giấu: [ĐIỀN]; đề xuất điểm nền, điểm sau sửa, một lần dự phòng (AGENT_RULES 8.6).

## Rủi ro đã biết

- KB một bước; luật 1.8 lỗi (L-026, L-027), khái niệm 1.7 phân mảnh (L-024): điểm đầu cuối sẽ phản ánh lỗi tích lũy. Điểm nền nên thấp; không sửa prompt theo từng câu.
- `ap_dung` qua `ap_gia_dinh` làm ngoại lệ không bắn (nêu ở B1).
- Bộ giấu có thể chứa câu cần văn bản hướng dẫn, BLLĐ 2012 hoặc ngoài kho; KB hiện chỉ có BLLĐ 2019. Báo độ phủ riêng với độ đúng theo `pham_vi`.
- Tình huống từ bộ gold gửi ra ckey: chủ đề tài báo dữ liệu không có thông tin cá nhân và đồng ý gửi (02/12, A85). Đây là ngoại lệ của CONTRIBUTING dòng 39 (chỉ cho gửi văn bản luật công khai); agent không kiểm nội dung bộ giấu.
- Các ca thử tốc độ (L-029) có đủ dữ kiện khớp thân luật; câu thật có thể ít dữ kiện, chưa đo. Hết giờ được ghi nhận, không phải lỗi mã.

## Không làm

Cắt lát chương trình (A84), Q7, QD-013 (ưu tiên, cụ thể thắng chung), lọc mốc τ, suy diễn nhiều bước, văn bản hướng dẫn, nối `run_all`, sửa 1.6 đến 1.9 (đóng băng đến đợt sửa sau điểm nền), thu thập câu hỏi từ web (AGENT_RULES 8.4).

## Quyết định (cập nhật 02/12, A85 và A86)

**Đã duyệt thẻ (02/12, A87).** **Đã quyết:** xung đột thì `loi` + `xung_dot`; gửi tình huống ra ckey; thư mục bộ giấu bằng biến môi trường (cách làm do agent đề xuất); lấy ứng viên bằng TF-IDF cộng embedding như 1.7; luật nhận bản sửa và chia dev/test (mục dưới); đổi nhãn máy sang nhãn gold (đúng/sai/không đủ căn cứ, `khong_tra_loi` và `loi` báo riêng); câu về số: có mức trần, máy phân biệt bằng cụm so sánh (A87); bỏ cổng kiểm cực ở bản đầu; B1b lấy điều kiện theo cách A (cấu trúc); ngày mặc định là ngày hiện tại.

**Luật nhận bản sửa (đã ok):** chia bộ gold 50/50 thành dev và test, ghi hạt giống. Điểm nền = chạy B1 ba lần trên dev, trung bình và độ lệch (cao nhất trừ thấp nhất). Giữ một bản sửa khi điểm trung bình mới hơn điểm nền nhiều hơn độ lệch; nếu không thì "không phân biệt được" và bỏ. Chạy test một lần ở cuối, còn 2 lần dự phòng. Dừng nếu cổng trượt quá 20%.

**Còn chờ chủ đề tài trước khi chạy:**
1. Duyệt thẻ này (chưa duyệt thì chưa viết mã, AGENT_RULES 3).
2. Đặt `KLTN_HELDOUT_DIR` (thư mục ngoài repo).
3. Cho viết `utils/question_answering_check_gold.py` (chủ đề tài tự chạy trên hai file gold ngoài repo, agent không mở).
4. Duyệt chữ prompt `dich-cau-hoi-1` và `chon-dieu-kien-1` (diff), rồi duyệt lần thử 5 đầu vào bịa.
