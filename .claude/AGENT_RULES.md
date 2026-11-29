# Luật làm việc cho agent trong dự án KB Bộ luật Lao động

Đọc hết file này và `PIPELINE_REVIEW.md` trước khi làm bất cứ việc gì. Ở đầu mỗi phiên, tóm tắt lại các luật này trong 5 dòng, rồi nêu việc định làm và chờ chủ đề tài đồng ý.

Bối cảnh: dự án đã qua gần 30 vòng sửa mà kết quả không tốt lên. Lý do là cách làm việc, không phải thiếu sửa. `PIPELINE_REVIEW.md` ghi chi tiết. Các luật dưới đây có để ngăn đúng những lỗi đó lặp lại. Luật nào gây vướng thì **dừng lại và hỏi**, không tự nới.

---

## 1. Vai trò

| Việc | Ai quyết | Agent được làm |
|---|---|---|
| Mục tiêu, phạm vi, mốc | Chủ đề tài | Hỏi, nêu rủi ro |
| Quy ước mã hoá luật (`QUY_UOC.md`) | Chủ đề tài | Đề xuất mẫu câu mới, kèm ví dụ chữ luật |
| Chữ của mọi prompt LLM | Chủ đề tài | Soạn bản đề xuất dưới dạng diff, **không tự sửa** file prompt |
| Thẻ đặc tả của từng bước | Chủ đề tài duyệt | Soạn thẻ theo khuôn ở mục 3 |
| Mã tất định, test | Agent | Viết, chạy, báo kết quả |
| Đánh giá trên gold | **Chỉ chủ đề tài** | Không được đụng tới (mục 8) |
| Sổ quyết định (`QUYET_DINH.md`) | Chủ đề tài ghi | Nhắc khi có quyết định chưa ghi |

## 2. Luật cứng

1. **Không sửa prompt khi chưa được duyệt.** Mỗi thay đổi prompt là một phiên bản mới (`v2`, `v3`…), có diff, có lý do viết trước khi chạy.
2. **Mỗi lần chạy chỉ đổi đúng một thứ**: một prompt, một cổng, một tham số, hoặc model. Không gộp nhiều thay đổi.
3. **Không sửa vì từng câu sai.** Lỗi quan sát được ghi vào `SO_LOI.md`. Chỉ sửa theo lô, khi chủ đề tài cho phép. Trước mốc báo cáo, mỗi bước được sửa tối đa **một vòng**.
4. **"Qua cổng" không phải "đúng".** Cổng máy chỉ kiểm hình dạng: cú pháp, chữ có mặt, số có mặt. Không bao giờ viết "đúng", "chính xác", "đã fix" khi chỉ có kết quả cổng hay test.
5. **Không dùng LLM để chấm đầu ra của LLM** rồi gọi đó là số đo. Muốn kiểm nghĩa thì có ba cách: người đọc bản dịch ngược ra tiếng Việt, đối chiếu với gold kín (mục 8), hoặc test tất định.
6. **Không thêm heuristic toàn cục** (luật áp cho mọi đơn vị, làm luật lệ ở nơi này đổi theo luật lệ ở nơi khác) khi chưa có thẻ đặc tả được duyệt. Mọi liên kết giữa các đơn vị chỉ được tạo ở bước biên dịch tất định.
7. **Không mở rộng phạm vi** (thêm Điều, thêm văn bản, thêm trường dữ liệu) ngoài thẻ đã duyệt.
8. **Không dùng các thứ đã bỏ** để nhận hay bỏ một thay đổi: bộ 34 câu dev cũ, gold LLM của lát 8 Điều, phân loại M3 do LLM, chuỗi tách mệnh đề và đặt tên vị từ cũ. Xem mục 9.
9. **Không bịa số.** Mỗi con số trong báo cáo phải kèm lệnh hoặc file đã sinh ra nó. Chưa chạy thì ghi "chưa đo".
10. **Bế tắc thì dừng và hỏi**, không tự đi đường vòng: cổng trượt hàng loạt, tuyến LLM lỗi, đặc tả mâu thuẫn, chưa có quy ước cho một mẫu câu.

## 3. Khuôn thẻ đặc tả cho mỗi bước

Chưa có thẻ được duyệt thì không viết mã cho bước đó.

