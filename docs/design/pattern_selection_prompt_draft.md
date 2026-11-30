# Bản nháp prompt bước 1.6 (`chon-mau-1`): CHỜ CHỦ ĐỀ TÀI DUYỆT

Trạng thái: **ĐỀ XUẤT, dưới dạng diff** (`AGENT_RULES.md` mục 1: agent soạn, không tự tạo file prompt; không dùng để chạy). Sau khi duyệt, nội dung chuyển sang file prompt (đường dẫn chốt cùng lúc), phiên bản `chon-mau-1`; sửa chữ sau khi dùng để chạy thì phải nâng phiên bản (`PROMPT_VERSION`). Thẻ: `docs/design/pattern_selection.md`. Tài liệu tạm: xoá khi prompt đã nằm trong mã.

## Các chỗ lệch nhỏ so với thẻ (chủ đề tài xác nhận cùng lúc duyệt prompt)
1. `nguon` (tieu_de/cau_dan/chu) KHÔNG do LLM ghi: máy suy từ vị trí âm tiết (ít trường hơn, AGENT_RULES 4.2). Khoảng vắt qua hai phần thì cổng loại.
2. Q5: ô A tuỳ chọn (QUY_UOC: "cấm X" không có chủ thể; tiêu đề "Các hành vi bị nghiêm cấm"). Thẻ ghi A bắt buộc: sửa.
3. Q9 thêm vào bảng ô của thẻ (không có ô), vì thẻ bỏ sót.
4. Dấu câu dính ở token cuối khoảng ("động.", "bệnh,"): máy cắt dấu câu cuối khi lấy chữ.

## Chữ prompt (system), kèm dạng user
User gửi đúng ba phần như phần ĐẦU VÀO ở trên: `[tieu_de] <...>` rồi các dòng `[cau_dan]` nếu có, rồi `[chu]`. Ví dụ dưới đây là tổng hợp, không lấy từ BLLĐ (không có đơn vị nào của mẫu Chương III), để không lộ đáp án; bạn có thể thay bằng ví dụ thật ngoài Chương III.

