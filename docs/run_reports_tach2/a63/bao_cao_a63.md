# Báo cáo A63: pipeline làm gì, vì sao KB trả lời kém

Viết 28/11/2026, bằng lời thường. Số liệu lấy từ báo cáo chạy của KB `tach2` (gói A63) và các phép đếm offline trên KB dựng lại bằng `--llm replay`. Chỗ nào là suy luận, chưa đo, có ghi rõ.

## 1. Mục tiêu và ý tưởng

**Mục tiêu:** hệ thống trả lời câu hỏi có/không về Luật Lao động, luôn chỉ ra căn cứ (Điều, Khoản, Điểm), và đúng theo ngày (luật đổi thì câu trả lời đổi theo).

**Ý tưởng:** không để LLM trả lời thẳng (có thể bịa, không có căn cứ chắc chắn). Thay vào đó, biến luật thành các luật lệ "nếu… thì…" cho máy, rồi để máy suy luận như giải toán (bộ suy luận s(CASP)).

Ví dụ:
- Luật lệ: *nếu người lao động tự ý bỏ việc 5 ngày liền, không có lý do chính đáng, thì công ty được đơn phương chấm dứt hợp đồng.*
- Câu hỏi được chuyển thành sự việc: *anh A bỏ việc 5 ngày liền, không lý do.*
- Máy so: khớp thì trả lời "được", kèm căn cứ.

## 2. Kết quả

Bộ 34 câu (`data/eval_dev/blld_questions.json`, đóng băng). Mỗi KB được dịch câu hỏi 3 lần, cùng một model dịch.

| KB | Cách dựng | Đúng (3 lần) | Trung bình |
|---|---|---|---|
| `tach2` | nhiều bước LLM nhỏ, có cổng kiểm (gói A63) | 13 / 17 / 14 | 14,7 / 34 (≈ 43%) |
| `ckey` | DeepSeek trích một lượt | 15 / 18 / 13 | 15,3 / 34 (≈ 45%) |
| `tach` | bản trước của `tach2` | 13 / 13 / 13 | 13,0 / 34 |

- Hai KB tốt nhất ngang nhau trong phạm vi nhiễu: riêng `ckey` chạy lại đã dao động 13–18 câu.
- Không KB nào đúng quá một nửa.
- Luật giữ đặt trước (`tach2` phải hơn `ckey`) không đạt.
- Chưa từng đo LLM thương mại trả lời thẳng 34 câu này, nên chưa biết khoảng cách so với nó.

## 3. Pipeline, từng bước

### Phần máy tự làm, không dùng LLM (đang ổn)

| Bước | Làm gì |
|---|---|
| 1.1 | Cắt văn bản thành Điều, Khoản, Điểm |
| 1.2 | Tìm chỗ luật nhắc đến nhau ("theo Điều 36…") |
| 1.3 – 1.5 | Điều khoản giao cho văn bản khác; loại Điều; ngoại lệ ghi rõ ("trừ trường hợp…") |
| 2.2 – 2.4 | Nối các văn bản; theo dõi bản sửa đổi, ngày nào bản nào có hiệu lực |

### Phần nhờ LLM hiểu nghĩa (đây là chỗ hỏng)

**1.6A: tách câu luật thành "nếu… thì…"**
- Làm gì: máy cắt câu. Lượt 1, LLM gạch ranh giới từng ý. Lượt 2, LLM gán vai cho từng ý: điều kiện hay kết luận, ai là chủ thể, phải/được/cấm, các ý nối với nhau bằng "và" hay "hoặc".
- Số đo: 876/881 đơn vị qua cổng kiểm.
- Vấn đề: cổng chỉ kiểm đầu ra có đúng mẫu không, không kiểm có đúng ý luật không. Vẫn còn ý bị tách sai, ví dụ D27.K1: cụm "đối với trường hợp…" bị tách thành điều kiện, kết luận "chấm dứt" không có chủ thể.

**1.6B: đặt tên cho từng ý**
- Làm gì: LLM đặt một tên tiếng Anh ngắn cho mỗi cụm chữ, ví dụ "tự ý bỏ việc" thành `arbitrarily_abandon_work`. Mỗi cụm được xem tối đa 10 tên cũ gần nghĩa nhất để chọn dùng lại. Sau đó máy gộp các tên có cùng mặt chữ.
- Số đo: 2.441 cụm chữ cho ra 2.111 tên. LLM chọn dùng lại tên cũ chỉ 12%. Chỉ 269 tên được dùng ở từ 2 Điều trở lên.
- Vấn đề: gần như mỗi cụm chữ một tên riêng, nên cùng một ý vẫn mang nhiều tên khác nhau.

**1.7: tìm ngoại lệ không ghi rõ giữa các Điều**
- Làm gì: máy ghép các cặp quy tắc ở hai Điều khác nhau dùng chung tên. LLM đọc chữ luật hai bên và quyết định một bên có phải ngoại lệ của bên kia không.
- Số đo: 617 cặp được hỏi (vượt ngân sách 400), nhận 15 cạnh.
- Vấn đề: không có cách kiểm cạnh nhận vào là đúng hay sai.

**1.8: ghép thành luật lệ cho máy**
- Làm gì: máy dịch các ý đã có tên thành luật lệ s(CASP), rồi chạy bộ quét tìm luật lệ trùng hoặc hỏng.
- Số đo: 2.166 luật lệ (140 luật lệ không nối với gì), 425 quan hệ chặn. Bộ quét báo 44 vấn đề, hầu hết là trùng.
- Vấn đề: 601 trên 2.026 luật lệ (30%) chỉ còn chủ thể, không còn điều kiện nào, kiểu "công ty thì cấm X". Nhiều luật lệ trong số đó đúng (luật vốn viết như vậy), nhưng có những luật lệ là do điều kiện bị rơi khi chép. Máy không phân biệt được hai loại này. `ckey` cũng có 492 luật lệ như vậy.