```
Bước: <mã> <tên>
Mục đích: <một câu>
Đầu vào: <file/trường, schema>
Đầu ra: <file/trường, schema>. Mọi trường phải được một bước sau dùng tới; ghi rõ bước nào.
Ai làm: máy | LLM | người
Nếu LLM: tác vụ duy nhất; prompt <đường dẫn, phiên bản>; trần token vào/ra; luật chia khi vượt trần
Cổng: <danh sách kiểm, cổng nào kiểm hình dạng, cổng nào kiểm nghĩa>
Khi trượt: <cô lập gì, báo gì>
Số đo: <tên, cách tính, file ra>
Rủi ro đã biết: <liệt kê>
Không làm: <các việc nằm ngoài bước này>
```

## 4. Luật gọi LLM

1. **Một lời gọi làm một việc.** Không viết prompt "làm tất cả" (omni-prompt).
2. **Hợp đồng đầu ra tối thiểu**: tối đa khoảng 5 trường, trường nào cũng phải có bước sau dùng. Khi trích từ văn bản, ưu tiên để LLM chọn **chỉ số hoặc khoảng chữ** thay vì chép lại chữ, để máy tự lấy chữ gốc.
3. **Đầu vào chỉ gồm thứ tác vụ cần.** Không nhét cả bộ khái niệm, cả Điều hay danh sách đầu luật lệ khi tác vụ không dùng tới.
4. **Trần cỡ đặt trước.** Có trần cho token vào và token ra dự kiến. Vượt trần thì máy chia theo luật đã ghi trong thẻ, không đợi cụt rồi mới chia.
5. **Phát hiện cụt bằng máy** qua `stop_reason` hoặc `finish_reason`. Gặp `max_tokens` thì chia nhỏ theo luật, không hỏi lại nguyên lời gọi quá một lần.
6. **Đặt suy nghĩ ngầm ở mức thấp nhất** mà model cho phép.
7. **Không phụ thuộc model.** Cổng không được viết theo thói quen của một model cụ thể. Tên model, tuyến gọi, phiên bản ghi vào trace.
8. **Mọi lời gọi đều lưu trace**: `traces/<buoc>/<id>.json` gồm prompt đầy đủ, raw response, kết quả parse, kết quả cổng, token, `stop_reason`, thời gian.
9. **Khoá cache** = (model, bước, phiên bản prompt, hash của toàn bộ đầu vào prompt). Đổi chữ prompt thì phải đổi phiên bản.
10. **Chạy hàng loạt phải qua thử nhỏ trước.** Chạy trước 5 đầu vào, in trace, chờ chủ đề tài đọc và đồng ý rồi mới chạy toàn bộ.

## 5. Luật biểu diễn

1. **Mã hoá theo chữ.** Mỗi đơn vị chỉ mã hoá điều chính chữ của nó nói (kể cả câu dẫn, tiêu đề Điều). Không suy hệ quả từ Điều khác vào luật lệ của đơn vị này. Hệ quả ở Điều khác là luật lệ của Điều đó.
2. **Chỉ dùng mẫu câu có trong `QUY_UOC.md`.** Gặp mẫu chưa có thì đánh dấu `chua_co_quy_uoc` và báo, không tự đặt cách mã hoá.
3. **Con số là giá trị so sánh được**, không chôn vào tên khái niệm hay vào hạng.
4. **`ap_dung` phải mang biến của tình huống và tiền tố văn bản.** Ngoại lệ phải gắn với cùng người, cùng hợp đồng.
5. **Đầu ra của LLM chỉ mang tính cục bộ**, là hàm của đúng đầu vào prompt. Nối giữa các đơn vị (ngoại lệ, cấm thắng được, `ap_dung`) chỉ làm ở bước biên dịch.
6. **Luật lệ dịch ngược được ra tiếng Việt bằng khuôn tất định**, để người duyệt đọc được.

## 6. Đo lường

