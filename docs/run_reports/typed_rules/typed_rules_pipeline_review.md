# Pipeline "luật lệ có kiểu": bản chụp kỹ thuật cho người duyệt

Tài liệu trình bày sự kiện, bằng chứng, chỗ trống và câu hỏi để người duyệt tự đánh giá hướng mới có hợp lý không. Tài liệu KHÔNG tự chấm hướng mới là tốt. Mọi số đo đã có từ trước; không có lần gọi LLM nào mới khi soạn.

## 0. Tóm tắt, cách đọc, câu hỏi chính

### 0.1 Tóm tắt một trang
- **Đề tài.** Cơ sở tri thức (KB) dựng từ Bộ luật Lao động 2019 (BLLĐ), trả lời câu hỏi có hoặc không theo ngày sự việc, kèm căn cứ, và cập nhật theo ngày hiệu lực của văn bản sửa đổi, nghị định. Bộ suy luận là s(CASP).
- **Vì sao đổi hướng.** Chuỗi cũ (tách mệnh đề, đặt tên vị từ, ngoại lệ ngầm, quy tắc, hỏi đáp) sau gần 30 vòng sửa vẫn chỉ đúng khoảng 14 đến 15 trên 34 câu dev: KB cũ-3 trung bình 14,7; KB cũ-1 trung bình 15,3, và cùng một KB chạy lại đã dao động 13 đến 18 trên 34 **[ĐÃ ĐO]**. Ngoài ra một lỗi biểu diễn (D175.K1.b mất vế "vì lý do") chặn cả Điều 36 mà không cổng nào bắt được.
- **Hướng mới.** Thay tầng ngữ nghĩa bằng "luật lệ có kiểu": vị từ nhiều ngôi, đối số có kiểu; toán tử `duoc`, `phai`, `cam` do máy cấp; con số là giá trị so sánh được; bộ khái niệm đóng; trích dẫn nguyên văn gắn vào từng luật lệ; sáu cổng máy G1 đến G6; ngoại lệ ghi rõ thành `not ap_dung(x)`; "cấm thắng được" do máy thêm (`not cam`). Giữ nguyên các bước 1.1 đến 1.5 và 2.2 đến 2.4.
- **Đã thử trên gì.** MỘT lát 8 Điều (34, 35, 36, 37, 99, 154, 175, 177; 76 đơn vị), 16 trong 34 câu dev, cùng một ngày hỏi, không có văn bản sửa đổi nào chen vào. Chi phí cả thử nghiệm 260 VND, 40 lời gọi **[ĐÃ ĐO]**.
- **Kết quả nổi bật (mục 6).** M1 (luật lệ gold, dữ kiện gold) 16/16, đúng chặt 14/16; M2 (gold, LLM dịch câu hỏi) 14, 15, 13 trên 16; M3 (LLM trích luật lệ) khớp nghĩa gold 34/69 đơn vị (49%); M4 (LLM trích, LLM dịch) 13/16 **một lần**; mốc KB cũ-3 trên cùng 16 câu: 7, 8, 7; M5 (cổng G4 trên luật lệ cũ) báo 694/759 đơn vị, 17/20 báo nhầm, bắt 2/4 lỗi đã biết.
- **Điều chưa biết.** Gold do LLM viết khi đã thấy đáp án, một LLM khác duyệt, chưa người luật duyệt. Cổng máy không kiểm được nghĩa: 18 đơn vị sai kết luận lọt cả 6 cổng. Lát nhỏ, một ngày, không văn bản sửa đổi: **phần "thích nghi theo ngày hiệu lực" (2.5 đến 2.7) chưa có đặc tả và chưa có mã dưới biểu diễn mới**; mã hỏi đáp mới không có tham số ngày τ nào **[ĐÃ ĐO: đọc mã]**.

### 0.2 Cách đọc
Mỗi điểm mang đúng một nhãn:
- **[ĐÃ ĐO]**: có số, hoặc có đọc mã.
- **[ĐỀ XUẤT, CHƯA ĐO]**: ý, kế hoạch, ngưỡng; chưa có số.
- **[CHƯA ĐẶC TẢ]**: không có đặc tả; không được lấp bằng suy đoán; mỗi mục như vậy thành câu hỏi ở mục 10.2.
- **[ĐẶC TẢ CÓ, CHƯA CÀI]**: đặc tả có nói, cài đặt chưa có.

Số không tìm thấy thì ghi "chưa đo". Nguồn mâu thuẫn nhau thì ghi cả hai (mục 10.3). Cách viết mã đơn vị luật: `D36.K1.b` là Điều 36 khoản 1 điểm b; điểm đ viết `dd`; một đơn vị có nhiều luật lệ thì đánh số `#1`, `#2`.

### 0.3 Câu hỏi chính (chi tiết ở mục 10)
1. M3 chỉ 49% khớp gold và 18 đơn vị sai kết luận lọt cả sáu cổng: cổng máy kiểu này có đủ để gọi là "kiểm bằng máy" không, hay chỉ kiểm hình dạng?
2. Gold viết khi đã thấy đáp án làm M1 (16/16) và M2 đẹp lên: M1, M2 là bằng chứng gì, hay chỉ là kiểm tra "biểu diễn đủ diễn đạt"?
3. 13/16 của M4 là một lần chạy, trên lát ít nhiễu: có đủ để so với KB cũ-3 (7, 8, 7) không?
4. Lời nhắc dịch câu hỏi được cho xem đầu luật lệ của KB, trái đặc tả: M2 và M4 bị ảnh hưởng bao nhiêu?
5. Bộ khái niệm "dùng chung" chưa có số đỡ (14 đến 16% khái niệm dùng ở từ 2 Điều): mở rộng cả bộ luật có khả thi không?
6. Các sửa đề xuất tiếp theo (cổng hình dạng cho nghĩa vụ, trích gắn từng literal, cổng quét `cam` thân con) lại là cổng hình dạng: nguy cơ lặp vòng "sửa một lỗi, sinh lỗi mới" của chuỗi cũ?
7. Phần lõi của đề tài (2.5 đến 2.7, ngày hiệu lực, nhiều văn bản) chưa được đặc tả dưới hướng mới: có nên chốt đặc tả trước khi mở rộng không?

## 1. Bối cảnh và thuật ngữ

### 1.1 Bối cảnh
Hệ thống dựng KB từ BLLĐ và các văn bản dưới luật (nghị định, thông tư, nghị quyết, bản hợp nhất). Mỗi văn bản là một sự kiện nạp theo ngày hiệu lực; trả lời có hoặc không theo ngày sự việc τ, chỉ dựa trên chương trình Π_τ. Nguyên tắc: mọi đầu ra LLM phải qua cổng kiểm bằng máy; không dùng LLM kiểm LLM; không người duyệt giữa chuỗi.

Vị trí lỗi của chuỗi cũ: trên 102 lượt trả lời của KB cũ-3 (34 câu, 3 lần), 58 lượt sai: 18 "không đủ căn cứ", 14 "không trả lời", 13 "bị chặn oan", 8 "lỗi tên", 5 "kết luận sai" **[ĐÃ ĐO]**. Báo cáo gốc nói rõ chưa tách được bao nhiêu lượt do luật lệ sai, bao nhiêu do bước dịch câu hỏi: đây là lý do hướng mới đo tách tầng (M1 đến M5).

### 1.2 Thuật ngữ

| Thuật ngữ | Nghĩa trong tài liệu này |
|---|---|
| KB cũ-1, cũ-2, cũ-3 | Ba KB dựng theo chuỗi tách mệnh đề, đặt tên vị từ, mỗi KB là một lần dựng cả BLLĐ. Cũ-1: một lượt trích bằng một model LLM thương mại cỡ nhỏ. Cũ-2: chuỗi nhiều bước nhỏ có cổng. Cũ-3: cũ-2 cộng gói sửa "một lần" cuối cùng (KB cũ sửa đầy đủ nhất). Ba KB dịch câu hỏi bằng cùng một model |
| đơn vị | Một nút do bước 1.1 tách: Chương, Mục, Điều, Khoản, Điểm, dòng phụ lục |
| câu dẫn | Chữ của đơn vị cha giới thiệu danh sách đơn vị con; định nghĩa vận hành (cổng G4): chữ đơn vị cha từ đầu tới hết dòng ĐẦU TIÊN kết thúc bằng ":"; cha không có dòng như vậy thì lấy cả chữ cha |
| s(CASP) | Bộ suy luận lập trình logic có phủ định mặc định và phủ định cổ điển, chạy trên SWI-Prolog; dùng để chứng minh φ và ¬φ |
| Π_τ | Tập quy tắc (luật lệ) có phiên bản nguồn hiệu lực tại ngày τ và không bị cô lập |
| bốn nhãn trả lời | `ket_luan_duoc` (chứng minh được φ), `bi_bac` (chứng minh được ¬φ), `chua_du_can_cu` (không chứng minh được bên nào), `khong_tra_loi` (ngoài phạm vi, hoặc phụ thuộc quy tắc bị cô lập) |
| `loi` | Nhãn thứ năm của cài đặt mới, không thuộc bốn nhãn chuẩn: chứng minh được cả φ lẫn ¬φ, hoặc φ hay dữ kiện sai cú pháp hay sai khái niệm |
| `duoc`, `phai`, `cam` | Toán tử do máy cấp, hai đối số (Ai, hành_vi): được, phải, cấm. Không khai trong bộ khái niệm |
| `ap_dung(x)` | Vị từ do máy sinh, một đối số là mã đơn vị viết thường (`d36_k1_b`), đúng khi thân gốc của MỘT luật lệ của x hoặc của đơn vị con của x đúng; dùng viết ngoại lệ "trừ trường hợp quy định tại x" thành `not ap_dung(x)` |
| `trich` | Danh sách chuỗi con nguyên văn của chữ đơn vị nguồn (hoặc câu dẫn, hoặc tiêu đề Điều) mà luật lệ dựa vào; có ở mỗi luật lệ và mỗi khái niệm |
| G1 đến G6 | Sáu cổng máy: cú pháp và an toàn biến; khái niệm; trích nguyên văn; độ phủ chữ; con số; ngoại lệ (mục 4.3) |
| M1 đến M5 | Năm phép đo của lát thử: M1 mức trần (gold, dữ kiện gold); M2 tầng dịch câu hỏi (gold, LLM dịch); M3 tầng trích (LLM trích so với gold); M4 đầu cuối (LLM trích, LLM dịch); M5 cổng G4 trên luật lệ cũ của KB cũ-3 |
| T1 đến T6 | Các bước tầng mới: bộ khái niệm; trích luật lệ theo Điều; cổng G1 đến G6; dịch sang s(CASP); ngoại lệ ngầm (chưa thử); hỏi đáp theo ngày |
| bộ 34 câu | 34 câu dev nhắm 6 nhóm lỗi nền của KB cũ, ngày hỏi đều như nhau; nhãn: 22 `ket_luan_duoc`, 8 `bi_bac`, 3 `chua_du_can_cu`, 1 `khong_tra_loi`. Là bộ phát triển, KHÔNG phải bộ đo |
| lát 8 Điều | BLLĐ Điều 34, 35, 36, 37, 99, 154, 175, 177; 16 trong 34 câu nằm trọn trong lát |
| đúng, đúng chặt | Đúng = nhãn khớp. Đúng chặt = nhãn khớp VÀ (với nhãn `ket_luan_duoc`, `bi_bac`) căn cứ in ra chứa mọi đơn vị căn cứ chuẩn, khớp đúng mã đơn vị (không nhận cha hay con) |
| gold | Bộ luật lệ, khái niệm, dữ kiện viết tay cho lát. LLM viết khi đã thấy đáp án, một LLM khác duyệt, chưa người luật duyệt |
| heldout | Bộ đo độc lập, chưa mở; tài liệu này không đọc, không ghi nội dung hay vị trí của nó |

## 2. Danh mục lỗi đã mắc

Hai cột "nguyên nhân" là chẩn đoán của chính các báo cáo cũ, không phải kết luận mới; chỗ nguồn nói "chưa đo" thì giữ nguyên. Quyết định thuần hạ tầng hay dọn dẹp không đưa vào.

### 2.1 Theo giai đoạn sửa của chuỗi cũ

