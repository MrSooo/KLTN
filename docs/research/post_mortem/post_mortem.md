# Post-mortem: hai hướng dựng KB BLLĐ đi vào ngõ cụt

Viết 06/12/2026. Tôi chỉ đọc tài liệu trong repo, không chạy lại gì và không đọc gold.

**Cách ghi nhãn:**
- `[ĐÃ CHẠY]`: tài liệu nguồn có ghi lệnh và số. Tôi chỉ chép lại số đó, nên ghi "theo" kèm nguồn.
- `[ĐỌC MÃ/TÀI LIỆU]`: tôi tự đọc tài liệu hoặc mã. Tôi ghi kèm file:dòng, trong đó `D:` là viết tắt của `docs/decisions.md:`.
- `(phán đoán LLM)`: con số do người đọc Opus đưa ra. Nó không phải số đo.

**Hai hướng đã thử:**
- **Hướng 1:** tách mệnh đề, đặt tên vị từ, rồi dựng quy tắc. Kết quả 13–18/34 trên bộ 34 câu do LLM soạn [ĐỌC MÃ/TÀI LIỆU] PIPELINE_REVIEW.md:7,72.
- **Hướng 2:** QUY_UOC, các bước 1.6–1.9, rồi B1–B3. Số "đúng có căn cứ" trên dev đi 9 → 12 → 13/110 [ĐÃ CHẠY, theo D:1205, 1228, 1257].
- Hai thang không so được với nhau: khác bộ câu, khác cách chấm, và bộ 34 câu do LLM soạn (PIPELINE_REVIEW.md:24).

## (a) Tính chất cấu trúc chung

Các giả thuyết dưới đây xếp theo sức nặng của bằng chứng, mạnh trước.

1. **Độ phủ biểu diễn: bằng chứng mạnh nhất.**
   - [ĐỌC MÃ/TÀI LIỆU] D:1246, 1251; status.md:21 (phán đoán LLM): khoảng 61–67/110 câu thua vì KB không chứa, hoặc không biểu diễn được, điều câu hỏi cần.
   - [ĐÃ CHẠY, theo D:1224] Trong 1070 mục của các đơn vị ok có `khac` 361 và `khong_quy_tac` 110, tức khoảng 44%.
   - [ĐỌC MÃ/TÀI LIỆU] D:1255: phần `khac` thuần chủ yếu là định nghĩa và danh sách (152), cùng danh từ trần (139).
   - Kappa 0,78 và 0,84 chỉ đo mức hai Opus đồng ý với nhau, không đo độ đúng (D:1246, 1251).

2. **Hình thức hoá cả bộ luật trước khi biết câu hỏi cần gì: bằng chứng mạnh.**
   - [ĐÃ CHẠY, theo D:1244] Vòng sửa áp cho cả KB chỉ chạm đơn vị quyết định của 7/110 câu dev.
   - [ĐÃ CHẠY, theo D:1257] QUY_UOC v3 chạy lại 136 đơn vị cộng 657 lời gọi 1.7, nhưng chỉ được +1 câu.
   - [ĐỌC MÃ/TÀI LIỆU] D:917, 944: cổng X = 80% (A67/A70) đo trên đơn vị Chương III rút ngẫu nhiên, không đo trên các đơn vị mà câu hỏi trích.
   - Đây một phần là **hệ quả của chính sách giữ kín gold** chứ không do tình cờ về thời điểm. Bộ câu hỏi đã có từ 30/11 nhưng bị cố ý giấu khỏi agent (D:1033; QD-009).

3. **Lỗi lan truyền qua chuỗi dài: có, và thấy rõ cơ chế.** [ĐỌC MÃ/TÀI LIỆU]
   - Lỗi khoảng chữ của 1.6 đi nguyên vào luật 1.8 (SO_LOI L-026, L-027).
   - 1.8 bị đóng băng khi đã biết ít nhất 21/572 luật hỏng (D:1088).
   - Cả 14 lỗi K2 đều sinh ra ở 1.6 (D:1246, phán đoán LLM).
   - Phễu [ĐÃ CHẠY, theo D:1229]: trong 85 câu, chỉ 21 tới được đơn vị gold.

4. **Khớp ứng viên theo từ vựng và phân mảnh khái niệm: cơ chế có thật nhưng ít khi là nguyên nhân chính.** [ĐỌC MÃ/TÀI LIỆU]
   - Embedding cho độ giống 0,79 giữa NLĐ và NSDLĐ, hai vai ngược nhau (D:1061).
   - Số cặp nối xuyên Điều giảm từ 48 còn 21 (D:1073).
   - 409/531 hành vi chỉ xuất hiện ở một Điều (SO_LOI L-028).
   - Nhưng K3 (phân mảnh) chỉ có 1 câu (D:1242), và F1b (thiếu ứng viên thật) chỉ 5–6 câu [ĐÃ CHẠY, theo D:1250]. Nút này từng bị đánh giá quá cao (xem b1).

