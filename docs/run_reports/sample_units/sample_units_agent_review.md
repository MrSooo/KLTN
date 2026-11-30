# Duyệt bản đánh của agent (Chương III, 69 dòng đầu)

## Cách duyệt

- Mỗi mục là một đoạn luật. Đọc **chữ luật**, rồi xem agent đánh gì (**c/k** và **mẫu**) và vì sao.
- Sai thì ghi lại số thứ tự và kết luận của bạn, ví dụ `46 → Q8` (đổi mẫu), `19 → ?` (bạn chưa xác định), `33 → k` (không có quy tắc). Gửi tôi danh sách đó, hoặc sửa thẳng vào file `sample_units_BLLD_45-2019_CIII_agent.tsv`. Đồng ý thì không cần ghi gì.
- `?` nghĩa là *bạn* chưa xác định nó thuộc mẫu nào; tôi sẽ báo X hai biên (xem cuối file).

**Bảng mã**

| Mã | Nghĩa |
|---|---|
| Q1 | có quyền |
| Q2 | phải làm (nghĩa vụ) |
| Q4 | không cần … trong trường hợp |
| Q5 | cấm / chỉ được khi |
| Q8 | định nghĩa ("X là …") |
| Q9 | câu dẫn thuần |
| TT | sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…) |
| MS | mức số (không quá / ít nhất N …) |
| KH | KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ |

Q6 (trừ trường hợp…) và Q7 (giao Chính phủ) do máy lấy, không ghi ở đây. Một dòng có thể có nhiều mã nối bằng `+`.

## Xem trước các dòng này

| stt | mã đơn vị | agent đánh | lý do cần xem |
|---|---|---|---|
| 16 | D56.K3 | KH | có KH |
| 17 | D56.K2 | KH | có KH |
| 19 | D36.K1.b | Q1 | agent không chắc |
| 22 | D51.K1.a | KH | có KH |
| 24 | D22.K1 | Q8+KH | có KH |
| 27 | D40.K1 | KH | có KH, agent không chắc |
| 42 | D57.K6 | KH | có KH |
| 46 | D46.K3 | KH | có KH |
| 48 | D29.K3 | Q1+MS+KH | có KH, agent không chắc |
| 52 | D42.K3 | Q2+KH | có KH |
| 53 | D14.K1 | Q2+MS+KH | có KH |
| 54 | D58.K2 | KH | có KH |
| 62 | D18.K2 | Q1+Q2+KH | có KH |

(Dòng D18 stt 8, 34, 37, 61 agent đổi từ Q1 sang Q8; nếu bạn đọc là Q1 hay KH thì sửa các dòng đó.)

---
## Từng dòng, theo thứ tự đã xáo

### 1. D16.K2
- **Điều:** Nghĩa vụ cung cấp thông tin khi giao kết hợp đồng lao động
- **Chữ luật:** Người lao động phải cung cấp thông tin trung thực cho người sử dụng lao động về họ tên, ngày tháng năm sinh, giới tính, nơi cư trú, trình độ học vấn, trình độ kỹ năng nghề, xác nhận tình trạng sức khỏe và vấn đề khác liên quan trực tiếp đến việc giao kết hợp đồng lao động mà người sử dụng lao động yêu cầu.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** nghĩa vụ phải cung cấp thông tin

### 2. D17.K1
- **Điều:** Hành vi người sử dụng lao động không được làm khi giao kết, thực hiện hợp đồng lao động
- **Chữ luật:** Giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ của người lao động.
- **Agent đánh:** **c** → **Q5** (cấm / chỉ được khi)
- **Lý do của agent:** cấm qua tiêu đề Điều: không được giữ giấy tờ

### 3. D51.K1
- **Điều:** Xử lý hợp đồng lao động vô hiệu
- **Chữ luật:** Khi hợp đồng lao động bị tuyên bố vô hiệu từng phần thì xử lý như sau:
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** câu dẫn thuần giới thiệu cách xử lý ở các điểm

### 4. D37.K1
- **Điều:** Trường hợp người sử dụng lao động không được thực hiện quyền đơn phương chấm dứt hợp đồng lao động
- **Chữ luật:** Người lao động ốm đau hoặc bị tai nạn, bệnh nghề nghiệp đang điều trị, điều dưỡng theo chỉ định của cơ sở khám bệnh, chữa bệnh có thẩm quyền, trừ trường hợp quy định tại điểm b khoản 1 Điều 36 của Bộ luật này.
- **Agent đánh:** **c** → **Q5** (cấm / chỉ được khi)
- **Lý do của agent:** không được đơn phương chấm dứt khi NLĐ đang điều trị; trừ là Q6