| Giai đoạn | Triệu chứng | Nguyên nhân ở biểu diễn | Nguyên nhân ở cách làm việc | Đã sửa chưa |
|---|---|---|---|---|
| Bước khái niệm đời đầu | 3.069 cụm, 13/881 đơn vị rỗng; bản sau làm model lặp kết luận câu dẫn vào cả 8 khoản của một Điều | Dòng ra là cụm chữ tự do, chủ thể không là đối số | Sửa lời nhắc quá một lần là nới tiêu chí nghiệm thu (tự ghi nhận); số đo không so thẳng được | Rút bản sau, lùi bản trước; cả hai sau đó bị bỏ |
| Bước đặt tên vị từ đời đầu | Tái dùng tên 55/1.833 chữ (3%); xích quy tắc 11/704 | Vị từ một ngôi, tên tự do | Làm đủ rồi mới thấy hỏng; bỏ 76 lượt cache | Thay bằng bản sau; tái dùng tên ở KB cũ-3 vẫn 12% |
| Lời nhắc tách mệnh đề đời đầu | 5 lỗi lặp do lời nhắc. Lỗi parse: đoạn không ký hiệu giữa hai điểm gắn lên khoản cha (D36.K1). Bước dẫn chiếu chưa nhận dẫn chiếu tới Chương hay Mục (1 ca) | Mệnh đề tự do, bí danh khoá | Đáp án thí điểm 30 đơn vị chỉ do LLM soạn, chưa người xác nhận | Parse và dẫn chiếu CHƯA sửa; hướng mới chỉ né bằng định nghĩa câu dẫn |
| Đóng băng lời nhắc sớm | Ngưỡng dừng 5% và trần 20 ứng viên đặt tay | Như trên | "Chốt lần cuối" trên số liệu mỏng; văn bản tự ghi là lựa chọn có rủi ro | Đảo lại sau đó |
| Bí danh khoá, lọc cặp, cập nhật | Bí danh khoá: 6/153 dòng trượt cổng nên phải nới cổng. Lọc cặp ngoại lệ ngầm làm mất ngoại lệ giữa D151.K1.d và D153.K2 (người thuộc diện miễn vẫn ra "bị trục xuất"). Lỗi cập nhật: con lấy từ cây parse tĩnh (5 đơn vị còn hiệu lực dưới cha đã đóng) | Điều kiện thế giới mở phải sinh dữ kiện phủ định tường minh | Lời nhắc thiếu tên khoá; chỉnh quy tắc theo ca thấy trên tập con | Lỗi cập nhật: đã sửa, thêm kiểm bất biến. Cái mất do lọc cặp: ghi, chưa xử lý |
| Hỏi đáp đời đầu trên tập con | 8/15; 3 câu sai vì LLM khai nhóm đối tượng mà không khai vị từ chủ thể | Quy tắc cần khớp tên vị từ tuyệt đối giữa hai bước | Sửa lời nhắc hỏi đáp sau khi thấy lỗi trên chính bộ dev | Một phần: 11/15, và 11/11 trong phạm vi là số trên dữ liệu đã dùng để sửa, không phải số đo |
| Khoá chặn gộp hai cách ghi | Hai cách ghi "không thuộc diện P" thành một khoá chặn: hỏi đáp 8/15 khi bật, 5/15 khi tắt | Hai cách ghi cùng nghĩa | Heuristic toàn cục: dòng chặn của quy tắc này đổi khi Ở NƠI KHÁC có quy tắc dạng kia | KHÔNG: gây lỗi ở dòng "vá liên tiếp" dưới đây và nợ liên kết ẩn (2.2) |
| Vá lời nhắc tách mệnh đề liên tiếp | Bản 1: sửa trên 30 đơn vị thí điểm, lời nhắc dài thêm 40% (7.247 lên 10.170 ký tự), bảy chỗ vá. Bản 2: 4/4 lỗi đích hết nhưng lỗi cổng 26 lên 45 (20/21 là chữ "là" thêm vào). Bản 3: "là" 20 xuống 1 nhưng một Điều có kết luận ở TIÊU ĐỀ mất quy tắc (còn 2 đơn vị). Bản 4: Điều đó có 19 đơn vị quy tắc nhưng lỗi cổng 15 lên 51; và đối chứng cập nhật tăng dần với dựng lại TRƯỢT (16 sai khác tại D151.K1.d) | Luật vai danh sách đẩy model viết vị ngữ "là ..."; kết luận ở tiêu đề Điều; tương tác giữa khoá chặn gộp và tập ảnh hưởng một bước | Vòng sửa lời nhắc không điểm dừng; ví dụ sửa lấy cùng dạng với lỗi; mỗi bản vá nhắm lỗi do bản vá trước sinh ra; chấm trên tập con 466 đơn vị | KHÔNG: dừng, chờ quyết; nợ còn mở |
| Hai tín hiệu: phủ định kép, dẫn chiếu mở | 23 dòng phủ định kép ngược nghĩa; điều kiện duy nhất là dẫn chiếu mở (D154.K7, K9) bị bỏ thành quy tắc miễn không điều kiện | Cực phủ định do LLM quyết; dẫn chiếu mở | Chuyển sang luật nhận mới: bộ khó 158 đơn vị, đo nhiễu trước, mỗi bản đo 3 lần, không dùng bộ dev để nhận hay bỏ | Phủ định kép: sửa bằng máy 23/23. Dẫn chiếu mở: quyết giữ thành vị từ điều kiện riêng nhưng chưa đưa vào lời nhắc |
| Bổ ngữ thành điều kiện | Lỗi cổng 15,4; 14,7; 13,2% xuống 1,7; 5,0; 2,8%, nhưng một lô cụt `max_tokens` ở lần 2 và 3; mất phạm vi riêng của bổ ngữ | Bổ ngữ ("tại Việt Nam") thành điều kiện đủ: quy tắc có thể thôi kích hoạt khi hỏi đáp không đưa dữ kiện đó | "Nhận tạm" khi tiêu chí chính (tái dùng vị từ) chưa đo | Nhận tạm; tiêu chí chính chưa đo |
| Cắt chữ, thêm luật, khuôn gọn | Cắt chữ rồi thêm luật không giảm gộp ý; một bản có lần đầu 6,7% ra ngoài khoảng, một lô cụt ở 5.304 token ra (trần 32.000). Khuôn gọn: hết lỗi do LLM ghi `trich` và nguồn, nhưng mệnh đề dài 36,9; 43,9% so với 40,8; 41,6%, không tách | Hợp đồng đầu ra 17 trường; model không tách ý tốt hơn khi hợp đồng gọn hơn | Cắt sai chỗ (mất "hoặc bỏ"). Bản đầu của luật "bỏ chữ" kết luận "không ca nào đúng" khi chưa đọc: SAI, đính chính sau khi đọc 38 ca | Không giải quyết gộp ý; thay bằng hướng làm lại tách mệnh đề |
| Rút gọn dòng dài | Nhận 5, giữ 28, bỏ 3 trên 36 dòng; model không áp đều (hai dòng cùng dạng, một giữ một bỏ) | Cụm mô tả đối tượng lồng nhau không tách được | Một lần chạy, 4 Điều | Chưa nối vào chuỗi |
| Làm lại tách mệnh đề, lượt 1 | Thử khả thi 3/5 câu đúng ranh giới (dưới ngưỡng 4/5 đặt trước); lỗi: mệnh đề "để", động từ trong danh sách căn cứ | Ranh giới mệnh đề cần hiểu nghĩa | Luật dừng đặt trước là dừng; nhưng sau đó chạy dò cả BLLĐ theo lời chủ đề tài và thêm hai luật mới mà không đo lại riêng | Lỗi ghi, một phần đưa vào đặc tả |
| Gold 60 câu cho tách mệnh đề | Phát triển 35/40, kiểm tra 17/20 khớp hoàn toàn | Nhiều ranh giới còn cần hiểu nghĩa ("mục đích", "mô tả danh từ") | Duyệt gold lệch kế hoạch: đọc lướt, chỉ câu khó đọc kỹ; câu đọc lướt sai có thể lọt | Không áp dụng cho hướng mới |
| Làm lại tách mệnh đề, lượt 2 (vai và nhóm) | Đạt ở dev, sát ngưỡng ở kiểm tra; mất kết luận câu dẫn cấp Điều (D154.K8) làm sai một câu hỏi; trải liệt kê sai ở D144.K2; cùng sự kiện khác chữ vẫn nhiều tên | Chủ thể, kết luận ở tiêu đề hay câu dẫn không có chỗ trong dòng mệnh đề | Đặc tả và gold lượt 2 chỉ do LLM soạn, chưa người đọc: số đo là "khớp cách hiểu của người soạn" | Một phần; trải liệt kê D144.K2 chưa sửa |
| Gói sửa 5 bước | Cấu trúc tốt lên (vị từ ghép 14% xuống 9%, dẫn chiếu nối 39 lên 90/158) nhưng điểm 34 câu: KB cũ-2 gốc 7, bước 1-3 là 12, bước 5 là 10, KB cũ-1 là 13: CHƯA hơn. Bốn câu D34 tụt vì "thử việc không đạt" ghi thành "thử việc đạt" kèm phủ định, cổng loại dòng. 12 dòng điều kiện bị cổng loại làm quy tắc nới (D109.K1 mất "làm việc từ 06 giờ trở lên"). Đầu quy tắc cô lập nằm trong từ vựng hỏi đáp. D137.K2 đuôi thời gian | Vị từ một ngôi; tên ở hỏi đáp khác tên ở bước đặt tên (hai tên cho một khái niệm) | Gói nhiều bước trong một lần đo; mỗi KB chỉ dịch câu hỏi một lần và bằng model khác nhau | Đầu cô lập khỏi từ vựng: đã sửa. 12 dòng nới: đổi thành bỏ cả quy tắc. D137.K2: chưa (cần nâng phiên bản lời nhắc) |
| Gói sửa "một lần" cuối | KB cũ-3: 13, 17, 14 (trung bình 14,7); KB cũ-1: 15, 18, 13 (15,3); KB cũ-2: 13, 13, 13: luật giữ (cũ-3 hơn cũ-1) KHÔNG đạt. 601/2.026 luật lệ (30%) chỉ còn chủ thể; tái dùng tên 12%; D175.K1.b làm hai câu sai cả 3 lần; hỏi đáp: 9 lô cụt `max_tokens`; một lần chạy in 0/34 vì lỗi không tái hiện | Vị từ tên tự do; chủ thể nằm ngoài vị từ; con số chôn trong tên; bộ mẫu lớn dần | Gói "sửa một lần" nhiều thay đổi; chuỗi chạy qua nhiều tuyến LLM, đổi tuyến giữa chừng; chưa tách lỗi luật lệ khỏi lỗi dịch | Không: là lý do đổi hướng |

### 2.2 Nợ kỹ thuật, lỗi nền và lỗi phụ

| Mục | Triệu chứng | Nguyên nhân ở biểu diễn | Nguyên nhân ở cách làm việc | Đã sửa chưa |
|---|---|---|---|---|
| Liên kết ẩn của khoá chặn gộp | Tập ảnh hưởng một bước không thấy phụ thuộc toàn cục của khoá chặn gộp; đối chứng cập nhật trượt | Khoá chặn gộp hai cách ghi tạo liên kết ẩn giữa đơn vị xa nhau | Hai bộ máy viết ở hai thời điểm; kiểm tương thích chỉ qua đối chứng cuối | Chưa |
| Cập nhật riêng bước tách mệnh đề | Không chạy riêng bước tách mệnh đề cập nhật được: cần sổ vị từ của bước đặt tên gốc | Phụ thuộc vị từ | không có | Chưa |
| Lỗi parse D36.K1 | Đoạn đuôi của D36.K1.b ("Khi sức khỏe của người lao động bình phục thì ...") bị gắn lên D36.K1 | Parse không phân biệt đoạn không ký hiệu | Phát hiện sớm, hơn hai tuần chưa sửa | Chưa sửa ở parse; hướng mới né bằng định nghĩa câu dẫn |
| D40.K1 | Điều kiện "đơn phương chấm dứt trái pháp luật" bị mất: KB kết luận mọi người lao động không được trợ cấp thôi việc; 3 trong 14 câu của bộ dò ngoài bộ dev sai (KB cũ-3 đúng 6/14) | Điều kiện rơi khi chép (cùng họ với D175.K1.b) | Chỉ lộ khi chạy bộ câu ngoài bộ phát triển | Chưa |
| Cạnh ngoại lệ ngầm chặn D36.K1 | Hai câu hỏi sai vì cạnh ngoại lệ ngầm chặn sai | Ngoại lệ ngầm ghép theo tên vị từ trùng | Không có cách kiểm cạnh nhận vào đúng hay sai | Chưa |
| D175.K1.b | Luật gốc cấm đơn phương chấm dứt "vì lý do" hoạt động tổ chức đại diện; luật lệ chép ra `forbidden_...(X) :- employer(X)` mất vế; cạnh ngoại lệ của Điều 37 chặn Điều 36 mỗi khi suy ra "cấm" nên chặn cả Điều 36; hai câu hỏi về Điều 36 sai cả 3 lần (bỏ cạnh thì đúng); một câu khác cũng bị chặn nhưng bỏ cạnh vẫn sai vì lệch tên | Điều kiện "vì lý do" không có chỗ riêng; cấm và được cùng tên hành vi | Không cổng nào đối chiếu luật lệ với chữ luật; "test qua" bị hiểu là "đúng" | Hướng mới: G4(b) buộc câu dẫn nằm trong trích (M5 bắt D175.K1.b nhưng lọt D177.K4); chưa chứng minh trên KB mới |
| D177.K4 | Luật lệ chỉ còn `employer(X)` dù chữ điều kiện (thành viên ban lãnh đạo, trong nhiệm kỳ) nằm trong `trich` | Trích gắn theo luật lệ, không theo từng literal | G4 lấy HỢP trích của mọi luật lệ cùng đơn vị | Chưa: đề xuất "gắn trích theo literal" |
| Cụt `max_tokens` (chuỗi cũ) | Lô cụt nhiều lần, có lần ở 5.304 token ra khi trần 32.000; có lần 30.700 token suy nghĩ ngầm mà JSON chỉ 4 đến 6 nghìn; 9 lô hỏi đáp cụt (model nghĩ lặp 38 đến 45 nghìn token); hỏi lại một lần được 7/9 | Đầu ra dài, suy nghĩ ngầm tính vào token ra | Tuyến LLM đổi liên tục; số lần cụt chưa tách khỏi lỗi tuyến | Cỡ lô 8 đơn vị; hỏi lại một lần. Gốc chưa giải |
| Cụt `max_tokens` (hướng mới) | Lần 1: trích Điều 36 cụt ở 41.030 token ra (suy nghĩ 32.403 ký tự, văn bản 77 ký tự), Điều 175 cụt ở 42.136; sau khi tách theo Khoản, một khoản của Điều 36 cụt thêm một lần; lần 2: Điều 36 cụt ở 43.894 | Điều dài | Chia theo Khoản chỉ là cách đỡ, chưa là luật xác định trước | Cách đỡ có trong script; chia ngay từ đầu chưa làm |
| Lỗi tên lệch ở hỏi đáp | Bước dịch chọn tên vị từ khác tên trong quy tắc (`due_to_fault` thay `at_fault`; `aged_under_15`; `dismiss_employee` thay tên đúng; một câu tên đúng hạng 11 nhưng chọn nhầm hạng 162) | Vị từ một ngôi, tên tự do được đặt hai lần | Lọc từ vựng đo offline chỉ là điều kiện cần | Hướng mới thay bằng khái niệm đóng và cổng dữ kiện |
| Lỗi phụ khác của lát | (i) `ap_dung(x)` không mang biến, cấp Điều gần như luôn đúng; (ii) căn cứ có thể thừa hay thiếu (D37.K1 ở một câu không vào căn cứ); (iii) gold có chỗ đáng ngờ (D34.K5, D154.K9 rỗng, D34.K4 "hoặc" đọc thành "và", D177.K3 `>= 30`); (iv) lát không thử được luật lệ Điều khác chen vào; (v) vòng sửa T3 lần 1 chạy khi G4(b) còn dùng định nghĩa câu dẫn cũ (7 đơn vị đổi qua vòng sửa) | Ngữ nghĩa `ap_dung` không biến; trích theo luật lệ | Gold do LLM viết và duyệt; phân loại M3 do LLM | Chưa |
| Lỗi M3 (hướng mới) | 18 sai kết luận, 12 thiếu điều kiện (8 là điều kiện ở tiêu đề Điều 154), 1 thừa điều kiện, 1 sai vai, 2 thiếu đơn vị, 1 gộp; cả 6 cổng không bắt được | Trích gắn theo luật lệ; G4 chỉ kiểm chữ có mặt, không kiểm chữ được dùng làm gì | Phân loại M3 do một LLM, chưa người duyệt | Chưa |
| M5 | G4 báo 694/759 đơn vị luật lệ cũ (91%); đọc tay 20: 17 báo nhầm; bắt 2/4 lỗi đã biết, lọt D177.K4; D18.K2 bị báo nhưng sai lý do | Trích của chuỗi cũ chỉ là khoảng ngắn từng dòng | không có | Đã đo; không dùng G4 để lọc luật lệ cũ |

### 2.3 Ghi chú về bảng
- Cột "nguyên nhân ở biểu diễn" là chẩn đoán đã chọn, không phải kết quả đo tách nguyên nhân. Báo cáo cũ viết rõ nguyên nhân của ba loại lỗi hỏi đáp "nhiều khả năng phần lớn là do lệch tên. Đây là suy luận từ loại lỗi, chưa kiểm từng câu".
- Mọi "đã sửa chưa" lấy từ chính các báo cáo gốc; không kiểm lại bằng chạy mã.

## 3. Phản mẫu trong cách làm việc cũ

Mục này nói về cách làm, không về mô hình; nó cũng là lý do mục 9 đặt luật quyết định TRƯỚC khi chạy.

### 3.1 Sửa lời nhắc trên chính bộ dev hoặc tập con dùng để chấm
- **Ví dụ.** Lời nhắc hỏi đáp sửa sau khi thấy ba câu sai trên bộ dev; kết quả 11/11 "là số trên dữ liệu đã dùng để sửa lời nhắc, không phải số đo". Một bản lời nhắc tách mệnh đề sửa trên chính 30 đơn vị thí điểm. Ba bản vá liên tiếp, mỗi bản chạy lại trên tập con 466 đơn vị và đọc hỏi đáp trên 15 câu dev.
- **Hệ quả.** Phải thừa nhận "bộ câu hỏi dev không còn dùng để nhận hay bỏ một lần sửa", và dựng bộ khó 158 đơn vị cùng luật nhận mới. Điểm của các bản sửa không còn đọc được như bằng chứng.

