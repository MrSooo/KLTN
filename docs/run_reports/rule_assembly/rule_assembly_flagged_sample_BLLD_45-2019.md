# Mẫu 45 luật bị cờ ở 1.8: nhãn đề xuất của agent, chờ chủ đề tài duyệt (BLLĐ 45/2019)

**Trạng thái:** bước 0 trước khi chọn (a) đóng băng 1.8 hay (b) thêm cổng cô lập. Nhãn là **ĐỀ XUẤT CỦA AGENT**, chủ đề tài đọc và phản biện (không phải đã duyệt).

**Tiêu chí (một):** nhìn bản ghi `o` của luật đối chiếu với câu nguồn.
- **Đ** = cờ đúng, khoảng chữ hỏng nội dung: cụt/mất đối tượng hay vế hạn định làm luật rộng hơn hoặc sai nghĩa, lệch vai (A không phải bên của nguồn), Z không phải điều kiện hoặc là hồi chỉ chết, gộp khái niệm đổi cả số điều.
- **Đ-nhẹ** `[THÊM]` (agent tự thêm 02/12, nếu chỉ Đ/S thì hai loại khác hậu quả bị gộp; gộp lại thì Đ-nhẹ coi là Đ) = cờ đúng nhưng nghĩa chính còn: khoảng mang thêm hoặc mất một từ nối ("có" của "có quyền" nằm ở A, "theo" cụt), mã khái niệm lệch nên sẽ không khớp cùng khái niệm ở chỗ khác.
- **S** = dương tính giả: khoảng đủ nghĩa dù có dấu hiệu bề mặt.

