# Scientific Paper Writing Cookbook

Nov 16, 2026 · @Tú Lê

## 0. Phạm vi

Tài liệu này chỉ chứa cách viết rút ra từ ba bài mẫu: cách dẫn đoạn, cách triển khai ý, cách đặt công thức, cách trình bày thuật toán, hình và bảng. Không có nội dung chuyên môn của ba bài, không có khuyến nghị nào ngoài điều ba bài đã làm.

- **\[3/3\], \[2/3\], \[1/3\]**: số bài mẫu dùng cách viết đó.
- **X, Y, A, B, f, k, n**: ký hiệu giữ chỗ, thay bằng nội dung của bài đang viết.
- **Cụm tiếng Anh trong ngoặc kép** là cụm nối ba bài dùng, không phải câu mẫu để chép nguyên.

## 1. Tóm tắt, Giới thiệu, Công trình liên quan

### Tóm tắt (4–7 câu)

1. Nhu cầu hoặc tầm quan trọng của bài toán \[3/3\].
2. Hạn chế của cách hiện có, nêu 2–3 hạn chế cụ thể trong một câu \[2/3\].
3. Đề xuất: “This study proposes / introduces…”, kết hợp thành phần A với thành phần B, nói mỗi bên đóng góp gì \[3/3\].
4. Quy trình tóm theo thứ tự, dùng từ nối thứ tự (“begins with”, “Next”, “To ensure…”) \[1/3\].
5. Dữ liệu kiểm chứng và đặc điểm khiến nó khó \[1/3\].
6. Kết quả và lợi ích của hệ \[3/3\].

Keywords: 4–5 cụm, trộn tên kỹ thuật với miền ứng dụng \[3/3\].

### Giới thiệu (3–4 đoạn)

| Đoạn | Nội dung | Nhãn |
| --- | --- | --- |
| 1 | Tầm quan trọng của miền → nhu cầu → khó khăn. Câu cuối nêu yêu cầu mà hệ phải đáp ứng | \[3/3\] |
| 2 | Các hướng hiện có: mặt mạnh, rồi “However” / “Conversely” nêu mặt yếu. Thường đặt hai hướng cạnh nhau để thấy mỗi hướng thiếu thứ hướng kia có | \[2/3\] |
| 3 | Đề xuất: “This study proposes X that integrates A with B”. Câu phân vai: A lo việc gì, B lo việc gì. Nơi kiểm chứng và kết quả chính | \[3/3\] |
| 3 (biến thể) | Bài nối tiếp công trình trước của nhóm: một câu nói công trình trước đã làm gì, rồi “This paper proposes…”, “The paper also conducts experiments…” | \[1/3\] |
| 4 | Lộ trình: “The next section…”, “Section 3 describes…”, “Next is…”, “Finally…” | \[2/3\] |

### Công trình liên quan

**Đoạn mở:** một đến hai câu tổng quát về tiến bộ của lĩnh vực, trích các bài khảo sát \[3/3\].

**Thân bài, hai cách tổ chức:**

- **Mỗi đoạn một công trình** \[1/3\]: “The study \[n\] introduces X for Y” → cách làm 1–2 câu → kết quả có số → “However, it requires / faces…”.
- **Mỗi đoạn một hướng tiếp cận** \[2/3\]: mở bằng tiêu đề in nghiêng đầu đoạn hoặc câu chủ đề → hướng đó làm gì → điểm mạnh → “However” điểm yếu. Đoạn của hướng sau có thể mở bằng “To overcome the shortcomings of X, researchers have proposed Y”.

**Đoạn đóng:** “From the above analysis…” tổng hợp rằng cần một giải pháp gộp các thành phần, rồi dẫn sang đề xuất của bài \[2/3\].

## 2. Section mô hình / biểu diễn

Section ngay sau Công trình liên quan định nghĩa các đối tượng mà phần phương pháp sẽ dùng \[3/3\]. Câu mở section nói section này thiết kế cấu trúc gì và để làm gì \[2/3\].