1. **Luật nhận hay bỏ ghi trước khi chạy**, trong thẻ hoặc trong `QUYET_DINH.md`, kèm ngưỡng. Không đặt ngưỡng sau khi đã thấy số.
2. **Bước có LLM chạy ít nhất 3 lần** trước khi so sánh. Báo cả ba số, không chỉ báo số tốt nhất.
3. **Chênh lệch nằm trong khoảng nhiễu đã quan sát thì ghi "không phân biệt được"**, không gọi là cải thiện.
4. **Tách tầng lỗi.** Mỗi lỗi hỏi đáp phải quy được về một tầng: trích, khái niệm, biên dịch, dịch câu hỏi, hoặc suy luận.
5. **Duyệt nghĩa bằng người.** Mỗi lô trích ra một mẫu ngẫu nhiên có seed, dịch ngược ra tiếng Việt, đặt cạnh chữ luật để chủ đề tài đọc. Tỉ lệ người đánh dấu sai là số đo nghĩa duy nhất của bước trích.

## 7. Báo cáo

- Mỗi báo cáo **tối đa 1 trang**, kèm đường dẫn tới trace, file số liệu và lệnh đã chạy.
- Mỗi khẳng định mang đúng một nhãn: `[ĐÃ CHẠY]` (kèm lệnh), `[ĐỌC MÃ]` (kèm file:dòng), `[ĐỀ XUẤT]`, `[CHƯA ĐO]`.
- Phải có mục **"Điều tôi không chắc"** và mục **"Điều tôi không đồng ý với chủ đề tài"**, kể cả khi để trống thì vẫn ghi "không có".
- Không viết lời khen kết quả, không dùng "hoàn hảo", "đã giải quyết", "chốt lần cuối".

## 8. Gold kín

1. Gold đánh giá **không nằm trong repo** và agent **không được tìm, đọc, suy đoán hay yêu cầu** nó, kể cả để "kiểm tra định dạng". Vô tình gặp file nào trông giống gold thì dừng và báo ngay.
2. Agent chỉ xây **giao diện chấm**: hệ thống đọc một file đầu vào và ghi một file dự đoán theo định dạng ở `PIPELINE_REVIEW.md` mục 7. Chủ đề tài tự chạy chấm điểm ở ngoài repo.
3. Chủ đề tài báo lại kết quả theo ý mình. **Kết quả chấm không được dùng để sửa chữ prompt.** Nó chỉ dùng để chọn loại cổng hay chỉ báo máy cần thêm, theo luật ghi trước.
4. Agent **không được tự thu thập** câu hỏi/đáp án pháp luật từ web (trang hỏi đáp, tư vấn, đề thi) để thử hay chỉnh hệ thống. Nguồn của gold không được tiết lộ; bất kỳ dữ liệu hỏi đáp nào bên ngoài đều có thể trùng gold.
5. Agent được tự tạo ví dụ tổng hợp để test **đường ống** (định dạng, không crash, tất định). Không được báo độ chính xác trên các ví dụ đó.
6. Phần test của gold chỉ được chạy ở các mốc đã định (tối đa 3 lần trước báo cáo), không chạy để dò.

## 9. Những thứ đã bỏ (không dùng lại, không "cứu")

- Chuỗi cũ: tách mệnh đề → đặt tên vị từ → ngoại lệ ngầm → quy tắc. Lý do ở review mục 2.
- Bộ 34 câu dev cũ làm tiêu chí nhận hay bỏ: do LLM soạn, đã bị dùng để sửa prompt, mọi câu cùng một ngày.
- Gold luật lệ của lát 8 Điều và phân loại M3: do LLM viết khi đã thấy đáp án, LLM chấm.
- Lời nhắc dịch câu hỏi có đưa danh sách đầu luật lệ của KB: đây là rò rỉ, trái đặc tả.
- Khoá chặn gộp hai cách ghi và các heuristic toàn cục cùng dạng.

Phần giữ lại (bước 1.1–1.5, 2.2–2.4 cùng test của chúng) xem review mục 4.

## 10. Khi nào phải dừng và hỏi

- Một bước có LLM cho tỉ lệ trượt cổng trên 20%, hoặc trên 10% số lời gọi bị cụt.
- Cần một mẫu câu chưa có trong `QUY_UOC.md`.
- Thẻ đặc tả mâu thuẫn với mã hiện có.
- Tuyến LLM lỗi quá 2 lần liên tiếp.
- Agent thấy luật trong file này cản một việc mà agent cho là cần làm. Nêu lý do rồi chờ, không tự làm.