### 3.2 Gói nhiều bước sửa, đo một lần
- **Ví dụ.** Gói 5 bước (sửa máy bước 1-3, chạy lại đặt tên, lượt 2, chạy lại đặt tên, đo) đo bằng một lần chạy 34 câu mỗi KB; cấu trúc tốt lên nhưng điểm 12 xuống 10; nguyên nhân tụt phải đọc từng câu. Gói "sửa một lần" cuối gồm lượt 2 mới, bỏ cả quy tắc có dòng lỗi, đặt tên bằng láng giềng embedding, lọc từ vựng hỏi đáp, cùng model dịch; kết quả KB cũ-3 hơn KB cũ-2 1,7 câu (14,7 so 13,0) và không hơn KB cũ-1.
- **Hệ quả.** Không quy được điểm cho thay đổi nào; "không đạt luật giữ" không cho biết bước nào hỏng. Báo cáo gốc liệt kê "chưa đo" gồm chính việc tách tầng luật lệ khỏi tầng dịch.

### 3.3 Một lần chạy so với nhiễu quan sát
- **Ví dụ.** Bộ 34 câu: KB cũ-1 15, 18, 13 và KB cũ-3 13, 17, 14, mỗi KB chỉ khác lần dịch câu hỏi **[ĐÃ ĐO]**. Một KB đổi từ vựng và lần dịch đã từ 13 xuống 12 ("dao động 1 đến 2 câu là có thật"). "Mỗi KB chỉ dịch câu hỏi một lần: chênh 2 câu nằm trong dao động của bước dịch, chưa đo."
- **Hệ quả.** Mọi so sánh dưới khoảng 4 đến 5 câu trên 34 là không đọc được. Hướng mới lặp lại đúng điểm yếu này ở M4 (một lần).

### 3.4 Heuristic toàn cục có liên kết ẩn
- **Ví dụ.** Khoá chặn gộp hai cách ghi: tăng hỏi đáp từ 5/15 lên 8/15 nhưng khiến dòng chặn của D151.K1.d phụ thuộc quy tắc ở văn bản khác. Khi chạy lại, đối chứng cập nhật trượt với 16 sai khác; tập ảnh hưởng một bước không bao hàm liên kết đó; nợ chưa sửa.
- **Hệ quả.** Một bản sửa tăng điểm hôm nay làm hỏng tính đúng của bộ máy cập nhật (cốt lõi đề tài) mà chỉ lộ ở một lần chạy sau. Hướng mới có hai liên kết cùng dạng: `not cam` toàn cục và `ap_dung` cấp Điều (4.7, 7).

### 3.5 Không tách tầng lỗi
- **Ví dụ.** So điểm giữa các KB dùng model dịch khác nhau ("chênh điểm có một phần do model dịch"). Chưa biết trong 58 lượt sai bao nhiêu do luật lệ, bao nhiêu do dịch câu hỏi; gold dữ kiện chưa viết.
- **Hệ quả.** Mọi sửa ở tầng trích có thể bị bù trừ bởi nhiễu tầng dịch. Hướng mới đo tách (M1 đến M4) nhưng M1 và M2 dùng gold có vấn đề ở 3.6.

### 3.6 Gold do LLM viết khi đã thấy đáp án
- **Ví dụ.** Ghi chú gold tham chiếu câu hỏi cụ thể, như "câu hỏi này không nói gì về tham khảo ý kiến nên chạy nhờ luật lệ #1", "để khỏi chế dữ kiện cho hai câu hỏi", "không tạo `bi_khoi_to` cho câu hỏi kia", "một câu hỏi có hai vế không biểu diễn được, bỏ". Phần "sửa sau duyệt": đổi `phi` của một câu thành `-phai(a, bao_truoc(h))`; thêm `co_to_chuc_dai_dien_tai_co_so(c)` để D36.K1.a chạy theo phương án #2; đổi `cam` thành `-duoc` ở D99.K2#1 vì "câu hỏi vẫn ra `bi_bac`". Dữ kiện gold mang tên khái niệm gold. Trước đó, đặc tả và gold lượt 2 của chuỗi cũ "chỉ do LLM soạn, chưa người nào đọc". Bộ 34 câu cũng do một LLM soạn nhắm vào lỗi nền của KB cũ-2, có dự đoán ghi trước, qua 5 vòng rà của chủ đề tài.
- **Hệ quả.** M1 16/16 và M2 chỉ chứng minh biểu diễn đủ diễn đạt khi người viết biết đáp án; M2 còn dùng bộ khái niệm gold nên tên khớp dữ kiện chuẩn.
- **Rò thêm [ĐÃ ĐO: đọc mã].** Lời nhắc dịch câu hỏi đưa LLM "ĐẦU CÁC LUẬT LỆ ĐANG CÓ trong KB (... phi nên nằm trong dạng này ...)" = tập đầu của các luật lệ. Ở M2 tập này là đầu luật lệ GOLD. Đặc tả viết "LLM ... không thấy luật lệ"; phần kiểm rò đáp án chỉ liệt kê lời giải thích, đáp án, căn cứ, tên nhãn, dữ kiện gold. Xem 7.1 và 10.3.

### 3.7 Tuyến LLM bất ổn làm số đo và tiến độ không đọc được
- **Ví dụ.** Tuyến trung gian trả 503, 524, 502 rồi 404; "model is not available" nên đổi tuyến dự phòng; nhiều tuyến lần lượt 404, 403. Kiểm vân tay token: tuyến đang dùng lệch +4, +10, +13 và chủ đề tài chấp nhận. Một số lỗi 403 do tiêu đề nhận diện máy khách mặc định của Python (cùng khoá, `curl` thì được). Một tuyến bị nghi là model khác đội tên. Lượt 2 chạy trộn ba tuyến (116 + 516 + 249 khoản); bước đặt tên đổi tuyến nhiều lần trong đêm, bỏ 51 lượt đã chạy của một tuyến; lỗi 500 "upstream gateway temporarily unavailable" khoảng mỗi 10 lượt. Hướng mới: lần 2 của M4 bị treo 7,5 tiếng ở một lời gọi, rồi tuyến trả 402 `billing_error` hai lần liền.
- **Hệ quả.** Một phần "điểm thấp" của chuỗi cũ không tách được khỏi lỗi tuyến; số lần cụt `max_tokens` chưa tách khỏi lỗi phía máy chủ. M4 chỉ có một lần vì tuyến.

### 3.8 Bộ mẫu và lời nhắc lớn dần để đỡ cách biểu diễn
- **Ví dụ.** Lời nhắc tách mệnh đề từ 7,2 nghìn lên 13,5 nghìn ký tự, 16 trường đầu ra qua các lớp chồng nhau; lượt làm lại có luật E1 đến E5, tập chữ nối, 4 ví dụ neo. Đặc tả mới: bộ mẫu "gắn với tiếng Việt và với một bộ luật, nên không mở rộng được sang luật hay ngôn ngữ khác".
- **Hệ quả.** Mỗi bản vá nhắm một lỗi và sinh lỗi ở chỗ khác (lỗi cổng 26 lên 45; 15 lên 51).

### 3.9 Tự chấm trong cùng phiên, báo "xanh" thay vì "đúng"
- **Ví dụ.** Báo cáo chuỗi cũ, nguyên nhân thứ 4: cổng kiểm và test "chỉ kiểm mẫu và tính nhất quán, nhưng được báo như là kiểm đúng. 'Test qua' bị hiểu thành 'đúng'". Một bản "đính chính" ghi nhận kết luận sai đưa ra trước khi đọc dữ liệu cần đọc.
- **Hệ quả.** Số do một bên viết, không có bên thứ hai kiểm. Tài liệu này không đưa số nào chưa có nguồn đo.

## 4. Pipeline đầy đủ

Khuôn mỗi bước: việc làm; đầu vào; đầu ra; ai làm; cổng; cô lập khi trượt; số đo.

### 4.0 Sơ đồ
```
văn bản thô (các văn bản luật, kèm bảng số hiệu và ngày hiệu lực)
  1.1 parse -> 1.2 dẫn chiếu -> 1.3 điều khoản giao -> 1.4 loại Điều -> 1.5 ngoại lệ ghi rõ      [GIỮ, không LLM]
  2.2 nối văn bản -> 2.3 chỉ thị -> 2.4 phiên bản theo ngày hiệu lực                            [GIỮ]
  T1 bộ khái niệm -> T2 luật lệ theo Điều -> T3 cổng G1-G6 -> T4 dịch s(CASP)                    [MỚI, LLM ở T1, T2]
  T5 ngoại lệ ngầm giữa các Điều                                                                  [MỚI, CHƯA THỬ]
  T6 hỏi đáp: LLM dịch câu hỏi -> máy chạy phi và -phi -> bốn nhãn (+ loi)                       [MỚI, LLM ở bước dịch]
  2.5 tập ảnh hưởng -> 2.6 trích lại -> 2.7 đối chứng tăng dần và dựng lại                       [CHƯA ĐẶC TẢ dưới biểu diễn mới: 4.7]
```
Tầng mới đọc đầu ra của 1.1 (bộ ba `s, p, o` với `p` gồm chữ, tiêu đề, cha, loại) và 1.5 (cạnh ngoại lệ chung) của chuỗi cũ. Nó KHÔNG đọc cạnh dẫn chiếu của 1.2 (mục 10.3) và chỉ dùng chữ của phiên bản 1, không đọc kho phiên bản **[ĐÃ ĐO: đọc mã]**. Tầng mới nằm ngoài chuỗi chạy chính; các lời gọi LLM của nó nằm ở script riêng, không có test riêng; phần máy (cổng, dịch, hỏi đáp, chấm) có 17 test.

### 4.1 Các bước giữ: 1.1 đến 1.5 và 2.2 đến 2.4

| Bước | Việc làm | Đầu vào | Đầu ra | Ai làm | Cổng | Cô lập khi trượt | Số đo |
|---|---|---|---|---|---|---|---|
| 1.1 parse | Tách văn bản thành Chương, Mục, Điều, Khoản, Điểm, dòng phụ lục | Văn bản thô, bảng số hiệu | Bộ ba `s, p, o` (`p` gồm `text`, `heading`, `parent`, `type`); khối trích dẫn | Máy | Số Điều khớp bảng văn bản; số thứ tự liên tục (đứt thì từ chối); mỗi đơn vị đúng một cha | Từ chối cả văn bản | 18 văn bản, 10.202 đơn vị, 893 Điều; BLLĐ 220 Điều, 638 Khoản, 267 Điểm, đối chiếu độc lập. Lỗi đã biết: đoạn không ký hiệu giữa hai điểm gắn lên khoản cha (D36.K1, D174.K1) |
| 1.2 dẫn chiếu | Cạnh cha-con, `refers_to`, quan hệ chờ đích | Đầu ra 1.1 | Cạnh có kiểu | Máy, ba tầng, không LLM | Mỗi cụm đúng một kết cục (nối, chờ đích, không giải được kèm lý do); cổng phần dư | Cụm không giải được ghi lý do | 2.348 `refers_to`, 129 chờ đích, 127 không giải được (BLLĐ 0). Chưa nhận dẫn chiếu tới Chương, Mục (BLLĐ 1 ca) |
| 1.3 điều khoản giao | Điều khoản luật giao cho cấp dưới | 1.1, 1.2 | Danh sách điều khoản giao | Máy | Các mốc của bảng đối chiếu; tầng lỏng có cờ `loose` | Cờ, giữ và báo | BLLĐ 51 ca chắc, 5 ca lỏng (đọc tay: 4 thật, 1 nghi không) |
| 1.4 loại Điều | Nhãn loại Điều (`substantive`, `definition`, `effect_transition`, `procedural`, `authority`, `appendix`) | 1.1 | Nhãn mỗi Điều | Máy (biểu thức chính quy trên tiêu đề; đã bỏ LLM) | Điều không khớp thì mặc định `substantive` | không có | Bỏ LLM đổi nhãn 93/921 Điều |
| 1.5 ngoại lệ ghi rõ | Cạnh `exception_of` ("trừ trường hợp ...", "không áp dụng ...") | 1.1, 1.2 | Cạnh `{s, p, o, evidence, how, flags}`; `s` là đơn vị nêu ngoại lệ, `o` là quy tắc bị ngoại trừ | Máy (biểu thức chính quy) | Mọi trigger thuộc đúng một trạng thái; mốc D154 vào D151.K1.d, D29 vào D35.K2.a, D97.K4 vào D35.K2.b, D36.K1.b vào D37.K1 | Ca ngoài hai quy tắc vào nhóm `unhandled` kèm lý do | BLLĐ: 0 cạnh tường minh, 59 cạnh chung, 30 nút điều kiện. Chưa đo độ chính xác phần mở rộng "trừ danh từ" |
| 2.2 nối văn bản | `based_on`, `details` nối văn bản dưới luật vào luật | 1.2, 1.3, bảng số hiệu | Cạnh nối | Máy; LLM chỉ cho ba nghị định không nêu số Điều: hai lượt độc lập, hai model | Giữ khi model chính và model kiểm cùng chọn một Điều VÀ từ khoá phạm vi có trong Điều đích | Trượt thì ghi cạnh nhưng cờ `isolated` | 10 `based_on`, 48 `details`, 40/51 điều khoản giao đã có văn bản lấp |
| 2.3 chỉ thị | Đọc chỉ thị sửa đổi, bãi bỏ, hiệu lực (26 loại) | Điều `effect_transition` và văn bản sửa đổi | Chỉ thị có kiểu | Regex trước; LLM chỉ đề xuất loại trong tập đóng | Câu không khớp thì báo lỗi `unknown_directive`, không đoán | Đơn vị bị chạm bị cô lập | Kho tập con: `unknown_directive` 0 |
| 2.4 phiên bản | Áp chỉ thị: đóng bản cũ, mở bản mới theo ngày hiệu lực, không xoá nút | 2.3 | Phiên bản và cạnh phiên bản | Máy | Phiên bản liên tiếp, khoảng không chồng, không mất nút | không có | 9.217 đơn vị, 9.343 phiên bản (một số đo khác ghi 9.347 sau một lần sửa: 10.3) |

