# Rà soát toàn kho một lượt trước khi đóng băng prompt `chon-mau-3` (30/11)

Chủ đề tài giao (30/11): rà một lượt rồi đóng băng; cái gì thấy rồi thì sửa luôn, cái mới thì ghi cho đợt chỉnh cuối; thêm mẫu khoảng số "từ … đến".
Cách làm: máy đếm theo từng văn bản (`utils/pattern_scan_perdoc.py`, regex, 18 văn bản, 6.232 đơn vị), rồi ba người rà (Opus, chỉ đọc, không gold, không web, không LLM): BLLĐ (đọc 521 đơn vị, 17/17 chương), ba nghị định xử phạt ND_12-2022, ND_28-2020, ND_283-2026 (khoảng 380), 13 văn bản hướng dẫn còn lại (khoảng 490 đọc kỹ, 445 đọc lướt). Advisor điều phối (kế hoạch, duyệt danh sách thay đổi).
**Nhãn:** mọi số đếm là regex hay đọc mã, xấp xỉ, cận trên, KHÔNG phải số đo hay tỉ lệ lỗi. Phần "cổng nhận hay không" của người rà nghĩa là kiểm bằng đầu ra giả, không nói LLM sẽ chọn gì. Không văn bản nào được đo bằng LLM trong lượt rà.
**Chưa rà:** BLLĐ Chương I (15/57 đơn vị), V, XIII, XI thưa; văn bản hướng dẫn nhỏ đọc hết; nghị định xử phạt chỉ đọc các Điều đại diện; phần dư của máy (1.465 đơn vị không từ khoá) chỉ đọc 40 mẫu. Lượt rà chắc chắn chưa đủ (chủ đề tài đã biết).

## Đã sửa ngay (chon-mau-3, QUY_UOC v2; xem `.claude/QUY_UOC.md` mục 4c)
| # | Phát hiện (nguồn) | Sửa |
|---|---|---|
| 1 | Đơn vị con chỉ mang điều kiện Z bị luật 8 và cổng 3b(b) bỏ, câu dẫn giữ quy tắc vô điều kiện: ~56 con BLLĐ (D53.K2/K3, D107.K3 mâu thuẫn D107.K2.c, D36.K1, D122.K4), ~54 ở hướng dẫn (ND_152 D12.K1, D16.K1…) (cả ba người rà) | 3b(b) nhận ô Z, `chi_khi`; luật 8 sửa chữ; test |
| 2 | Từ điển Q11 thiếu biến thể mặt chữ: "tối đa là", "nhiều nhất", "ít nhất là", "tối đa không quá", "không được vượt quá/thấp hơn", "từ … trở lên" ghép hai khoảng (~20-60) | thêm vào `COMPARATORS` và prompt |
| 3 | Khoảng số "từ N đến M" (BLLĐ 12; hướng dẫn 18; ND xử phạt ~200 trong ngữ cảnh phạt tiền) không có chỗ; câu dẫn khung tiền chọn `khong_quy_tac` làm mất khung | mẫu Q12, cổng 3/5/6, ví dụ 6 |
| 4 | ~870 đơn vị con "hành vi vi phạm" dưới câu dẫn "Phạt tiền" (~450 mở bằng "Không") qua cổng như Q5 = ép "phạt" thành "cấm", phủ định hai lần | luật 6: `khac` |
| 5 | "Mẫu số 01/PLI" (67), ngày tháng không có năm (16-19), "năm 2028", số hiệu không năm, "kỳ họp thứ 8" làm cổng 3 ép khoảng rác (~90) | che số mở rộng (hẹp: không che "thứ N" chung) |
| 6 | Q10: ô E chỉ là "sau đây" (D49.K1 3/3 lần t0), trạng thái ngoài danh sách (thu hồi, giải thể, miễn nhiệm…) (~32 + ≤109 regex lỏng) | cổng loại E con trỏ; prompt: danh sách mở |
| 7 | "chỉ được X" không có "khi" bị ép thành Q5 ngược nghĩa (~8); Q8 thiếu "Nhãn: nội dung" (~37); Q2 thiếu "có trách nhiệm" (~71); câu dẫn hỗn hợp "Trách nhiệm của X:" + động từ trần (~11 + ~83) | làm rõ ở prompt |
| 8 | `khong_quy_tac` nhận "liệt kê nội dung" nên nội dung ở con mất (~48 BLLĐ, ~70 hướng dẫn) | bỏ cụm đó; con là cụm từ/hành vi thuộc nội dung: `khac` |
| 9 | Luật 7 im lặng với `khac`; ô chỉ trỏ ("các trường hợp sau đây") được tính là đã điền (~25 câu dẫn) | luật 7 sửa |
| 10 | Ô X của Q11 nuốt "Không" khiến `cum_so_sanh` = "quá" (D25.K1 mọi lần) | prompt: `cum_so_sanh` lấy trọn cụm |

Cố ý KHÔNG đưa vào Q11: "trong thời hạn", "chậm nhất" (regex: 149 đơn vị có chữ số, khoảng 60 = 40% nằm dưới câu dẫn phạt tiền, mô tả vi phạm hay điều kiện; sẽ thành trần giả), "dưới/trên N", "nhiều hơn" (cần toán tử `<`, `>` mà bảng chưa có).

