# Thử nghiệm thăm dò của agent chính (06/12/2026)

Phạm vi: BLLĐ 45/2019 (220 Điều), 110 câu dev; TEST không đọc, không chạy. Model `deepseek-v4.1-flash` qua ckey, nhiệt độ 0. Script ở `pilot_scripts/` (đường dẫn gold đã thay bằng `<GOLD_DEV_DIR>`; chạy bằng python 3.12, không dùng cờ -I vì import cạnh). Mọi số là `[ĐÃ CHẠY]`, một hoặc hai lần chạy, nhiễu cỡ ±2 câu. Dev đã bị agent nhìn, nên đây là số thăm dò, không phải bằng chứng nghiệm thu. Nhãn so theo `nhan_neu_ap_BLLD2019` (bộ chấm mặc định).

## T1. Lấy đơn vị luật (BM25 thư viện chuẩn, truy vấn = tình huống + mệnh đề) — chấm lại theo bộ nhãn BLLĐ 2019 (mẫu số 91 câu có căn cứ gold BLLĐ)
Điều chứa ĐỦ mọi căn cứ trong top-1/3/5/10/20 = 48/65/71/75/78 trên 91 (53%/71%/78%/82%/86%); ít nhất một căn cứ: 64/78/80/84/86. Mức Khoản (đủ mọi căn cứ): 40/50/56/62/67. (Số cũ 57/68 dùng bộ nhãn theo luật tại ngày hỏi, mẫu số khác: bỏ.)

## T2. LLM nền (hai lần chạy mỗi chế độ) — ĐÃ CHẤM LẠI bằng MỘT bộ nhãn (BLLĐ 2019: `nhan_neu_ap_BLLD2019`, `can_cu_BLLD2019_tuong_ung`, `pham_vi_neu_ap_BLLD2019`)
(Bản trước trộn nhãn theo luật tại ngày hỏi với nhãn BLLĐ 2019; số cũ "43 câu ngoài kho" thuộc bộ nhãn kia. Dưới bộ BLLĐ 2019: chỉ BLLĐ 81, ngoài kho 20, cần văn bản hướng dẫn 9; căn cứ gold rỗng 19; có căn cứ 91; nhãn sai 59, đúng 47, không đủ 4.)
- Đóng sách: nhãn 97 và 96/110 (chỉ BLLĐ 73/81 và 72/81; ngoài kho 16/20); trích đủ Điều gold 53-54/91; nhãn+trích 45.
- RAG top-3 Điều BM25: nhãn 94 và 95/110 (chỉ BLLĐ 76-77/81; ngoài kho 11/20; cần văn bản 7/9); trích đủ 67-68/91; nhãn+trích 62-63.
- RAG sai cả hai lần: 15 câu (9 ngoài kho, 4 chỉ BLLĐ, 2 cần văn bản; 12 thuộc luật hiệu lực "BLLĐ 2019", 3 thuộc "BLLĐ 2012"). Hằng "luôn sai" 59/110. Đóng sách nhỉnh hơn RAG ở NHÃN (lời dặn "chỉ dựa vào luật cung cấp" làm RAG mất ở nhóm ngoài kho); RAG hơn rõ ở TRÍCH DẪN.
- Đồng ý giữa các nhánh (kiểm chứng rẻ, tính theo bộ nhãn cũ nhan_dung, chưa chấm lại): RAG lần 1 với RAG lần 2 đồng ý 108/110; RAG với đóng sách đồng ý 92/110, đúng 88 (96%).
- Pipeline hiện tại cùng thước (chan_doan_dev lần 1, câu chưa trả lời tính sai): nhãn đúng 12/110, nhãn + căn cứ đủ Điều 8/110.
- Ngày hỏi: 2019 13, 2020 16, 2021 19, 2022 14, 2023 18, 2024 21, 2025 3, 2026 6; 29 câu thuộc luật hiệu lực BLLĐ 2012 nhưng chấm theo nhãn BLLĐ 2019 (nhãn đổi ở 2 câu, căn cứ đổi ở 23).

## T3. Trích quy phạm theo vai trên cả 220 Điều (một lời gọi mỗi Điều, không câu dẫn tách riêng)
Lược đồ: quy phạm {nguon, loai, chu_the, hanh_vi, dieu_kien (nhóm tất cả/một trong), ngoai_le, dong, so}. Kết quả: 220/220 JSON hợp lệ, không cụt; 817 quy phạm (trung vị 3 mỗi Điều, tối đa 16); 1.937 khoảng chữ, 1.887 khớp nguyên văn (97,4%) chưa có vòng sửa; 306 quy phạm có điều kiện, 37 có ngoại lệ, 155 có số, 44 cờ "đóng". Độ phủ ký tự của các khoảng chữ: trung vị 82%, p10 46%; 172/220 Điều phủ ≥ 70%. Chưa đo: đúng nghĩa của từng quy phạm (cần người đọc mẫu), cờ "dong" đúng hay sai.
Lỗi thấy khi đọc mẫu: Điều 125 khi chưa đưa chữ của Điều (câu dẫn nằm ở nút Điều) làm mất câu dẫn: đã sửa trong script; lần đầu "hanh_vi" lẫn điều kiện kích hoạt.