### 5. D52.K1
- **Điều:** Cho thuê lại lao động
- **Chữ luật:** Cho thuê lại lao động là việc người lao động giao kết hợp đồng lao động với một người sử dụng lao động là doanh nghiệp cho thuê lại lao động, sau đó người lao động được chuyển sang làm việc và chịu sự điều hành của người sử dụng lao động khác mà vẫn duy trì quan hệ lao động với người sử dụng lao động đã giao kết hợp đồng lao động.
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …"))
- **Lý do của agent:** định nghĩa cho thuê lại lao động

### 6. D35.K2.dd
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người lao động
- **Câu dẫn:** Người lao động có quyền đơn phương chấm dứt hợp đồng lao động không cần báo trước trong trường hợp sau đây:
- **Chữ luật:** Lao động nữ mang thai phải nghỉ việc theo quy định tại khoản 1 Điều 138 của Bộ luật này;
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q4** (không cần … trong trường hợp)
- **Lý do của agent:** quyền chấm dứt, không cần báo trước khi Z

### 7. D35.K2.g
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người lao động
- **Câu dẫn:** Người lao động có quyền đơn phương chấm dứt hợp đồng lao động không cần báo trước trong trường hợp sau đây:
- **Chữ luật:** Người sử dụng lao động cung cấp thông tin không trung thực theo quy định tại khoản 1 Điều 16 của Bộ luật này làm ảnh hưởng đến việc thực hiện hợp đồng lao động.
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q4** (không cần … trong trường hợp)
- **Lý do của agent:** quyền chấm dứt, không cần báo trước khi Z

### 8. D18.K4.d
- **Điều:** Thẩm quyền giao kết hợp đồng lao động
- **Câu dẫn:** Người giao kết hợp đồng lao động bên phía người lao động là người thuộc một trong các trường hợp sau đây:
- **Chữ luật:** Người lao động được những người lao động trong nhóm ủy quyền hợp pháp giao kết hợp đồng lao động.
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …"))
- **Lý do của agent:** câu dẫn 'người giao kết ... là người thuộc': định nghĩa người giao kết hợp lệ

### 9. D57.K2
- **Điều:** Quyền và nghĩa vụ của bên thuê lại lao động
- **Chữ luật:** Không được phân biệt đối xử về điều kiện lao động đối với người lao động thuê lại so với người lao động của mình.
- **Agent đánh:** **c** → **Q5** (cấm / chỉ được khi)
- **Lý do của agent:** không được phân biệt đối xử, có chữ 'không được' nên không phải động từ trần

### 10. D48.K3.b
- **Điều:** Trách nhiệm khi chấm dứt hợp đồng lao động
- **Câu dẫn:** Người sử dụng lao động có trách nhiệm sau đây:
- **Chữ luật:** Cung cấp bản sao các tài liệu liên quan đến quá trình làm việc của người lao động nếu người lao động có yêu cầu. Chi phí sao, gửi tài liệu do người sử dụng lao động trả.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** trách nhiệm cung cấp bản sao nếu có yêu cầu; chịu chi phí

### 11. D36.K1.c
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động
- **Câu dẫn:** Người sử dụng lao động có quyền đơn phương chấm dứt hợp đồng lao động trong trường hợp sau đây: Khi sức khỏe của người lao động bình phục thì người sử dụng lao động xem xét để tiếp tục giao kết hợp đồng lao động với người lao động;
- **Chữ luật:** Do thiên tai, hỏa hoạn, dịch bệnh nguy hiểm, địch họa hoặc di dời, thu hẹp sản xuất, kinh doanh theo yêu cầu của cơ quan nhà nước có thẩm quyền mà người sử dụng lao động đã tìm mọi biện pháp khắc phục nhưng vẫn buộc phải giảm chỗ làm việc;
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** quyền đơn phương chấm dứt khi điều kiện Z

### 12. D20.K1.b
- **Điều:** Loại hợp đồng lao động
- **Câu dẫn:** Hợp đồng lao động phải được giao kết theo một trong các loại sau đây:
- **Chữ luật:** Hợp đồng lao động xác định thời hạn là hợp đồng mà trong đó hai bên xác định thời hạn, thời điểm chấm dứt hiệu lực của hợp đồng trong thời gian không quá 36 tháng kể từ thời điểm có hiệu lực của hợp đồng.
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …")) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** định nghĩa HĐ xác định thời hạn, không quá 36 tháng

### 13. D31
- **Điều:** Nhận lại người lao động hết thời hạn tạm hoãn thực hiện hợp đồng lao động
- **Chữ luật:** Trong thời hạn 15 ngày kể từ ngày hết thời hạn tạm hoãn thực hiện hợp đồng lao động, người lao động phải có mặt tại nơi làm việc và người sử dụng lao động phải nhận người lao động trở lại làm công việc theo hợp đồng lao động đã giao kết nếu hợp đồng lao động còn thời hạn, trừ trường hợp hai bên có thỏa thuận hoặc pháp luật có quy định khác.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** hai bên phải có mặt/nhận lại trong 15 ngày; trừ là Q6

