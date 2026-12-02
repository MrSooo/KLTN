# Thẻ đặc tả: chọn mẫu câu và khoảng chữ

Trạng thái: **ĐÃ DUYỆT (chủ đề tài 30/11: "duyệt thẻ", A73)**; ba chỉnh nhỏ đánh dấu `[chờ xác nhận cùng prompt]` ở `pattern_selection_prompt_draft.md` (`AGENT_RULES.md` mục 3: chưa duyệt thì chưa viết mã, chưa viết chữ prompt). Chọn cách (a): QD-011, `docs/decisions.md` Phần 0 và A70. Nhãn: `[ĐỀ XUẤT]` là của agent; `[ĐÃ CHẠY]` kèm lệnh; `[CHƯA ĐO]`.

**Bước:** A2 (khung `PIPELINE_REVIEW.md` mục 6) = bước **1.6** (chủ đề tài chốt giữ số 1.6, A72; số này từng là chuỗi cũ đã gỡ ở A69, còn ở tag `chuoi-cu-truoc-khi-go`). Chọn khái niệm (A3) là thẻ riêng; lắp luật lệ (A4) là bước máy.

**Mục đích:** với MỘT đơn vị luật, LLM chọn mã mẫu câu trong tập đóng của `QUY_UOC.md` v1 và chỉ ra các khoảng chữ điền vào chỗ trống của mẫu; máy lấy chữ gốc từ khoảng.

**Đầu vào** (mỗi lời gọi một đơn vị; mọi đơn vị có chữ, kể cả câu dẫn kết thúc bằng ":" vì D35.K1 là câu dẫn mà vẫn mang Q1+Q2):
- tiêu đề Điều, chuỗi chữ của MỌI tổ tiên có chữ (không chỉ cha), chữ đơn vị; từ `data/processed/parse/parse_triples_<doc>.jsonl` `[ĐỌC MÃ]`.
- Tách thành "âm tiết" (token cách trắng) bằng MỘT bộ tách tất định dùng chung cho dựng prompt và lấy chữ: NFC; token là chuỗi không trắng, dấu câu dính (`động,`, `sau:`) và số (`06`, `85%`, `12/06`) ở lại trong token; đánh số liên tục qua tiêu đề, câu dẫn, đơn vị; mỗi khoảng là `[dau, cuoi]` ĐÓNG hai đầu; `nguon` (`tieu_de`/`cau_dan`/`chu`) do máy suy từ vị trí, không do LLM ghi `[chờ xác nhận]`; khoảng vắt qua hai phần thì cổng loại; dấu câu cuối token bị cắt khi lấy chữ. Không dùng `textutil.text_norm` (nó xoá khoảng trắng, chỉ là khoá so sánh). Phiên bản bộ tách nằm trong payload của khoá cache (`llm_client.cache_key` băm payload), để đổi cách tách thì cache không trỏ nhầm.
- Cụm của Q6/Q7 do máy lấy lúc biên dịch: bước 1.5 chung (`exceptions_general_conditions_<doc>.jsonl` và cạnh `exception_of` nguồn `exceptions_general` trong `graph_edges.jsonl`) và 1.3 (`delegation_clauses.jsonl`, trường `phrase`). [ĐÃ CHẠY, đọc báo cáo] `exceptions_explicit_edges_BLLD_45-2019.jsonl` rỗng là đúng thiết kế: 45 trigger, 0 vào hai quy tắc tường minh, 45 chuyển sang ngoại lệ chung. Máy gióng cụm đó với khoảng âm tiết. Nếu một khoảng LLM chọn (thường là ô Z, điều kiện) chứa luôn cụm "trừ trường hợp quy định tại …" hay "theo quy định của Chính phủ" thì ngoại lệ bị mã hoá hai lần (một lần trong Z, một lần là `not ap_dung` của Q6 lúc biên dịch). Chủ đề tài chốt "cắt" (A73): máy CẮT phần chồng khỏi khoảng, giữ phần còn lại (khoảng có thể tách thành hai); mẫu và các ô khác giữ nguyên; chỉ khi một ô BẮT BUỘC mất hết chữ thì đơn vị trượt cổng và bị cô lập (không tự thành `khac`).  `[CHƯA ĐO]` việc gióng cụm trên dữ liệu thật.

