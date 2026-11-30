# QUY_UOC v1: làm rõ (không thêm mẫu)

Trạng thái: **ĐÃ DUYỆT ở A78 ("vá A"), nội dung đã chuyển vào `.claude/QUY_UOC.md` mục 4b**; file này giữ lại làm báo cáo quét toàn kho (mục 6 đến 8). Trạng thái cũ: ĐỀ XUẤT, chờ chủ đề tài duyệt một lần (30/11, sau khi advisor rà bộ quy ước). Tài liệu tạm: sau khi duyệt, nội dung chuyển vào `.claude/QUY_UOC.md` (mục làm rõ + dòng lịch sử), thẻ `pattern_selection.md`, prompt và mã; rồi xoá file này. Mọi trích dẫn dưới đây chép từ file gốc; chưa có LLM nào chạy với prompt này.

## 1. Câu dẫn: ai giữ nội dung của nó? (chặn lần thử)
- `QUY_UOC.md` nguyên tắc 1: "Mỗi đơn vị chỉ mã hoá điều chính chữ của nó nói, kể cả câu dẫn và tiêu đề Điều của nó." Đọc theo chữ thì con cái mã hoá lại luật của câu dẫn.
- Dòng Q9: "Câu dẫn thuần, chỉ giới thiệu danh sách → `khong_quy_tac`; nội dung của nó đi vào luật lệ của các điểm con."
- Prompt: "Mẫu câu gán cho đơn vị ([chu]); tiêu đề và câu dẫn là ngữ cảnh của nó". Luật 5 chỉ nói về câu dẫn Q1/Q2 ("có quyền X nhưng phải báo trước như sau:"); không nói về câu dẫn kiểu Q8/Q10 (D18.K3, D49.K1, D42.K1).
- Mâu thuẫn: nguyên tắc 1 và prompt không cùng nói ai giữ nội dung câu dẫn; tiêu chí "riêng chữ câu dẫn điền đủ ô bắt buộc" tôi đưa ra trước đó KHÔNG có trong quy ước.
- **Đề xuất, hai nửa:** (a) một câu dẫn chỉ nhận một mẫu nếu RIÊNG [chu] của nó điền đủ mọi ô bắt buộc; không thì `khong_quy_tac`. (b) một đơn vị con chỉ phát một mục nếu ít nhất một ô BẮT BUỘC lấy từ [chu] của chính nó (ô khác được mượn từ tiêu đề hay câu dẫn). Nửa (b) máy kiểm được vì `nguon` do máy suy: mục không qua thì bị bỏ, ghi lại và đếm thành số đo (kiểm cục bộ trong một đơn vị, không phải heuristic toàn cục).
- [ĐÃ CHẠY, 5 ví dụ tổng hợp của prompt] Nửa (b) trên 5 ví dụ đã duyệt của prompt: cả 5 mục có ô (Q1, Q2, Q4, Q5, Q11) đều qua (Q4: Z từ [chu]; Q11: X, N từ [chu]); ví dụ `khac` không áp dụng. Phụ tác dụng: D35.K1 và D35.K2 cùng ra Q1 cho một quyền; trùng này vô hại.

## 2. Q5 mất cực tính (chặn lần thử)
- `QUY_UOC.md` đầu file: Q5 gồm mặt chữ "chỉ được X khi Y": `cam(A, X) :- not Y`. Thẻ ghi Q5 là `cam(A,X) :- Z`; prompt dùng cùng ô Z cho cả hai dạng.
- Mâu thuẫn: bước lắp luật không phân biệt được `:- Z` với `:- not Z`.
- **Đề xuất:** thêm ô tuỳ chọn riêng `chi_khi` (điều kiện của "chỉ được X khi Y"); logic `cam(A,X) :- Z, not chi_khi`. [ĐÃ CHẠY, 18 văn bản] "chỉ được": BLLĐ 19, nghị định 6, thông tư 2 (VBHN_125 chồng BLLĐ); "chỉ được … khi/nếu": BLLĐ 7, nghị định 3, thông tư 1; ca sống trong lần thử: lời dẫn D25.K1 ("chỉ được thử việc một lần"). Đổi hợp đồng ô sau lần thử là tốn vòng sửa.