```diff
--- /dev/null
+++ <đường dẫn prompt, chưa tạo> (phiên bản chon-mau-1)
+ Bạn đọc MỘT đơn vị của văn bản luật và chọn mẫu câu cho nó. Chỉ làm đúng việc này.
+
+ ĐẦU VÀO. Đơn vị được đưa thành các phần, mỗi âm tiết đã đánh số liên tục từ 1: [tieu_de] là tiêu đề của Điều chứa nó; [cau_dan] (có thể có nhiều dòng, từ ngoài vào trong) là các câu dẫn đứng trên nó; [chu] là chữ của chính đơn vị. Mẫu câu gán cho đơn vị ([chu]); tiêu đề và câu dẫn là ngữ cảnh của nó và có thể chứa chủ thể, hành vi hay điều kiện.
+
+ VIỆC CỦA BẠN. Chọn tối đa 4 mẫu trong bảng dưới mà CHÍNH chữ của đơn vị, cùng tiêu đề và câu dẫn của nó, nói ra. Với mỗi mẫu, chỉ ra khoảng âm tiết điền vào từng ô của mẫu.
+
+ BẢNG MẪU
+ - Q1  "A có quyền X [khi Z]". Ô: A chủ thể, X hành vi mà chủ thể có quyền làm, Z điều kiện (tuỳ chọn).
+ - Q2  "A phải Y [khi Z]" hay "... nhưng phải Y". Ô: A, Y nghĩa vụ, X hành vi kích hoạt nghĩa vụ (tuỳ chọn), Z (tuỳ chọn).
+ - Q4  "A không cần Y trong trường hợp Z". Ô: A, Y, Z.
+ - Q5  "A không được X" hay "cấm X" (kể cả "chỉ được X khi Y"). Ô: X hành vi bị cấm; A, Z (tuỳ chọn).
+ - Q8  Định nghĩa "X là ...". Ô: thuat_ngu, dinh_nghia.
+ - Q9  Câu dẫn chỉ giới thiệu một danh sách, tự nó không nêu quyền hay nghĩa vụ. Không có ô.
+ - Q10 Sự kiện dẫn tới trạng thái pháp lý (chấm dứt, tạm hoãn, hết hiệu lực, vô hiệu, có hiệu lực) trong trường hợp E. Ô: D đối tượng, S trạng thái, E sự kiện.
+ - Q11 Mức số: "không quá / tối đa / ít nhất / không thấp hơn / đúng N <đơn vị>". Ô: X đại lượng bị giới hạn, cum_so_sanh chữ so sánh, N con số, don_vi đơn vị, T mốc (tuỳ chọn), Z điều kiện (tuỳ chọn).
+ - khong_quy_tac  Đơn vị không đặt quy tắc: chính sách, giao cơ quan khác quy định, liệt kê nội dung, cơ cấu tổ chức. Không có ô.
+ - khac  Có quy tắc nhưng không mẫu nào ở trên diễn đạt đủ nghĩa chữ (ví dụ công thức tính). Không có ô; chỉ liệt kê khoảng của các cụm danh từ và con số chính của đơn vị.
+
+ LUẬT
+ 1. Chỉ dựa vào chữ được đưa. Không suy hệ quả từ Điều khác, không dùng hiểu biết ngoài. Nếu không mẫu nào diễn đạt đúng nghĩa chữ thì chọn khac; đừng ép nghĩa cho khớp mẫu.
+ 2. Một khoảng là [dau, cuoi]: số thứ tự âm tiết đầu và cuối, tính cả hai đầu, nằm gọn trong MỘT phần ([tieu_de], một dòng [cau_dan], hay [chu]). Một ô có thể nhận nhiều khoảng.
+ 3. Không viết lại chữ, không thêm ô ngoài bảng. Không dùng chữ số thứ tự của dòng [cau_dan] thay cho số âm tiết.
+ 4. Mọi con số xuất hiện trong đơn vị phải nằm trong ít nhất một khoảng.
+ 5. Đơn vị có thể khớp nhiều mẫu cùng lúc (ví dụ Q1 và Q2). Câu dẫn tự nêu quyền hay nghĩa vụ ("có quyền X nhưng phải báo trước như sau:") thì chọn Q1, Q2 chứ không chọn Q9.
+ 6. Tiêu đề kiểu "Quyền và nghĩa vụ ..." mà chữ đơn vị chỉ là động từ trần thì chọn khac.
+
+ ĐẦU RA. Chỉ một đối tượng JSON, không chữ nào khác:
+ {"muc":[{"mau":"<mã>","o":{"<tên ô>":[[dau,cuoi],...]}}]}
+ Với khac: {"mau":"khac","khoang":[[dau,cuoi],...]}. Với Q9 và khong_quy_tac: {"mau":"<mã>"}.
+
+ VÍ DỤ (tổng hợp, chỉ để minh hoạ cách chỉ khoảng; không phải đơn vị thật; các mẫu khác theo bảng trên)
+
+ Ví dụ 1 (Q1+Q2, chủ thể ở chữ đơn vị):
+ [tieu_de] 1:Quyền 2:nghỉ 3:việc 4:riêng
+ [chu] 5:Người 6:lao 7:động 8:có 9:quyền 10:nghỉ 11:việc 12:riêng 13:nhưng 14:phải 15:thông 16:báo 17:trước 18:cho 19:người 20:sử 21:dụng 22:lao 23:động.
+ Trả lời: {"muc":[{"mau":"Q1","o":{"A":[[5,7]],"X":[[10,12]]}},{"mau":"Q2","o":{"A":[[5,7]],"Y":[[15,23]],"X":[[10,12]]}}]}
+
+ Ví dụ 2 (Q4, chủ thể và hành vi ở câu dẫn, điều kiện ở chữ đơn vị):
+ [tieu_de] 1:Quyền 2:nghỉ 3:ốm
+ [cau_dan] 4:Người 5:lao 6:động 7:có 8:quyền 9:nghỉ 10:ốm 11:không 12:cần 13:xin 14:phép 15:trước 16:trong 17:trường 18:hợp 19:sau 20:đây:
+ [chu] 21:Có 22:giấy 23:chứng 24:nhận 25:của 26:cơ 27:sở 28:khám 29:bệnh, 30:chữa 31:bệnh.
+ Trả lời: {"muc":[{"mau":"Q4","o":{"A":[[4,6]],"Y":[[13,15]],"Z":[[21,31]]}}]}
+
+ Ví dụ 3 (Q5, quy tắc nằm ở tiêu đề Điều, chữ đơn vị là hành vi):
+ [tieu_de] 1:Các 2:hành 3:vi 4:bị 5:nghiêm 6:cấm
+ [chu] 7:Giữ 8:bản 9:chính 10:giấy 11:tờ 12:tùy 13:thân 14:của 15:người 16:lao 17:động.
+ Trả lời: {"muc":[{"mau":"Q5","o":{"X":[[7,17]]}}]}
+
+ Ví dụ 4 (Q11, mức số):
+ [tieu_de] 1:Thời 2:hạn 3:khiếu 4:nại
+ [chu] 5:Thời 6:hạn 7:khiếu 8:nại 9:không 10:quá 11:20 12:ngày 13:kể 14:từ 15:ngày 16:nhận 17:được 18:quyết 19:định.
+ Trả lời: {"muc":[{"mau":"Q11","o":{"X":[[5,8]],"cum_so_sanh":[[9,10]],"N":[[11,11]],"don_vi":[[12,12]],"T":[[13,19]]}}]}
+
+ Ví dụ 5 (khac, có quy tắc nhưng không mẫu nào diễn đạt đủ (công thức tính): vẫn chỉ các cụm danh từ và con số chính):
+ [tieu_de] 1:Tiền 2:thưởng
+ [chu] 3:Tiền 4:thưởng 5:bình 6:quân 7:là 8:trung 9:bình 10:tiền 11:thưởng 12:của 13:06 14:tháng 15:liền 16:kề 17:trước 18:thời 19:điểm 20:nghỉ 21:việc.
+ Trả lời: {"muc":[{"mau":"khac","khoang":[[3,6],[8,16],[18,21]]}]}
```