**Đầu ra** (mỗi dòng của kết quả một đơn vị; trường nào cũng có bước sau dùng):
`{ma_don_vi, muc: [{mau, o: {ten_o: [[dau, cuoi], ...]}}], ...}` (`khac`: `khoang: [[dau, cuoi], ...]` và `ghi_chu` tuỳ chọn, tối đa 20 từ, chỉ để người duyệt, A78). Tối đa **4** mục (chủ đề tài chốt, A72; trần 3 sát: trong mẫu 60 dòng có 42 dòng 1 mã, 12 dòng 2 mã, 6 dòng 3 mã, không dòng 4, `..._agent_goc.tsv`, `[ĐÃ CHẠY]`).

| Mẫu | Ô bắt buộc | Ô tuỳ chọn | Bước sau dùng |
|---|---|---|---|
| Q1 | A (chủ thể), X (hành vi) | Z (điều kiện) | lắp `duoc(A,X) :- Z` |
| Q2 | A, Y (nghĩa vụ) | X (hành vi kích hoạt), Z | lắp `phai(A,Y) :- thuc_hien(A,X), Z` |
| Q4 | A, Y, Z | | `-phai(A,Y) :- Z` |
| Q5 | X | A, Z, `chi_khi` (Y của "chỉ được X khi Y") | `cam(A,X) :- Z, not chi_khi` ("cấm X" không có chủ thể) |
| Q8 | thuat_ngu, dinh_nghia | | khái niệm loại kết luận |
| Q10 (sự kiện → trạng thái) | D, S, E | | `trang_thai(D,S) :- E` |
| Q11 (mức số) | X, cum_so_sanh, N, don_vi | T (mốc), Z | `muc(X,Op,N,don_vi) :- Z` |
| Q12 (khoảng số, v2 30/11) | X, cum_so_sanh (các chữ "từ", "đến", "đủ", "dưới", "chưa đủ"), N, M, don_vi | T, Z | `khoang(X,N,M,don_vi,kieu) :- Z`, kieu `[]` hay `[)` (máy suy từ cụm so sánh) |
| `khac` | danh sách khoảng, không ô (A71) | `ghi_chu` | chọn khái niệm (thẻ A3) |
| `khong_quy_tac` (gồm Q9 cũ: câu dẫn chỉ giới thiệu danh sách) | không | | không |

Mã: Q10, Q11 (đặt ở `QUY_UOC.md`, A72; tên cũ `TT`, `MS` chỉ còn ở bản đánh mẫu A70). `Op` KHÔNG do LLM chọn: máy ánh xạ `cum_so_sanh` qua từ điển cố định ("không quá", "không được quá", "không vượt quá", "tối đa", "trở xuống" → `<=`; "ít nhất", "tối thiểu", "không thấp hơn", "không ít hơn", "trở lên" → `>=`; "đúng" → `=`); ngoài từ điển thì cổng loại. `N` do máy đọc chữ số trong khoảng.

**Ai làm:** LLM chọn mẫu và khoảng; máy tách, kiểm, lấy chữ. Không người trong vòng (người chỉ duyệt mẫu, mục Số đo).

**Nếu LLM:** tác vụ duy nhất: chọn mẫu và khoảng cho một đơn vị. Prompt `src/prompts/pattern_selection.txt`, phiên bản `chon-mau-3` (30/11: Q12, luật 6-8 sửa, ví dụ 6, từ điển Q11 mở rộng; `chon-mau-2` đã thử 9 đơn vị) (hằng `PROMPT_VERSION` trong mã; `chon-mau-1` chưa chạy lần nào, nâng vì đợt làm rõ A78). Quy trình đã làm: thẻ duyệt → prompt diff → duyệt → mã → thử 9 đơn vị qua hộp cát ckey (`deepseek-v4.1-flash`, không `--llm live`), trace ở `docs/run_reports/pattern_selection/trial/`; chạy toàn kho do chủ đề tài chạy ở máy nhà (A78). Suy nghĩ ngầm đặt thấp nhất (AGENT_RULES 4.6). Trần `[ĐỀ XUẤT]`, chốt sau lần thử 5 đơn vị (QD-019): vào ≤ 400 token cách trắng (BLLĐ nay lớn nhất 273, p99 205, 0 đơn vị vượt 400, `[ĐÃ CHẠY]` trên 954 đơn vị có chữ); ra ≤ 1.000 token. Đơn vị vượt trần vào: BỎ khỏi lô, ghi `vuot_tran.tsv`, chạy tiếp phần còn lại (A78: không dừng cả văn bản; không chia giữa đơn vị vì phá "một đơn vị một lời gọi"). Phát hiện cụt bằng `stop_reason` (`llm_client` đã loại mọi giá trị khác `end_turn`); cụt thì hỏi lại đúng một lần, rồi cô lập đơn vị. Trace chỉ ghi tên model (A66), không raw response.