## 3. "được" có nhiều nghĩa, v1 chỉ gọi tên "có quyền" (chặn lần thử)
- `PIPELINE_REVIEW.md` mục 2.3: 17/18 lỗi M3 do chưa quyết `duoc`. Q1 trong bảng: "A có quyền X".
- [ĐÃ CHẠY, Chương III, regex] 15 đơn vị chứa "không được", nhiều nghĩa (toàn kho xem mục 6):

| Nghĩa | Ví dụ (chữ thật) | Gán |
|---|---|---|
| cấm | D15.K2, D18.K5, D53.K3-K4, D55.K3, D57.K2 ("Không được phân biệt đối xử…") | Q5 |
| trần số | D29.K1, D48.K1 ("không được quá 30 ngày") | Q11 |
| mất quyền hưởng | D30.K2, D34.K4, D40.K1 ("Không được trợ cấp thôi việc.") | KH (D40.K1 chủ đề tài đã đồng ý ở A70) |
| điều kiện bị động dưới câu dẫn | D35.K2.a-b ("Không được bố trí theo đúng công việc…", "Không được trả đủ lương…"), D41.K1 | Q4 (Z), không phải Q5 |

- **Đề xuất:** thêm một dòng vào quy ước và một dòng vào prompt: "được" quyền hưởng là Q1; "không được" + động từ bị động mô tả tình huống là điều kiện chứ không là Q5; "không được quá N" là Q11.
- Phát hiện kèm theo: từ điển so sánh của Q11 (thẻ) có "không quá" mà KHÔNG có "không được quá", nên D29.K1 và D48.K1 sẽ bị loại ở cổng. **Đề xuất:** thêm "không được quá" vào từ điển (→ `<=`).

## 4. Q9 và `khong_quy_tac` là một (cùng lúc sửa prompt thì gộp)
- Cùng dạng logic `khong_quy_tac`; mã Q9 xuất hiện 0 lần trong 60 dòng đánh mẫu A70.
- **Đề xuất:** bỏ Q9 khỏi các mã LLM được chọn; giữ dòng Q9 trong bảng như chú thích. Miễn cổng phủ số chỉ còn áp cho `khong_quy_tac`.

## 5. Gộp vào cùng đợt
- `khac` nhận `ghi_chu` tuỳ chọn, ngắn, có trần độ dài, chỉ để chủ đề tài duyệt ở đợt thêm mẫu, không dùng để lắp luật (phương án a; đổi từ đề xuất cũ, vì prompt đằng nào cũng đổi và QUY_UOC v1 nói `khac` "kèm ghi chú"; chính trường này biến lần chạy thành một lần quét theo nghĩa).
- Lần thử thêm 2 câu dẫn loại "chỉ giới thiệu danh sách": D49.K1, D42.K1 (khai trước khi chạy), để kiểm mục 1.
- Phiên bản prompt nâng `chon-mau-2` (AGENT_RULES 2.1: mỗi thay đổi một phiên bản kèm diff và lý do viết trước), dù `chon-mau-1` chưa chạy lần nào; sha mới ghi vào sổ.