### 14. D50
- **Điều:** Thẩm quyền tuyên bố hợp đồng lao động vô hiệu
- **Chữ luật:** Tòa án nhân dân có quyền tuyên bố hợp đồng lao động vô hiệu.
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** Tòa án có quyền tuyên bố vô hiệu

### 15. D49.K1
- **Điều:** Hợp đồng lao động vô hiệu
- **Chữ luật:** Hợp đồng lao động vô hiệu toàn bộ trong trường hợp sau đây:
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** câu dẫn thuần; trạng thái vô hiệu đi vào các điểm con

### 16. D56.K3  ⚠ có KH
- **Điều:** Quyền và nghĩa vụ của doanh nghiệp cho thuê lại lao động
- **Câu dẫn:** Ngoài các quyền và nghĩa vụ quy định tại Điều 6 của Bộ luật này, doanh nghiệp cho thuê lại lao động có các quyền và nghĩa vụ sau đây:
- **Chữ luật:** Thông báo cho bên thuê lại lao động biết sơ yếu lý lịch của người lao động, yêu cầu của người lao động;
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** động từ trần dưới tiêu đề quyền và nghĩa vụ (như D57)

### 17. D56.K2  ⚠ có KH
- **Điều:** Quyền và nghĩa vụ của doanh nghiệp cho thuê lại lao động
- **Câu dẫn:** Ngoài các quyền và nghĩa vụ quy định tại Điều 6 của Bộ luật này, doanh nghiệp cho thuê lại lao động có các quyền và nghĩa vụ sau đây:
- **Chữ luật:** Thông báo cho người lao động biết nội dung của hợp đồng cho thuê lại lao động;
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** động từ trần dưới tiêu đề quyền và nghĩa vụ (như D57)

### 18. D53.K2.c
- **Điều:** Nguyên tắc hoạt động cho thuê lại lao động
- **Câu dẫn:** Bên thuê lại lao động được sử dụng lao động thuê lại trong trường hợp sau đây:
- **Chữ luật:** Có nhu cầu sử dụng lao động trình độ chuyên môn, kỹ thuật cao.
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** được sử dụng lao động thuê lại khi Z

### 19. D36.K1.b  ⚠ agent không chắc
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động
- **Câu dẫn:** Người sử dụng lao động có quyền đơn phương chấm dứt hợp đồng lao động trong trường hợp sau đây: Khi sức khỏe của người lao động bình phục thì người sử dụng lao động xem xét để tiếp tục giao kết hợp đồng lao động với người lao động;
- **Chữ luật:** Người lao động bị ốm đau, tai nạn đã điều trị 12 tháng liên tục đối với người làm việc theo hợp đồng lao động không xác định thời hạn hoặc đã điều trị 06 tháng liên tục đối với người làm việc theo hợp đồng lao động xác định thời hạn có thời hạn từ 12 tháng đến 36 tháng hoặc quá nửa thời hạn hợp đồng lao động đối với người làm việc theo hợp đồng lao động xác định thời hạn có thời hạn dưới 12 tháng mà khả năng lao động chưa hồi phục.
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** quyền chấm dứt; ngưỡng 12/06 tháng nằm trong điều kiện Z, không phải mức MS

### 20. D34.K7
- **Điều:** Các trường hợp chấm dứt hợp đồng lao động
- **Chữ luật:** Người sử dụng lao động là cá nhân chết; bị Tòa án tuyên bố mất năng lực hành vi dân sự, mất tích hoặc đã chết. Người sử dụng lao động không phải là cá nhân chấm dứt hoạt động hoặc bị cơ quan chuyên môn về đăng ký kinh doanh thuộc Ủy ban nhân dân cấp tỉnh ra thông báo không có người đại diện theo pháp luật, người được ủy quyền thực hiện quyền và nghĩa vụ của người đại diện theo pháp luật.
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** HĐ chấm dứt khi NSDLĐ chết/chấm dứt hoạt động

### 21. D17.K2
- **Điều:** Hành vi người sử dụng lao động không được làm khi giao kết, thực hiện hợp đồng lao động
- **Chữ luật:** Yêu cầu người lao động phải thực hiện biện pháp bảo đảm bằng tiền hoặc tài sản khác cho việc thực hiện hợp đồng lao động.
- **Agent đánh:** **c** → **Q5** (cấm / chỉ được khi)
- **Lý do của agent:** cấm qua tiêu đề: yêu cầu biện pháp bảo đảm

### 22. D51.K1.a  ⚠ có KH
- **Điều:** Xử lý hợp đồng lao động vô hiệu
- **Câu dẫn:** Khi hợp đồng lao động bị tuyên bố vô hiệu từng phần thì xử lý như sau:
- **Chữ luật:** Quyền, nghĩa vụ và lợi ích của hai bên được giải quyết theo thỏa ước lao động tập thể đang áp dụng; trường hợp không có thỏa ước lao động tập thể thì thực hiện theo quy định của pháp luật;
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** luật chọn nguồn giải quyết (thỏa ước, nếu không thì pháp luật); không mẫu nào