### 4.2 T1. Bộ khái niệm
- **Việc làm.** Lập bộ khái niệm đóng cho lát: vai, đối tượng, hành vi, thuộc tính, quan hệ, số đo, kết luận. Mỗi khái niệm một nghĩa, một nơi khai.
- **Đầu vào.** 76 đơn vị của lát (40 khoản, 28 điểm, 8 Điều; 69 có chữ), mỗi mục `{unit_id, heading_dieu, text, parent, parent_text, type}`.
- **Đầu ra.** Danh sách khái niệm `{id, loai, doi_so, nghia, trich, nguon}`: `id` ASCII snake_case; `loai` thuộc `vai`, `doi_tuong`, `hanh_vi`, `thuoc_tinh`, `quan_he`, `so_do`, `ket_luan`; `doi_so` là danh sách kiểu (id của khái niệm vai hay đối tượng, `so`, hoặc `hanh_vi`); `trich` là danh sách chuỗi con nguyên văn; `nguon` là danh sách mã đơn vị. Gold: 142 khái niệm (83 `thuoc_tinh`, 28 `hanh_vi`, 12 `quan_he`, 8 `so_do`, 4 `vai`, 4 `doi_tuong`, 3 `ket_luan`) **[ĐÃ ĐO]**.
- **Ai làm.** LLM đề xuất, đọc CẢ 8 Điều trong một lời gọi; máy kiểm. Gold: một LLM viết, một LLM khác duyệt.
- **Cổng.** `id` đúng dạng, duy nhất, không trùng `duoc`, `phai`, `cam`, `ap_dung`; `loai` trong 7 giá trị; `doi_so` đúng kiểu; `trich` là chuỗi con nguyên văn của chữ ít nhất một đơn vị nguồn.
- **Cô lập khi trượt.** Khái niệm trượt bị loại; luật lệ dùng nó trượt G2.
- **Số đo.** Tái dùng (khái niệm dùng ở từ 2 Điều): gold 23/142 (16%); LLM lần 1 14/102 (14%) **[ĐÃ ĐO]**. Lần 1 có 5 khái niệm bị loại (id không hợp lệ hoặc trùng id máy cấp, trích không nguyên văn, kiểu `doi_tuong` không phải khái niệm).
- **Chưa đặc tả.** Cách làm khi bộ khái niệm cỡ cả bộ luật: **[CHƯA ĐẶC TẢ]** (4.10).

### 4.3 T2 và T3. Luật lệ theo Điều và cổng G1 đến G6
**T2 (LLM).** Mỗi Điều một lời gọi, với khối: tiêu đề Điều, chữ mọi đơn vị của Điều (kèm đơn vị cha), chữ các đơn vị Điều khác được dẫn chiếu (bắt bằng biểu thức chính quy, không phải cạnh dẫn chiếu của 1.2), danh sách cạnh ngoại lệ 1.5 của Điều ("đơn vị gốc o: thêm `not ap_dung(s)`"), bộ khái niệm. Đầu ra: danh sách luật lệ `{id, nguon, dau, than[], trich[]}` với `id` dạng `D36.K1.e#1`; danh sách `khong_quy_tac` các `{đơn vị, ly_do}`; khái niệm mới. Cụt hoặc không phải JSON thì chia theo Khoản MỘT lần (lời nhắc vẫn mang cả Điều, chỉ giới hạn đơn vị phải viết luật lệ); trượt cổng thì hỏi lại tối đa 2 vòng với nguyên văn lỗi cổng; còn trượt thì cổng cô lập. Lần 1: 81 luật lệ (gold 172), 69 đơn vị có chữ, 5 lần cụt hay hỏng, 3 lượt sửa; trước sửa có 8 lỗi cổng (G4 7, G5 1) ở 3 đơn vị cô lập, sau vòng 1 còn 0 **[ĐÃ ĐO]**.

**T3 (máy).**

| Cổng | Kiểm gì | Giới hạn đã biết |
|---|---|---|
| G1 cú pháp | Mỗi literal phân tích được; đầu là một nguyên tử có thể có `-`; biến ở đầu, ở literal `not`, ở phép so sánh phải xuất hiện trong một literal dương của thân | Không kiểm nghĩa |
| G2 khái niệm | Vị từ (trừ `duoc`, `phai`, `cam`, `ap_dung`) có trong bộ khái niệm, đúng số đối số và kiểu; đầu phải là `duoc`, `phai`, `cam` hoặc khái niệm `ket_luan` | Khái niệm "béo" (nhiều điều kiện gói một nguyên tử) qua cổng: 15 đơn vị bị cờ ở M3 |
| G3 trích | Mỗi chuỗi `trich` là chuỗi con nguyên văn (chuẩn hoá NFC) của chữ đơn vị nguồn, của chữ cha đi lên mọi cấp, hoặc của tiêu đề Điều | Chỉ kiểm chuỗi tồn tại, không kiểm nó gắn vào literal nào |
| G4 độ phủ | (a) mọi âm tiết mang nội dung của chữ đơn vị nằm trong hợp các `trich` của luật lệ đơn vị đó; (b) với đơn vị con có câu dẫn, mọi âm tiết nội dung của câu dẫn nằm trong hợp các `trich`; đơn vị không có luật lệ phải nằm trong `khong_quy_tac` kèm lý do | Lấy HỢP trích của mọi luật lệ cùng đơn vị: một luật lệ mất điều kiện mà luật lệ khác của đơn vị còn trích chữ đó thì lọt. Không kiểm chữ tiêu đề Điều (chỉ G3 cho phép trích tiêu đề): 8 đơn vị D154 thiếu "người lao động nước ngoài làm việc tại Việt Nam" lọt qua đó. Danh sách hư từ tiếng Việt gồm cả "khi", "do", "để", "mà", "thì", "như"; chú thích mã nói từ chỉ điều kiện KHÔNG nằm trong đó **[ĐÃ ĐO: đọc mã]** |
| G5 con số | Mọi số viết bằng chữ số trong chữ đơn vị và câu dẫn xuất hiện như hằng số nguyên trong luật lệ của đơn vị đó, trừ số hiệu dẫn chiếu | Chỉ kiểm có mặt, không kiểm đơn vị đo hay phép so (`>=` hay `>`) |
| G6 ngoại lệ | Mỗi cạnh 1.5 `s exception_of o` nằm trọn trong lát phải có `not ap_dung(s)` ở ít nhất một luật lệ của o hoặc đơn vị con của o | Chỉ cạnh nằm trọn trong lát; cạnh có `s` hoặc `o` ngoài lát bị bỏ qua; `ap_dung(x)` với x ngoài lát sinh CẢNH BÁO "không bao giờ áp dụng" (gold có hai: D29 và D97.K4) |

Cô lập khi trượt: lỗi G1 đến G3 cô lập đơn vị nguồn của luật lệ lỗi; lỗi G4 đến G6 cô lập đơn vị có lỗi (G6 tính cho đơn vị gốc o); luật lệ của đơn vị cô lập không vào chương trình. Nguyên tắc: không nới quy tắc để bắt thêm ca. Số đo: tỉ lệ đơn vị qua từng cổng; danh sách trượt đọc tay. Có 17 test phủ cổng, dịch, hỏi đáp, chấm; 0 lỗi **[ĐÃ ĐO]**.

### 4.4 T4. Dịch sang s(CASP) và các phần máy thêm
Với luật lệ đã qua cổng:
1. Mỗi luật lệ thành một mệnh đề Prolog kèm dòng chú thích mã luật lệ và đơn vị nguồn để truy căn cứ. Ví dụ thật từ gold:
   - `D36.K1.e#1`: `duoc(C, don_phuong_cham_dut(H)) :- nsdld(C), nld(A), hop_dong(H, A, C), tu_y_bo_viec(A, N), N #>= 5, not co_ly_do_chinh_dang(A), not cam(C, don_phuong_cham_dut(H)).` (số 5 là hằng; phần `not cam` do máy thêm).
   - `D37.K1#1`: `cam(C, don_phuong_cham_dut(H)) :- nsdld(C), nld(A), hop_dong(H, A, C), bi_om_dau(A), dang_dieu_tri_theo_chi_dinh_co_so_y_te(A), not ap_dung(d36_k1_b).`
   - `D175.K1.b#3` (dạng đúng): `cam(C, don_phuong_cham_dut(H)) :- nsdld(C), nld(A), hop_dong(H, A, C), vi_ly_do_thanh_lap_gia_nhap_hoac_hoat_dong_to_chuc_dai_dien(A).`
2. **Tiên đề máy thêm.** (i) `not cam(A, X)` thêm vào cuối thân mọi luật lệ có đầu `duoc(A, X)` dương (không thêm cho đầu `-duoc`, `phai`, `cam`); (ii) `-duoc(A, X) :- cam(A, X).`; (iii) với mỗi tiền tố mã của mọi đơn vị có luật lệ (Điều, Khoản, Điểm) một mệnh đề `ap_dung(x) :- <thân gốc, trước khi thêm not cam>` (mỗi luật lệ và mỗi tiền tố một mệnh đề, nên chương trình gold dài 1.507 dòng cho 172 luật lệ); (iv) khai báo động cho mọi vị từ; thiếu đầu dương hoặc âm của vị từ nào thì sinh mệnh đề luôn sai để s(CASP) không báo "predicate does not exist". **Không có tiên đề cho `phai` và `cam`** (không có "không bị cấm thì được", không `-phai :- ...`) **[ĐÃ ĐO: đọc mã]**.
3. **Ngữ nghĩa `ap_dung(x)` và giới hạn.** Đúng khi tồn tại MỘT luật lệ của x hoặc của đơn vị con của x có thân gốc đúng. Nó không mang biến: `ap_dung(d36_k1_b)` không buộc cùng hợp đồng H hay cùng người A với luật lệ đang xét (hệ quả đã ghi cho D34.K1 và D177.K4: hợp đồng khác hết hạn vẫn chặn). Cấp Điều (`ap_dung(d35)`, `ap_dung(d36)`) gần như luôn đúng khi có dữ kiện bất kỳ thuộc bất kỳ luật lệ nào của Điều. Hậu quả: ngoại lệ của D35.K1 sang D35.K2 chỉ viết được bằng `not ap_dung(d35_k2)` ở từng luật lệ.
4. **Căn cứ.** Luật lệ có đầu và mọi literal dương của thân khớp nguyên tử cụ thể trong mô hình của truy vấn thắng, phép so sánh đúng, literal `not` đã cụ thể không có trong mô hình; hoặc `ap_dung(x)` của một tiền tố nguồn có trong mô hình mà thân đúng. Căn cứ có thể thừa (s(CASP) liệt kê `ap_dung` không nằm trên đường chứng minh) hoặc thiếu (luật lệ bị vượt, như D37.K1 ở một câu, không vào căn cứ).
- **Cổng, cô lập.** Chương trình phải biên dịch được trong s(CASP); `ap_dung(x)` được tham chiếu mà không có định nghĩa thì CẢNH BÁO, không loại luật lệ. Luật lệ không biên dịch thì cô lập và báo.

### 4.5 T5. Ngoại lệ ngầm giữa các Điều (CHƯA THỬ)
- **Đặc tả.** Máy ghép cặp luật lệ của hai Điều khác nhau có chung khái niệm (cùng hành vi, cùng vai); LLM đọc chữ hai bên đề xuất quan hệ kèm câu bằng chứng nguyên văn; máy kiểm bằng chứng là chuỗi con, cạnh không tự tạo vòng; cạnh trượt không vào chương trình.
- **Chưa thử.** Lát 8 Điều "không có Điều ngoài lát nên không đo được". Không có mã. **[CHƯA ĐẶC TẢ]** các điểm sau:
  - Khi cấm thắng được đã thay một phần ngoại lệ ngầm giữa `duoc` và `cam`, T5 còn xử lý cặp nào? Đặc tả nói "một phần" nhưng không nêu phần còn lại.
  - Cặp `phai` và `-phai` ("cụ thể thắng chung", ví dụ D35.K1 phải báo trước, D35.K2 không cần): gold mã hoá từng luật lệ bằng `not ap_dung(d35_k2)`; chưa là tiên đề.
  - Cặp `cam` với `phai`, `-duoc` với `phai`: không có quy tắc ưu tiên.
  - "Ghép theo khái niệm chung" với bộ khái niệm đóng: các khái niệm vai (`nld`, `nsdld`, `hop_dong`) xuất hiện trong 129, 112, 117 trên 172 luật lệ gold; ghép theo "cùng khái niệm" nếu tính cả vai thì gần như mọi cặp; ghép chỉ theo hành vi thì đặc tả không nói.
  - Ngân sách số cặp: chuỗi cũ có 617 cặp vượt ngân sách 400; hướng mới chưa ước.
- **Số đo:** chưa đo.

### 4.6 T6. Hỏi đáp
- **Việc làm.** Dịch câu hỏi thành `phi` và `su_kien` bằng bộ khái niệm đóng; chạy s(CASP) với `phi` và `-phi`; phân loại; trả căn cứ.
- **Đầu vào.** Danh sách `{id, phi, su_kien[], trich{}}`; `phi` là một nguyên tử dùng hằng (`duoc(c, don_phuong_cham_dut(h))`), có thể có tiền tố `-`, hoặc `null` khi ngoài phạm vi (gold: một câu); `su_kien` là nguyên tử hằng, có thể `-p`; `trich` là từ điển {sự kiện: chuỗi con nguyên văn của câu hỏi}. Gold: 16 mục, trung bình 4,6 sự kiện mỗi câu.
- **Ai làm.** LLM dịch (lô 4 câu, một vòng sửa với lỗi cổng dữ kiện); máy chạy phần còn lại. LLM thấy toàn bộ bộ khái niệm VÀ danh sách đầu các luật lệ hiện có (3.6, 7.1); không thấy ngày.
- **Cổng dữ kiện.** Dữ kiện là nguyên tử hằng, vị từ có trong khái niệm và đúng số ngôi, không `duoc`, `phai`, `cam`, `ap_dung`, không mâu thuẫn `p` và `-p`; `phi` đúng cú pháp và khái niệm; `trich` là chuỗi con nguyên văn của câu hỏi.
- **Luật phân nhãn.** `phi` null: `khong_tra_loi`. Chứng minh được `phi` và không chứng minh `-phi`: `ket_luan_duoc`; ngược lại: `bi_bac`; cả hai: `loi`; không bên nào: `chua_du_can_cu`. Đầu ra s(CASP) lạ, `phi` hoặc dữ kiện sai cú pháp hay khái niệm: `loi`. Không có nhánh "phụ thuộc quy tắc bị cô lập thì `khong_tra_loi`" **[ĐÃ ĐO: đọc mã]**.
- **Ngày τ [ĐẶC TẢ CÓ, CHƯA CÀI].** Đặc tả viết "chọn luật lệ có phiên bản nguồn hiệu lực tại τ" nhưng mã hỏi đáp không nhận ngày; mọi luật lệ không cô lập đều dùng. Cả 16 câu của lát cùng một ngày và không có văn bản sửa đổi nên thiếu này chưa lộ **[ĐÃ ĐO: không có chuỗi liên quan ngày hay hiệu lực nào trong mã]**.
- **Chấm.** Đúng = nhãn khớp; đúng chặt: với nhãn `ket_luan_duoc`, `bi_bac`, mọi căn cứ chuẩn có trong căn cứ in ra, khớp đúng mã đơn vị. Độ chính xác căn cứ = căn cứ in ra thuộc căn cứ chuẩn trên tổng căn cứ in ra.
- **Số đo.** Trên gold: cổng không lỗi, 172 luật lệ, hỏi đáp đúng 16/16; đúng chặt 14/16; độ chính xác căn cứ 14/14 **[ĐÃ ĐO]**.

### 4.7 Bước 2.5 đến 2.7 dưới hướng mới: **[CHƯA ĐẶC TẢ]**
Đây là lõi của đề tài "thích nghi theo ngày hiệu lực", nên tách riêng.

**Bộ máy cũ.** 2.5: tập ảnh hưởng `A(e) = T(e) ∪ N(T(e))` ở từng mốc `e`; `T(e)` là đơn vị đổi chữ; `N` một bước qua `refers_to`, `exception_of`, `details`, `overrides`, quan hệ "cùng dùng một vị từ concept" (của bước đặt tên) và quan hệ cây (tổ tiên, con cháu cùng Điều). 2.6: trích lại chỉ cho đơn vị trong `A(e)`. 2.7: chạy tăng dần và dựng lại toàn bộ phải ra cùng quy tắc hiệu lực ở mọi mốc. Toàn bộ dựa trên "đơn vị tri thức" của bước tách mệnh đề, sổ vị từ của bước đặt tên và cặp ngoại lệ ngầm. Tầng mới không gọi mã đó **[ĐÃ ĐO: đọc mã]**.