## 6. Số liệu toàn kho (30/11, `utils/pattern_scan.py`, 18 văn bản, 6.232 đơn vị, regex, nhãn phụ là đoán)
Báo cáo: `docs/run_reports/pattern_selection/pattern_scan_report.txt`; ví dụ có seed: `pattern_scan_examples.tsv`. Cột BLLĐ và VBHN_125 trùng nhau (VBHN_125 là bản hợp nhất), nên đừng cộng hai cột.
- "không được": BLLĐ 58 (46 cấm ứng viên, 7 trần số, 3 mất quyền hưởng, 2 điều kiện bị động?), nghị định 64 (đều "cấm ứng viên" theo regex), thông tư 3.
- Cụm so sánh ngoài từ điển của thẻ, đi với số: "từ N đến M" 295 (nghị định 266), "trở lên/trở xuống" 104 (nghị định 86), "dưới/trên N" 142, "%" 46, "không được quá" 16 (BLLĐ 8), "không vượt quá" 11 (nghị định). Từ điển hiện tại chỉ phủ 397 đơn vị có số. **Mẫu Q11 hiện hẹp hơn kho**: khoảng, "dưới/trên", "trở lên" nằm ngoài (QUY_UOC mục 4 chỉ nói "không quá / tối đa / ít nhất / đúng N"); đây là ứng viên cho đợt thêm mẫu duy nhất, không vá trong đợt làm rõ.
- Cổng phủ số (mọi chữ số phải nằm trong một khoảng): trong số đơn vị có số mà không có cụm so sánh nào, **1.012 đơn vị (BLLĐ 105) chỉ có số trong dẫn chiếu Điều/khoản/điểm, ngày hay số hiệu** (regex đoán). Cổng sẽ loại oan các đơn vị này nếu LLM không đưa dẫn chiếu vào một khoảng. **Đề xuất thêm:** cổng phủ số chỉ kiểm các số nằm NGOÀI dẫn chiếu/ngày/số hiệu (máy che trước). Đây là sửa thẻ, chờ duyệt cùng đợt.
- Câu dẫn kết thúc ":": có từ khoá quyền/nghĩa vụ 205, không có từ khoá ("thuần?") 589; trong nghị định, thuần chiếm 480/594. Từ khoá không có nghĩa là quy tắc đủ.
- Ngoại lệ không có cạnh `exception_of`: "không áp dụng" 8 (BLLĐ 3, nghị định 2, VBHN 3); "trừ/ngoại trừ" 69 đơn vị, trong đó VBHN_125 50 (không có cạnh vì bước 1.5 không chạy ra cạnh cho văn bản này), BLLĐ 7, nghị định 12; regex "trừ" còn lẫn nghĩa không phải ngoại lệ, nên đây là cận trên.
- Cụm giao quyền: bước 1.3 (`delegation_clauses.jsonl`) chỉ có đơn vị BLLĐ (44); ngoài BLLĐ regex tìm thấy 59 đơn vị (nghị định 57, thông tư 2) mà Q7 chưa có nguồn. Với văn bản hướng dẫn Q7 lấy từ bước máy sẽ trống.
- **Quét này KHÔNG phát hiện được:** ai giữ nội dung câu dẫn, cực tính của "chỉ được", nghĩa của "được" (1.374 đơn vị chứa "được"), ô nào được điền đúng. Cái đó chỉ lộ khi chạy bước 1.6 thật. Bảng đóng luôn có phần dư (`khac`, A71).

## 7. Cách phân loại để dừng vòng lặp (advisor, 30/11)
Bộ lọc regex không còn quyết bảng mẫu. Mỗi hạng mục chịu đúng một câu hỏi:
- **(A) vá trong đợt này:** nếu không sửa, đầu ra ĐÚNG của một đơn vị mà một mẫu HIỆN CÓ đã nhận sẽ bị cổng loại hoặc không lắp được.
- **(B) vào `khac` bây giờ:** chưa mẫu nào nhận đơn vị đó; quyết trong đợt thêm mẫu duy nhất, dựa vào đầu ra thật (phần dư `khac` kèm khoảng và ghi chú), không dựa vào regex.