Nhãn là về **luật** (cái mà một cổng cô lập sẽ loại), không phải việc dấu hiệu có trúng đúng khoảng bị lỗi hay không: luật có lỗi ở chỗ khác vẫn là Đ (ví dụ #14).

**Kết quả đề xuất:** Đ 21, Đ-nhẹ 21, S 3 / 45 (dương tính giả 7%).

| Dấu hiệu | luật | Đ | Đ-nhẹ | S |
|---|---|---|---|---|
| A cuối từ nối | 2 | 2 | 0 | 0 |
| A nuốt trợ động từ | 16 | 4 | 12 | 0 |
| X cuối từ nối | 7 | 4 | 3 | 0 |
| X<=2 từ | 8 | 5 | 0 | 3 |
| Y cuối từ nối | 11 | 5 | 6 | 0 |
| Z hồi chỉ | 4 | 4 | 0 | 0 |

(Một luật có thể mang nhiều dấu hiệu nên cộng cột lớn hơn 45.)

## 1. D10.K1#0.2 [duoc] — dấu hiệu: X cuối từ nối

- Bản ghi `o`: `{"A": ["người lao động"], "X": ["ở bất kỳ nơi nào mà"], "Z": ["pháp luật không cấm"]}`
- Câu nguồn (đủ, từ parse): Được tự do lựa chọn việc làm, làm việc cho bất kỳ người sử dụng lao động nào và ở bất kỳ nơi nào mà pháp luật không cấm.
- **Nhãn đề xuất: Đ.** X cụt "ở bất kỳ nơi nào mà": không có nghĩa hành vi

## 2. D100.K2#1 [duoc] — dấu hiệu: A nuốt trợ động từ, Z hồi chỉ

- Bản ghi `o`: `{"A": ["người sử dụng lao động là chủ chính có"], "X": ["quyền yêu cầu người cai thầu hoặc người có vai trò trung gian tương tự đền bù"], "Z": ["trong trường hợp này"]}`
- Câu nguồn (đủ, từ parse): Trường hợp người cai thầu hoặc người có vai trò trung gian tương tự không trả lương hoặc trả lương không đầy đủ và không bảo đảm các quyền lợi khác cho người lao động thì người sử dụng lao động là chủ chính phải chịu trách nhiệm trả lương và bảo đảm các quyền lợi cho người lao động.
Trong trường hợp này, người sử dụng lao động là chủ chính có quyền yêu cầu người cai thầu hoặc người có vai trò trung gian tương tự đền bù hoặc yêu cầu cơ quan nhà nước có thẩm quyền giải quyết tranh chấp theo quy định của pháp luật.
- **Nhãn đề xuất: Đ.** Z là hồi chỉ "trong trường hợp này" (chết); A mang "có"

## 3. D100.K2#2 [duoc] — dấu hiệu: A nuốt trợ động từ, X cuối từ nối, Z hồi chỉ

- Bản ghi `o`: `{"A": ["người sử dụng lao động là chủ chính có"], "X": ["yêu cầu cơ quan nhà nước có thẩm quyền giải quyết tranh chấp theo"], "Z": ["trong trường hợp này"]}`
- Câu nguồn (đủ, từ parse): Trường hợp người cai thầu hoặc người có vai trò trung gian tương tự không trả lương hoặc trả lương không đầy đủ và không bảo đảm các quyền lợi khác cho người lao động thì người sử dụng lao động là chủ chính phải chịu trách nhiệm trả lương và bảo đảm các quyền lợi cho người lao động.
Trong trường hợp này, người sử dụng lao động là chủ chính có quyền yêu cầu người cai thầu hoặc người có vai trò trung gian tương tự đền bù hoặc yêu cầu cơ quan nhà nước có thẩm quyền giải quyết tranh chấp theo quy định của pháp luật.
- **Nhãn đề xuất: Đ.** X cụt "...giải quyết tranh chấp theo"; Z hồi chỉ; A mang "có"

## 4. D107.K2.b#0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người sử dụng lao động"], "Y": ["bảo đảm số giờ làm thêm của người lao động không quá 50 số giờ làm việc bình thường trong"], "X": ["làm thêm giờ"], "Z": ["đáp ứng đầy đủ các yêu cầu sau đây"]}`
- Câu nguồn (đủ, từ parse): Bảo đảm số giờ làm thêm của người lao động không quá 50% số giờ làm việc bình thường trong 01 ngày; trường hợp áp dụng quy định thời giờ làm việc bình thường theo tuần thì tổng số giờ làm việc bình thường và số giờ làm thêm không quá 12 giờ trong 01 ngày; không quá 40 giờ trong 01 tháng;
- Câu dẫn của đơn vị cha (D107.K2): Người sử dụng lao động được sử dụng người lao động làm thêm giờ khi đáp ứng đầy đủ các yêu cầu sau đây:
- **Nhãn đề xuất: Đ-nhẹ.** Y cụt "...trong" (mất "01 ngày"); số đã có ở các luật `muc`

## 5. D108.K2#0 [phai] — dấu hiệu: X cuối từ nối

- Bản ghi `o`: `{"A": ["người lao động"], "Y": ["thực hiện các công việc nhằm bảo vệ tính mạng con người tài sản của cơ quan tổ chức cá nhân trong phòng ngừa khắc phục hậu quả thiên tai hỏa hoạn dịch bệnh nguy hiểm và thảm họa"], "X": ["từ chối trong"], "Z": ["trong trường hợp sau đây"]}`
- Câu nguồn (đủ, từ parse): Thực hiện các công việc nhằm bảo vệ tính mạng con người, tài sản của cơ quan, tổ chức, cá nhân trong phòng ngừa, khắc phục hậu quả thiên tai, hỏa hoạn, dịch bệnh nguy hiểm và thảm họa, trừ trường hợp có nguy cơ ảnh hưởng đến tính mạng, sức khỏe của người lao động theo quy định của pháp luật về an toàn, vệ sinh lao động.
- Câu dẫn của đơn vị cha (D108): Người sử dụng lao động có quyền yêu cầu người lao động làm thêm giờ vào bất kỳ ngày nào mà không bị giới hạn về số giờ làm thêm theo quy định tại Điều 107 của Bộ luật này và người lao động không được từ chối trong trường hợp sau đây:
- **Nhãn đề xuất: Đ.** X "từ chối trong" cụt; Z "trong trường hợp sau đây" chỉ trỏ vào câu dẫn

## 6. D11.K2#0 [khong_phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người lao động"], "Y": ["trả chi phí cho"], "Z": ["việc tuyển dụng lao động"]}`
- Câu nguồn (đủ, từ parse): Người lao động không phải trả chi phí cho việc tuyển dụng lao động.
- **Nhãn đề xuất: Đ.** Y cụt "trả chi phí cho"; đối tượng "việc tuyển dụng lao động" nằm ở Z, không phải điều kiện

## 7. D110#0 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["người lao động làm"], "X": ["nghỉ ít"], "Z": ["trước khi chuyển sang ca làm việc khác"]}`
- Câu nguồn (đủ, từ parse): Người lao động làm việc theo ca được nghỉ ít nhất 12 giờ trước khi chuyển sang ca làm việc khác.
- **Nhãn đề xuất: Đ.** A "người lao động làm" cụt; X "nghỉ ít" mất "nhất" (12 giờ ở `muc`)

## 8. D122.K1.b#0.0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["tổ chức đại diện người lao động"], "Y": ["có sự tham gia của"]}`
- Câu nguồn (đủ, từ parse): Phải có sự tham gia của tổ chức đại diện người lao động tại cơ sở mà người lao động đang bị xử lý kỷ luật là thành viên;
- Câu dẫn của đơn vị cha (D122.K1): Việc xử lý kỷ luật lao động được quy định như sau:
- **Nhãn đề xuất: Đ.** Sai bên: A là tổ chức đại diện (bên tham gia), bên có nghĩa vụ ngầm là người sử dụng lao động; Y "có sự tham gia của" mất đối tượng

## 9. D122.K1.c#2 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người lao động"], "Y": ["có sự tham gia của"], "Z": ["người chưa đủ 15 tuổi"]}`
- Câu nguồn (đủ, từ parse): Người lao động phải có mặt và có quyền tự bào chữa, nhờ luật sư hoặc tổ chức đại diện người lao động bào chữa; trường hợp là người chưa đủ 15 tuổi thì phải có sự tham gia của người đại diện theo pháp luật;
- Câu dẫn của đơn vị cha (D122.K1): Việc xử lý kỷ luật lao động được quy định như sau:
- **Nhãn đề xuất: Đ.** Y mất đối tượng "người đại diện theo pháp luật"

## 10. D13.K2#0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người sử dụng lao động"], "Y": ["giao kết hợp đồng lao động với"], "X": ["trước khi nhận người lao động vào làm việc"]}`
- Câu nguồn (đủ, từ parse): Trước khi nhận người lao động vào làm việc thì người sử dụng lao động phải giao kết hợp đồng lao động với người lao động.
- **Nhãn đề xuất: Đ-nhẹ.** Y mất đối tượng "người lao động" (suy ra được)

## 11. D139.K4#3 [duoc] — dấu hiệu: Z hồi chỉ

- Bản ghi `o`: `{"A": ["lao động nữ"], "X": ["vẫn tiếp tục được hưởng"], "Z": ["trong trường hợp này"]}`
- Câu nguồn (đủ, từ parse): Trước khi hết thời gian nghỉ thai sản theo quy định tại khoản 1 Điều này, lao động nữ có thể trở lại làm việc khi đã nghỉ ít nhất được 04 tháng nhưng người lao động phải báo trước, được người sử dụng lao động đồng ý và có xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền về việc đi làm sớm không có hại cho sức khỏe của người lao động. Trong trường hợp này, ngoài tiền lương của những ngày làm việc do người sử dụng lao động trả, lao động nữ vẫn tiếp tục được hưởng trợ cấp thai sản theo quy định của pháp luật về bảo hiểm xã hội.
- **Nhãn đề xuất: Đ.** X "vẫn tiếp tục được hưởng" mất đối tượng; Z hồi chỉ (chết)

## 12. D143.K3#1 [cam] — dấu hiệu: X cuối từ nối

- Bản ghi `o`: `{"X": ["làm công việc nhẹ theo"], "chi_khi": ["người từ đủ 13 tuổi đến chưa đủ 15 tuổi"]}`
- Câu nguồn (đủ, từ parse): Người từ đủ 13 tuổi đến chưa đủ 15 tuổi chỉ được làm công việc nhẹ theo danh mục do Bộ trưởng Bộ Lao động - Thương binh và Xã hội ban hành.
- **Nhãn đề xuất: Đ-nhẹ.** X cụt "...theo" (mất "danh mục do Bộ trưởng ban hành"); ý chính còn

## 13. D145.K1.a#0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người sử dụng lao động"], "Y": ["giao kết hợp đồng lao động bằng văn bản với"], "Z": ["sử dụng người chưa đủ 15 tuổi làm việc"]}`
- Câu nguồn (đủ, từ parse): Phải giao kết hợp đồng lao động bằng văn bản với người chưa đủ 15 tuổi và người đại diện theo pháp luật của người đó;
- Câu dẫn của đơn vị cha (D145.K1): Khi sử dụng người chưa đủ 15 tuổi làm việc, người sử dụng lao động phải tuân theo quy định sau đây:
- **Nhãn đề xuất: Đ-nhẹ.** Y mất đối tượng "người chưa đủ 15 tuổi..."; Z đã nói đối tượng đó

## 14. D150.K1#0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người lao động việt nam"], "Y": ["tuân theo quy định của pháp luật việt nam pháp luật nước sở tại"]}`
- Câu nguồn (đủ, từ parse): Nhà nước khuyến khích doanh nghiệp, cơ quan, tổ chức, cá nhân tìm kiếm và mở rộng thị trường lao động để đưa người lao động Việt Nam đi làm việc ở nước ngoài.
Người lao động Việt Nam đi làm việc ở nước ngoài phải tuân theo quy định của pháp luật Việt Nam, pháp luật nước sở tại, trừ trường hợp điều ước quốc tế mà nước Cộng hòa xã hội chủ nghĩa Việt Nam là thành viên có quy định khác.
- **Nhãn đề xuất: Đ.** A "người lao động việt nam" mất vế "đi làm việc ở nước ngoài" của nguồn nên luật rộng hơn (áp cho mọi người lao động Việt Nam); dấu hiệu bắn ở Y "...nước sở tại" chỉ là kết thúc bằng "tại", chính Y đủ nghĩa

## 15. D159.K2#0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người sử dụng lao động"], "Y": ["tham khảo ý kiến của"], "X": ["khi quyết định những vấn đề liên quan đến quyền và lợi ích của họ"]}`
- Câu nguồn (đủ, từ parse): Người sử dụng lao động phải tham khảo ý kiến của người lao động là người khuyết tật khi quyết định những vấn đề liên quan đến quyền và lợi ích của họ.
- **Nhãn đề xuất: Đ.** Y mất đối tượng "người lao động là người khuyết tật" nên luật rộng hơn nguồn (đối với mọi người lao động)

## 16. D160.K2#0.0 [cam] — dấu hiệu: X cuối từ nối

- Bản ghi `o`: `{"X": ["sử dụng người lao động là người khuyết tật làm công việc nặng nhọc độc hại nguy hiểm theo danh mục do"], "Z": ["đã được người sử dụng lao động cung cấp đầy đủ thông tin về công việc đó"]}`
- Câu nguồn (đủ, từ parse): Sử dụng người lao động là người khuyết tật làm công việc nặng nhọc, độc hại, nguy hiểm theo danh mục do Bộ trưởng Bộ Lao động - Thương binh và Xã hội ban hành mà không có sự đồng ý của người khuyết tật sau khi đã được người sử dụng lao động cung cấp đầy đủ thông tin về công việc đó.
- **Nhãn đề xuất: Đ.** X cụt "...theo danh mục do"; Z có vẻ là phần khác của điều kiện chứ không là điều kiện đúng chỗ

## 17. D18.K2#1 [phai] — dấu hiệu: Z hồi chỉ

- Bản ghi `o`: `{"A": ["hợp đồng lao động"], "Y": ["giao kết bằng văn bản và có hiệu lực như giao kết với từng người lao động"], "Z": ["trong trường hợp này"]}`
- Câu nguồn (đủ, từ parse): Đối với công việc theo mùa vụ, công việc nhất định có thời hạn dưới 12 tháng thì nhóm người lao động từ đủ 18 tuổi trở lên có thể ủy quyền cho một người lao động trong nhóm để giao kết hợp đồng lao động; trong trường hợp này, hợp đồng lao động phải được giao kết bằng văn bản và có hiệu lực như giao kết với từng người lao động.
Hợp đồng lao động do người được ủy quyền ký kết phải kèm theo danh sách ghi rõ họ tên, ngày tháng năm sinh, giới tính, nơi cư trú và chữ ký của từng người lao động.
- **Nhãn đề xuất: Đ.** Z hồi chỉ "trong trường hợp này" (chết); A "hợp đồng lao động" khớp chủ ngữ nguồn nên Đ chỉ vì Z

## 18. D18.K2#2 [phai] — dấu hiệu: A cuối từ nối

- Bản ghi `o`: `{"A": ["hợp đồng lao động do"], "Y": ["kèm theo danh sách ghi rõ họ tên ngày tháng năm sinh giới tính nơi cư trú và chữ ký của từng người lao động"], "X": ["người được ủy quyền ký kết"]}`
- Câu nguồn (đủ, từ parse): Đối với công việc theo mùa vụ, công việc nhất định có thời hạn dưới 12 tháng thì nhóm người lao động từ đủ 18 tuổi trở lên có thể ủy quyền cho một người lao động trong nhóm để giao kết hợp đồng lao động; trong trường hợp này, hợp đồng lao động phải được giao kết bằng văn bản và có hiệu lực như giao kết với từng người lao động.
Hợp đồng lao động do người được ủy quyền ký kết phải kèm theo danh sách ghi rõ họ tên, ngày tháng năm sinh, giới tính, nơi cư trú và chữ ký của từng người lao động.
- **Nhãn đề xuất: Đ.** A cụt "hợp đồng lao động do", vế hạn định "người được ủy quyền ký kết" trượt sang X

## 19. D181.K3#1 [phai] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["cơ quan tiếp nhận yêu cầu giải quyết tranh chấp lao động có"], "Y": ["trách nhiệm chuyển yêu cầu đến hòa giải viên lao động đối với trường hợp bắt buộc phải qua thủ tục hòa giải lao động chuyển đến hội đồng trọng tài trong trường hợp yêu cầu hội đồng trọng tài giải quyết hoặc hướng dẫn gửi đến tòa án để giải quyết"], "Z": ["trong thời hạn 05 ngày làm việc"]}`
- Câu nguồn (đủ, từ parse): Khi có yêu cầu, cơ quan chuyên môn về lao động thuộc Ủy ban nhân dân là đầu mối tiếp nhận yêu cầu giải quyết tranh chấp lao động và có trách nhiệm phân loại, hướng dẫn, hỗ trợ, giúp đỡ các bên trong giải quyết tranh chấp lao động.
Trong thời hạn 05 ngày làm việc, cơ quan tiếp nhận yêu cầu giải quyết tranh chấp lao động có trách nhiệm chuyển yêu cầu đến hòa giải viên lao động đối với trường hợp bắt buộc phải qua thủ tục hòa giải lao động, chuyển đến Hội đồng trọng tài trong trường hợp yêu cầu Hội đồng trọng tài giải quyết hoặc hướng dẫn gửi đến Tòa án để giải quyết.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có", Y mang "trách nhiệm" ("có trách nhiệm" bị chia đôi); nghĩa còn

## 20. D182.K1.c#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các bên có"], "X": ["yêu cầu thay đổi người tiến hành giải quyết tranh chấp lao động"], "Z": ["có lý do cho rằng người đó có thể không vô tư hoặc không khách quan"]}`
- Câu nguồn (đủ, từ parse): Yêu cầu thay đổi người tiến hành giải quyết tranh chấp lao động nếu có lý do cho rằng người đó có thể không vô tư hoặc không khách quan.
- Câu dẫn của đơn vị cha (D182.K1): Trong giải quyết tranh chấp lao động, các bên có quyền sau đây:
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có" (chữ của "có quyền"); nghĩa còn

## 21. D188.K7.b#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["bên tranh chấp có"], "X": ["yêu cầu tòa án giải quyết"], "Z": ["trường hợp không bắt buộc phải qua thủ tục hòa giải quy định tại khoản 1 điều này hoặc trường hợp hết thời hạn hòa giải quy định tại khoản 2 điều này mà hòa giải viên lao động không tiến hành hòa giải hoặc trường hợp hòa giải không thành theo quy định tại khoản 4 điều này"]}`
- Câu nguồn (đủ, từ parse): Yêu cầu Tòa án giải quyết.
- Câu dẫn của đơn vị cha (D188.K7): Trường hợp không bắt buộc phải qua thủ tục hòa giải quy định tại khoản 1 Điều này hoặc trường hợp hết thời hạn hòa giải quy định tại khoản 2 Điều này mà hòa giải viên lao động không tiến hành hòa giải hoặc trường hợp hòa giải không thành theo quy định tại khoản 4 Điều này thì các bên tranh chấp có quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp:
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có"; nghĩa còn

## 22. D189.K1#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các bên tranh chấp có"], "X": ["quyền yêu cầu hội đồng trọng tài lao động giải quyết tranh chấp"], "Z": ["trong trường hợp quy định tại khoản 7 điều 188 của bộ luật này"]}`
- Câu nguồn (đủ, từ parse): Trên cơ sở đồng thuận, các bên tranh chấp có quyền yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp trong trường hợp quy định tại khoản 7 Điều 188 của Bộ luật này. Khi yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp, các bên không được đồng thời yêu cầu Tòa án giải quyết, trừ trường hợp quy định tại khoản 4 Điều này.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có", "quyền" nằm ở X; nghĩa còn

## 23. D189.K4#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các bên có"], "X": ["quyền yêu cầu tòa án giải quyết"], "Z": ["trường hợp hết thời hạn quy định tại khoản 2 điều này mà ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 điều này mà ban trọng tài lao động không ra quyết định giải quyết tranh chấp"]}`
- Câu nguồn (đủ, từ parse): Trường hợp hết thời hạn quy định tại khoản 2 Điều này mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều này mà Ban trọng tài lao động không ra quyết định giải quyết tranh chấp thì các bên có quyền yêu cầu Tòa án giải quyết.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có", "quyền" nằm ở X; nghĩa còn

## 24. D192.K2.a#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["bên tranh chấp có"], "X": ["yêu cầu hội đồng trọng tài lao động giải quyết theo quy định tại điều 189 của bộ luật này"], "Z": ["trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 điều 188 của bộ luật này mà hòa giải viên lao động không tiến hành hòa giải thì các"]}`
- Câu nguồn (đủ, từ parse): Yêu cầu Hội đồng trọng tài lao động giải quyết theo quy định tại Điều 193 của Bộ luật này;
- Câu dẫn của đơn vị cha (D192.K2): Trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải thì các bên tranh chấp có quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp:
- **Nhãn đề xuất: Đ.** X ghi "điều 189" trong khi nguồn ghi "Điều 193" (gộp khái niệm sai ở 1.7, đổi số điều); Z cụt "thì các"; A mang "có"

## 25. D192.K2.b#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["bên tranh chấp có"], "X": ["yêu cầu tòa án giải quyết"], "Z": ["trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 điều 188 của bộ luật này mà hòa giải viên lao động không tiến hành hòa giải thì các"]}`
- Câu nguồn (đủ, từ parse): Yêu cầu Tòa án giải quyết.
- Câu dẫn của đơn vị cha (D192.K2): Trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải thì các bên tranh chấp có quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp:
- **Nhãn đề xuất: Đ-nhẹ.** Z cụt "thì các"; A mang "có"; nghĩa còn

## 26. D193.K1#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các bên tranh chấp có"], "X": ["quyền yêu cầu hội đồng trọng tài lao động giải quyết tranh chấp"], "Z": ["trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 điều 188 của bộ luật này mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành"]}`
- Câu nguồn (đủ, từ parse): Trên cơ sở đồng thuận, các bên tranh chấp có quyền yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có", "quyền" nằm ở X; nghĩa còn

## 27. D193.K3#2 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["ban trọng tài lao động"], "Y": ["lập biên bản và chuyển hồ sơ tài liệu đến cơ quan có thẩm quyền xem xét xử lý theo"], "Z": ["đối với tranh chấp quy định tại điểm b và điểm c khoản 2 điều 179 của bộ luật này mà xác định có hành vi vi phạm pháp luật"]}`
- Câu nguồn (đủ, từ parse): Trong thời hạn 30 ngày kể từ ngày được thành lập, căn cứ vào quy định của pháp luật về lao động, thỏa ước lao động tập thể, nội quy lao động đã được đăng ký và các quy chế, thỏa thuận hợp pháp khác, Ban trọng tài phải ra quyết định về việc giải quyết tranh chấp và gửi cho các bên tranh chấp.
Đối với tranh chấp quy định tại điểm b và điểm c khoản 2 Điều 179 của Bộ luật này mà xác định có hành vi vi phạm pháp luật thì Ban trọng tài lao động không ra quyết định giải quyết mà lập biên bản và chuyển hồ sơ, tài liệu đến cơ quan có thẩm quyền xem xét, xử lý theo quy định của pháp luật.
- **Nhãn đề xuất: Đ-nhẹ.** Y cụt "...xử lý theo" (mất "quy định của pháp luật"); ý chính còn

## 28. D193.K5#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các bên có"], "X": ["quyền yêu cầu tòa án giải quyết"], "Z": ["trường hợp hết thời hạn quy định tại khoản 2 điều này mà ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 điều này mà ban trọng tài lao động không ra quyết định giải quyết tranh chấp"]}`
- Câu nguồn (đủ, từ parse): Khi hết thời hạn quy định tại khoản 2 Điều này mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều này mà Ban trọng tài lao động không ra quyết định giải quyết tranh chấp thì các bên có quyền yêu cầu Tòa án giải quyết.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có"; nghĩa còn

## 29. D197.K1#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["bên tranh chấp có"], "X": ["quyền yêu cầu hội đồng trọng tài lao động giải quyết tranh chấp"], "Z": ["trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 điều 188 của bộ luật này mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành"]}`
- Câu nguồn (đủ, từ parse): Trên cơ sở đồng thuận, các bên tranh chấp có quyền yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có", "quyền" nằm ở X; nghĩa còn

## 30. D197.K3#0 [phai] — dấu hiệu: A cuối từ nối

- Bản ghi `o`: `{"A": ["ban trọng tài lao động làm việc theo"], "Y": ["ra quyết định về việc giải quyết tranh chấp và gửi"], "Z": ["trong thời hạn 30 ngày kể từ ngày được thành lập căn cứ vào quy định của pháp luật về lao động thỏa ước lao động tập thể nội quy lao động đã được đăng ký và các quy chế thỏa thuận hợp pháp khác"]}`
- Câu nguồn (đủ, từ parse): Trong thời hạn 30 ngày kể từ ngày được thành lập, căn cứ vào quy định của pháp luật về lao động, thỏa ước lao động tập thể, nội quy lao động đã được đăng ký và các quy chế, thỏa thuận hợp pháp khác, Ban trọng tài lao động phải ra quyết định về việc giải quyết tranh chấp và gửi cho các bên tranh chấp.
- **Nhãn đề xuất: Đ.** A "ban trọng tài lao động làm việc theo" và Y "...và gửi" đều cụt

## 31. D199.K1#0 [duoc] — dấu hiệu: X cuối từ nối

- Bản ghi `o`: `{"A": ["tổ chức đại diện người lao động là bên tranh chấp lao động tập thể"], "X": ["tiến hành thủ tục quy định tại các điều 200 201 và 202 của bộ luật này để đình công trong"], "Z": ["hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 điều 188 của bộ luật này mà hòa giải viên lao động không tiến hành hòa giải"]}`
- Câu nguồn (đủ, từ parse): Hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải;
- Câu dẫn của đơn vị cha (D199): Tổ chức đại diện người lao động là bên tranh chấp lao động tập thể về lợi ích có quyền tiến hành thủ tục quy định tại các điều 200, 201 và 202 của Bộ luật này để đình công trong trường hợp sau đây:
- **Nhãn đề xuất: Đ-nhẹ.** X cụt "...để đình công trong"; ý chính còn

## 32. D205#1 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["người sử dụng lao động"], "Y": ["niêm yết công khai quyết định đóng cửa tạm thời nơi làm việc tại nơi làm việc và thông báo cho"], "Z": ["ít nhất 03 ngày làm việc trước ngày đóng cửa tạm thời nơi làm việc"]}`
- Câu nguồn (đủ, từ parse): Ít nhất 03 ngày làm việc trước ngày đóng cửa tạm thời nơi làm việc, người sử dụng lao động phải niêm yết công khai quyết định đóng cửa tạm thời nơi làm việc tại nơi làm việc và thông báo cho các cơ quan, tổ chức sau đây:
- **Nhãn đề xuất: Đ-nhẹ.** Y cụt "...thông báo cho" (mất đối tượng cơ quan, tổ chức)

## 33. D216#0.0 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["thanh tra lao động"], "X": ["thanh tra"]}`
- Câu nguồn (đủ, từ parse): Thanh tra lao động có quyền thanh tra, điều tra nơi thuộc đối tượng, phạm vi thanh tra được giao theo quyết định thanh tra.
Khi thanh tra đột xuất theo quyết định của người có thẩm quyền trong trường hợp khẩn cấp có nguy cơ đe dọa an toàn, tính mạng, sức khỏe, danh dự, nhân phẩm của người lao động tại nơi làm việc thì không cần báo trước.
- **Nhãn đề xuất: S.** Dương tính giả: "thanh tra" là một vế của "thanh tra, điều tra" (vế kia là luật khác); nghĩa đúng

## 34. D32.K3#0 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["người lao động làm việc không trọn thời gian"], "X": ["hưởng lương"]}`
- Câu nguồn (đủ, từ parse): Người lao động làm việc không trọn thời gian được hưởng lương; bình đẳng trong thực hiện quyền và nghĩa vụ với người lao động làm việc trọn thời gian; bình đẳng về cơ hội, không bị phân biệt đối xử, bảo đảm an toàn, vệ sinh lao động.
- **Nhãn đề xuất: S.** Dương tính giả: "hưởng lương" là hành vi đủ nghĩa

## 35. D53.K3.b#0 [cam] — dấu hiệu: X cuối từ nối

- Bản ghi `o`: `{"X": ["sử dụng lao động thuê lại trong"], "A": ["bên thuê lại lao động"], "Z": ["không có thỏa thuận cụ thể về trách nhiệm bồi thường tai nạn lao động bệnh nghề nghiệp của người lao động thuê lại với doanh nghiệp cho thuê lại lao động"]}`
- Câu nguồn (đủ, từ parse): Không có thỏa thuận cụ thể về trách nhiệm bồi thường tai nạn lao động, bệnh nghề nghiệp của người lao động thuê lại với doanh nghiệp cho thuê lại lao động;
- Câu dẫn của đơn vị cha (D53.K3): Bên thuê lại lao động không được sử dụng lao động thuê lại trong trường hợp sau đây:
- **Nhãn đề xuất: Đ-nhẹ.** X cụt "sử dụng lao động thuê lại trong"

## 36. D58.K3#0 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["người lao động thuê lại"], "X": ["trả lương"], "Z": ["không thấp hơn tiền lương của người lao động của bên thuê lại lao động có cùng trình độ làm cùng công việc hoặc công việc có giá trị như nhau"]}`
- Câu nguồn (đủ, từ parse): Được trả lương không thấp hơn tiền lương của người lao động của bên thuê lại lao động có cùng trình độ, làm cùng công việc hoặc công việc có giá trị như nhau;
- Câu dẫn của đơn vị cha (D58): Ngoài các quyền và nghĩa vụ theo quy định tại Điều 5 của Bộ luật này, người lao động thuê lại có các quyền và nghĩa vụ sau đây:
- **Nhãn đề xuất: Đ.** Z "không thấp hơn tiền lương..." là mức ràng buộc của hành vi "trả lương", không phải điều kiện

## 37. D68.K2#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["tổ chức có"], "X": ["quyền yêu cầu thương lượng"], "Z": ["trường hợp doanh nghiệp có nhiều tổ chức đại diện người lao động tại cơ sở đáp ứng quy định tại khoản 1 điều này"]}`
- Câu nguồn (đủ, từ parse): Trường hợp doanh nghiệp có nhiều tổ chức đại diện người lao động tại cơ sở đáp ứng quy định tại khoản 1 Điều này thì tổ chức có quyền yêu cầu thương lượng là tổ chức có số thành viên nhiều nhất trong doanh nghiệp. Các tổ chức đại diện người lao động tại cơ sở khác có thể tham gia thương lượng tập thể khi được tổ chức đại diện người lao động có quyền yêu cầu thương lượng tập thể đồng ý.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có", "quyền" nằm ở X; nghĩa còn

## 38. D68.K3#0 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các tổ chức có"], "X": ["tự nguyện kết hợp với nhau để yêu cầu thương lượng tập thể"], "Z": ["trường hợp doanh nghiệp có nhiều tổ chức đại diện người lao động tại cơ sở mà không có tổ chức nào đáp ứng quy định tại khoản 1 điều này"]}`
- Câu nguồn (đủ, từ parse): Trường hợp doanh nghiệp có nhiều tổ chức đại diện người lao động tại cơ sở mà không có tổ chức nào đáp ứng quy định tại khoản 1 Điều này thì các tổ chức có quyền tự nguyện kết hợp với nhau để yêu cầu thương lượng tập thể nhưng tổng số thành viên của các tổ chức này phải đạt tỷ lệ tối thiểu theo quy định tại khoản 1 Điều này.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có"; nghĩa còn

## 39. D68.K3#1 [phai] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các tổ chức có"], "Y": ["đạt tỷ lệ tối thiểu"], "Z": ["trường hợp doanh nghiệp có nhiều tổ chức đại diện người lao động tại cơ sở mà không có tổ chức nào đáp ứng quy định tại khoản 1 điều này"]}`
- Câu nguồn (đủ, từ parse): Trường hợp doanh nghiệp có nhiều tổ chức đại diện người lao động tại cơ sở mà không có tổ chức nào đáp ứng quy định tại khoản 1 Điều này thì các tổ chức có quyền tự nguyện kết hợp với nhau để yêu cầu thương lượng tập thể nhưng tổng số thành viên của các tổ chức này phải đạt tỷ lệ tối thiểu theo quy định tại khoản 1 Điều này.
- **Nhãn đề xuất: Đ-nhẹ.** A mang "có"; Y "đạt tỷ lệ tối thiểu" thiếu số (đã ở `muc`)

## 40. D78.K3#1 [duoc] — dấu hiệu: A nuốt trợ động từ

- Bản ghi `o`: `{"A": ["các bên có"], "X": ["quyền thỏa thuận"], "Z": ["thời hạn khác nhau đối với các nội dung của thỏa ước lao động tập thể"]}`
- Câu nguồn (đủ, từ parse): Thỏa ước lao động tập thể có thời hạn từ 01 năm đến 03 năm. Thời hạn cụ thể do các bên thỏa thuận và ghi trong thỏa ước lao động tập thể. Các bên có quyền thỏa thuận thời hạn khác nhau đối với các nội dung của thỏa ước lao động tập thể.
- **Nhãn đề xuất: Đ.** A mang "có"; Z "thời hạn khác nhau đối với các nội dung..." là đối tượng, không phải điều kiện

## 41. D80.K2#1 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["người lao động"], "X": ["giải quyết"], "Z": ["trường hợp thỏa ước lao động tập thể doanh nghiệp hết hiệu lực do người sử dụng lao động chấm dứt hoạt động"]}`
- Câu nguồn (đủ, từ parse): Trường hợp thỏa ước lao động tập thể doanh nghiệp hết hiệu lực do người sử dụng lao động chấm dứt hoạt động thì quyền lợi của người lao động được giải quyết theo quy định của pháp luật.
- **Nhãn đề xuất: Đ.** Câu bị động thuần ("quyền lợi của người lao động được giải quyết theo quy định của pháp luật") ép vào `duoc`: X "giải quyết" trơ, mất "quyền lợi" và "theo quy định của pháp luật"

## 42. D82.K1#1 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["thỏa ước lao động tập thể"], "X": ["thực hiện"], "Z": ["như việc thương lượng ký kết thỏa ước lao động tập thể"]}`
- Câu nguồn (đủ, từ parse): Thỏa ước lao động tập thể chỉ được sửa đổi, bổ sung theo thỏa thuận tự nguyện của các bên, thông qua thương lượng tập thể.
Việc sửa đổi, bổ sung thỏa ước lao động tập thể được thực hiện như việc thương lượng, ký kết thỏa ước lao động tập thể.
- **Nhãn đề xuất: Đ.** Câu bị động thuần ("việc sửa đổi, bổ sung thỏa ước ... được thực hiện như ...") ép vào `duoc`: A cụt "thỏa ước lao động tập thể", X "thực hiện" trơ

## 43. D82.K2#1 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["người lao động"], "X": ["thực hiện"], "Z": ["trong thời gian tiến hành sửa đổi bổ sung thỏa ước lao động tập thể"]}`
- Câu nguồn (đủ, từ parse): Trường hợp quy định của pháp luật thay đổi dẫn đến thỏa ước lao động tập thể không còn phù hợp với quy định của pháp luật thì các bên phải tiến hành sửa đổi, bổ sung thỏa ước lao động tập thể cho phù hợp với quy định của pháp luật. Trong thời gian tiến hành sửa đổi, bổ sung thỏa ước lao động tập thể thì quyền lợi của người lao động được thực hiện theo quy định của pháp luật.
- **Nhãn đề xuất: Đ.** Câu bị động thuần ("quyền lợi của người lao động được thực hiện theo quy định của pháp luật") ép vào `duoc`: X "thực hiện" trơ, mất "quyền lợi" và "theo quy định của pháp luật"

## 44. D9.K2#0 [phai] — dấu hiệu: Y cuối từ nối

- Bản ghi `o`: `{"A": ["nhà nước người sử dụng lao động và xã hội"], "Y": ["tham gia giải quyết việc làm bảo đảm cho"]}`
- Câu nguồn (đủ, từ parse): Nhà nước, người sử dụng lao động và xã hội có trách nhiệm tham gia giải quyết việc làm, bảo đảm cho mọi người có khả năng lao động đều có cơ hội có việc làm.
- **Nhãn đề xuất: Đ-nhẹ.** Y cụt "...bảo đảm cho" (mất đối tượng)

## 45. D97.K1#0.1 [duoc] — dấu hiệu: X<=2 từ

- Bản ghi `o`: `{"A": ["người lao động"], "X": ["trả gộp"], "Z": ["hưởng lương theo giờ ngày tuần"]}`
- Câu nguồn (đủ, từ parse): Người lao động hưởng lương theo giờ, ngày, tuần thì được trả lương sau giờ, ngày, tuần làm việc hoặc được trả gộp do hai bên thỏa thuận nhưng không quá 15 ngày phải được trả gộp một lần.
- **Nhãn đề xuất: S.** Đủ nghĩa: "được trả gộp" là quyền hưởng, QUY_UOC mục 3 xếp "được" chỉ quyền hưởng vào Q1; dấu hiệu bắn vì khoảng là một vế của hai lựa chọn, ngắn