## Để đợt cuối (KHÔNG làm bây giờ; đợt đóng băng này đã spend một vòng sửa trước KB, đợt sau KB vẫn còn)
**Mẫu mới / hợp đồng mới**
- Cấu trúc phạt tiền: hành vi ở con, khung tiền ở cha (~870 con); câu dẫn đảo (tiền ở con, hành vi ở cha: ~20/17/26 câu dẫn, ~300 con); mức phạt theo quy mô; "gấp 02 lần" cho tổ chức; phạt theo % ("0,03%/ngày"); biện pháp khắc phục "Buộc …" (không chủ thể).
- Ngưỡng số làm ĐIỀU KIỆN chứ không phải chuẩn (BLLĐ ~55, hướng dẫn ~54): "từ đủ 12 tháng trở lên", "dưới 12 tháng tuổi".
- Số liệt kê không có chữ so sánh ("Tết Âm lịch: 05 ngày", ~15), "là N"/"thời hiệu 01 năm", số viết bằng chữ ("một lần", "nửa tháng"), tần suất/chu kỳ ("ít nhất 02 năm một lần" đảo chiều toán tử), so với mốc không phải số ("không thấp hơn mức lương tối thiểu"), mức tương đối ("N% so với B").
- Gán loại có điều kiện ("(không) được tính là", ~38), dẫn chiếu thi hành và chọn mức áp dụng (~35), phương án thay thế (~20), bảng/lộ trình chèn trong chữ (~4), hiệu lực/chuyển tiếp/sửa đổi (E là ngày, ~110), định nghĩa "N có thể", quyền ngầm ("có thể", "có thẩm quyền"), thủ tục thức kể, nghĩa vụ bị động không chủ thể (~19), "không phải Y" không có Z (Q4 đòi Z), đơn vị ≥3 câu và vượt trần 4 mục.
- Toán tử chặt `<`, `>` ("dưới", "trên", "nhiều hơn", "chưa đủ").
**Cổng**
- (BLLĐ 30/11, SO_LOI L-021) Đầu ra JSON hợp lệ rồi dư `}`/`]}` hay object thứ hai (phân tích ở L-021): 7/954 lô ở t0 lặp lại khi hỏi lại. Chủ đề tài quyết có cho máy parse object đầu tiên không; cái giá: nới cổng hình dạng (nhận đầu ra model viết sai), lợi: lấy lại ~0,7% đơn vị.
- Cổng 3 chạy trước 3b: số được một mục "phủ" rồi mục đó bị 3b bỏ thì số mất mà không báo (có thể gây `bo_het`).
- Số ở [cau_dan] không bao giờ bị kiểm.
**Parse** (báo bước parse, không thuộc 1.6)
- Tiêu đề dính chữ qua xuống dòng ("Biện pháp khắc phục hậu quả" ND_12 D8.K4: ~46); tên Chương viết hoa và khối ký tên lọt vào [chu] (TT_09 D2.K3, ND_135 D9, ND_219 D36.K1…); khoản-tiêu-đề không có ":" nên không nhận là câu dẫn (~21 ND_219, ND_283 D13.K7); chữ được sửa ở `parse_payloads` (ND_70, 22 khối) bước 1.6 không đọc.
**Yêu cầu cho thẻ A4 (lắp luật)**
- Câu dẫn cộng các con chỉ mang Z phải biên dịch thành điều kiện hợp (hoặc), không để câu dẫn đứng thành quy tắc vô điều kiện (G1 phụ thuộc điều này).
- Bước 1.5 có tạo cạnh Q6 cho câu dẫn "trừ các trường hợp sau:" (ND_145 D8.K1) hay không (nghi mã hoá hai lần): chưa kiểm.

## Lần thử `chon-mau-3` (30/11, `temperature = 0`, qua `sandbox_api`, 17 đơn vị; CHỈ số cổng, KHÔNG kiểm nghĩa, một lần chạy)
Đơn vị: 7 BLLĐ cũ (D16.K2, D25.K1, D35.K1, D35.K2.a, D50, D49.K1, D42.K1), D23.K3 và D43.K2.b cũ, cộng D53.K3.a, D107.K3.a, D46.K1 (BLLĐ), ND_145 D4.K2, ND_12 D7.K1, D7.K1.a, D7.K1.b, D22.K2.
Kết quả cổng: 16/17 `ok`, 0 `tu_choi`, 1 `co_lap` (BLLĐ D46.K1: ô Z của Q4 hết chữ sau khi cắt Q6/Q7), 0 `bo_het`; D107.K3.a có 2 mục bị 3b bỏ. Mã chọn: D43.K2.b = Q12; ND_12 D7.K1 = Q12, hai con D7.K1.a và D7.K1.b = `khac`; D22.K2 = Q12+Q11; D25.K1 = Q11 (không còn Q5 thừa); D49.K1 vẫn Q10, D50 vẫn Q1+Q10. Không tính được tỉ lệ cổng toàn kho từ 17 đơn vị chọn có chủ ý.