### Thứ tự trong section

1. **Cấu trúc của dữ liệu đầu vào** (nếu đầu vào có cấu trúc riêng): danh sách cấp bậc dạng “Level k: tên. Mô tả một câu.” kèm một hình; sau đó một đoạn nói cấu trúc này dùng vào việc gì trong hệ \[1/3\].
2. **Cấu trúc tổng thể**: “Definition k:” + bộ n-phần tử, sau đó “where,” / “In which,” và gạch đầu dòng cho từng thành phần \[3/3\]. Nếu mô hình lấy từ công trình trước, trích ngay sau chữ Definition \[1/3\].
3. **Đơn vị nhỏ nhất** cấu thành cấu trúc: một định nghĩa riêng, rồi đặt tên cho tập hợp các đơn vị (“A collection of these… is defined as…”, “The set of all…”) \[2/3\].
4. **Một ví dụ ngắn** ngay sau định nghĩa đơn vị (xem Mục 4) \[1/3\].
5. **Quy trình xây dựng cấu trúc**: một câu báo trước “is divided into N main steps illustrated in Figure k”, rồi từng Step \[3/3\] (khuôn một bước ở Mục 3).
6. **Công thức chuỗi** nối tất cả các bước, đặt cuối quy trình với câu dẫn “Overall process…:” \[1/3\].

### Mở một subsection có lập luận \[1/3\]

Vai trò của thành phần → khó khăn riêng của miền → cách truyền thống và cái giá của nó → “Therefore, this study proposes…” → một công thức một dòng tóm cả đề xuất → hình.

### Ý nhỏ trong subsection \[2/3\]

Dùng tiêu đề in đậm hoặc in nghiêng đầu đoạn thay cho subsection cấp 3. Mỗi ý: một câu khẳng định → vì sao ý đó cần cho bước sau → “is formulated as Equation (k)” → việc hệ làm → “as shown in Figure k”.

### Khung tư duy cho một cơ chế \[1/3\]

Câu đặt khung theo dạng “models X not as A, but as B” để nói rõ cách nhìn của bài, rồi mới đưa ký hiệu (“Let X\_t represent…”) và định nghĩa.

### Cơ chế có nhiều loại \[1/3\]

Một định nghĩa tổng quát, rồi “There are N kinds of…:” và danh sách đánh số. Mỗi mục cùng một khuôn: tên in đậm kèm ký hiệu → khi nào xảy ra → chữ ký hàm → định nghĩa → where. Sau danh sách là một đoạn ngắn nói vì sao chọn cách này thay vì cách đơn giản hơn (“By utilizing X rather than Y…”).

### Quan hệ có hai vế \[1/3\]

Công thức tổng quát → “In which:” gạch đầu dòng từng tập → “These two sides correspond to…” → mỗi vế một tên in đậm, một câu giải thích và một công thức riêng → ví dụ điền giá trị → công thức cụ thể.

### Tiêu chí so khớp bằng lời \[1/3\]

Khi một tiêu chí không viết thành công thức: gạch đầu dòng theo thứ tự kiểm tra (kiểm tra cách thứ nhất; nếu không áp dụng được thì cách thứ hai), giá trị ngưỡng và cách chọn ngưỡng trong cùng câu, rồi điều kiện dừng (“If any component does not match, the comparison stops”).

## 3. Section phương pháp và thuật toán

### Đoạn mở section (chọn một)

| Kiểu | Cách dẫn | Nhãn |
| --- | --- | --- |
| Vấn đề → giải pháp | Đoạn 1 liệt kê các kiểu thất bại của cách hiện có. Đoạn 2 mở bằng “Thus, this section proposes…”, nêu số giai đoạn, trỏ hình, phân vai: thành phần nào hiểu đầu vào, thành phần nào là bộ máy xử lý chính | \[1/3\] |
| Phân vai trực tiếp | Một đoạn: thành phần A dùng cho việc gì, B dùng cho việc gì, “illustrated in Figure k” | \[1/3\] |
| Nhu cầu → nhiệm vụ | “After completing X, it is necessary to… To achieve this, it is essential to… In this section, the study presents…” + hình kiến trúc | \[1/3\] |