### 23. D34.K8
- **Điều:** Các trường hợp chấm dứt hợp đồng lao động
- **Chữ luật:** Người lao động bị xử lý kỷ luật sa thải.
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** HĐ chấm dứt khi bị sa thải

### 24. D22.K1  ⚠ có KH
- **Điều:** Phụ lục hợp đồng lao động
- **Chữ luật:** Phụ lục hợp đồng lao động là bộ phận của hợp đồng lao động và có hiệu lực như hợp đồng lao động.
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …")) + **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** phụ lục là bộ phận HĐ (Q8); 'có hiệu lực như HĐ' tương đương hiệu lực, không mẫu nào

### 25. D35.K1.a
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người lao động
- **Câu dẫn:** Người lao động có quyền đơn phương chấm dứt hợp đồng lao động nhưng phải báo trước cho người sử dụng lao động như sau:
- **Chữ luật:** Ít nhất 45 ngày nếu làm việc theo hợp đồng lao động không xác định thời hạn;
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** câu dẫn quyền + phải báo trước; ít nhất 45 ngày

### 26. D53.K2.b
- **Điều:** Nguyên tắc hoạt động cho thuê lại lao động
- **Câu dẫn:** Bên thuê lại lao động được sử dụng lao động thuê lại trong trường hợp sau đây:
- **Chữ luật:** Thay thế người lao động trong thời gian nghỉ thai sản, bị tai nạn lao động, bệnh nghề nghiệp hoặc phải thực hiện các nghĩa vụ công dân;
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** được sử dụng lao động thuê lại khi Z

### 27. D40.K1  ⚠ có KH, agent không chắc
- **Điều:** Nghĩa vụ của người lao động khi đơn phương chấm dứt hợp đồng lao động trái pháp luật
- **Chữ luật:** Không được trợ cấp thôi việc.
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** 'không được trợ cấp' là mất quyền hưởng, không phải cấm Q5

### 28. D42.K1
- **Điều:** Nghĩa vụ của người sử dụng lao động trong trường hợp thay đổi cơ cấu, công nghệ hoặc vì lý do kinh tế
- **Chữ luật:** Những trường hợp sau đây được coi là thay đổi cơ cấu, công nghệ:
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** câu dẫn thuần giới thiệu danh sách trường hợp

### 29. D42.K2
- **Điều:** Nghĩa vụ của người sử dụng lao động trong trường hợp thay đổi cơ cấu, công nghệ hoặc vì lý do kinh tế
- **Chữ luật:** Những trường hợp sau đây được coi là vì lý do kinh tế:
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** câu dẫn thuần giới thiệu danh sách trường hợp

### 30. D36.K1.e
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động
- **Câu dẫn:** Người sử dụng lao động có quyền đơn phương chấm dứt hợp đồng lao động trong trường hợp sau đây: Khi sức khỏe của người lao động bình phục thì người sử dụng lao động xem xét để tiếp tục giao kết hợp đồng lao động với người lao động;
- **Chữ luật:** Người lao động tự ý bỏ việc mà không có lý do chính đáng từ 05 ngày làm việc liên tục trở lên;
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** quyền chấm dứt; 05 ngày là ngưỡng trong điều kiện

### 31. D41.K3
- **Điều:** Nghĩa vụ của người sử dụng lao động khi đơn phương chấm dứt hợp đồng lao động trái pháp luật
- **Chữ luật:** Trường hợp người sử dụng lao động không muốn nhận lại người lao động và người lao động đồng ý thì ngoài khoản tiền người sử dụng lao động phải trả theo quy định tại khoản 1 Điều này và trợ cấp thôi việc theo quy định tại Điều 46 của Bộ luật này, hai bên thỏa thuận khoản tiền bồi thường thêm cho người lao động nhưng ít nhất bằng 02 tháng tiền lương theo hợp đồng lao động để chấm dứt hợp đồng lao động.
- **Agent đánh:** **c** → **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** bồi thường thêm ít nhất 02 tháng lương khi Z

### 32. D34.K3
- **Điều:** Các trường hợp chấm dứt hợp đồng lao động
- **Chữ luật:** Hai bên thỏa thuận chấm dứt hợp đồng lao động.
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** HĐ chấm dứt khi hai bên thỏa thuận

### 33. D42.K4
- **Điều:** Nghĩa vụ của người sử dụng lao động trong trường hợp thay đổi cơ cấu, công nghệ hoặc vì lý do kinh tế
- **Chữ luật:** Trong trường hợp vì lý do kinh tế mà nhiều người lao động có nguy cơ mất việc làm, phải thôi việc thì người sử dụng lao động phải xây dựng và thực hiện phương án sử dụng lao động theo quy định tại Điều 44 của Bộ luật này.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** phải xây dựng phương án khi Z

