# Lần thử chon-mau-2 (A78): 9 đơn vị, deepseek-v4.1-flash qua ckey, `[ĐÃ CHẠY]` 30/11

Mỗi mục: chữ đơn vị, các mục LLM chọn (đã cắt Q6/Q7 nếu có) với chữ từng ô, mục bị bỏ theo luật sở hữu, cảnh báo. Đây là hình dạng đã qua cổng, KHÔNG phải xác nhận đúng nghĩa; chủ đề tài đọc.

**Số đo lượt gọi** (`[ĐÃ CHẠY, 9 lượt]`, log `sandbox_api`; model trả về `deepseek-v4.1-flash` ở cả 9 lượt, không dùng tuyến dự phòng): mỗi lượt khoảng 2 giây; token vào 1.796 đến 2.147 (hầu hết là chữ prompt, đơn vị chỉ thêm vài chục đến vài trăm), token ra 19 đến 78; không lượt nào cụt; 7 lượt BLLĐ chạy song song 4 mất 16 giây. Cổng: 9/9 qua, trượt 0%; 1 mục bị bỏ theo luật sở hữu (D35.K2.a, Q1 bị bỏ vì không ô bắt buộc nào từ [chu]); cắt Q6 chạy đúng ở D35.K2.a (Z [36,71] còn [36,59], bỏ "trừ trường hợp quy định tại Điều 29 của Bộ luật này").

**Điều đọc được nhưng KHÔNG sửa (giao thức A78, ghi `SO_LOI.md`):** D25.K1: ô X của Q11 là "Không" (chữ "Thời gian thử việc" ở tiêu đề mới đúng); D50: ô E của Q10 là "quyền tuyên" (rác) và X của Q1 chứa "quyền"; ND_283 D43.K2.b: một khoảng `khac` kết thúc sớm một âm tiết ("người lao" thiếu "động;"), có thể là lỗi lệch một; D42.K1, D49.K1, ND_145 D23.K3 ra `khong_quy_tac` như luật 7 dạy.

### BLLD_45-2019.D16.K2  [ok]
- mục: [{"mau": "Q2", "o": {"A": [[14, 16]], "Y": [[18, 29], [30, 80]]}}]
- chữ ô: [{"mau": "Q2", "o": {"A": ["Người lao động"], "Y": ["cung cấp thông tin trung thực cho người sử dụng lao động", "về họ tên, ngày tháng năm sinh, giới tính, nơi cư trú, trình độ học vấn, trình độ kỹ năng nghề, xác nhận tình trạng sức khỏe và vấn đề khác liên quan trực tiếp đến việc giao kết hợp đồng lao động mà người sử dụng lao động yêu cầu"]}}]

### BLLD_45-2019.D25.K1  [ok]
- mục: [{"mau": "Q11", "o": {"X": [[46, 46]], "cum_so_sanh": [[46, 47]], "N": [[48, 48]], "don_vi": [[49, 49]], "T": [[50, 84]]}}]
- chữ ô: [{"mau": "Q11", "o": {"X": ["Không"], "cum_so_sanh": ["Không quá"], "N": ["180"], "don_vi": ["ngày"], "T": ["đối với công việc của người quản lý doanh nghiệp theo quy định của Luật Doanh nghiệp, Luật Quản lý, sử dụng vốn nhà nước đầu tư vào sản xuất, kinh doanh tại doanh nghiệp"]}, "op": "<=", "N": "180"}]

### BLLD_45-2019.D35.K1  [ok]
- mục: [{"mau": "Q1", "o": {"A": [[14, 16]], "X": [[19, 26]]}}, {"mau": "Q2", "o": {"A": [[14, 16]], "Y": [[28, 36]], "X": [[19, 26]]}}]
- chữ ô: [{"mau": "Q1", "o": {"A": ["Người lao động"], "X": ["đơn phương chấm dứt hợp đồng lao động"]}}, {"mau": "Q2", "o": {"A": ["Người lao động"], "Y": ["phải báo trước cho người sử dụng lao động"], "X": ["đơn phương chấm dứt hợp đồng lao động"]}}]

### BLLD_45-2019.D35.K2.a  [ok]
- mục: [{"mau": "Q4", "o": {"A": [[14, 16]], "Y": [[29, 30]], "Z": [[36, 59]]}}]
- chữ ô: [{"mau": "Q4", "o": {"A": ["Người lao động"], "Y": ["báo trước"], "Z": ["Không được bố trí theo đúng công việc, địa điểm làm việc hoặc không được bảo đảm điều kiện làm việc theo thỏa thuận"]}}]
- mục bị bỏ: [{"muc": 1, "mau": "Q1", "ly_do": "b", "chu_thich": "không có ô bắt buộc (hay khoảng khac) nào trong [chu]"}]
- đã cắt Q6/Q7: [{"muc": 0, "o": "Z", "truoc": [36, 71], "sau": [[36, 59]]}]

### BLLD_45-2019.D42.K1  [ok]
- mục: [{"mau": "khong_quy_tac"}]
- chữ ô: [{"mau": "khong_quy_tac"}]

### BLLD_45-2019.D49.K1  [ok]
- mục: [{"mau": "khong_quy_tac"}]
- chữ ô: [{"mau": "khong_quy_tac"}]

### BLLD_45-2019.D50  [ok]
- mục: [{"mau": "Q1", "o": {"A": [[11, 14]], "X": [[16, 24]]}}, {"mau": "Q10", "o": {"D": [[19, 22]], "S": [[23, 24]], "E": [[16, 17]]}}]
- chữ ô: [{"mau": "Q1", "o": {"A": ["Tòa án nhân dân"], "X": ["quyền tuyên bố hợp đồng lao động vô hiệu"]}}, {"mau": "Q10", "o": {"D": ["hợp đồng lao động"], "S": ["vô hiệu"], "E": ["quyền tuyên"]}}]

### ND_145-2020.D23.K3  [ok]
- mục: [{"mau": "khong_quy_tac"}]
- chữ ô: [{"mau": "khong_quy_tac"}]

### ND_283-2026.D43.K2.b  [ok]
- mục: [{"mau": "khac", "khoang": [[12, 27], [28, 48], [49, 71], [72, 115], [116, 148], [149, 154], [155, 165]], "ghi_chu": "cấu trúc phạt tiền theo hành vi và số người, không mẫu nào đủ"}]
- chữ ô: [{"mau": "khac", "khoang": ["Phạt tiền đối với người sử dụng lao động khi có một trong các hành vi", "không đăng ký hoặc đăng ký không đầy đủ số người phải tham gia bảo hiểm xã hội bắt buộc trong", "thời hạn 60 ngày kể từ ngày hết thời hạn quy định tại khoản 1 Điều 28 của Luật Bảo hiểm xã hội", "không đăng ký hoặc đăng ký không đầy đủ số người phải tham gia bảo hiểm xã hội bắt buộc sau thời hạn 60 ngày kể từ ngày hết thời hạn quy định tại khoản 1 Điều 28 của Luật Bảo hiểm xã hội", "nhưng thuộc trường hợp pháp luật quy định không bị coi là trốn đóng bảo hiểm xã hội bắt buộc theo quy định của pháp luật, theo một trong các mức sau đây", "Từ 10.000.000 đồng đến 15.000.000 đồng", "khi vi phạm từ 10 người đến dưới 50 người lao"], "ghi_chu": "cấu trúc phạt tiền theo hành vi và số người, không mẫu nào đủ"}]