**Tách thành bài toán con** \[1/3\]: “Specifically, there are two key problems to be solved:”, gạch đầu dòng “Problem k: tên: mô tả”. Mỗi bài toán con sau đó có một thuật toán riêng.

**Mỗi subsection là một giai đoạn**, theo đúng thứ tự dữ liệu chạy và thứ tự khối trong hình tổng quan \[3/3\]. Tiêu đề subsection là một cụm động từ hoặc danh động từ \[3/3\].

### Khuôn một giai đoạn \[2/3\]

1. Câu mở: giai đoạn ánh xạ từ đâu sang đâu, đóng vai trò gì.
2. Một công thức chuỗi cho cả giai đoạn, nếu giai đoạn có nhiều bước \[1/3\].
3. “Step k: tên” (in đậm hoặc in nghiêng) → câu dẫn “This step is generally modeled as follows:” → công thức → where.
4. Một đoạn nói bước làm cụ thể những việc gì.
5. Nếu đầu ra của bước có thể lệch so với đầu vào: bước kiểm chứng đặt ngay sau, gồm hàm đo và điều kiện chấp nhận “accepted if and only if…, where τ is…” \[1/3\].
6. Câu nói đầu ra của bước (“Then, X is…”, “The result of this step is…”) \[2/3\].

**Dạng rút gọn** \[1/3\]: các bước viết thành gạch đầu dòng, mỗi gạch gồm tên in đậm, hàm viết dạng ký hiệu : miền → đích, và một mệnh đề mục đích.

**Giai đoạn có bước con** \[1/3\]: “Stage k — tên.” + câu nói thành phần chịu trách nhiệm gì → “This process is as follows:” → Step 1..n, mỗi Step một câu và một thuật toán.

**Khái niệm hình thức giữa phương pháp** \[1/3\]: “Definition k:” chia mục a), b) với tên in nghiêng, mỗi mục một định nghĩa và một câu nói mục đích.

**Kiểm tra hoặc ràng buộc** \[1/3\]: tiêu đề in nghiêng đầu đoạn → “The system adopts the Y principle” → “A conclusion C is validated only if…:” → công thức → một câu nói hệ dùng nó ra sao.

**Tiêu chí ưu tiên** \[1/3\]: “an arbitration function Ω is applied based on N…:”, danh sách đánh số, mỗi tiêu chí một dòng cùng dạng bất đẳng thức. Câu kết nói kết quả cuối lấy theo ưu tiên lớn nhất.

**Mô tả kiến trúc hoặc mô-đun** \[1/3\]: “with the following sequential components:”, mỗi thành phần một đoạn mở bằng tên in đậm và dấu hai chấm, theo thứ tự trong hình. Danh sách yêu cầu cũng viết dạng gạch đầu dòng với tên in đậm.

**Đoạn sau thuật toán** \[1/3\]: cách xử lý khi đầu vào thiếu thông tin, kèm một ví dụ một dòng.

**Câu đóng giai đoạn** \[1/3\]: “not only… but also…” để nói thành phần làm được hơn mức cơ bản. Cụm này có trong cả ba bài, nhưng chỉ một bài đặt nó ở cuối giai đoạn.

### Thuật toán

| Dạng | Cấu trúc | Dùng khi | Nhãn |
| --- | --- | --- | --- |
| Danh sách bước | “Algorithm k: tên in nghiêng”; Input; Output (gạch đầu dòng); “Step 1: tên”; dưới mỗi Step là gạch và gạch con ◦ | Quy trình mô tả bằng lời, có quyết định dựa trên từ khoá hoặc heuristic | \[1/3\] |
| Mã giả đánh số dòng | “Algorithm k: tên”; Input và Output trên một dòng; for, if, end for, return có số dòng | Thao tác trên tập hoặc cấu trúc đã định nghĩa bằng ký hiệu | \[1/3\] |