**Cổng** (tất cả là kiểm HÌNH DẠNG, không kiểm nghĩa; qua cổng KHÔNG có nghĩa là đúng). Thứ tự cố định (A74; cắt Q6/Q7 phải đứng SAU cổng phủ số, vì 11/17 đơn vị Chương III có cạnh Q6 mang chữ số trong cụm, ví dụ "Điều 29"; `[ĐÃ CHẠY]` đếm từ `graph_edges.jsonl`):
1. JSON đúng lược đồ; `mau` thuộc tập đóng (Q9 không còn là mã LLM chọn); `khong_quy_tac` không đi cùng mẫu khác; `ghi_chu` quá 20 từ thì cắt và cảnh báo.
2. Khoảng hợp lệ: `dau <= cuoi`, nằm trong chữ, KHÔNG vắt qua hai phần (`nguon` do máy suy); ô bắt buộc có mặt.
3. Cụm so sánh của Q11 thuộc từ điển và của Q12 thuộc danh sách khoảng (ô N, M có chữ số); ô E của Q10 không chỉ là "sau đây"/"như sau"; mọi chữ số trong đơn vị rơi vào ít nhất một khoảng (kiểm trên khoảng THÔ của LLM, trước khi cắt), TRỪ số nằm trong dẫn chiếu Điều/khoản/điểm, ngày hay số hiệu văn bản (máy che, A78; 1.2 `refers_to` đã giữ dẫn chiếu). `khong_quy_tac` được miễn cổng này.
3b. Sở hữu nội dung (A78; 30/11 đổi (b)): câu dẫn (chữ kết thúc ":") chỉ giữ mục khi mọi ô bắt buộc lấy từ [chu] của nó; đơn vị khác giữ mục khi ít nhất một ô bắt buộc HOẶC ô điều kiện (Z, `chi_khi`) lấy từ [chu] của nó (`khac`: ít nhất một khoảng trong [chu]); mục không qua bị bỏ, ghi `muc_bo` và đếm; bỏ hết thì trạng thái `bo_het`, không tự thành `khong_quy_tac`.
4. Máy cắt phần chồng cụm Q6/Q7 khỏi khoảng (A73).
5. Ô bắt buộc còn chữ sau khi cắt; không còn thì cô lập đơn vị.
6. Lấy chữ (cắt dấu câu cuối token).
Phủ chữ chỉ là số đo, không là cổng. Có phủ định ("không", "không được") mà không có Q4/Q5/khoảng phủ: CẢNH BÁO, không loại (tránh heuristic toàn cục).

**Khi trượt:** đơn vị trượt bị cô lập (không vào bước lắp), ghi lý do cổng; báo tỉ lệ. Dừng và hỏi khi trượt cổng > 20%, cụt > 10%, hoặc tuyến lỗi quá 2 lần liên tiếp (AGENT_RULES mục 10).

**Nhiệt độ** (30/11, chủ đề tài): mọi lượt 1.6 ở `temperature = 0` (`NHIET_DO` trong `pattern_selection.py`, ghi vào `cau_hinh.json`; vào khoá cache và bản ghi). Giảm dao động, không bảo đảm giống nhau từng bit và không sửa lỗi nghĩa hệ thống.

**Số đo** (A78: MỘT lần chạy toàn kho do chủ đề tài chạy ở máy nhà; đo nhiễu ba lần và duyệt mẫu bằng người thuộc đợt sau khi có KB, cùng đợt sửa prompt và thêm mẫu duy nhất; AGENT_RULES 6.2 vì thế được hoãn có chủ đích, báo mọi số là "một lần chạy"):
- tỉ lệ trượt cổng, tỉ lệ cụt, tỉ lệ `khac` (chỉ BÁO, không dừng vì `khac` vẫn đóng góp khái niệm, A71-A72); số khoảng bị cắt vì chồng Q6/Q7; chi phí token.
- nghĩa: người duyệt mẫu có seed, xem (chữ đơn vị, mẫu, chữ của từng ô), đánh sai/đúng; tỉ lệ sai là số đo nghĩa của bước QD-017: chủ đề tài chọn "sai càng thấp càng tốt", CHƯA có con số ngưỡng (A72): báo số, không có phán "đạt/không đạt"; muốn phán thì phải có số đặt trước khi chạy (AGENT_RULES 6.1).
- Bảng 69 dòng ở A70 do LLM nháp, người duyệt: chủ đề tài chốt chỉ dùng THAM KHẢO, "không là chân lý" (A72); không làm chuẩn độ chính xác, không dùng để sửa prompt theo từng câu (AGENT_RULES 2.3).