### 34. D18.K4.c
- **Điều:** Thẩm quyền giao kết hợp đồng lao động
- **Câu dẫn:** Người giao kết hợp đồng lao động bên phía người lao động là người thuộc một trong các trường hợp sau đây:
- **Chữ luật:** Người chưa đủ 15 tuổi và người đại diện theo pháp luật của người đó;
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …"))
- **Lý do của agent:** câu dẫn 'người giao kết ... là người thuộc': định nghĩa người giao kết hợp lệ

### 35. D44.K2
- **Điều:** Phương án sử dụng lao động
- **Chữ luật:** Khi xây dựng phương án sử dụng lao động, người sử dụng lao động phải trao đổi ý kiến với tổ chức đại diện người lao động tại cơ sở đối với nơi có tổ chức đại diện người lao động tại cơ sở. Phương án sử dụng lao động phải được thông báo công khai cho người lao động biết trong thời hạn 15 ngày kể từ ngày được thông qua.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** phải trao đổi; phải thông báo trong 15 ngày

### 36. D36.K3
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động
- **Chữ luật:** Khi đơn phương chấm dứt hợp đồng lao động quy định tại điểm d và điểm e khoản 1 Điều này thì người sử dụng lao động không phải báo trước cho người lao động.
- **Agent đánh:** **c** → **Q4** (không cần … trong trường hợp)
- **Lý do của agent:** không phải báo trước khi chấm dứt theo điểm d, e

### 37. D18.K3.b
- **Điều:** Thẩm quyền giao kết hợp đồng lao động
- **Câu dẫn:** Người giao kết hợp đồng lao động bên phía người sử dụng lao động là người thuộc một trong các trường hợp sau đây:
- **Chữ luật:** Người đứng đầu cơ quan, tổ chức có tư cách pháp nhân theo quy định của pháp luật hoặc người được ủy quyền theo quy định của pháp luật;
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …"))
- **Lý do của agent:** câu dẫn 'người giao kết ... là người thuộc': định nghĩa người giao kết hợp lệ

### 38. D55.K2.dd
- **Điều:** Hợp đồng cho thuê lại lao động
- **Câu dẫn:** Hợp đồng cho thuê lại lao động gồm các nội dung chủ yếu sau đây:
- **Chữ luật:** Nghĩa vụ của mỗi bên đối với người lao động.
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** liệt kê nội dung hợp đồng

### 39. D30.K1.h
- **Điều:** Tạm hoãn thực hiện hợp đồng lao động
- **Câu dẫn:** Các trường hợp tạm hoãn thực hiện hợp đồng lao động bao gồm:
- **Chữ luật:** Trường hợp khác do hai bên thỏa thuận.
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** tạm hoãn HĐ khi hai bên thỏa thuận

### 40. D30.K1.a
- **Điều:** Tạm hoãn thực hiện hợp đồng lao động
- **Câu dẫn:** Các trường hợp tạm hoãn thực hiện hợp đồng lao động bao gồm:
- **Chữ luật:** Người lao động thực hiện nghĩa vụ quân sự, nghĩa vụ tham gia Dân quân tự vệ;
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** tạm hoãn HĐ khi thực hiện nghĩa vụ quân sự

### 41. D35.K1.b
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người lao động
- **Câu dẫn:** Người lao động có quyền đơn phương chấm dứt hợp đồng lao động nhưng phải báo trước cho người sử dụng lao động như sau:
- **Chữ luật:** Ít nhất 30 ngày nếu làm việc theo hợp đồng lao động xác định thời hạn có thời hạn từ 12 tháng đến 36 tháng;
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** câu dẫn quyền + phải báo trước; ít nhất 30 ngày

### 42. D57.K6  ⚠ có KH
- **Điều:** Quyền và nghĩa vụ của bên thuê lại lao động
- **Chữ luật:** Cung cấp cho doanh nghiệp cho thuê lại lao động chứng cứ về hành vi vi phạm kỷ luật lao động của người lao động thuê lại để xem xét xử lý kỷ luật lao động.
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** D57 động từ trần dưới tiêu đề quyền và nghĩa vụ (QUY_UOC)

### 43. D36.K1.dd
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động
- **Câu dẫn:** Người sử dụng lao động có quyền đơn phương chấm dứt hợp đồng lao động trong trường hợp sau đây: Khi sức khỏe của người lao động bình phục thì người sử dụng lao động xem xét để tiếp tục giao kết hợp đồng lao động với người lao động;
- **Chữ luật:** Người lao động đủ tuổi nghỉ hưu theo quy định tại Điều 169 của Bộ luật này, trừ trường hợp có thỏa thuận khác;
- **Agent đánh:** **c** → **Q1** (có quyền)
- **Lý do của agent:** quyền chấm dứt khi đủ tuổi nghỉ hưu; trừ là Q6

