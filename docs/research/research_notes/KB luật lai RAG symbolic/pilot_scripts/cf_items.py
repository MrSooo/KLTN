# (id, Điều, tình huống, mệnh đề, nhãn mong đợi theo luật SAU sửa đổi giả định, nhãn theo luật gốc)
AMEND={ # Điều -> list (chuỗi cũ, chuỗi mới)
 'D25':[('Không quá 180 ngày đối với','Không quá 120 ngày đối với'),('Không quá 60 ngày đối với','Không quá 45 ngày đối với')],
 'D35':[('Ít nhất 45 ngày nếu','Ít nhất 60 ngày nếu'),('Ít nhất 30 ngày nếu','Ít nhất 20 ngày nếu')],
 'D123':[('là 06 tháng kể từ','là 04 tháng kể từ')],
 'D113':[('12 ngày làm việc đối với người làm công việc trong điều kiện bình thường','10 ngày làm việc đối với người làm công việc trong điều kiện bình thường')],
 'D98':[('Vào ngày nghỉ hằng tuần, ít nhất bằng 200%','Vào ngày nghỉ hằng tuần, ít nhất bằng 150%')],
 'D125':[('05 ngày cộng dồn trong thời hạn 30 ngày','03 ngày cộng dồn trong thời hạn 30 ngày')],
}
ITEMS=[
 ('C01','D25','Công ty M tuyển anh B làm kỹ sư phần mềm, vị trí yêu cầu bằng đại học. Hai bên thỏa thuận thử việc 50 ngày, đây là lần thử việc đầu tiên cho công việc này.','Thời gian thử việc 50 ngày này phù hợp với quy định về thời gian thử việc tối đa.','sai','đúng'),
 ('C02','D25','Công ty M tuyển anh B làm kỹ sư phần mềm, vị trí yêu cầu bằng đại học. Hai bên thỏa thuận thử việc 40 ngày, đây là lần thử việc đầu tiên cho công việc này.','Thời gian thử việc 40 ngày này phù hợp với quy định về thời gian thử việc tối đa.','đúng','đúng'),
 ('C03','D25','Bà H được bổ nhiệm làm người quản lý doanh nghiệp (giám đốc) của công ty cổ phần X theo Luật Doanh nghiệp và được thử việc 150 ngày cho chức danh này.','Công ty X đã quy định thời gian thử việc vượt quá mức tối đa cho phép.','đúng','sai'),
 ('C04','D25','Bà H được bổ nhiệm làm người quản lý doanh nghiệp (giám đốc) của công ty cổ phần X theo Luật Doanh nghiệp và được thử việc 100 ngày cho chức danh này.','Công ty X đã quy định thời gian thử việc vượt quá mức tối đa cho phép.','sai','sai'),
 ('C05','D35','Chị K làm việc cho công ty Y theo hợp đồng lao động không xác định thời hạn và gửi thông báo đơn phương chấm dứt hợp đồng trước 50 ngày so với ngày nghỉ việc. Chị K không thuộc trường hợp được nghỉ không cần báo trước.','Chị K đã báo trước đủ thời hạn theo quy định.','sai','đúng'),
 ('C06','D35','Chị K làm việc cho công ty Y theo hợp đồng lao động không xác định thời hạn và gửi thông báo đơn phương chấm dứt hợp đồng trước 65 ngày so với ngày nghỉ việc. Chị K không thuộc trường hợp được nghỉ không cần báo trước.','Chị K đã báo trước đủ thời hạn theo quy định.','đúng','đúng'),
 ('C07','D123','Anh T có hành vi vi phạm nội quy lao động (đi làm muộn nhiều lần), hành vi này không liên quan đến tài chính, tài sản hay bí mật của công ty. Đến nay đã 5 tháng kể từ ngày xảy ra vi phạm và công ty chưa xử lý kỷ luật.','Công ty vẫn còn thời hiệu để xử lý kỷ luật lao động đối với anh T.','sai','đúng'),
 ('C08','D123','Anh T có hành vi vi phạm nội quy lao động (đi làm muộn nhiều lần), hành vi này không liên quan đến tài chính, tài sản hay bí mật của công ty. Đến nay đã 3 tháng kể từ ngày xảy ra vi phạm và công ty chưa xử lý kỷ luật.','Công ty vẫn còn thời hiệu để xử lý kỷ luật lao động đối với anh T.','đúng','đúng'),
 ('C09','D113','Chị L làm việc đủ 12 tháng cho công ty Z trong điều kiện bình thường (không nặng nhọc, độc hại). Công ty bố trí cho chị nghỉ hằng năm 11 ngày làm việc trong năm đó.','Số ngày nghỉ hằng năm công ty bố trí cho chị L là đủ theo quy định.','đúng','sai'),
 ('C10','D113','Chị L làm việc đủ 12 tháng cho công ty Z trong điều kiện bình thường (không nặng nhọc, độc hại). Công ty bố trí cho chị nghỉ hằng năm 9 ngày làm việc trong năm đó.','Số ngày nghỉ hằng năm công ty bố trí cho chị L là đủ theo quy định.','sai','sai'),
 ('C11','D98','Anh P được công ty yêu cầu làm thêm giờ vào ngày nghỉ hằng tuần và công ty trả lương làm thêm bằng 170% tiền lương theo công việc đang làm của ngày làm việc bình thường.','Mức lương làm thêm giờ công ty trả cho anh P đáp ứng mức tối thiểu theo quy định.','đúng','sai'),
 ('C12','D98','Anh P được công ty yêu cầu làm thêm giờ vào ngày nghỉ hằng tuần và công ty trả lương làm thêm bằng 140% tiền lương theo công việc đang làm của ngày làm việc bình thường.','Mức lương làm thêm giờ công ty trả cho anh P đáp ứng mức tối thiểu theo quy định.','sai','sai'),
 ('C13','D125','Anh Q tự ý bỏ việc 4 ngày cộng dồn trong thời hạn 30 ngày tính từ ngày đầu tiên tự ý bỏ việc và không có lý do chính đáng.','Công ty có thể áp dụng hình thức xử lý kỷ luật sa thải đối với anh Q vì lý do tự ý bỏ việc.','đúng','sai'),
 ('C14','D125','Anh Q tự ý bỏ việc 2 ngày cộng dồn trong thời hạn 30 ngày tính từ ngày đầu tiên tự ý bỏ việc và không có lý do chính đáng.','Công ty có thể áp dụng hình thức xử lý kỷ luật sa thải đối với anh Q vì lý do tự ý bỏ việc.','sai','sai'),
 ('C15','D35','Anh V làm việc theo hợp đồng lao động xác định thời hạn 24 tháng và báo trước 25 ngày cho công ty khi đơn phương chấm dứt hợp đồng. Anh V không thuộc trường hợp được nghỉ không cần báo trước.','Anh V đã báo trước đủ thời hạn theo quy định.','đúng','sai'),
 ('C16','D35','Anh V làm việc theo hợp đồng lao động xác định thời hạn 24 tháng và báo trước 15 ngày cho công ty khi đơn phương chấm dứt hợp đồng. Anh V không thuộc trường hợp được nnghỉ không cần báo trước.'.replace('nghỉ không','nghỉ không').replace('nghỉ không cần','nghỉ không cần'),'Anh V đã báo trước đủ thời hạn theo quy định.','sai','sai'),
]