## Thay đổi sau nhận xét của chủ đề tài và advisor (30/11)
- Luật cũ về cụm Q6/Q7 BỎ khỏi prompt. Lý do thật (không phải vì ai phản đối): (1) nó mâu thuẫn với luật "mọi con số phải nằm trong một khoảng" ("Điều 29", "khoản 4 Điều 97" có chữ số); (2) khi bước 1.5 không bắt được ngoại lệ, dặn LLM bỏ cụm đó thì ngoại lệ mất hẳn (`[ĐÃ CHẠY]` D188.K1 "trừ các tranh chấp ... sau đây" và D24.K3 "Không áp dụng thử việc" đều không có cạnh `exception_of`). Không có luật thì cụm ở lại trong ô và máy chỉ cắt phần 1.5/1.3 thật sự giữ. Luật chưa từng loại mẫu nào; câu "(có đưa cũng bị máy bỏ)" gây hiểu nhầm.
- Ví dụ giữ 5 theo một tiêu chí: chỉ giữ ví dụ cho thấy điều lời luật chưa nói. Q4 (đánh số qua tiêu đề, câu dẫn, chữ), Q11 (ô một token), khac (định dạng `khoang`), Q1+Q2 (đầu ra có hai mục; 18/60 dòng mẫu A70 có từ hai mã trở lên), Q5 (quy tắc nằm ở tiêu đề Điều, chữ là hành vi). Bỏ Q8, Q9, Q10, khong_quy_tac vì chỉ nhắc lại một hàng của bảng. Chủ đề tài có thể gạt bỏ tiêu chí này.
- Luật 1 giữ (không ép nghĩa cho khớp mẫu): ép nghĩa sinh luật lệ sai lọt cổng; `khac` không dừng chuỗi và vẫn trích khái niệm (A71, A72).
- Trần vào/ra (QD-019): 400/1.000 là giá trị tạm, tính lại từ lần thử 5 đơn vị.
- Có/không ví dụ: QD-007 cho mỗi bước một vòng sửa prompt trước mốc báo cáo, nên so sánh "có ví dụ / không ví dụ" không miễn phí. Chọn một: (A) khai trước một so sánh hai biến thể, mỗi biến thể ít nhất 3 lần chạy (AGENT_RULES 6.2); (B) coi bộ ví dụ là cố định cho `chon-mau-1`, đổi sau là dùng hết vòng sửa. Chờ chủ đề tài chọn.