### 44. D38
- **Điều:** Hủy bỏ việc đơn phương chấm dứt hợp đồng lao động
- **Chữ luật:** Mỗi bên đều có quyền hủy bỏ việc đơn phương chấm dứt hợp đồng lao động trước khi hết thời hạn báo trước nhưng phải thông báo bằng văn bản và phải được bên kia đồng ý.
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** quyền hủy bỏ trước hạn; phải thông báo và được đồng ý

### 45. D35.K1.c
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người lao động
- **Câu dẫn:** Người lao động có quyền đơn phương chấm dứt hợp đồng lao động nhưng phải báo trước cho người sử dụng lao động như sau:
- **Chữ luật:** Ít nhất 03 ngày làm việc nếu làm việc theo hợp đồng lao động xác định thời hạn có thời hạn dưới 12 tháng;
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** câu dẫn quyền + phải báo trước; ít nhất 03 ngày làm việc

### 46. D46.K3  ⚠ có KH
- **Điều:** Trợ cấp thôi việc
- **Chữ luật:** Tiền lương để tính trợ cấp thôi việc là tiền lương bình quân của 06 tháng liền kề theo hợp đồng lao động trước khi người lao động thôi việc.
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** công thức tính tiền lương bình quân 06 tháng, không mẫu nào

### 47. D36.K2.c
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người sử dụng lao động
- **Câu dẫn:** Khi đơn phương chấm dứt hợp đồng lao động trong trường hợp quy định tại các điểm a, b, c, đ và g khoản 1 Điều này, người sử dụng lao động phải báo trước cho người lao động như sau:
- **Chữ luật:** Ít nhất 03 ngày làm việc đối với hợp đồng lao động xác định thời hạn có thời hạn dưới 12 tháng và đối với trường hợp quy định tại điểm b khoản 1 Điều này;
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** phải báo trước ít nhất 03 ngày làm việc

### 48. D29.K3  ⚠ có KH, agent không chắc
- **Điều:** Chuyển người lao động làm công việc khác so với hợp đồng lao động
- **Chữ luật:** Người lao động chuyển sang làm công việc khác so với hợp đồng lao động được trả lương theo công việc mới. Nếu tiền lương của công việc mới thấp hơn tiền lương của công việc cũ thì được giữ nguyên tiền lương của công việc cũ trong thời hạn 30 ngày làm việc. Tiền lương theo công việc mới ít nhất phải bằng 85% tiền lương của công việc cũ nhưng không thấp hơn mức lương tối thiểu.
- **Agent đánh:** **c** → **Q1** (có quyền) + **MS** (mức số (không quá / ít nhất N …)) + **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** được trả lương, giữ lương 30 ngày; 85% lương cũ và sàn lương tối thiểu là mức tương đối

### 49. D45.K1
- **Điều:** Thông báo chấm dứt hợp đồng lao động
- **Chữ luật:** Người sử dụng lao động phải thông báo bằng văn bản cho người lao động về việc chấm dứt hợp đồng lao động khi hợp đồng lao động chấm dứt theo quy định của Bộ luật này, trừ trường hợp quy định tại các khoản 4, 5, 6, 7 và 8 Điều 34 của Bộ luật này.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** phải thông báo bằng văn bản; trừ là Q6

### 50. D20.K2.b
- **Điều:** Loại hợp đồng lao động
- **Câu dẫn:** Khi hợp đồng lao động quy định tại điểm b khoản 1 Điều này hết hạn mà người lao động vẫn tiếp tục làm việc thì thực hiện như sau:
- **Chữ luật:** Nếu hết thời hạn 30 ngày kể từ ngày hợp đồng lao động hết hạn mà hai bên không ký kết hợp đồng lao động mới thì hợp đồng đã giao kết theo quy định tại điểm b khoản 1 Điều này trở thành hợp đồng lao động không xác định thời hạn;
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** quá 30 ngày không ký mới thì trở thành HĐ không xác định thời hạn

### 51. D21.K1.c
- **Điều:** Nội dung hợp đồng lao động
- **Câu dẫn:** Hợp đồng lao động phải có những nội dung chủ yếu sau đây:
- **Chữ luật:** Công việc và địa điểm làm việc;
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** liệt kê nội dung hợp đồng

### 52. D42.K3  ⚠ có KH
- **Điều:** Nghĩa vụ của người sử dụng lao động trong trường hợp thay đổi cơ cấu, công nghệ hoặc vì lý do kinh tế
- **Chữ luật:** Trường hợp thay đổi cơ cấu, công nghệ mà ảnh hưởng đến việc làm của nhiều người lao động thì người sử dụng lao động phải xây dựng và thực hiện phương án sử dụng lao động theo quy định tại Điều 44 của Bộ luật này; trường hợp có chỗ làm việc mới thì ưu tiên đào tạo lại người lao động để tiếp tục sử dụng.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ)) + **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** phải xây dựng phương án; 'ưu tiên đào tạo lại' không phải 'phải', không mẫu nào