**1.9: trả lời câu hỏi**
- Làm gì: máy chọn cho mỗi câu hỏi khoảng 100–150 tên có chữ trùng với câu hỏi. LLM chuyển câu hỏi thành sự việc, dùng các tên đó, cộng với điều cần hỏi. Máy suy luận và trả lời.
- Số đo: tên cần thiết có mặt trong danh sách ở 30/33 câu (đếm offline, so với luật lệ ứng với căn cứ chuẩn).

## 4. Vì sao KB trả lời kém

Trong 3 lần chạy, `tach2` có 58 lượt sai trên 102 lượt (34 câu × 3). Chia theo loại kết quả:

| Kết quả sai | Số lượt | Nghĩa là |
|---|---|---|
| Không đủ căn cứ | 18 | sự việc không khớp điều kiện của luật lệ nào |
| Không trả lời | 14 | không tìm được điều cần hỏi trong KB |
| Bị chặn oan | 13 | một luật lệ "cấm" chặn câu trả lời đúng |
| Lỗi tên | 8 | LLM dùng tên không có trong danh sách, cổng loại |
| Kết luận sai | 5 | trả lời "được" khi đáp án khác |

### Nguyên nhân 1: máy chỉ so chữ, không hiểu nghĩa
Luật lệ ghi một tên, sự việc ghi một tên khác cùng nghĩa, thì máy coi là không liên quan. Tên do LLM đặt ở hai lúc khác nhau (bước 1.6B khi đọc luật, bước 1.9 khi đọc câu hỏi) nên rất hay lệch. Ba loại "không đủ căn cứ", "không trả lời", "lỗi tên" (40 lượt) nhiều khả năng phần lớn là do lệch tên. Đây là **suy luận từ loại lỗi, chưa kiểm từng câu**.

### Nguyên nhân 2: luật lệ bị chép sai, không ai phát hiện
Ca đã kiểm tận gốc: D175.K1.b.
- Luật gốc: cấm công ty đơn phương chấm dứt hợp đồng **vì lý do** người lao động hoạt động trong tổ chức đại diện người lao động.
- Luật lệ chép ra: `forbidden_unilaterally_terminate_employment_contract(X) :- employer(X).`, tức là cấm mọi công ty, mất vế "vì lý do".
- Bước 1.7 nhận đúng cạnh "Điều 37 là ngoại lệ của Điều 36". Cạnh này chặn Điều 36 mỗi khi suy ra được "cấm chấm dứt". Luật lệ hỏng của D175 lại suy ra điều đó cho mọi công ty, nên **toàn bộ Điều 36 bị chặn**.
- Hậu quả đo được: B17 và B24 sai cả 3 lần chỉ vì cạnh này (bỏ cạnh thì đúng). B30 cũng bị chặn, nhưng bỏ cạnh vẫn sai vì lệch tên.
- `tach` và `ckey` có cùng luật lệ hỏng nhưng không có cạnh chặn Điều 36, nên lỗi không lộ.

Lỗi này lọt qua mọi cổng kiểm và mọi test, vì không bước nào đối chiếu luật lệ với ý của luật gốc.

### Nguyên nhân 3: dây chuyền quá dài
Từ chữ luật đến câu trả lời có khoảng 5 bước dùng LLM nối tiếp nhau. Ví dụ minh hoạ (số giả định, không phải số đo): mỗi khâu đúng 85% thì đến cuối còn khoảng 44%. Máy suy luận đòi khớp tuyệt đối, nên một khâu sai là cả câu sai.

### Nguyên nhân 4: cách làm việc
- Cổng kiểm và test chỉ kiểm mẫu và tính nhất quán, nhưng được báo như là kiểm đúng. "Test qua" bị hiểu thành "đúng".
- Thước đo theo nghĩa (bộ 34 câu) đến A61 mới có. Trước đó nhiều vòng sửa không được đo.
- Mỗi vòng sửa một bước, điểm chỉ nhích lên trong phạm vi nhiễu. Bộ 34 câu quá nhỏ để thấy được các bản sửa nhỏ.
- Số bước giao cho LLM tăng dần qua các vòng, trong khi ban đầu đã thống nhất LLM chỉ giúp hiểu nghĩa.

### Điều số liệu KHÔNG cho thấy
`ckey` giao nhiều việc cho LLM hơn, lại ít bước kiểm hơn, mà vẫn ngang `tach2`. Vậy chưa có bằng chứng rằng giảm số bước LLM khi dựng KB sẽ nâng điểm. Chỗ nghẽn chung của cả hai KB là khớp tên ở bước 1.9 và việc máy đòi khớp tuyệt đối.

## 5. Chưa đo
- Trong 58 lượt sai, bao nhiêu lượt do luật lệ sai và bao nhiêu do bước dịch câu hỏi. Muốn tách phải viết tay sự việc "đúng" cho từng câu rồi cho máy chạy thẳng.
- Có bao nhiêu trong 601 luật lệ "chỉ có chủ thể" là bị rơi điều kiện.
- Điểm của LLM thương mại trả lời thẳng 34 câu.
- Phần "thích nghi theo ngày" (2.5–2.7) mới chạy trên tập con nhỏ, chưa có đánh giá trên quy mô thật.