5. **Thế giới đóng và phủ định: có thật nhưng hiện nhỏ.** [ĐỌC MÃ/TÀI LIỆU]
   - Cả 17 câu "chưa đủ căn cứ" đều có B1b `dung=[]` (D:1242).
   - Lever "luật không nói X" chỉ còn khoảng 2 câu dư địa (D:1253).
   - P4 trả lời 12 câu: 4 đúng nhãn, trong đó chỉ 1 đúng lý do (D:1251).

6. **Baseline "LLM đọc thẳng điều luật (truy xuất đúng hoặc gold) rồi trả lời": [CHƯA ĐO].**
   - Tôi grep decisions, status, design, run_reports và `.claude/` mà không thấy lần chạy nào như vậy.
   - Khoảng trống này nằm đúng chỗ lõi của luận văn: chưa ai biết s(CASP) thêm được gì so với một LLM đơn thuần (PIPELINE_REVIEW.md:15).
   - **Lớp đa số** [ĐỌC MÃ/TÀI LIỆU]:
     - Dev có 47 câu nhãn đúng, 59 sai, 4 không đủ căn cứ (D:1206). Luôn đáp "sai" sẽ được 59/110 = 54% điểm nghiêm, so với 12–19/110 của hệ thống (D:1228, 1257).
     - Nếu chỉ tính các câu hệ thống đã trả lời thì nó đúng 41–47%, vẫn dưới mức hằng 54% (D:1240). Con số này chỉ được nhắc lúc chẩn đoán, chưa bao giờ được ghi làm mốc.
   - **Oracle KB:**
     - A64 M1 (gold KB, gold dịch) đạt 16/16; M2 đạt 14/15/13 (D:839).
     - Cả hai chạy trên lát 16 câu do LLM viết, lát này đã bị bỏ (D:856).
     - Bản "B2 lý tưởng với B1 viết tay" chưa làm (status.md:14).

## (b) Lỗi đo lường

Tất cả các mục dưới đây đều ở mức [ĐỌC MÃ/TÀI LIỆU].

1. **Đổi định nghĩa chỉ số làm lạc cả một vòng (A99 → A100).**
   - S1a hai chiều ra 6, nên kết luận "KB không phải nút thắt" (D:1228). Vòng 2 vì thế nhắm vào B1 và không thu được gì (D:1235).
   - S1a một chiều thật ra là 24–29/91 (D:1243, 1250).
   - Bị che: nút thắt thật là KB thiếu mệnh đề.

2. **Bảng điểm không có dòng hằng số.**
   - Việc đổi số chính sang "đúng có căn cứ" ở A96 là hợp lệ, vì có ghi trước (D:1198; AGENT_RULES 6.1).
   - Chỗ hụt là không in kèm dòng "luôn đáp sai". Thước mới chấm 0 cho mọi câu không có căn cứ, nên không thấy được nhãn của hệ thống kém hơn một hằng số.
   - Khớp tiền tố hai chiều có thể tính cả ca đúng nhãn mà sai lý do. Phần này [CHƯA ĐO]; D:1242 (phán đoán LLM) đếm được 5 câu "đúng tình cờ".

3. **Đo một lần, nhiễu ±2, và chưa đo nhiễu khi dựng lại KB.**
   - A99 bỏ việc chạy ba lần (D:1220).
   - A94 có 6/110 câu đổi nhãn giữa các lần chạy (D:1183).
   - Chỉ đổi K_X mà số câu trả lời đã đi từ 41 xuống 37 (D:1232).
   - Nhiễu khi dựng lại KB chưa đo, nhưng ±2 vẫn được dùng làm ngưỡng (D:1257).
   - Bị che: không quy được 9 → 12 → 13 cho sửa nào.

4. **Đổi nhiều thứ trong một lần đo.**
   - Gói A63 (PIPELINE_REVIEW.md:58).
   - `chon-mau-3` (D:1035).
   - Vòng 1 có hơn 8 sửa, cộng 1.7 chạy lại 742 lời gọi (status.md:54–55).
   - A101 lẫn với 657 lời gọi 1.7 chạy lại (D:1257).

5. **LLM làm thước, người duyệt không sửa dòng nào.**
   - A70 sửa 0/69 dòng (D:941); A80 sửa 0/48 (D:1071); A82 nhận cả 45 nhãn (D:1087).
   - X = 80,0% có khoảng tin cậy 68–89%, trùm qua ngưỡng 80% (D:944), vậy mà QD-011 (a) vẫn dựa vào nó.

6. **Cổng hình dạng được báo như kiểm đúng.**
   - Số lỗi cổng đi 26 → 45 → 15 → 51 (PIPELINE_REVIEW.md:30).
   - A64: 0 lỗi cổng nhưng chỉ 34/69 khớp nghĩa (D:839).
   - Gọi lại 1.6: 12/50 qua cổng, trong đó khoảng 3 là rác (D:1254).