### 53. D14.K1  ⚠ có KH
- **Điều:** Hình thức hợp đồng lao động
- **Chữ luật:** Hợp đồng lao động phải được giao kết bằng văn bản và được làm thành 02 bản, người lao động giữ 01 bản, người sử dụng lao động giữ 01 bản, trừ trường hợp quy định tại khoản 2 Điều này. Hợp đồng lao động được giao kết thông qua phương tiện điện tử dưới hình thức thông điệp dữ liệu theo quy định của pháp luật về giao dịch điện tử có giá trị như hợp đồng lao động bằng văn bản.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …)) + **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** phải văn bản, đúng 02 bản; HĐ điện tử 'có giá trị như' văn bản không mẫu nào

### 54. D58.K2  ⚠ có KH
- **Điều:** Quyền và nghĩa vụ của người lao động thuê lại
- **Câu dẫn:** Ngoài các quyền và nghĩa vụ theo quy định tại Điều 5 của Bộ luật này, người lao động thuê lại có các quyền và nghĩa vụ sau đây:
- **Chữ luật:** Chấp hành kỷ luật lao động, nội quy lao động; tuân theo sự quản lý, điều hành, giám sát hợp pháp của bên thuê lại lao động;
- **Agent đánh:** **c** → **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** động từ trần dưới tiêu đề quyền và nghĩa vụ (như D57)

### 55. D34.K1
- **Điều:** Các trường hợp chấm dứt hợp đồng lao động
- **Chữ luật:** Hết hạn hợp đồng lao động, trừ trường hợp quy định tại khoản 4 Điều 177 của Bộ luật này.
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** HĐ chấm dứt khi hết hạn; trừ là Q6

### 56. D49.K2
- **Điều:** Hợp đồng lao động vô hiệu
- **Chữ luật:** Hợp đồng lao động vô hiệu từng phần khi nội dung của phần đó vi phạm pháp luật nhưng không ảnh hưởng đến các phần còn lại của hợp đồng.
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** HĐ vô hiệu từng phần khi Z

### 57. D37.K3
- **Điều:** Trường hợp người sử dụng lao động không được thực hiện quyền đơn phương chấm dứt hợp đồng lao động
- **Chữ luật:** Người lao động nữ mang thai; người lao động đang nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi.
- **Agent đánh:** **c** → **Q5** (cấm / chỉ được khi)
- **Lý do của agent:** không được đơn phương chấm dứt khi mang thai, nuôi con dưới 12 tháng

### 58. D20.K2
- **Điều:** Loại hợp đồng lao động
- **Chữ luật:** Khi hợp đồng lao động quy định tại điểm b khoản 1 Điều này hết hạn mà người lao động vẫn tiếp tục làm việc thì thực hiện như sau:
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** câu dẫn thuần giới thiệu các điểm

### 59. D48.K1.a
- **Điều:** Trách nhiệm khi chấm dứt hợp đồng lao động
- **Câu dẫn:** Trong thời hạn 14 ngày làm việc kể từ ngày chấm dứt hợp đồng lao động, hai bên có trách nhiệm thanh toán đầy đủ các khoản tiền có liên quan đến quyền lợi của mỗi bên, trừ trường hợp sau đây có thể kéo dài nhưng không được quá 30 ngày:
- **Chữ luật:** Người sử dụng lao động không phải là cá nhân chấm dứt hoạt động;
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ)) + **MS** (mức số (không quá / ít nhất N …))
- **Lý do của agent:** thời hạn thanh toán được kéo dài không quá 30 ngày khi NSDLĐ chấm dứt hoạt động

### 60. D30.K1.g
- **Điều:** Tạm hoãn thực hiện hợp đồng lao động
- **Câu dẫn:** Các trường hợp tạm hoãn thực hiện hợp đồng lao động bao gồm:
- **Chữ luật:** Người lao động được ủy quyền để thực hiện quyền, trách nhiệm của doanh nghiệp đối với phần vốn của doanh nghiệp đầu tư tại doanh nghiệp khác;
- **Agent đánh:** **c** → **TT** (sự kiện dẫn tới trạng thái (chấm dứt, vô hiệu, có hiệu lực…))
- **Lý do của agent:** tạm hoãn HĐ khi được ủy quyền quản lý vốn

### 61. D18.K4.b
- **Điều:** Thẩm quyền giao kết hợp đồng lao động
- **Câu dẫn:** Người giao kết hợp đồng lao động bên phía người lao động là người thuộc một trong các trường hợp sau đây:
- **Chữ luật:** Người lao động từ đủ 15 tuổi đến chưa đủ 18 tuổi khi có sự đồng ý bằng văn bản của người đại diện theo pháp luật của người đó;
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …"))
- **Lý do của agent:** định nghĩa người giao kết hợp lệ: 15-18 tuổi khi có đồng ý văn bản