## T4. Đánh giá có cấu trúc: LLM chọn quy phạm + phán điều kiện, máy tính kết luận
Máy: nhóm "tất cả/một trong", ngoại lệ chặn (NAF: ngoại lệ không rõ coi như không kích hoạt), so số bằng phép so (đơn vị phải khớp), kết luận đúng/sai/không đủ căn cứ theo cực; điều kiện không rõ thì không kết luận (nhường RAG). Hai bản lời nhắc cho bước cực (khang_dinh), chạy một lần mỗi bản (đã sửa lời nhắc đúng một lần sau khi thấy lỗi).
- Oracle đơn vị gold (91 câu có Điều gold BLLĐ): phủ 66-71, symbolic đúng 52/66 (79%) bản 1 và 46/71 (65%) bản 2; RAG trên đúng tập đó 60 và 65 (91%).
- BM25 top-3 (110 câu): phủ 57-62; symbolic đúng 44/57 (77%) và 39/62 (63%); RAG cùng tập 52 và 57.
- ĐÍNH CHÍNH (advisor soát): con số "trần 89-92% nếu cực hoàn hảo" ở bản trước KHÔNG hợp lệ: script đếm một câu là đúng nếu BẤT KỲ cực nào cho ra nhãn gold; vì gần như mọi nhãn là nhị phân nên nó chỉ đo "máy ra được kết luận xác định", không đo chất lượng phán điều kiện. Trần thật CHƯA ĐO [CHƯA ĐO]; cách đo: một người/agent không thấy gold gán cực cho từng mệnh đề, rồi tính lại.
- Bước cực KHÔNG ổn định: bản 1 chọn "khong" 56/91; bản 2 chọn "khong" 14/91; hai bản trùng cực chỉ 41/91 (đúng 90% trên tập trùng, phủ 45%). Cực bằng regex phủ định: 59-62% đúng, tệ hơn.
- Đối chiếu symbolic với RAG: tập ĐỒNG Ý (oracle 43-50 câu; BM25 36-43 câu trên 110): đúng 95-98%; tập BẤT ĐỒNG: RAG đúng 75-85%, symbolic đúng 3-4 câu. NHƯNG kiểm chứng rẻ RAG-đồng-ý-đóng-sách cho 96% đúng ở độ phủ 84%, tốt hơn. Kết luận: trên dev, tầng symbolic hiện KHÔNG thêm độ tin cậy nhãn so với một đối chiếu LLM rẻ.
- Trích dẫn của nhánh symbolic (đo ở mức Khoản, chặt hơn mức Điều của RAG; quy phạm được chọn là chỗ trích): trên cùng tập symbolic trả lời và có căn cứ gold: BM25 n=56: symbolic nhãn đúng 44, nhãn+trích 34; RAG nhãn đúng 52, nhãn+trích 44. Oracle n=66: symbolic 52 và 37; RAG 60 và 46. Symbolic không thắng RAG ở trích dẫn (mỗi câu chỉ một quy phạm, trong khi gold thường cần từ hai đơn vị).
- Đọc 8 ca sai của bản 1: 6 là đảo cực; 1 chọn nhầm quy phạm (câu định nghĩa); 1 số trong tình huống không có ở mệnh đề.

## Hạn chế
Một lần chạy mỗi biến thể, dev đã bị nhìn, hai bản lời nhắc, không có người đọc kiểm nghĩa quy phạm, không đo trích dẫn của nhánh symbolic, nhánh RAG dùng top-3 Điều thô không có lọc ngày. "Đóng sách" có thể hưởng lợi từ việc model đã thấy các trang tư vấn nguồn của gold (chưa kiểm).

## T5. Thử "sửa đổi giả định" (16 câu, 8 ngưỡng số, không dính ký ức mô hình)
Sửa chữ của 6 Điều (D25 hai ngưỡng, D35 hai ngưỡng, D123, D113, D98, D125) sang giá trị chưa từng có trong luật thật; mỗi ngưỡng hai câu (một câu đảo nhãn so với luật gốc, một câu đối chứng), nhãn mong đợi tính tay theo luật SAU sửa đổi, 8 sửa chặt lại và 8 nới ra. Câu và nhãn do agent viết (chưa có người ngoài duyệt). `cf_items.py`, `cf_run.py`, `cf_struct.py`. Một lần chạy, nhiễu lớn vì n=16.
- Đóng sách: đúng theo luật mới 11/16 (khớp luật cũ 9): gần như đoán.
- RAG trên văn bản CŨ: đúng theo luật mới 7/16, khớp luật cũ 15/16: mô hình bám ngữ cảnh, không dùng ký ức.
- RAG trên văn bản ĐÃ SỬA (chỉ mục BM25 vá lại): đúng theo luật mới 14/16.
- Nhánh có cấu trúc (CHỈ trích xuất lại 6 Điều bị sửa, các Điều khác giữ nguyên; đánh giá bằng máy): phủ 14/16; bản cực 1 đúng 4/14; bản cực 2 đúng 10/14; RAG đã sửa trên cùng tập 12/14. Quan sát: trích xuất lại D25 gộp 4 khoản vào MỘT quy phạm (không phân biệt được ngưỡng theo chức danh) nên hai câu D25 không phủ.
- Kết luận thăm dò: trên ngưỡng số đơn lẻ, LLM đọc văn bản đã cập nhật đủ tốt (14/16); tầng đánh giá có cấu trúc hiện tại KHÔNG thắng, và tính "dựng lại 6 Điều" chỉ chứng minh cập nhật cục bộ chạy được, chưa chứng minh lợi thế đúng sai. Văn liệu nói symbolic thắng ở nhiễu loạn số với mô hình yếu hơn / nhiều bước; thử này chỉ một ngưỡng mỗi câu, một mô hình rẻ, n=16: không đủ để bác hay xác nhận.