7. **Dev bị nhiễm.** A95 và A100 cho agent đọc dev kèm chữ thật (D:1193, 1241). Từ đó điểm dev không còn chứng minh được cải thiện.

8. **Đọc sai cột.** Một bullet ngày 03/12 trong A100 ghi "30 câu" và "trần ≈ 50/110". Bullet đó bị thay ở D:1253 (04/12, đính chính ở status.md:8). Bị che: lever đó thật ra chỉ còn khoảng 2 câu dư địa.

9. **Số hạ tầng sai mà không kiểm lại.** Con số "35–50 giây mỗi truy vấn" không tái hiện được, nhưng đã dẫn tới quyết định cắt lát (SO_LOI L-029; D:1106).

10. **Sửa theo từng ca.**
    - "Mẫu khac" được chọn từ chẩn đoán trên dev, lệch luật 8.3 (D:1221).
    - Hướng 1 có khoảng 30 vòng vá, mỗi vòng nhắm vào lỗi do vòng trước sinh ra (PIPELINE_REVIEW.md:30).

## (c) Kiểm rẻ, viết thành luật làm việc [ĐỀ XUẤT]

Các kiểm cần đơn vị gold (c1, c2) do chủ đề tài chạy, qua script chỉ in số tổng (kiểu `question_answering_score.py`), để không phạm QD-009.

1. **Ghi bậc thang baseline trước khi dựng.**
   - Các bậc: lớp đa số; LLM đọc điều luật gold; LLM đọc kết quả truy xuất BM25; gold KB cộng B1 viết tay.
   - Mọi bảng điểm in kèm các dòng này.
   - Bắt được: (a6), (b2).
2. **Ngày đầu chạy oracle một chiều:** "đơn vị gold có mệnh đề tại nó hay dưới nó không". Bắt được: (b1).
3. **Đo độ phủ biểu diễn trên đơn vị mà câu hỏi của bộ c4 trích,** không trên đơn vị rút ngẫu nhiên. Ghi trước ngưỡng dừng ở cấp câu. Bắt được: (a1), (a2), trước khi dựng 954 đơn vị.
4. **Thử đầu cuối trên khoảng 20 câu trước khi chạy cả kho.**
   - Câu do chủ đề tài tự viết, không thuộc gold, không lấy từ web (AGENT_RULES 8.4).
   - Bắt được: (a2).
5. **Đo nhiễu, gồm cả nhiễu khi dựng lại KB, trước khi đặt ngưỡng giữ hay hoàn.** Bắt được: (b3).
6. **Định nghĩa chỉ số mới thì thêm cột, không thay cột cũ.** Bắt được: (b1).
7. **Mỗi lần đo chỉ đổi một thứ.** Chạy lại một bước LLM cũng tính là một thay đổi. Bắt được: (b4).
8. **Ghi số dòng người duyệt đã sửa.** Nếu 0 dòng thì ghi "không độc lập". Bắt được: (b5).
9. **Không nhập đầu ra đã qua cổng khi chưa đọc một mẫu có seed.** Bắt được: (b6).
10. **Trước khi ghi một cận trên hay một số hạ tầng, tính lại bằng script từ cột gốc.** Bắt được: (b8), (b9).
11. **Tách riêng một phần dev cho chẩn đoán; phần còn lại không ai đọc.** Bắt được: (b7).

## Điều tôi không chắc
- Con số 65/110 và các nhóm K1/K2/R1 đều là phán đoán của Opus. Ranh giới K1/R1 có thể đổi (D:1246).
- Tôi không biết trong 9–13 câu "đúng có căn cứ" có bao nhiêu câu sai lý do.
- (a2) có thể chỉ là hệ quả của (a1).
- Có xung đột giữa việc giữ gold kín (QD-009) và việc phân tích nhu cầu theo câu hỏi. Bộ c4 chỉ giải được xung đột này nếu nó đại diện được cho gold, và điều đó [CHƯA ĐO].

## Phần KHÔNG nên khái quát hoá
- Chỉ có một model là `deepseek-v4.1-flash`, chạy qua tuyến ckey không ổn định và trộn tuyến (PIPELINE_REVIEW.md:65; D:788–827).
- Máy chạy có lỗi RAM (D:1048–1050).
- Chỉ 110 câu, một bộ luật, một người viết gold.
- Nhận định "s(CASP) chậm" là sai (SO_LOI L-029).
- Nhận định "B1 là nút thắt" là ảo ảnh do thước đo (xem b1).
- Thất bại ở đây là thất bại của cách dựng KB toàn cục trước khi biết câu hỏi. Nó không chứng minh hướng neural-symbolic nói chung là sai.