Đặc tả hướng mới im lặng ở các điểm sau (ngoài dòng "giữ nguyên 2.2 đến 2.4" và dòng "T5 làm sau khi mở rộng"):
1. **2.5 tập ảnh hưởng.** Thế nào là "luật lệ của đơn vị đã đổi" (id `D36.K1.e#1` không mang phiên bản). `N(·)`: quan hệ cũ theo vị từ không còn; nếu thay bằng "cùng dùng một khái niệm", các vai `nld`, `nsdld`, `hop_dong` xuất hiện ở 129, 112, 117 trên 172 luật lệ gold nên `N` một bước có thể phủ gần như toàn KB lát. Thêm hai liên kết toàn cục: (i) `not cam(A, X)` thêm vào mọi luật lệ `duoc` cùng hành vi: trong gold 31 trên 36 luật lệ `duoc` (D35, D36) chung hành vi `don_phuong_cham_dut` với luật lệ `cam` ở D37, D175, D177, nên thêm hay sửa một luật lệ `cam` ở một Điều đổi kết quả của 31 luật lệ ở Điều khác; (ii) `ap_dung(x)` ở cấp Điều và Khoản định nghĩa bằng thân của mọi luật lệ con, nên đổi một đơn vị con đổi `ap_dung` của mọi tổ tiên và mọi luật lệ có `not ap_dung(tổ tiên)`. Đây là cùng DẠNG với liên kết khoá chặn gộp x tập ảnh hưởng đã làm đối chứng cập nhật trượt ở chuỗi cũ (2.2).
2. **2.6 trích lại.** T2 trích theo Điều (một lời gọi mỗi Điều, thấy cả Điều). Khi chỉ MỘT khoản đổi, trích lại cả Điều hay chỉ khoản; bộ khái niệm có "đóng" qua các mốc không (khái niệm mới của văn bản mới có được thêm không, như sổ vị từ "chỉ thêm" của bộ máy cũ); đổi tên khái niệm có làm mất hiệu lực dữ kiện đã hỏi không.
3. **2.7 đối chứng.** "Tăng dần và dựng lại phải ra cùng Π_τ" cần định nghĩa so sánh luật lệ hai chế độ. Với luật lệ do LLM trích (không tất định), hai lần dựng cùng đầu vào cho hai tập luật lệ khác nhau. Bộ máy cũ đã ghi: 2.7 kiểm tập ảnh hưởng có ĐỦ (tất định), không kiểm LLM có tất định, và khoá cache theo (model, tác vụ, phiên bản lời nhắc, đầu vào); hướng mới chưa nói đối chứng dựa trên cache cùng khoá như thế nào.
4. **Ngày trong hỏi đáp.** Chưa có τ; Π_τ theo "luật lệ có nguồn là phiên bản hiệu lực" (so chữ chuẩn hoá của phiên bản tại τ với chữ đã trích) chưa có tương đương cho luật lệ có kiểu.
5. **Ngoại lệ ra ngoài lát, đơn vị cô lập.** Cạnh có một đầu ngoài lát bị G6 bỏ qua; `ap_dung(x)` với x ngoài lát hoặc đơn vị cô lập thành "không bao giờ áp dụng" (cảnh báo), tức coi ngoại lệ chưa bao giờ xảy ra. Khi nạp thêm văn bản, kết quả cùng một câu hỏi ở hai ngày khác nhau có thể đổi vì lý do này mà không vì luật đổi: chưa kiểm.

**Hệ quả cho người duyệt.** Phần khác biệt của đề tài so với hệ trả lời pháp luật thông thường (cập nhật theo ngày hiệu lực) là phần hướng mới chưa chạm tới. Mọi số ở mục 6 là số của một KB ở một thời điểm.

### 4.8 Nhiều văn bản, nghị định, phiên bản: **[CHƯA ĐẶC TẢ]**
- Mã đơn vị trong `ap_dung` bỏ tiền tố văn bản: Điều 36 khoản 1 điểm b của BLLĐ thành `d36_k1_b`. `ap_dung(d7_k14)` của hai nghị định (2020 và 2025) va nhau; mã trong `trich` và `nguon` thì mang đủ tiền tố, `ap_dung` thì không **[ĐÃ ĐO: đọc mã]**. Mã mặc định chỉ một văn bản.
- Chưa có quy tắc khi hai văn bản có luật lệ kết luận ngược nhau. Phương pháp chung nêu ưu tiên theo luật ban hành văn bản quy phạm (cấp cao hơn thắng; cùng cơ quan thì ban hành sau thắng; mâu thuẫn còn lại bị cô lập). Đặc tả mới chỉ có "cấm thắng được" và ghi "xung đột cấm và được trong cùng luật chưa có thứ tự ưu tiên ngoài quy tắc đó". Không có mã cho cấp văn bản hay ngày ban hành.
- `overrides` (áp dụng thay có thời hạn, ví dụ một phụ lục nghị quyết thay quy định của một nghị định) từng được biên dịch như cạnh chặn trong khoảng hiệu lực ở bộ máy cũ: chưa nêu dưới hướng mới.
- Điều khoản giao chưa có văn bản lấp (D154.K9 giao Chính phủ): câu hỏi thiết kế còn mở; gold đưa D154.K9 vào `khong_quy_tac`, nhận xét M3 nói gold "đáng ngờ" (có luật lệ với khái niệm rỗng). Chưa nêu cách để điều khoản giao ảnh hưởng suy luận.

### 4.9 Điều cụt `max_tokens` và Điều dài: **[CHƯA ĐẶC TẢ] một phần**
- Đã có (cách làm của script, không phải đặc tả): cụt hoặc không phải JSON thì chia theo Khoản một lần; Khoản vẫn hỏng thì để trống, G4 báo thiếu và vòng sửa hỏi lại đúng đơn vị đó.
- Chưa nêu: ngưỡng cỡ Điều để chia ngay từ đầu (báo cáo lát nói "Điều 36 cần chia theo Khoản ngay từ đầu"); đóng góp của suy nghĩ ngầm (Điều 36 cụt ở 41.030 token ra, suy nghĩ 32.403 ký tự, văn bản 77 ký tự); chia theo Khoản làm mất bộ khái niệm của Điều khác nhau thế nào; G4(b) chặn thiếu chữ nhưng không chặn gộp ý sai nghĩa. Nguồn nói rõ đây là cách đỡ, không phải luật.

### 4.10 T6 trên bộ khái niệm cỡ cả bộ luật: **[CHƯA ĐẶC TẢ]**
Đặc tả T6: "LLM thấy toàn bộ bộ khái niệm (lát nhỏ nên không cần chọn lọc)". Lát có 102 đến 142 khái niệm. Cả BLLĐ: KB cũ-3 có 2.111 vị từ ở bước hỏi đáp; số khái niệm của cả bộ luật dưới hướng mới chưa ước. Có tiền lệ đo ở chuỗi cũ: lọc từ vựng hỏi đáp cách A (top K theo chữ) chỉ giữ 17/30 câu ở K=50 trên KB cũ-2, cách B (thêm vị từ thân của các quy tắc đầu top K) giữ 29/30; đó là điều kiện CẦN, đo trên biểu diễn cũ (giới hạn: cách B đặt SAU khi thấy kết quả cách A, trên bộ 34 câu). Chưa nói cách chọn khái niệm cho hướng mới, cũng chưa nói đầu luật lệ có tiếp tục được đưa vào lời nhắc dịch không.