| (A) đợt này | (B) `khac` bây giờ | Ghi SO_LOI, không vá ở đây |
|---|---|---|
| Câu dẫn: nửa (a) và (b) của mục 1 | Khoảng "từ N đến M" (hai số, đổi ô): [ĐÃ CHẠY, 3 ví dụ có seed] chủ yếu là mức tiền phạt theo số người ở nghị định xử phạt (D43.K2.b: "Từ 10.000.000 đồng đến 15.000.000 đồng, khi vi phạm từ 10 người đến dưới 50 người") | 1.3 không có điều khoản giao ngoài BLLĐ: Q7 trống ở văn bản hướng dẫn |
| Q5 ô `chi_khi` | "dưới/trên N" làm giới hạn riêng của quy tắc (cần toán tử `<`, `>` ngoài {<=, >=, =}) | 1.5 chưa có cạnh ngoại lệ cho VBHN_125 |
| Một dòng làm rõ "được" | "%", tiền phạt, công thức | |
| Cổng phủ số che số trong dẫn chiếu Điều/khoản/điểm, ngày, số hiệu (1.2 `refers_to` đã giữ dẫn chiếu nên không mất gì) | | |
| Từ điển Q11 thêm đồng nghĩa của toán tử CÓ SẴN: không được quá, không vượt quá, trở xuống → `<=`; không ít hơn, trở lên → `>=` | | |
| Bỏ Q9 khỏi mã LLM được chọn | | |

Kiểm ví dụ có seed: "dưới/trên N" và "trở lên" trong `pattern_scan_examples.tsv` phần lớn là ĐIỀU KIỆN nằm trong ô Z (D160.K1 "từ 51% trở lên", D154.K4 "dưới 03 tháng", D122.K4.d "nuôi con dưới 12 tháng tuổi"), nên cổng phủ số xử lý được khi số nằm trong khoảng Z; chỉ khi chúng là giới hạn riêng của quy tắc mới thuộc hạng (B). Duyệt xong thì ĐÓNG đợt; phát hiện mới ghi `SO_LOI.md` cho tới khi có đầu ra 1.6 thật.

## 8. Quét theo nghĩa = chạy bước 1.6 (sau lần thử)
Sau lần thử 7 đơn vị: chạy 1.6 một lần trên BLLĐ (KB gốc), rồi trên các văn bản hướng dẫn để kiểm độ phủ (bỏ VBHN_125 vì trùng BLLĐ; muốn lấy 8 Điều lệch thì khử trùng theo chữ). Báo giá và thời gian từ số token thực của lần thử TRƯỚC khi chạy. Phần dư `khac` (khoảng, ghi chú), nhóm theo loại văn bản, là đầu vào cho đợt thêm mẫu duy nhất. Văn bản hướng dẫn không thuộc KB gốc (QD-004) nhưng độ phủ của chúng cần vì C3 trích lại bằng cùng prompt. Sửa lại chỗ tôi nói trước đây: lý do "chỉ chạy Chương III để khỏi đốt vòng sửa" sai, vì mọi lần đổi prompt đều dùng vòng sửa bất kể chạy bao nhiêu đơn vị; chỉ khác tiền và thời gian.

## Chủ đề tài quyết (cho cả đợt)
1. Duyệt danh sách (A) ở mục 7 một lần (các mục 1 đến 4 và cổng phủ số, từ điển Q11) hay gạt từng cái; (B) đi vào `khac`. Chọn `ghi_chu` phương án (a).
2. Đợt làm rõ này CÓ hay KHÔNG tính vào vòng sửa prompt của QD-007 và "một đợt" thêm mẫu của `QUY_UOC.md`. `[ĐỀ XUẤT AGENT]`: KHÔNG tính, vì chưa thấy đầu ra nào nên không thể là chỉnh theo kết quả; quyết định là của chủ đề tài.

## Không đụng ở đợt này (thuộc thẻ A4/A7)
Q8 chỉ có dạng "khái niệm `ket_luan`" (lớp D46.K3); QD-013 (`phai` với `-phai`); phạm vi Q7 (anh em nào thêm `not <nhóm riêng>`); cách so Q11 với Q2 (`QUY_UOC.md` mục 3).