Cách gắn thuật toán vào bài \[1/3\]: mỗi thuật toán đứng dưới một Step, sau một câu dẫn; Input và Output dùng ký hiệu đã có trong công thức; nhiều thuật toán nối nhau sao cho Output của thuật toán trước là Input của thuật toán sau.

## 4. Cách đặt công thức và ví dụ

### Quanh mỗi công thức

- **Câu dẫn kết thúc bằng dấu hai chấm**, công thức đứng riêng một dòng, đánh số (k) \[3/3\]. Cụm dẫn ba bài dùng: “as follows:”, “is defined as follows:”, “Thus, we have:”, “is formulated as:”, “is expressed as follows:”, “This step is generally modeled as follows:”, “comprises the following elements:”.
- **Sau công thức**: “where,” hoặc “In which,” rồi gạch đầu dòng cho từng ký hiệu, hoặc một câu nêu nghĩa các ký hiệu \[3/3\]. Trường hợp con của một ký hiệu dùng gạch con ◦ \[1/3\].
- **Gạch đầu dòng cho ký hiệu** có dạng “• X: mô tả” \[3/3\]; nếu là tập hoặc hàm thì ghi kiểu ngay trước dấu hai chấm (“• E ⊆ V × V: …”) \[1/3\].
- **Nhắc lại trong văn** bằng số: “formulated as Equation (k)”, “as Equation (k)” \[1/3\].

### Các dạng công thức có trong ba bài

| Dạng | Cách viết | Nhãn |
| --- | --- | --- |
| Bộ n-phần tử định nghĩa cấu trúc | X = (A, B, C), sau đó where | \[3/3\] |
| Tập liệt kê | S = {s₁, s₂, …, sₙ} | \[2/3\] |
| Tập theo điều kiện | T\_c := {r ∈ T ∣ điều kiện} | \[1/3\] |
| Nói kiểu bằng tích Descartes | e ∈ A × R × A ; E ⊆ V × V | \[2/3\] |
| Hàm đặt tên theo vai trò | ℱ\_{tên} : A ↦ B (chữ hoa thư pháp, chỉ số là tên chức năng) | \[2/3\] |
| Chữ ký rồi định nghĩa, hai dòng liền | f : A × B → A, dòng dưới f(a, b) := … | \[1/3\] |
| Định nghĩa bằng := | Y := ℒ(X) | \[2/3\] |
| Chuỗi mũi tên có nhãn hàm | A → B → C, tên hàm hoặc ràng buộc ghi trên mũi tên | \[2/3\] |
| Hợp thành toán tử | T = δₙ ∘ δₙ₋₁ ∘ … ∘ δ₁ | \[1/3\] |
| Chuyển trạng thái theo thời điểm | X\_{t+1} = T(X\_t) | \[1/3\] |
| Hàm đo dạng phân số, vector định nghĩa ở công thức kế tiếp | sim(a, b) = (a · b) / (‖a‖ ‖b‖), rồi v(x) = Embed(x) | \[1/3\] |
| Điều kiện chấp nhận nằm trong câu văn | “x is accepted if and only if sim(…) > τ, where τ is…” | \[2/3\] |
| Luật logic | (∧ các điều kiện) ∧ ¬(∨ các loại trừ) ⇒ (∧ các kết quả) | \[1/3\] |
| Điều kiện hợp lệ bằng ⇔ | Valid(c) ⇔ P(c) ∧ ¬P(e(c)) | \[1/3\] |
| Ràng buộc với ∀ và ⇒ | ∀e ∈ E: f(e) ∈ E′ | \[1/3\] |
| Tiêu chí ưu tiên | Ω(rᵢ) > Ω(rⱼ) if Rank(rᵢ) > Rank(rⱼ) | \[1/3\] |
| Bộ có trường kiểu liệt kê | x = ⟨T, d, Type⟩, Type ∈ {A, B} | \[1/3\] |