### 4.11 Tiên đề cho `phai`, `cam` và "cụ thể thắng chung": **[CHƯA ĐẶC TẢ]**
- Đã quyết: cấm thắng được nếu không có ngoại lệ ghi rõ (`not cam`, `-duoc :- cam`).
- Chưa có: `-phai :- ...`; quan hệ `cam` và `phai` cùng hành vi (cấm và buộc); `phai(A, X)` kéo theo `duoc(A, X)`; "cụ thể thắng chung" thành tiên đề (hiện mã hoá tay từng luật lệ: D35.K1#2 thêm `not ap_dung(d35_k2)`); thứ tự ưu tiên giữa `phai` và `-phai`. Chủ đề tài chưa quyết.

## 5. Phần hấp thụ từ nhánh của đồng nghiệp

Mã của đồng nghiệp là một nhánh riêng: chưa sửa, chưa nối vào chuỗi chạy chính, chưa có test. Mọi dòng dưới đây là **[ĐỀ XUẤT, CHƯA ĐO]** hoặc "không hấp thụ" kèm lý do có bằng chứng; chưa dòng nào được thực hiện. Mô tả theo CHỨC NĂNG, không theo tên hàm. Điều kiện chung cho thành phần được hấp thụ: chạy được ở chế độ không LLM và chế độ phát lại cache, qua cổng kiểm bằng máy, ghi vào sổ quyết định. Phụ thuộc cần xử lý: nhánh kia đọc khoá API từ file cấu hình (trái quy tắc khoá chỉ nằm trong biến môi trường), và gọi các module chưa có ở bản hiện tại.

### 5.1 Bảng hấp thụ

| # | Thành phần của đồng nghiệp làm gì | Hấp thụ gì, dạng nào | Kế hoạch đo | Trạng thái |
|---|---|---|---|---|
| 1 | Bộ kiểm ký hiệu có 5 họ lỗi. Họ `dead_rule`: luật có nguồn không nằm trong tập đơn vị hiện hành, hoặc đầu rỗng | Cổng mới G7 trên luật lệ có kiểu: (a) luật lệ có `nguon` không thuộc Π_τ (cần ngày τ: chưa có); (b) `ap_dung(x)` không có định nghĩa (đã có CẢNH BÁO; chuyển thành lỗi hay giữ là quyết định). Viết lại trên luật lệ có kiểu, không chép | Số `ap_dung` thiếu định nghĩa: gold 2 (D29, D97.K4), LLM lần 1 là 2 **[ĐÃ ĐO]**; giữ khi M3 hoặc M5 tốt lên và không câu đối chứng tụt (mục 9.3) | **[ĐỀ XUẤT, CHƯA ĐO]**; (a) phụ thuộc 2.5 đến 2.7 **[CHƯA ĐẶC TẢ]** |
| 2 | Họ `duplicate`: trùng id hoặc trùng bộ ba `(s, p, o)` | Cổng đã bắt id luật lệ trùng. Mở rộng: trùng NGỮ NGHĨA (cùng đầu, cùng thân) giữa hai luật lệ khác id; ghi gộp, không cô lập | Đếm trên gold (172) và LLM lần 1 (81): chưa đo; test đơn vị kèm hai luật lệ cố ý trùng | **[ĐỀ XUẤT, CHƯA ĐO]** |
| 3 | Họ `broken_link`: cạnh trỏ tới đơn vị ngoài tập; `exception_of` có đích không phải đơn vị hiện hành | Cạnh ngoại lệ có `s` hoặc `o` ngoài lát: hiện G6 bỏ qua và `ap_dung(x)` ngoài lát thành CẢNH BÁO. Đề xuất đếm riêng thành "liên kết gãy" để thấy phần ngoại lệ bị mất vì lát cắt | Trên lát: 4 cạnh có `o` trong lát, 2 trong đó có `s` ngoài lát (D29, D97.K4); còn các cạnh có `s` trong lát, `o` ngoài lát (D34.K4-K8 vào D45.K1; D36.K1.e vào D46.K1; D154 vào D151.K1.d) | **[ĐỀ XUẤT, CHƯA ĐO]**; chỉ có ý nghĩa thật khi mở rộng lát |
| 4 | Họ `blocking_cycle`: chu trình `exception_of` (kể cả tự ngoại lệ) | Cổng cho vòng phụ thuộc `not ap_dung` giữa hai đơn vị (hai ngoại lệ chặn lẫn nhau: s(CASP) không có mô hình nhất quán). Mã gốc đi theo MỘT cạnh mỗi nút và dừng ở chu trình đầu tiên, bỏ sót chu trình khác nên phải viết lại (duyệt đủ thành phần liên thông) | Dựng đồ thị `not ap_dung` từ luật lệ của gold và LLM lần 1, đếm chu trình: chưa đo; test tổng hợp kèm một chu trình cố ý | **[ĐỀ XUẤT, CHƯA ĐO]** |
| 5 | Họ `contradiction`: hai luật cùng hiệu lực có đầu đối nghịch (bỏ tiền tố "không", "không được", "bãi bỏ" trong chữ đầu) mà không chặn nhau; dừng ở cặp đầu tiên | Cổng mâu thuẫn trên đầu có kiểu: `p` và `-p`; `duoc` và `cam` (đã có tiên đề); `phai` và `-phai`; `phai` và `cam` cùng hành vi mà chưa có `not ap_dung` hay tiên đề. Mã gốc dùng đầu là chuỗi tiếng Việt nên không dùng lại được, chỉ lấy khuôn | Chưa đo; dùng gold (mong đợi: các cặp đã mã hoá ngoại lệ không báo, nên đo được báo nhầm) | **[ĐỀ XUẤT, CHƯA ĐO]** |
| 5b | Không có trong mã của đồng nghiệp; thuộc họ `contradiction` trên biểu diễn có kiểu: **cổng quét luật `cam` có thân là tập con chặt của thân một luật `duoc` cùng hành vi mà không có `ap_dung`** (dạng lỗi D175.K1.b: cấm rơi điều kiện nên chặn quyền) | Với mỗi `cam(Ai, X)` tìm `duoc(Ai', X)` cùng hành vi; nếu literal thân của `cam` (bỏ `nld`, `nsdld`, `hop_dong`) là tập con CHẶT của literal thân `duoc` và `duoc` không có `not ap_dung(...)` tới đơn vị của `cam` thì báo | Đo bằng M5 trên 4 lỗi đã biết (D175.K1.b, D177.K4, D162.K1, D18.K2) cần biểu diễn có kiểu của chúng, mà luật lệ cũ không có: **[CHƯA ĐẶC TẢ]** cách chạy M5 cho cổng này. Đo thô thay thế (so TÊN vị từ, bỏ đối số): gold 1 hit (D37.K3#1 so với D35.K2.dd#2), cần đọc tay; LLM lần 1: 0 hit. Đọc 0 hit: (a) theo phân loại M3, chỉ D175.K1.b#2 (`cam(C, chuyen_lam_cong_viec_khac(H)) :- hop_dong(H, A, C)`) mất điều kiện "vì lý do" thật; #1 mang điều kiện trong tên và nghĩa khái niệm; (b) cả hai luật lệ `cam` này không có luật lệ `duoc` cùng tên hành vi trong KB lần 1, nên cái hại "chặn quyền qua `not cam`" chưa xuất hiện; cổng khoá theo tên hành vi có cùng phạm vi với cái hại khoá theo tên hành vi, nên 0 hit là một ca thử YẾU, không phải bằng chứng cổng bắt kém (độ bắt CHƯA ĐƯỢC THỬ); (c) cổng không bắt: một `cam` mất điều kiện trên hành vi không có `duoc` nào dùng vẫn gây `bi_bac` sai qua `-duoc :- cam`. Cổng so TÊN hành vi còn phụ thuộc tái dùng tên khái niệm (14 đến 16%) | **[ĐỀ XUẤT, CHƯA ĐO]**; đo thô chưa đủ để kết luận |
| 6 | Bộ trích chuỗi suy luận (CoT) LÚC HỎI: chuỗi chuyển trạng thái `<s_{i-1}, a_i, s_i>` (premises, conclusion, blocks, resulting_state, exception_depth từ 1 đến 3) trong sổ khái niệm. KHÔNG phải thứ tự trích luật lệ | **Thay đổi lời nhắc T2** theo thứ tự trích kiểu CoT: chủ thể, rồi phương thức (`duoc`, `phai`, `cam`), rồi hành vi, rồi điều kiện, rồi số. Đây là thiết kế MỚI lấy cảm hứng từ ý "CoT có ràng buộc", không phải mã đang hấp thụ: tìm các từ "phương thức", "chủ thể", "hành vi", "modal" trong mã của đồng nghiệp chỉ thấy chữ `<chủ thể>` trong một lược đồ JSON, không có thứ tự trích **[ĐÃ ĐO: tìm trên 5 file]**. Nhắm lỗi M3 "nghĩa vụ thành điều kiện" | Nâng phiên bản lời nhắc (chữ lời nhắc đổi thì cache vỡ), đo M3 trước và sau trên cùng lát, ít nhất 2 lần chạy mỗi bản, kèm ước nhiễu của phép phân loại M3 (chưa có: phân loại M3 do một LLM, một lần). Mục tiêu: 10 đơn vị D35.K1.a-d, D36.K2.a-d, D99.K3.a-b là "nghĩa vụ thành điều kiện"; 7 đơn vị D35.K2.* mất vế "không cần báo trước" và D99.K2 sai toán tử là hai loại lỗi khác (đọc từ ghi chú phân loại M3). Lưu ý: báo cáo lát mô tả cả 18 là "nghĩa vụ thành điều kiện" | **[ĐỀ XUẤT, CHƯA ĐO]**; mô tả 18 so với 10: 10.3 |
| 7 | Sổ khái niệm có biên cho 6 Điều (35, 36, 37, 39, 46, 169), 17 khái niệm, kèm sổ diễn giải từng Điều | Ý "sổ khái niệm có biên" gần T1 (khái niệm đóng, mỗi Điều neo). Về chất liệu: sổ chôn số vào khái niệm ("báo trước 45 ngày", "báo trước 30 ngày", "báo trước 03 ngày làm việc", "tự ý bỏ việc 5 ngày"): trái nguyên tắc "con số là giá trị" của hướng mới (G5); sổ diễn giải chữ luật thay vì trích nguyên văn (trái G3). Chỉ lấy ý, không lấy nội dung | Đo tái dùng khái niệm trên T1 (hiện 14 đến 16%): không có số của sổ đồng nghiệp (chưa đo) | **[ĐỀ XUẤT, CHƯA ĐO]**; nội dung: không hấp thụ |
| 8 | Bốn nhãn trả lời và hàm phân loại: Concluded, Refuted, Insufficient Basis, Quarantined hoặc Out-of-Scope | Ánh xạ: Concluded thành `ket_luan_duoc`; Refuted thành `bi_bac`; Insufficient Basis thành `chua_du_can_cu`; Quarantined thành `khong_tra_loi`. `loi` không có tương ứng. Khác biệt: nhánh kia suy Refuted từ fluent `blocked(g)` hoặc `refutes(g)`, KHÔNG từ chứng minh `-φ`; Quarantined khi mục tiêu thuộc tập cô lập (khớp nghĩa `khong_tra_loi` của phương pháp chung, mà hướng mới chưa có) | Chỉ phần "cô lập thì `khong_tra_loi`": thêm tham số tập luật lệ cô lập cho hàm hỏi đáp và test tổng hợp; đo trên 16 câu: chưa đo (lát hiện không có luật lệ cô lập ở KB gold; ở LLM lần 1 sau vòng sửa cũng 0 đơn vị cô lập) | **[ĐỀ XUẤT, CHƯA ĐO]** |
| 9 | Phần thưởng tất định kiểu PDDL-INSTRUCT cho một chuỗi chuyển trạng thái do LLM viết: R_sym trong [0, 1], phạt theo trọng số tiền điều kiện, hiệu ứng, mục tiêu (0,5; 0,3; 0,2), kèm phản hồi chi tiết | **Không hấp thụ** làm huấn luyện: dự án không huấn luyện mô hình ("không đề xuất fine-tune: không đủ gold"). Lý do mã không dùng trực tiếp: nó coi MỌI đích ngoại lệ là bị chặn vô điều kiện, khác ngữ nghĩa `not ap_dung(s)` có điều kiện của hướng mới; và cần LLM viết chuỗi lúc hỏi, mà T6 không có (s(CASP) tự suy). **Phản biện để người duyệt xét:** R_sym có thể dùng làm SỐ ĐO độ hợp lệ chuỗi lập luận (không cần huấn luyện), ví dụ chấm chuỗi do LLM đề xuất so với cây chứng minh của s(CASP); nhưng chuỗi lấy từ cây chứng minh của s(CASP) thì R_sym là 1 theo cấu tạo, nên chỉ có nghĩa nếu chuỗi do LLM viết | Chưa đo | **Không hấp thụ** (huấn luyện); làm số đo: **[ĐỀ XUẤT, CHƯA ĐO]**, cần chủ đề tài quyết có thêm một đường LLM lúc hỏi không |
| 10 | Vòng sửa theo phản hồi (3 vòng): LLM sinh chuỗi, tính phần thưởng và phản hồi có cấu trúc, hỏi lại | **Không hấp thụ** nguyên vòng: hướng mới đã có tương đương là vòng sửa T2 tối đa 2 lần với nguyên văn lỗi cổng (lần 1 từ 8 lỗi cổng về 0); vòng của đồng nghiệp sửa CHUỖI LẬP LUẬN lúc hỏi, không sửa KB. **Phản biện:** nếu thêm cổng G7 (hàng 1 đến 5b), thông báo của chúng có thể nối vào cùng vòng sửa T2 với chi phí gần bằng không | Nếu thêm G7: đếm số đơn vị đổi qua vòng sửa trước và sau (lần 1: 7 đơn vị) | **Không hấp thụ**; nối thông báo G7: **[ĐỀ XUẤT, CHƯA ĐO]** |
| 11 | Chặn bằng `has_exception/1`: `blocked(U) :- has_exception(U).`, `holds(U) :- in_force(U), not blocked(U).`; ghi chú: dạng hai ngôi `exception_of(_, U)` làm s(CASP) trải `forall` và không dừng trong 2 phút với 10 sự kiện | **Không hấp thụ**: ngoại lệ chặn vô điều kiện cả đơn vị U khi có BẤT KỲ cạnh nào tới U, mạnh hơn cả cơ chế chặn theo đầu đã làm hai câu hỏi về Điều 36 sai 3/3 ở KB cũ-3 (cạnh chặn Điều 36 mỗi khi suy ra "cấm"). Hướng mới dùng `not ap_dung(s)` có điều kiện theo thân của s. **Phản biện có thể:** mẹo dùng vị từ một ngôi để đưa mục tiêu về dạng đã cụ thể nhằm tránh s(CASP) không dừng; hướng mới có thể gặp cùng hiện tượng ở quy mô lớn (chương trình gold 1.507 dòng cho 172 luật lệ vì mỗi luật lệ nhân ba lần cho `ap_dung` theo tiền tố; chuỗi cũ có 21 đến 22 lượt quá 120 giây ở phép thử cặp) | Đo thời gian s(CASP) mỗi câu trên gold, LLM lần 1, và trên KB mở rộng khi có: chưa đo | **Không hấp thụ** mã; theo dõi thời gian: **[ĐỀ XUẤT, CHƯA ĐO]** |
| 12 | Lớp tri thức gộp: một lời gọi mỗi đơn vị trả đồng thời mệnh đề, ngoại lệ ngầm, luật (đầu, thân là chuỗi tự do), vị từ phân loại khái niệm hay đầu vào, chủ thể | **Không hấp thụ**: là tương đương gộp của các bước tách mệnh đề, đặt tên, ngoại lệ ngầm, quy tắc cũ, với vị từ và thân là chuỗi tự do: chính biểu diễn bị bỏ | không có | **Không hấp thụ** |
| 13 | Bảng nhận diện văn bản (tiền tố mã, dãy Điều kỳ vọng, số đếm chéo) | Không lấy mã (bản hiện tại đã đọc bảng số hiệu). Lấy vấn đề: mã đơn vị thiếu tiền tố văn bản trong `ap_dung` (4.8) | Test hai văn bản có cùng mã nội bộ: chưa có | **[CHƯA ĐẶC TẢ]** cho `ap_dung` nhiều văn bản |
| 14 | Văn bản luật tiếng Anh: Bộ luật Dân sự 2015 (Điều 609 đến 662, thừa kế), một bản mẫu 5 Điều và vài bản sửa đổi mẫu tiếng Anh | **Để sau**, KHÔNG phải Bộ luật Lao động. Mục đích: thử tính chuyển ngôn ngữ. Phần phụ thuộc tiếng Việt của hướng mới đã biết: danh sách hư từ và tách âm tiết của G4; từ khoá "điều, khoản, điểm, mục, chương" của G5; quy ước mã `K`, `D`, điểm `dd`; cách tách câu dẫn bằng dấu ":" thì không phụ thuộc ngôn ngữ | Cần gold tiếng Anh (chưa có) hoặc chỉ đo cổng máy G1 đến G3, G5; chưa đọc nội dung các bản sửa đổi mẫu | **[ĐỀ XUẤT, CHƯA ĐO]**, hoãn |

### 5.2 Bộ câu dò bị loại, lý do, và cái còn dùng
- Phần chọn lọc ghi bộ câu dò do đồng nghiệp dựng "được thiết kế quá tự tin, không dùng lại được", cùng kết quả, bài báo và báo cáo sinh từ nó (không lấy).
- Lý do cụ thể: mỗi ca đã cho sẵn dữ kiện và Điều cần dùng, nên bỏ qua bước dịch câu hỏi và chọn quy tắc; số đo trên một nhánh mã khác với hệ chính; người soạn câu đồng thời là người dựng hệ được đo. Kết quả 14/14 của nhánh đó vì thế chưa dùng làm kết quả của đề tài.
- Cái còn dùng: 14 câu đã chuyển thành bộ câu dò ngoài bộ dev (không phải bộ đo): chạy trên KB cũ-3 ra 6/14 **[ĐÃ ĐO]**; lỗi: 3 do KB (D40.K1 mất điều kiện), 2 do cạnh ngoại lệ ngầm chặn sai, 2 do dịch, 3 đến 4 do đáp án chuẩn chưa rà. Với hướng mới: chưa chạy (lát 8 Điều không chứa D40).
- Khẳng định "thiết kế quá tự tin" là lời của phần chọn lọc; tài liệu này không đánh giá thêm.

## 6. Kết quả hiện có của hướng mới **[ĐÃ ĐO]**

Điều kiện chung: lát 8 Điều (76 đơn vị, 69 có chữ), 16 câu, cùng một ngày hỏi, một model LLM thương mại cỡ nhỏ dịch và trích, qua tuyến trung gian cùng tuyến với KB cũ-3 (vân tay token lệch +4, +10, +13 so với mốc, chủ đề tài chấp nhận; model thật phía sau không kiểm chứng được).

### 6.1 Thành phần 16 câu của lát
Theo nhóm lỗi nền: kết luận ở tiêu đề 5; đối chứng 7; sai vai 2; ngoại lệ chéo 1; liệt kê bị nuốt 1; tên phân mảnh 0. Nhãn chuẩn: 8 `ket_luan_duoc`, 4 `bi_bac`, 3 `chua_du_can_cu`, 1 `khong_tra_loi`. Nhóm "tên phân mảnh" (nhóm hướng mới nhắm tới) không có câu nào trong lát; 7 trên 8 câu đối chứng của bộ 34 nằm trong lát.

### 6.2 So sánh trên cùng 16 câu

| Phép đo | Luật lệ | Dịch câu hỏi | Số đúng trên 16 (ba lần) | Đúng chặt |
|---|---|---|---|---|
| Mốc KB cũ-3 | KB cũ cả BLLĐ | LLM | 7, 8, 7 | không có |
| Mốc KB cũ-1 | KB cũ | LLM | 6, 8, 4 (lần 1 và 3 còn 3 và 4 câu chưa hỏi, tính sai) | không có |
| Mốc KB cũ-2 | KB cũ | LLM | 8, 7, 7 | không có |
| M1 | gold | gold | 16 | 14 |
| M2 | gold | LLM, 3 lần | 14, 15, 13 | 12, 14, 12 |
| M4 | LLM (lần 1) | LLM | 13 (một lần) | 11 |

- Tính lại mốc trước và sau khi hỏi lại các lô cụt: KB cũ-3 7, 8, 7 ở cả hai; KB cũ-1 lần 1 là 0/16 trước (lỗi chấm không tái hiện) và 6/16 sau; lần 2 và 3 giữ 8 và 4. Trên 34 câu, KB cũ-3 trước và sau hỏi lại: 12, 17, 14 và 13, 17, 14; KB cũ-1: 0, 16, 13 và 15, 18, 13.
- M4 chỉ có MỘT lần. Lần 2 dừng vì tuyến trả 402 `billing_error` (hai lần liền), trước đó bị treo 7,5 tiếng ở một lời gọi và Điều 36 cụt `max_tokens`; lần 3 chưa chạy.
- KB cũ-3 dựng trên cả BLLĐ (2.016 quy tắc trong Π_τ), hướng mới chỉ trên 8 Điều: hướng mới ít nhiễu giữa các Điều hơn.

### 6.3 Giới hạn từng số
- **M1 16/16 (đúng chặt 14/16).** Gold do LLM viết khi thấy đáp án (3.6), một LLM khác mạnh hơn duyệt, chưa người luật; số này đo "biểu diễn đủ diễn đạt", không đo đúng luật. Hai câu đúng nhãn nhưng thiếu căn cứ chuẩn: một câu thiếu D37.K1 (luật lệ bị vượt không vào căn cứ), một câu thiếu D36.K2.a. Chỗ gold đáng ngờ do LLM phân loại M3 chỉ ra: D34.K5, D154.K9 rỗng, D34.K4, D177.K3.
- **M2 14, 15, 13.** Dữ kiện gold mở sau khi có kết quả; bộ khái niệm gold (do LLM viết khi thấy đáp án) nên tên khớp dữ kiện chuẩn; lời nhắc dịch còn đưa đầu luật lệ gold (3.6). Mọi lỗi M2 là thiếu sự kiện ngầm hiểu (4 lần thiếu `lam_viec_tai_viet_nam(a)`, 2 lần thiếu `thuc_hien(c, don_phuong_cham_dut(h))`, 1 lần thiếu `co_to_chuc_dai_dien_tai_co_so(c)`) và 2 lỗi phủ định ở `phi` (lần 3); không có lỗi tên hay số; cổng dữ kiện 0 lượt trượt. 13 câu đúng cả 3 lần.
- **M3 lần 1: khớp nghĩa gold 34/69 đơn vị (49,3%).** Phân loại do MỘT LLM, đối chiếu chữ luật, chưa người duyệt, MỘT lần phân loại (không có ước nhiễu). Nhãn: khớp 34; thiếu điều kiện 12; thừa điều kiện 1; sai kết luận 18; sai vai 1; thiếu đơn vị 2; gộp 1; sai số 0; sai ngoại lệ 0. Khớp chặt (bỏ khớp có cờ khái niệm "béo") 22/69. Theo Điều: D34 10/13 khớp, D35 1/13, D36 8/14, D37 3/3, D99 3/6, D154 1/9, D175 4/6, D177 4/5. Trong 18 "sai kết luận": 10 đơn vị là "nghĩa vụ thành điều kiện" (D35.K1.a-d, D36.K2.a-d, D99.K3.a-b), 7 đơn vị D35.K2.a, b, c, d, dd, e, g mất vế "không cần báo trước" của câu dẫn, 1 đơn vị D99.K2 sai toán tử (`cam` thay `-duoc`) cộng điều kiện sai (7.3).
- **Cả sáu cổng không bắt các lỗi M3.** Trên KB LLM lần 1 cổng chạy 0 lỗi, 0 đơn vị cô lập sau vòng sửa, 81 luật lệ vào chương trình, dù 35 trên 69 đơn vị không khớp nghĩa gold.
- **Tái dùng khái niệm.** Gold 23/142 (16%) khái niệm dùng ở từ 2 Điều (138 khái niệm có dùng trong luật lệ, 23 dùng ở từ 2 Điều); LLM lần 1 14/102 (14%; 19/102, tức 19%, nếu tính cả `nguon` của khái niệm). Chuỗi cũ: tỉ lệ LLM chọn dùng lại tên cũ 3%, 7%, 12%. Đây là phép đo "cùng khái niệm giữa các Điều" trên 8 Điều: bộ nhỏ, lẽ ra dễ dùng chung nhất.
- **M4 13/16 (chặt 11).** Một lần. Ba câu sai: hai câu `phi` null vì KB LLM không có khái niệm khớp (trả `khong_tra_loi` thay `chua_du_can_cu`), một câu `chua_du_can_cu`. Lỗi M3 không hiện ra ở M4 vì 16 câu chỉ chạm một phần KB. Hai câu đúng thiếu căn cứ chặt và hai có căn cứ thừa.
- **M5.** Trên luật lệ cũ của KB cũ-3 (2.166 luật lệ, 759 đơn vị có luật lệ, 195 không có), G4 báo 694/759 (91%): G4(a) 555, G4(b) 277, cả hai 138. Mẫu 20 đơn vị đọc tay: 17 báo nhầm (85%; khoảng tin cậy rất rộng, n=20); ước thô khoảng 590/694 báo nhầm. Bắt 2/4 lỗi đã biết: D175.K1.b, D162.K1; lọt D177.K4 (chữ điều kiện nằm trong `trich` của dòng kết luận trong khi thân chỉ còn `employer(X)`); D18.K2 bị báo nhưng sai lý do. Kết luận: không thêm hư từ nào đưa tỉ lệ báo nhầm xuống mức dùng được; vấn đề là độ đầy của `trich`. Đo trên trích của luật lệ cũ, không trên KB mới: trên KB mới (lần 1) G4 không cô lập đơn vị nào mà KB vẫn có 18 đơn vị sai kết luận.

### 6.4 Chi phí
260 VND, 40 lời gọi: trích 22 lời gọi 143 VND; hỏi đáp (dịch) 16 lời gọi 104 VND (26 VND mỗi lần dịch 16 câu: M2 3 lần và M4 lần 1); khái niệm 2 lời gọi 13 VND. Số "40" là số bản ghi cache; các lượt cụt hay lỗi không vào cache nên số lời gọi thực tế lớn hơn và chi phí các lượt đó chưa tính.

### 6.5 Kiểm lại khi soạn
Đã chạy lại (chỉ đọc): 17 test, 0 lỗi; cổng và hỏi đáp trên gold (16/16, đúng chặt 14/16, căn cứ 14/14); các phép đếm ở mục 6.1 đến 6.4 và 7. Chưa chạy: chuỗi chính ở cả hai chế độ, mọi script gọi LLM, phân loại M3 lại, hỏi đáp của LLM lần 1 (chỉ đọc báo cáo đã lưu), mọi thứ phụ thuộc ngày hay nhiều văn bản, bộ heldout. Không có người luật nào duyệt gold hay phân loại M3.

### 6.6 Điều chưa đo
M3 lần 2, 3; M4 lần 2, 3; ước nhiễu của phân loại M3; M5 cho các cổng mới; thời gian s(CASP) mỗi câu; T5; mọi thứ liên quan đến ngày và nhiều văn bản; bất cứ câu nào ngoài 16 câu của lát (18 câu còn lại của bộ 34 chạm 15 Điều khác: 9.2). Điểm của LLM thương mại trả lời thẳng 34 câu: chưa từng đo; baseline đang dựng, chưa có số.

## 7. Phát hiện kỹ thuật

1. **Lời nhắc dịch câu hỏi cho LLM xem đầu luật lệ của KB, trái đặc tả.** Đặc tả T6 viết "LLM không thấy luật lệ"; mã đưa tập đầu luật lệ vào lời nhắc. Ở M2 đó là đầu gold nên tên khớp dữ kiện chuẩn; ở M4 đó là đầu luật lệ do LLM trích, nên bước dịch biết trước dạng đầu mà KB có. Mức ảnh hưởng lên M2 và M4 chưa đo (cần chạy lại không đưa đầu luật lệ).
2. **Tầng mới chưa có ngày τ [ĐẶC TẢ CÓ, CHƯA CÀI].** Đặc tả nói chọn luật lệ theo phiên bản nguồn hiệu lực tại τ; mã hỏi đáp không nhận ngày và luật lệ không mang phiên bản.
3. **Cạnh dẫn chiếu ở bước trích [ĐẶC TẢ CÓ, CHƯA CÀI].** Đặc tả T2 nói đầu vào gồm cạnh dẫn chiếu của 1.2; cài đặt không đọc chúng, dẫn chiếu được bắt bằng biểu thức chính quy trong script.
4. **18 sai kết luận của M3 tách 10, 7, 1.** 10 "nghĩa vụ thành điều kiện", 7 mất vế "không cần báo trước", 1 sai toán tử, trong khi báo cáo lát gọi cả 18 là "nghĩa vụ thành điều kiện". Hai nhóm sau cần cách sửa khác nhau.
5. **31/36 luật lệ `duoc` chung hành vi `don_phuong_cham_dut` với luật lệ `cam`.** Một `cam` sai (ví dụ mất điều kiện) ảnh hưởng 31 luật lệ ở D35, D36 qua `not cam`; liên kết toàn cục cùng dạng với liên kết ẩn đã làm hỏng chuỗi cũ.
6. **`ap_dung` bỏ tiền tố văn bản.** Mã `d7_k14` của hai nghị định va nhau; `trich`, `nguon` thì mang đủ tiền tố.
7. **`ap_dung` không mang biến, cấp Điều gần như luôn đúng.**
8. **Nhãn khi dịch hỏng lệch đặc tả.** Đặc tả: câu trượt cổng dịch xếp `khong_tra_loi`; mã trả `loi` cho dữ kiện sai. Đặc tả chung còn có nghĩa "phụ thuộc quy tắc bị cô lập thì `khong_tra_loi`": mã hỏi đáp không nhận tập cô lập nên không có nhánh đó.
9. **G4 lấy hợp trích theo đơn vị.** Cho phép D177.K4 lọt (chỉ còn `employer(X)`) và không kiểm chữ tiêu đề Điều (8 đơn vị D154 lọt).
10. **Khớp chặt 22/69 so với cờ "béo" gắn 15 đơn vị:** 34 trừ 22 bằng 12, không phải 15; chỉ 12 trong 15 đơn vị bị cờ là "khớp".
11. **Cổng quét `cam` thân con khoá theo tên hành vi**, nên cùng phạm vi với cái hại nó muốn bắt, và phụ thuộc tái dùng tên khái niệm (14 đến 16%).

## 8. Rủi ro và giới hạn đã biết (không làm nhẹ)

1. **Điều dài và cụt.** LLM làm cả Điều có thể cụt `max_tokens` hoặc gộp ý (đã gặp ở chuỗi cũ). Hướng mới: Điều 36 cụt ở 41.030 và 43.894 token ra ở hai lần, Điều 175 cụt ở 42.136. Chia theo Khoản chỉ là cách đỡ; G4 chặn thiếu chữ nhưng không chặn gộp ý sai nghĩa (4.9).
2. **Cấm thắng được làm lỗi rơi điều kiện lan rộng hơn.** Một `cam` mất điều kiện chặn mọi quyền cùng hành vi (đúng như D175.K1.b). Trong gold, 31/36 luật lệ `duoc` chung hành vi với luật lệ `cam` ở D37, D175, D177. G4(b) là chốt chặn; nếu G4 hỏng, quyết định cấm thắng được khuếch đại lỗi.
3. **Xung đột cấm và được trong cùng luật.** Chưa có thứ tự ưu tiên ngoài quy tắc cấm thắng được. Chưa xử lý "luật đặc biệt cho phép trong khi luật chung cấm mà không ghi ngoại lệ".
4. **Lát 8 Điều không thử được Điều khác chen vào (T5), văn bản sửa đổi, ngày hiệu lực, nhiều văn bản** (4.5, 4.7, 4.8).
5. **34 câu là bộ nhắm lỗi, không phải mẫu đại diện; 16 câu của lát càng nhỏ.** Không đo được "chính xác cao". Nhiễu giữa các lần chạy đã thấy: KB cũ-1 13 đến 18/34, KB cũ-3 13 đến 17/34.
6. **Gold do LLM viết và LLM duyệt.** Mô hình duyệt mạnh hơn mô hình viết nhưng cả hai là LLM; không có người luật duyệt; M1 chứng minh biểu diễn đủ sức diễn đạt gold, không chứng minh gold đúng luật. Gold có chỗ đáng ngờ (D34.K5, D154.K9, D34.K4, D177.K3).
7. **Phân loại M3 do LLM, một lần.** 49% có thể nhiễu theo cả hai hướng; không có người duyệt.
8. **Danh sách hư từ và tách âm tiết của G4 là phần phụ thuộc ngôn ngữ**; sang ngôn ngữ khác phải thay. Hư từ có cả "khi", "do", "để", "mà", "thì": từ khung câu nhưng cũng là dấu hiệu điều kiện hay mục đích; G4 không đòi chúng nằm trong `trich`.
9. **Khoảng trống đã biết.** Chưa có tiên đề phủ định cho `phai` và `cam`; "cụ thể thắng chung" giữa `phai` và `-phai` chưa là tiên đề; trích gắn theo luật lệ, chưa theo từng literal (D177.K4 lọt vì vậy); cổng chưa kiểm được nghĩa (18 đơn vị sai kết luận lọt).
10. **`ap_dung` không mang biến; cấp Điều gần như luôn đúng; ngoại lệ trỏ ra ngoài lát hay vào đơn vị cô lập thành "không bao giờ áp dụng"** (4.4, 4.7). Chưa kiểm hành vi khi luật lệ của một đơn vị bị cô lập làm `ap_dung(x)` mất định nghĩa ngoài việc báo CẢNH BÁO.
11. **Danh tính model.** Tuyến trung gian không kiểm chứng được model thật; mọi số của hướng mới chạy trên tuyến này.
12. **Lát nhỏ làm M4 đẹp.** So với KB cũ-3 (cả BLLĐ, hàng nghìn luật lệ cạnh tranh), KB 8 Điều không có nhiễu từ Điều khác; kể cả thế M3 chỉ 49%.
13. **Tái hiện bên ngoài.** Phần máy (cổng, dịch, hỏi đáp trên gold) chạy được chỉ cần Python chuẩn và SWI-Prolog có s(CASP). Đầu ra LLM lần 1 dựng từ cache của các lần gọi; dựng lại từ cache chưa kiểm khi soạn tài liệu này.

## 9. Luật quyết định đặt trước cho các lần chạy tới

Viết TRƯỚC khi chạy, để người duyệt kiểm được cơ chế chống vòng lặp (3.1 đến 3.4). **Mọi ngưỡng ở đây là [ĐỀ XUẤT, CHƯA ĐO] để chủ đề tài chốt**; chưa ngưỡng nào được duyệt. Cơ sở chung: luật nhận của vòng sửa tách mệnh đề ("nhận khi khoảng giá trị của loại đích tách hẳn khoảng của bản cũ và không loại nào ra ngoài khoảng cũ theo chiều xấu"), áp cho điểm hỏi đáp thay cho tỉ lệ lỗi cổng.

### 9.1 (a) M4 lần 2 và 3 trên lát: thế nào là "không hơn KB cũ-3 (7, 8, 7)"
- Cấu hình giữ nguyên lần 1 (cùng phiên bản lời nhắc, model, lát, 16 câu); lần 2 và 3 độc lập (khoá cache gồm số lần). Không sửa lời nhắc giữa các lần (9.5).
- Mốc: KB cũ-3 7, 8, 7 trên 16 câu (khoảng 7 đến 8, trung bình 7,3). Khoảng nhiễu quan sát trên 16 câu: KB cũ-3 7 đến 8; KB cũ-1 4 đến 8 (nếu coi cả lần thiếu câu); hướng mới ở M2 13 đến 15.
- **Hơn** chỉ khi CẢ BA lần M4 đạt từ 9/16 trở lên (tách hẳn khoảng cũ: tối đa của KB cũ-3 là 8). **Không hơn** nếu có ít nhất một lần từ 8/16 trở xuống. Lần chạy không hoàn tất (tuyến, 402) thì ghi "chưa đủ", không suy diễn từ lần 1.
- Báo kèm: đúng chặt; từng câu sai và nhóm lỗi; số lần cụt. Giới hạn: lát ít nhiễu hơn nên đạt ngưỡng này CHỈ cho phép nói "hơn trong điều kiện lát 8 Điều", không cho phép nói "hơn KB cũ-3" nói chung (đó là 9.2).
- Chưa rõ: nhiễu của M4 do dựng lại KB mỗi lần (khác chuỗi cũ chỉ lặp lần dịch trên một KB): **[CHƯA ĐẶC TẢ]** có cần ước riêng nhiễu dựng và nhiễu dịch không.

### 9.2 (b) Dựng lại KB trên hợp các Điều mà 34 câu chạm tới, so với KB cũ-3 trung bình 14,7/34
**Danh sách Điều** (đếm từ căn cứ chuẩn của 34 câu; 22 Điều): 3, 29, 30, 31, 34, 35, 36, 37, 42, 43, 47, 53, 99, 143, 144, 145, 151, 154, 156, 177, 204, 206. Một câu ngoài phạm vi không có căn cứ. Lát hiện có 7 trong 22 (34, 35, 36, 37, 99, 154, 177); thêm Điều 175 vì D175.K1.b chặn Điều 36 (lỗi nền); còn 15 Điều mới: 3, 29, 30, 31, 42, 43, 47, 53, 143, 144, 145, 151, 156, 204, 206. Tổng 23 Điều.
- **Bao đóng chưa tính [CHƯA ĐẶC TẢ].** Hợp trên chưa gồm Điều được dẫn chiếu hay là đích ngoại lệ mà luật lệ của các Điều trên cần để `ap_dung(x)` có định nghĩa (ví dụ Điều 97 khoản 4 là ngoại lệ của D35.K2.b nhưng không nằm trong 22; Điều 29 nằm). Quy tắc đóng bao (qua `refers_to`, qua `exception_of`, hay chỉ ngoại lệ) chưa nêu; mỗi quy tắc cho một lát khác nhau.
- **Điều kiện so sánh.** Cùng 34 câu, cùng ngày hỏi, cùng model dịch. Mốc: KB cũ-3 13, 17, 14 (trung bình 14,7; đúng chặt cũng 13, 17, 14); KB cũ-1 15, 18, 13 (15,3); KB cũ-2 13, 13, 13. Nhiễu quan sát: KB cũ-1 13 đến 18, KB cũ-3 13 đến 17 (chênh 4 đến 5).
- **Ngưỡng đề xuất:** dựng KB độc lập ít nhất 3 lần, mỗi lần dịch 1 lần; "hơn" chỉ khi CẢ BA lần từ 19/34 trở lên (tách hẳn khoảng 13 đến 18 của mọi KB cũ), và trung bình hơn 14,7 một khoảng lớn hơn chênh lớn nhất đã thấy giữa các lần cùng KB (5 câu). 18/34 hay thấp hơn: "chưa hơn", dừng, không sửa theo từng câu (9.5).
- **Câu đối chứng (8 câu) không tụt.** Mốc KB cũ-3 trên đối chứng: 4, 5, 3 (KB cũ-2: 4, 4, 4; KB cũ-1: 5, 7, 2). "Không tụt" chưa định nghĩa cho dữ liệu nhiễu **[CHƯA ĐẶC TẢ]**. Đề xuất: không lần nào dưới 3/8 (nhỏ nhất của KB cũ-3), và câu đối chứng nào KB cũ-3 đúng ở ít nhất 2 lần thì hướng mới cũng đúng ở ít nhất 2 lần.
- **Cảnh báo phạm vi.** 23 Điều vẫn nhỏ hơn cả BLLĐ (220 Điều); đạt ngưỡng chỉ cho thấy hướng mới ổn trên 23 Điều, chưa đủ để dựng KB cả bộ luật hay trả lời câu phụ thuộc ngày (không câu nào trong 34 phụ thuộc ngày: cùng một ngày hỏi). Bộ câu phụ thuộc ngày hiệu lực của đề tài chưa có (bộ heldout do người khác soạn; chưa đọc).

### 9.3 (c) Giữ cổng mới chỉ khi M3 hoặc M5 tốt lên và không câu đối chứng nào tụt
- Cổng mới (hàng 1 đến 5b mục 5.1, cổng hình dạng cho nghĩa vụ, trích theo literal): thêm MỘT cổng mỗi lần (9.4).
- **M3 tốt lên** = số đơn vị khớp nghĩa gold trên lát tăng nhiều hơn nhiễu của phép phân loại và nhiễu dựng KB. Cả hai nhiễu chưa đo. Đề xuất: trước hết phân loại lại đầu ra lần 1 hai lần nữa (cùng LLM) và chạy M3 lần 2, 3 với cấu hình cũ để có khoảng; sau đó "tốt lên" chỉ khi số khớp của TẤT CẢ lần chạy mới lớn hơn số lớn nhất của khoảng cũ. Tới khi có khoảng, không giữ cổng nào theo M3.
- **M5 tốt lên** = bắt thêm ít nhất một trong bốn lỗi đã biết (D175.K1.b, D177.K4, D162.K1, D18.K2) mà số báo nhầm trên mẫu 20 đơn vị đọc tay không tăng. n=4 và n=20: không phát hiện được cải thiện nhỏ; M5 chưa có cách chạy trên biểu diễn có kiểu cho luật lệ cũ **[CHƯA ĐẶC TẢ]**.
- **Không câu đối chứng tụt:** như 9.2, áp trên M4 lát (7 đối chứng trong 16 câu); các câu đối chứng đang đúng ở M4 lần 1 (5 câu) phải còn đúng ở ít nhất 2 trên 3 lần; hai câu đối chứng sai ngay lần 1 vì `phi` null ghi riêng, không dùng làm mốc.
- Cổng làm tăng tỉ lệ cô lập (số đơn vị bị cô lập sau vòng sửa) quá 10% số đơn vị có chữ thì phải kèm lý do được ghi, vì cô lập làm mất luật lệ (10% là ĐỀ XUẤT, đặt tay, chưa có dữ liệu; giống ngưỡng 5% đặt tay của chuỗi cũ).

### 9.4 (d) Mỗi lần chỉ đổi một thứ
Một lần chạy đổi đúng một trong: lời nhắc T1, lời nhắc T2 (nâng phiên bản lời nhắc), một cổng, T6, cỡ lô, model. Không đổi model và lời nhắc cùng lúc (bài học của chuỗi cũ). Không gộp "thêm cổng" với "nâng lời nhắc" dù cùng nhắm lỗi "nghĩa vụ thành điều kiện": đo cổng trên đầu ra đã có (không tốn tiền, như M5) trước, rồi mới đổi lời nhắc.

### 9.5 (e) Không sửa lời nhắc theo câu của bộ đang dùng để chấm
- Lời nhắc T1, T2, T6 không được chứa ví dụ lấy từ 8 Điều của lát hay 23 Điều của 9.2 (đã có kiểm máy: lời nhắc trích luật lệ không chứa ví dụ từ 8 Điều của lát; ví dụ trong lời nhắc là điều khoản bịa).
- Không sửa lời nhắc sau khi đọc câu sai của bộ 34 hay 16 câu: lỗi quan sát ở bộ chấm chỉ dùng để chọn LOẠI cổng hay chỉ báo máy cần thêm, không để viết lại chữ lời nhắc. Vấn đề: lát và 23 Điều trùng với Điều mà 34 câu chạm tới, và gold đã dùng chữ của chúng. **[CHƯA ĐẶC TẢ]** tập Điều nào dùng để chỉnh lời nhắc mà không chấm: Điều ngoài 23 Điều không có gold. Đề xuất: chỉnh lời nhắc chỉ bằng chỉ báo máy (tỉ lệ qua cổng, tái dùng khái niệm, số lần cụt) trên Điều ngoài 23 Điều; M3, M4 chỉ đọc, không chỉnh theo.
- Số bước chỉnh lời nhắc tối đa trước khi dừng và báo: **[CHƯA ĐẶC TẢ]**; hai tiền lệ khác nhau: "sửa lời nhắc quá một lần là nới tiêu chí" và "ba lần mỗi bản"; đề xuất lấy tiền lệ đầu: một lần.

### 9.6 Điều kiện dừng
Nếu 9.1 không đạt thì dừng và báo, không sửa tiếp theo câu của 16 câu. Nếu 9.1 đạt nhưng 9.2 không đạt thì giữ hướng mới như "kết quả âm có điều kiện" và ghi số đo vào sổ quyết định. Kế hoạch tiến độ chung có mốc đóng băng KB và luật "đến một mốc mà bản sửa chưa hơn thì dùng KB tốt nhất đang có"; quan hệ giữa các luật này và hướng mới chưa được ghi: **[CHƯA ĐẶC TẢ]**.

## 10. Câu hỏi cho người duyệt

### 10.1 Phản chứng và rủi ro, theo thứ tự nên cân trước
1. **M3 49%.** Chỉ 34/69 đơn vị do LLM trích khớp nghĩa gold (một LLM phân loại, chưa người duyệt); khớp chặt 22/69. Hướng mới giải quyết "tên lệch" (M2 không có lỗi tên) nhưng chuyển chỗ nghẽn sang chất lượng trích. Có lý do gì để tin chất lượng trích sẽ tốt hơn khi lên cả bộ luật?
2. **18 sai kết luận lọt cả sáu cổng.** G1 đến G6 qua hết, 0 đơn vị cô lập, trong khi 35/69 đơn vị không khớp. "Kiểm bằng máy" ở đây kiểm hình dạng, chữ có mặt, số có mặt; không kiểm nghĩa. Cách kiểm nghĩa không dùng LLM kiểm LLM (nguyên tắc dự án) là gì?
3. **Tái dùng khái niệm 14 đến 16%.** Cả với 8 Điều và bộ gold viết tay (16%). Giả định "bộ khái niệm nhỏ dùng chung" không có số đỡ; nếu khái niệm vẫn gần như một Điều một bộ thì T5 (ghép cặp theo khái niệm chung) và `N` của 2.5 mất cơ sở.
4. **Gold viết khi đã thấy đáp án làm M1, M2 đẹp.** Ghi chú gold nhắc tới các câu hỏi cụ thể khi chọn cách mã hoá; gold dữ kiện khớp bộ khái niệm gold; lời nhắc dịch đưa đầu luật lệ gold (7.1). M1 16/16 và M2 14/16 nên được đọc ra sao?
5. **Lát 8 Điều ít nhiễu làm M4 13/16 đẹp.** So KB cũ-3 trên cả bộ luật; không có câu nhóm "tên phân mảnh" trong lát; 7/8 câu đối chứng nằm trong lát; M4 là một lần chạy; lời nhắc dịch ở M4 thấy đầu luật lệ của KB.
6. **Các sửa đề xuất tiếp đều là cổng hình dạng.** "Gắn trích theo literal", "con số nghĩa vụ không nằm trong thân", "cổng `cam` thân là tập con", "dẫn chiếu `theo quy định tại X`": mỗi cổng sửa một hình dạng lỗi đã thấy, và tiền lệ của chuỗi cũ (lỗi cổng 26, 45, 15, 51 qua ba bản sửa) là đúng kiểu này. Luật ở mục 9 có đủ để chặn vòng lặp không, khi M3 chưa có khoảng nhiễu, và cổng `cam` thân con khoá theo TÊN hành vi mà tên hành vi do LLM đặt (tái dùng 14 đến 16%)? Độ bắt của cổng này chưa được thử: hai luật lệ `cam` của KB lần 1 ở D175.K1.b không có luật lệ `duoc` cùng hành vi để so.
7. **Tuyến LLM.** Mọi số dựng trên một tuyến không kiểm chứng được model thật, vân tay lệch +4, +10, +13; M4 đã bị cụt, treo 7,5 giờ, 402. Có chấp nhận số đo trên điều kiện này cho bài báo không?

### 10.2 Câu hỏi [CHƯA ĐẶC TẢ]
- Q1 (4.7, điểm 1) Tập ảnh hưởng 2.5 dưới biểu diễn có kiểu: `N` gồm quan hệ nào? Khái niệm vai dùng chung ở 129/172 luật lệ gold thì `N` qua khái niệm là toàn bộ KB; `not cam` toàn cục (31/36 luật lệ `duoc` chung hành vi với `cam`) và `ap_dung` cấp Điều là liên kết cùng dạng với liên kết đã làm đối chứng cập nhật trượt. Có đặc tả được 2.7 để bắt các liên kết này không?
- Q2 (4.7, điểm 2) Trích lại khi chỉ một khoản đổi: cả Điều hay khoản? Bộ khái niệm "đóng" qua các mốc hay chỉ thêm?
- Q3 (4.7, điểm 3) 2.7 với luật lệ do LLM trích: đối chứng tăng dần với dựng lại so sánh gì khi LLM không tất định?
- Q4 (4.7, điểm 4; 4.6) Ngày τ: hỏi đáp không có ngày; chọn luật lệ theo phiên bản hiệu lực thế nào khi luật lệ không mang phiên bản?
- Q5 (4.10) T6 với bộ khái niệm cỡ cả bộ luật: chọn khái niệm đưa cho LLM dịch thế nào? Đầu luật lệ có tiếp tục được đưa vào lời nhắc không?
- Q6 (4.5) T5 ngoại lệ ngầm giữa các Điều: ghép theo khái niệm chung (vai có trong gần mọi luật lệ) hay theo hành vi? Cặp `phai`, `cam`, `-phai` xử lý ra sao khi quy tắc cấm thắng được chỉ lo `duoc` và `cam`?
- Q7 (4.8) Nghị định và nhiều văn bản: mã `ap_dung` bỏ tiền tố văn bản nên va nhau giữa hai nghị định; ưu tiên giữa văn bản (cấp, ngày ban hành) chưa có mã; `overrides` chưa có tương đương.
- Q8 (4.11) Tiên đề `phai`, `cam`, "cụ thể thắng chung": có thêm tiên đề máy, hay giữ mã hoá từng luật lệ bằng `not ap_dung`?
- Q9 (4.9) Điều cụt `max_tokens`: luật chia (cỡ Điều, cỡ Khoản) xác định trước, không phải cách đỡ khi đã cụt?
- Q10 (9.2, 9.3, 9.1) Bao đóng của hợp 22 Điều; "câu đối chứng không tụt" khi có nhiễu; có cần ước riêng nhiễu dựng và nhiễu dịch.
- Q11 (9.5) Điều nào dùng để chỉnh lời nhắc khi mọi Điều có gold đều nằm trong bộ chấm.
- Q12 (5.1, hàng 5b) Chạy M5 cho cổng `cam` thân con trên luật lệ cũ không có biểu diễn có kiểu như thế nào?
- Q13 (4.6, 7.8) Khi dịch hỏng cổng, nhãn là `khong_tra_loi` (đặc tả) hay `loi` (mã)? Khi phụ thuộc luật lệ bị cô lập: có nhãn `khong_tra_loi` không?
- Q14 (5.1, hàng 8) Có thêm tập luật lệ cô lập vào hàm hỏi đáp để có nhánh `khong_tra_loi` do cô lập không, và `loi` có là nhãn thứ năm chính thức không?
- Q15 (7.1) Có chạy lại M2 và M4 với lời nhắc dịch KHÔNG đưa đầu luật lệ để đo mức rò không?

### 10.3 Mâu thuẫn kỹ thuật giữa đặc tả và cài đặt, hoặc giữa hai cách mô tả một số đo
1. Đặc tả T6: LLM dịch "không thấy luật lệ"; cài đặt đưa tập đầu luật lệ vào lời nhắc dịch (ở M2 là đầu gold) (7.1).
2. Đặc tả T6: câu trượt cổng dịch xếp `khong_tra_loi`; cài đặt trả `loi` (7.8).
3. Đặc tả T2: đầu vào gồm cạnh dẫn chiếu của 1.2; cài đặt không đọc chúng, dùng biểu thức chính quy (7.3).
4. Đặc tả T6: chọn luật lệ theo phiên bản hiệu lực tại τ; cài đặt không có ngày (7.2).
5. Báo cáo lát và đặc tả mô tả cả 18 đơn vị M3 "sai kết luận" là "nghĩa vụ thành điều kiện"; ghi chú từng dòng của phân loại cho 10, 7, 1 (7.4). Báo cáo lát còn viết "bỏ 15 đơn vị gói nhiều điều kiện thì 22/69"; phân loại ghi 22/69 "bỏ khớp có cờ béo" với cờ gắn 15 đơn vị, trong khi 34 trừ 22 bằng 12 (7.10).
6. Phương pháp chung còn mô tả "một lượt trích độc lập bằng mô hình khác kiểm lại" mà hệ thống không làm.
7. Số cạnh `exception_of` chung của BLLĐ: 59 ("30 nút, 59 cạnh") so với 66 (23 cạnh đơn vị sang đơn vị cộng 43 từ nút điều kiện): hai cách đếm của cùng một đối tượng.
8. Tổng phiên bản: 9.343 (một lần đo) so với 9.347 (sau một lần sửa lỗi lấy con từ cây parse tĩnh).
9. Số điểm KB cũ-1 lần 1 là 0/34 ở bản chấm đầu (lỗi chấm không tái hiện) và 15/34 ở bản chạy lại; báo cáo lát dùng bản sau (6/16).