### 62. D18.K2  ⚠ có KH
- **Điều:** Thẩm quyền giao kết hợp đồng lao động
- **Chữ luật:** Đối với công việc theo mùa vụ, công việc nhất định có thời hạn dưới 12 tháng thì nhóm người lao động từ đủ 18 tuổi trở lên có thể ủy quyền cho một người lao động trong nhóm để giao kết hợp đồng lao động; trong trường hợp này, hợp đồng lao động phải được giao kết bằng văn bản và có hiệu lực như giao kết với từng người lao động. Hợp đồng lao động do người được ủy quyền ký kết phải kèm theo danh sách ghi rõ họ tên, ngày tháng năm sinh, giới tính, nơi cư trú và chữ ký của từng người lao động.
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q2** (phải làm (nghĩa vụ)) + **KH** (KHÁC: có quy tắc nhưng mẫu nào cũng không diễn đạt đủ)
- **Lý do của agent:** có thể ủy quyền; phải văn bản, kèm danh sách; 'hiệu lực như từng người' không mẫu nào

### 63. D37.K2
- **Điều:** Trường hợp người sử dụng lao động không được thực hiện quyền đơn phương chấm dứt hợp đồng lao động
- **Chữ luật:** Người lao động đang nghỉ hằng năm, nghỉ việc riêng và trường hợp nghỉ khác được người sử dụng lao động đồng ý.
- **Agent đánh:** **c** → **Q5** (cấm / chỉ được khi)
- **Lý do của agent:** không được đơn phương chấm dứt khi đang nghỉ

### 64. D35.K2.c
- **Điều:** Quyền đơn phương chấm dứt hợp đồng lao động của người lao động
- **Câu dẫn:** Người lao động có quyền đơn phương chấm dứt hợp đồng lao động không cần báo trước trong trường hợp sau đây:
- **Chữ luật:** Bị người sử dụng lao động ngược đãi, đánh đập hoặc có lời nói, hành vi nhục mạ, hành vi làm ảnh hưởng đến sức khỏe, nhân phẩm, danh dự; bị cưỡng bức lao động;
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q4** (không cần … trong trường hợp)
- **Lý do của agent:** quyền chấm dứt, không cần báo trước khi Z

### 65. D44.K1.dd
- **Điều:** Phương án sử dụng lao động
- **Câu dẫn:** Phương án sử dụng lao động phải có những nội dung chủ yếu sau đây:
- **Chữ luật:** Biện pháp và nguồn tài chính bảo đảm thực hiện phương án.
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** liệt kê nội dung phương án

### 66. D20.K1.a
- **Điều:** Loại hợp đồng lao động
- **Câu dẫn:** Hợp đồng lao động phải được giao kết theo một trong các loại sau đây:
- **Chữ luật:** Hợp đồng lao động không xác định thời hạn là hợp đồng mà trong đó hai bên không xác định thời hạn, thời điểm chấm dứt hiệu lực của hợp đồng;
- **Agent đánh:** **c** → **Q8** (định nghĩa ("X là …"))
- **Lý do của agent:** định nghĩa HĐ không xác định thời hạn

### 67. D19.K1
- **Điều:** Giao kết nhiều hợp đồng lao động
- **Chữ luật:** Người lao động có thể giao kết nhiều hợp đồng lao động với nhiều người sử dụng lao động nhưng phải bảo đảm thực hiện đầy đủ các nội dung đã giao kết.
- **Agent đánh:** **c** → **Q1** (có quyền) + **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** có thể giao kết nhiều HĐ nhưng phải bảo đảm thực hiện

### 68. D44.K1.d
- **Điều:** Phương án sử dụng lao động
- **Câu dẫn:** Phương án sử dụng lao động phải có những nội dung chủ yếu sau đây:
- **Chữ luật:** Quyền và nghĩa vụ của người sử dụng lao động, người lao động và các bên liên quan trong việc thực hiện phương án sử dụng lao động;
- **Agent đánh:** **k** (không có quy tắc)
- **Lý do của agent:** liệt kê nội dung phương án

### 69. D41.K2
- **Điều:** Nghĩa vụ của người sử dụng lao động khi đơn phương chấm dứt hợp đồng lao động trái pháp luật
- **Chữ luật:** Trường hợp người lao động không muốn tiếp tục làm việc thì ngoài khoản tiền phải trả quy định tại khoản 1 Điều này người sử dụng lao động phải trả trợ cấp thôi việc theo quy định tại Điều 46 của Bộ luật này để chấm dứt hợp đồng lao động.
- **Agent đánh:** **c** → **Q2** (phải làm (nghĩa vụ))
- **Lý do của agent:** phải trả trợ cấp thôi việc khi NLĐ không muốn làm tiếp

---
## Cuối cùng: X sẽ báo hai biên

- **Biên thấp:** dòng bạn đánh `?` tính là *không khớp*.
- **Biên cao:** dòng bạn đánh `?` tính là *khớp*.
- Cả hai tính trên 60 dòng có quy tắc đầu tiên, theo luật A70. Quyết định (a)/(b) là của bạn.