### Thói quen ký hiệu

- Tập viết hoa, phần tử viết thường có chỉ số \[3/3\].
- Phiên bản sau xử lý đánh dấu phẩy (D → D′) hoặc chỉ số tên trạng thái (X\_raw, X\_norm) \[1/3\].
- Thời điểm dùng chỉ số t, t+1 \[1/3\].
- Các biến thể cùng loại dùng chung một chữ với chỉ số khác nhau (δ\_ins, δ\_upd, δ\_del) \[1/3\].
- Một công thức chuỗi tóm cả quy trình, đặt đầu giai đoạn hoặc cuối quy trình \[1/3\].

### Ví dụ

Hai bài dùng ví dụ, một bài không dùng \[2/3\]. Mọi ví dụ đều ngắn và chỉ minh hoạ một định nghĩa hoặc một bước.

- **Sau định nghĩa** \[1/3\]: “Example k:” in đậm → một câu tự nhiên trong ngoặc kép, in nghiêng → “can be represented as…:” → biểu diễn hình thức trên một dòng.
- **Cho một quan hệ hai vế** \[1/3\]: câu nguồn trong ngoặc kép → “represents… through the following sets:” → các tập liệt kê thẳng hàng, mỗi phần tử có nhãn f₁, f₂ → “The corresponding… is expressed as follows:” → công thức cụ thể dùng các nhãn đó.
- **Trong đoạn văn, cho trường hợp biên** \[1/3\]: một câu “For example, A may be related to B, C, etc.”.
- **Ở thực nghiệm** \[2/3\]: đầu vào in nghiêng trong ngoặc kép → “The system analyzes… and provides the following answer:” → đầu ra trong ngoặc kép; có thể kèm hình giao diện.

## 5. Hình, bảng, thực nghiệm, kết luận

### Hình

- Mọi hình được nhắc trong văn trước khi xuất hiện: “illustrated in Figure k”, “as shown in Figure k”, “(Figure k)” \[3/3\].
- Caption một dòng, là một cụm ngắn nói hình vẽ gì \[3/3\].
- Một hình kiến trúc tổng thể ở đầu phần phương pháp, và một hình riêng cho mỗi quy trình con \[3/3\].
- Tên các khối trong hình trùng tên bước hoặc tên thành phần trong văn \[3/3\].
- Hình trước/sau đặt cạnh nhau để minh hoạ một bước biến đổi \[1/3\].
- Kết quả thực nghiệm vẽ thêm biểu đồ cột cạnh bảng \[1/3\].

### Bảng

- Caption đặt phía trên bảng: “Table k. …” \[3/3\].
- Bảng phân bố dữ liệu kiểm thử: nhóm, mô tả nhóm, số lượng, dòng Total \[1/3\].
- Bảng kết quả: mỗi hàng một nhóm mẫu thử, mỗi cột một hệ so sánh, cột cuối là hệ đề xuất \[2/3\]. Bảng có cột số lượng mẫu \[2/3\], cột số mẫu đúng \[1/3\]. Dòng cuối là Total hoặc Average, in đậm \[2/3\].

### Thực nghiệm (theo thứ tự)