**Rủi ro đã biết:** cổng không bắt lỗi nghĩa (bài học M3); mẫu v1 mới thử ở Chương III, `khac` có thể cao ở chương khác (A70); khoảng chữ lệch một token (lỗi `hut_cuoi` của chuỗi cũ, còn ở tag, viết mã mới, không chép); số token tăng vì đánh số (tính vào QD-019); chủ thể ở câu dẫn nên phải gửi câu dẫn (dòng 19); `khac` thêm khái niệm vào bộ toàn cục (A71, chưa ước lượng).

**Không làm:** chọn khái niệm (thẻ A3), lắp luật lệ (A4), liên kết giữa đơn vị, Q6/Q7, viết chữ prompt, thêm mẫu mới, update engine, sửa `QUY_UOC.md`.

## Còn mở
0. (30/11) Danh sách để đợt chỉnh cuối (mẫu mới, cổng, parse, yêu cầu cho thẻ A4): `docs/run_reports/pattern_selection/rasoat_30_11.md` mục "Để đợt cuối". Prompt `chon-mau-3` và `QUY_UOC` v2 đóng băng tới đợt đó.
1. Trần vào/ra token (`[ĐỀ XUẤT]` 400/1.000): chốt sau lần thử 5 đơn vị (QD-019).
2. QD-017: nếu muốn phán "đạt" thì cần con số; hiện chỉ báo số.
3. Chữ prompt: `docs/design/pattern_selection_prompt_draft.md`, chờ chủ đề tài duyệt.

## Thẻ bản sửa 1.6, vòng 1 (A96; advisor soát 03/12; chữ prompt KHÔNG đổi)

Nguồn: A95-A96, SO_LOI L-019, L-020. Đọc 50 đơn vị `tu_choi` và 16 `co_lap` của BLLĐ (chữ luật công khai cạnh đầu ra LLM): phần lớn đầu ra bị từ chối là SAI thật (cụm so sánh lệch một hai chữ như "đa không quá", "nhất", "Ít"; lấy chính con số làm cụm so sánh, N="30" và cụm="30"; N không phải số như "bằng", "hưởng", "mức"; ô lệch một vị trí). Các mục anh em trong cùng đơn vị cũng thường sai dù qua cổng (ví dụ A: "của hai bên được", A: "Người lao động làm"): một mục hỏng là dấu hiệu LLM lệch chỉ số token cả đơn vị. Vì vậy KHÔNG giữ mục "qua cổng" của đơn vị hỏng (đó là chống chế qua cổng); sửa thật là sửa ranh giới có kiểm chứng và hỏi lại.

**Ba thay đổi, đều ở `src/pattern_selection.py`, tất định trừ (3), không đổi `PROMPT_VERSION`, không đổi từ điển:**
1. **Sửa ranh giới cụm so sánh có kiểm chứng.** Nếu chữ ô `cum_so_sanh` (Q11, Q12) không có trong từ điển, thử mở rộng khoảng sang trái hoặc phải tối đa 2 token trong [chu]; chấp nhận khi có đúng MỘT cách mở rộng NGẮN NHẤT cho ra chữ trong từ điển; khi hoà thì từ chối. Mở rộng mà đè lên khoảng ô khác của cùng mục thì không sửa (ca ô lệch vị trí vẫn bị từ chối). Ghi vào trường mới `da_sua` ({muc, truoc, sau}). Sau đó chạy lại đủ mọi cổng.
2. **Cô lập L-020 chỉ khi nội dung đã nằm nơi khác.** Mục Q4 có ô Z hết chữ SAU KHI máy cắt cụm Q6/Q7 (cụm "trừ trường hợp quy định tại W" mà 1.5 đã mã hoá thành cạnh ngoại lệ) thì bỏ riêng mục Q4 đó (ghi `muc_loi` {muc, cong, ly_do}) và giữ các mục còn lại. Mọi lỗi cổng khác vẫn từ chối cả đơn vị. Kiểm phủ chữ số chạy trên mục giữ lại; thiếu thì vẫn từ chối. Sau khi bỏ mục phải ánh xạ lại chỉ số `ops` như `gate_ownership` đã làm.
3. **Hỏi lại có phản hồi do máy ghép.** Đơn vị còn `tu_choi` hay `co_lap` sau (1) và (2) được hỏi lại tối đa 2 lần: đầu vào = đầu vào cũ cộng một đoạn cuối do máy dựng, kiểu: "[kiểm tra tự động] Đầu ra trước bị từ chối: <mã cổng và lý do, ví dụ mục 1: cụm so sánh '30' không phải cụm so sánh; N phải là số; khoảng của mỗi ô phải nằm trong đơn vị>. Hãy chọn lại các khoảng, vẫn theo đúng các luật trên.", tối đa 10 dòng. Chữ prompt hệ thống đã duyệt không đổi; đầu vào đổi nên khoá cache mới chỉ cho các đơn vị này. Đầu ra mới đi qua CÁC CỔNG NGUYÊN VẸN. Gộp luôn khoảng 8 luật có điều kiện nhúng vào hành vi (P3): cổng mới không thêm; chỉ khi đơn vị bị từ chối thì hỏi lại. Dùng nhiệt độ 0 như cũ (không tất định, L-015: ghi cả hai lần hỏi vào trace).