1. **Dữ liệu**: nguồn và phạm vi, liệt kê thành gạch đầu dòng nếu có nhiều nguồn \[3/3\]. Lý do chọn miền thử, nói đặc điểm khiến nó khó \[1/3\].
2. **Xây tài nguyên từ dữ liệu**: các bước dạng “Step k: …” \[1/3\]. Kết quả nêu bằng số thống kê (số phần tử, số quan hệ, số loại) kèm một câu nói cấu trúc này phản ánh điều gì \[3/3\].
3. **Dữ liệu kiểm thử**: số lượng và nguồn thu thập \[3/3\]; chia nhóm dạng “Kind k: tên” \[2/3\]; bảng phân bố \[1/3\].
4. **Ví dụ đầu vào – đầu ra**, mỗi nhóm một ví dụ \[2/3\].
5. **Hệ so sánh**: tên hệ và một câu mô tả \[2/3\]; đường dẫn đặt ở footnote \[1/3\]; một hình mô tả quy trình đánh giá các hệ so sánh \[1/3\].
6. **Cách chấm**: tên khung tiêu chí; quy tắc chấm chặt (một thành phần chỉ được điểm khi đạt mọi chỉ báo của nó); lý do không dùng độ đo tự động \[1/3\].
7. **Kết quả**: câu dẫn “The results are presented in the following table:” hoặc “The comparison results in Table k… show that…” \[3/3\]. Sau bảng là một đoạn diễn giải: hệ hơn ở đâu và gắn chỗ hơn với thành phần nào của phương pháp \[2/3\]. Thời gian phản hồi trung bình \[1/3\].
8. **Miền thử thứ hai** để cho thấy khả năng mở rộng, dùng lại đúng khuôn trên \[1/3\].

### Kết luận và lời cảm ơn

- 2–3 đoạn \[3/3\]. Đoạn đầu mở bằng “This study has developed / has presented / proposes…”, tóm phương pháp, đóng góp và kết quả kiểm chứng.
- Đoạn cuối mở bằng “In the future,…”, nêu 2–3 hướng cụ thể \[3/3\]; hướng nào dựa trên công trình khác thì có trích dẫn \[1/3\].
- Mục Acknowledgment một câu nêu nguồn tài trợ \[3/3\].

## 6. Câu chữ, từ nối, chỗ ba bài không nhất quán

### Câu chữ

- Chủ ngữ ngôi thứ ba: “this study”, “the study”, “this research”, “the system” \[3/3\].
- Thao tác của hệ viết ở thể bị động (“is represented”, “is decomposed”, “is defined”) \[3/3\].
- Thuật ngữ viết đầy đủ kèm viết tắt trong ngoặc ở lần đầu, sau đó chỉ dùng viết tắt \[3/3\].
- Đoạn 3–6 câu. Subsection phương pháp thường chỉ có 1–2 đoạn văn, phần còn lại là công thức, gạch đầu dòng, thuật toán \[3/3\].
- Cụm “not only… but also…” để nói một thành phần làm được hai việc \[3/3\].

### Từ nối theo vai trò \[3/3\]

| Vai trò | Từ nối ba bài dùng |
| --- | --- |
| Chuyển sang hạn chế | However, Nevertheless, Conversely |
| Dẫn tới đề xuất | Therefore, Thus, To address this, To overcome… |
| Thứ tự | Step k, First, Next, Then, After that, Finally |
| Bổ sung | Additionally, Furthermore, Moreover, In addition, Along with that |
| Cụ thể hoá | Specifically, In which, where |
| Tổng hợp | From the above analysis, Overall |

### Những chỗ ba bài không nhất quán, đừng chép theo

- Một ký hiệu dùng cho hai thứ khác nhau; cùng một hàm mang hai tên ở hai công thức liền nhau.
- Cùng một đối tượng được định nghĩa là một tập ở chỗ này, là một phần tử ở chỗ khác.
- Chữ ký hàm ghi một kiểu trả về, vế phải lại ra kiểu khác.
- Ngưỡng được nhắc nhưng không cho giá trị; quan hệ xấp xỉ dùng trong thuật toán nhưng không định nghĩa.
- Câu lộ trình ghi số section không khớp mục lục; câu nói “N thành phần” nhưng liệt kê ít hơn N; câu kết bằng “include:” mà không có danh sách theo sau.
- Đoạn thứ hai của subsection nói lại ý đoạn thứ nhất.
- Tỷ lệ phần trăm không khớp với mẫu số trong bảng.
- Sai chính tả ở tiêu đề mục.