**[THÊM] (agent tự thêm; vì sao / giá):** (a) "mở rộng tối đa 2 token, ngắn nhất, duy nhất": sửa lệch ranh giới mà không đoán; giá: có thể sửa nhầm, nên đọc hết `da_sua`. (b) đoạn phản hồi do máy ghép: chủ đề tài đã đồng ý P3(i) (A96) và advisor đã soát; giá: chữ gửi đi đổi nên không tất định, và LLM có thể bị lệch bởi đoạn thêm (đo qua tỉ lệ qua cổng trước và sau). (c) mục Q4 hết ô Z bỏ riêng: giá: vế "không cần ... trong trường hợp" mất; chấp nhận vì nội dung đó đã có ở cạnh ngoại lệ của 1.5.

**Không làm:** không giữ mục qua cổng của đơn vị hỏng; không thêm cụm vào từ điển (ví dụ "ít nhất bằng", "không được" đơn lẻ); không sửa `don_vi` kiểu "200%" (thẻ 1.8, L-026 (2)); không đổi cổng 1, 2, 4; không đổi chữ prompt hay QUY_UOC; số viết bằng chữ ("một") chưa xử lý (1 ca); mẫu `khac`/`khong_quy_tac` và sai bên để vòng 2.

**Luật nhận (ghi trước khi chạy, AGENT_RULES 6.1):** (a) test: sửa ranh giới chỉ khi duy nhất và không đè, hoà bị từ chối, ô lệch vị trí vẫn từ chối; cô lập L-020 chỉ mục Q4 hết Z do cắt, đơn vị có số chỉ nằm trong mục bị bỏ vẫn bị từ chối, ánh xạ `ops` đúng; hỏi lại: đầu vào đổi đúng bằng đoạn phản hồi, đầu ra đi qua cổng nguyên vẹn; (b) HỒI QUY: mọi đơn vị trước đó `ok` hay `bo_het` phải có `muc` và `chu_o` GIỐNG HỆT từng byte (test và kiểm khô); `muc_loi`, `da_sua` chỉ ghi khi không rỗng để hàng không đổi giữ nguyên byte; (c) KIỂM KHÔ trên `traces/<đơn vị>.json` (đã có `dau_ra_tho`; chạy lại `run_gates`, vài giây, không hộp cát): báo `ok`/`tu_choi`/`co_lap` trước và sau, mọi dòng `da_sua`, mọi `muc_loi`; agent chính ĐỌC hết (chữ luật công khai); sửa sai nghĩa nào thì bỏ phần 1; (d) sau hỏi lại: số đơn vị phục hồi, tỉ lệ qua cổng của lần hỏi lại; agent chính đọc dịch ngược mọi mục của đơn vị phục hồi nhờ hỏi lại, ngưỡng đã ghi trước: nếu hơn 1/10 đơn vị phục hồi có một mục sai nghĩa thì dừng và báo; (e) kiểm 1.7 trước khi dựng lại: `concept_selection chay` có chạy tăng dần (thêm khoảng mới mà không đổi liên kết cũ, không gọi lại) không; nếu không thì thêm chế độ chỉ-thêm hoặc ghi rõ nhiễu; (f) `run_all` hai chế độ, `--llm replay` giống hệt; cập nhật `PL_SHA16` và băm trong runbook.

**Rủi ro đã biết:** đoạn phản hồi có thể làm LLM đổi cả các mục đã đúng (nên hỏi lại chỉ cho đơn vị đã hỏng, giữ nguyên đơn vị ok); nhiệt độ 0 vẫn không tất định; không có ngưỡng "đạt" cho số đơn vị phục hồi (chỉ báo số).
