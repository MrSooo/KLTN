# Hướng dẫn viết Section 3 và Section 4

Dựa theo Cookbook v2 (`Scientific Paper Writing Cookbook (1).md`). Ký hiệu là **đề xuất**; bạn được đổi, miễn mỗi ký hiệu chỉ mang một nghĩa. Công thức đánh số (1)–(21) theo đúng thứ tự xuất hiện trong bài. Mỗi công thức có ghi "Dùng lại ở"; công thức nào không được dùng lại ở đâu thì bỏ.

**Dàn ý**
- **Section 3:** 3.1 Cấu trúc văn bản → 3.2 Mô hình KB → 3.3 Phiên bản → 3.4 Quan hệ, quy tắc, chương trình theo ngày → 3.5 Dựng KB.
- **Section 4:** đoạn mở → 4.1 Cập nhật KB → 4.2 Hỏi đáp theo ngày.
- **Hình:** Hình 1 cây văn bản (3.1); Hình 2 quy trình dựng KB (3.5); Hình 3 kiến trúc Section 4.
- **Thuật toán:** Thuật toán 1 ngoại lệ ngầm (3.5); Thuật toán 2 cập nhật (4.1); Thuật toán 3 hỏi đáp (4.2).

**Bốn chỗ phải quyết trước khi viết.** Mỗi lựa chọn làm đổi các công thức ghi kèm; quyết xong thì viết một lần là xong.
1. **Nút điều kiện** ("trừ trường hợp X") là phần tử của 𝒰, hay một tập riêng 𝒞? Ảnh hưởng (2), (3), (11).
2. **"Chủ thể hẹp hơn"** trong nguồn cặp C_subj, định nghĩa thế nào? Ví dụ: "lao động nữ" hẹp hơn "người lao động" vì có thêm định ngữ. Không định nghĩa được thì bỏ C_subj, chỉ giữ hai nguồn còn lại. Ảnh hưởng (13).
3. **Cặp giữa hai văn bản** (luật và nghị định) có tính vào C không? Ví dụ chạy suốt bài cần có. Ảnh hưởng (13).
4. **"Câu hỏi chạm Δ chưa có văn bản lấp thì chưa đủ căn cứ"** hiện chưa có cơ chế. Lý do: phủ định do thất bại sẽ coi "chưa có quy tắc miễn" là "không được miễn". Có cơ chế thì viết vào 4.2; không có thì bỏ câu này.

---

## A. Quy tắc chung

**Mở đoạn.** Câu đầu nói đoạn định nghĩa đối tượng gì, hoặc làm bước gì và để làm gì. Đoạn mở một bước thì nói: nhận gì, trả gì, vì sao cần.

**Triển khai một ý** (v2 §2):
1. Câu khẳng định ý.
2. Vì sao bước sau cần ý này.
3. **Câu dẫn:** đúng một câu, nói công thức ngay sau đây định nghĩa cái gì, kết thúc bằng dấu hai chấm. Ví dụ ý (bạn tự viết bằng tiếng Anh): *mỗi văn bản được biểu diễn bằng bộ bốn thuộc tính sau:*. Cụm tiếng Anh ba bài mẫu hay dùng cho câu này (v2 §4): "is defined as follows:", "is represented as:", "is formulated as:".
4. Công thức có số.
5. "where," và mỗi ký hiệu một gạch đầu dòng, có kiểu.
6. Hệ dùng nó làm gì.
7. Ví dụ, hoặc trỏ hình.

**Câu hỏi gợi ý cho mỗi ý:**
- Bỏ ý này thì bước sau hỏng ở đâu?
- Đây là đối tượng (thì định nghĩa) hay bước (thì nói vào, ra)?
- Có điều kiện nào máy kiểm được không? Có thì viết thành công thức.
- Ví dụ chạy suốt bài minh hoạ ý này ở chỗ nào?

**Nối đoạn.**
- **Định nghĩa → ví dụ:** "Example k:".
- **Bước trước → bước sau:** câu cuối nói đầu ra; câu đầu của bước sau lấy đúng đầu ra đó làm chủ ngữ.
- **Hạn chế → đề xuất:** "Therefore", "To address this".
- **Thêm ý:** "Additionally".
- **Cụ thể hoá:** "Specifically".
- **Tổng hợp:** "Overall".

**Nên viết thành công thức:** đối tượng (bộ n-phần tử); tập lọc theo điều kiện; hàm có chữ ký; điều kiện chấp nhận đầu ra LLM; luật suy luận; biến đổi KB.
**Viết bằng lời:** regex, tên file, chi tiết cài đặt. Điều kiện chấp nhận ngắn thì viết luôn trong câu văn (v2 §4).

---

## B. Ví dụ chạy suốt bài

- **BLLĐ Điều 151:** người lao động nước ngoài phải có giấy phép lao động.
- **BLLĐ Điều 154:** các trường hợp không thuộc diện cấp giấy phép. Khoản 9 giao Chính phủ quy định thêm.
- **NĐ 152/2020 Điều 7 khoản 8:** miễn khi dưới 30 ngày, tối đa 3 lần một năm. Hiệu lực [15/02/2021, 07/08/2025).
- **NĐ 219/2025**, hiệu lực 07/08/2025:
  - Điều 35 khoản 2 làm hết hiệu lực phần lao động nước ngoài của NĐ 152.
  - Điều 7 khoản 13 điểm a miễn khi tổng thời gian dưới 90 ngày một năm.
- **Câu hỏi:** người làm việc 45 ngày. Ngày 01/06/2025: phải có giấy phép. Ngày 01/10/2025: được miễn.

---

## C. Section 3

### Đoạn mở Section 3
1. **Mở đoạn:** section này dựng KB trong đó mỗi điều luật có phiên bản theo ngày và quy tắc có ngoại lệ.
2. Hai khó khăn, lấy từ ví dụ: kết luận đổi theo ngày; ngoại lệ nằm ở Điều khác hoặc văn bản khác.
3. Câu khung tư duy (v2 §2): KB là một dãy trạng thái theo các văn bản nạp vào, không phải một bản chụp tĩnh.
4. Lộ trình 3.1–3.5 trong một câu.

**Câu hỏi gợi ý:** Nếu KB chỉ lưu bản luật mới nhất thì câu hỏi ngày 01/06/2025 sai thế nào? Nếu chỉ dùng ngoại lệ có chữ "trừ" thì quy tắc miễn của NĐ 219 có nối được với Điều 151 không?

### 3.1 Cấu trúc văn bản pháp luật
1. **Mở đoạn:** văn bản pháp luật có cấu trúc cấp bậc cố định; KB lấy cấu trúc này làm khung.
2. **Văn bản.** Ý câu dẫn: *mỗi văn bản được biểu diễn bằng bốn thuộc tính sau:*

   **(1)** d = (id, type, t_iss, t_eff),  type ∈ {luật, nghị định, nghị quyết, thông tư}

   where: id là số hiệu; t_iss là ngày ban hành; t_eff là ngày hiệu lực; 𝒟 là tập mọi văn bản (dùng ngay ở (2)).
   *Dùng lại ở:* (4) thứ tự sự kiện; điều kiện kích hoạt ở 4.1 (so loại văn bản).
3. **Danh sách cấp**, mỗi cấp một dòng gồm tên và một câu mô tả: Chương, Mục, Điều, Khoản, Điểm. Trỏ **Hình 1**: cây NĐ 219 → Chương II → Mục 1 → Điều 7 → Khoản 13 → Điểm a, b; mỗi nút ghi mã; tô đậm nhánh tới Điểm a.
4. **Cây đơn vị.** Ý câu dẫn: *các đơn vị của một văn bản tạo thành cây, mô tả bằng tập đơn vị và quan hệ cha – con như sau:*

   **(2)** 𝒰 = ⋃_{d ∈ 𝒟} 𝒰(d),  parent : 𝒰 → 𝒰 ∪ 𝒟,  sub(u) = {u} ∪ { u′ ∈ 𝒰 : u là tổ tiên của u′ }

   where: 𝒰(d) là tập đơn vị của d; parent(u) là cấp ngay trên u; u là tổ tiên của u′ khi áp parent một hay nhiều lần từ u′ thì tới u; sub(u) là cây con gốc u. Mã đơn vị ghép theo đường đi từ gốc, ví dụ `ND_219-2025.D7.K13.a`.
   *Dùng lại ở:* (5) Δ; (6) phiên bản; (18) đóng cả cây con.
5. **Câu nối:** đơn vị là chỗ gắn phiên bản, đích của câu sửa đổi, và căn cứ hiện trong cây chứng minh. Các đơn vị này đi vào KB ở 3.2.

**Câu hỏi gợi ý:** Câu "Sửa đổi khoản 8 Điều 7" cần mã ở cấp nào thì mới áp được? Vì sao không gắn phiên bản ở cấp Điều cho gọn?

### 3.2 Mô hình KB
1. **Mở đoạn:** KB phải chứa năm thứ: văn bản, phiên bản, quan hệ, vị từ, quy tắc. Viết thành **Definition 1**:

   **(3)** 𝒦 = (𝒟, 𝒱, ℰ, 𝒫, ℛ)

   where:
   - 𝒟: tập văn bản (1);
   - 𝒱: tập phiên bản (6);
   - ℰ ⊆ 𝒩 × L × 𝒩: tập quan hệ, với 𝒩 = 𝒟 ∪ 𝒰 (thêm 𝒞 nếu chọn như vậy ở chỗ phải quyết 1), L là tập nhãn (8);
   - 𝒫: sổ vị từ (9);
   - ℛ: tập quy tắc; src : ℛ → 𝒱 cho biết quy tắc sinh từ phiên bản nào (10), (11).

   Gọi 𝕂 là tập mọi bộ như vậy.
   *Dùng lại ở:* khắp Section 3–4.
2. **KB đổi theo văn bản nạp vào.** Ý câu dẫn: *KB không cố định mà đổi mỗi lần nạp một văn bản, theo thứ tự hiệu lực:*

   **(4)** dᵢ ≺ dⱼ ⇔ (t_eff, t_iss, id)(dᵢ) <_lex (t_eff, t_iss, id)(dⱼ);  𝒦₀ = Build(d₀);  𝒦ᵢ = Update(𝒦ᵢ₋₁, dᵢ),  d₁ ≺ … ≺ dₙ

   where: d₀ là BLLĐ; Build : văn bản → 𝕂 (16); Update : 𝕂 × văn bản → 𝕂 (17).
   *Dùng lại ở:* (16), (17); hai bài toán con ở đầu Section 4.
3. **Hai tập dẫn xuất.** Ý câu dẫn: *từ KB, hệ rút ra hai tập con mà các bước sau dùng:*

   **(5)** Δ = { u ∈ 𝒰(d₀) : deleg(u) },  𝒬 = { r ∈ ℛ : r trượt cổng (15), hoặc r sinh từ một cạnh mang cờ isolated }

   where: deleg(u) đúng khi chữ của u có câu giao cho cấp dưới (Step 3); Δ là chỗ luật còn để trống; 𝒬 là các quy tắc bị cô lập.
   *Dùng lại ở:* Δ ở 4.1 Step 1; 𝒬 ở (12).
4. **Câu nối:** phần tử của 𝒱 là đơn vị nhỏ nhất của KB, định nghĩa ở 3.3.

**Câu hỏi gợi ý:** Vì sao 𝒰 và Δ không đứng riêng trong bộ (3)? Quy tắc gắn với phiên bản thì khi chữ đổi, quy tắc cũ đi đâu?

### 3.3 Phiên bản của đơn vị
1. **Mở đoạn:** chữ của một đơn vị đổi thì hệ không ghi đè mà tạo phiên bản mới, để vẫn hỏi được ở ngày cũ. Viết thành **Definition 2**:

   **(6)** v = (u, text, [t_from, t_to), μ),  u ∈ 𝒰,  μ ∈ {normal, pending, suspended}

   where: t_to có thể là ∞; "đến hết ngày X" thì t_to = X + 1; μ là trạng thái lưu; khi μ = pending thì t_from chưa xác định. 𝒱 là tập mọi phiên bản.
   *Dùng lại ở:* (7); các toán tử (18).
2. **Trạng thái tại ngày hỏi.** Ý câu dẫn: *trạng thái của một phiên bản tại ngày hỏi được tính bằng hàm sau:* Rồi viết chữ ký và định nghĩa trên hai dòng liền:

   **(7)** σ : 𝒱 × 𝕋 → Σ,  Σ = {not_yet, in_force, expired, pending, suspended}

   σ(v, τ) =
   - μ, nếu μ ≠ normal;
   - not_yet, nếu τ < t_from;
   - expired, nếu τ ≥ t_to;
   - in_force, trong các trường hợp còn lại.

   where: 𝕋 là tập ngày; τ là ngày hỏi.
   *Dùng lại ở:* (12).
3. **Câu giải thích:** trạng thái tính theo ngày hỏi, không lưu sẵn, vì cùng một phiên bản có trạng thái khác nhau ở các ngày khác nhau.
4. **Example 1:** NĐ 152 Điều 7 khoản 8 có khoảng [15/02/2021, 07/08/2025): in_force ngày 01/06/2025, expired ngày 01/10/2025. NĐ 219 Điều 7 khoản 13 điểm a có khoảng [07/08/2025, ∞): not_yet ngày 01/06/2025, in_force ngày 01/10/2025.
5. **Câu nối:** phiên bản mang chữ; 3.4 nói chữ ấy được nối với nhau và thành quy tắc thế nào.

**Câu hỏi gợi ý:** Nếu khoảng đóng cả hai đầu thì ngày 07/08/2025 thuộc phiên bản nào? pending khác suspended ở đâu? Vì sao đóng phiên bản thay vì xoá?

### 3.4 Quan hệ, quy tắc có ngoại lệ, chương trình theo ngày
Có ba ý, mỗi ý mở bằng một tiêu đề in đậm đầu đoạn.

**Quan hệ.**
1. **Mở đoạn:** đơn vị nối nhau bằng quan hệ có nhãn, mỗi quan hệ kèm câu bằng chứng nguyên văn.

   **(8)** e = (s, p, o, q, flags) ∈ ℰ,  p ∈ L = {refers_to, details, based_on, exception_of}

   where: q là câu bằng chứng; flags gồm cách tìm ra (regex hoặc LLM) và cờ isolated.
   *Dùng lại ở:* (11); (13); (19).
2. **Liệt kê nhãn,** mỗi nhãn một dòng: tên, khi nào có, hai đầu là gì.
   - Riêng exception_of: s là phần ngoại lệ, o là quy tắc bị ngoại trừ.
   - Ba nguồn: tường minh (Step 4), nút điều kiện (Step 4), ngầm (Step 7).

**Vị từ và quy tắc.**

3. **Mở đoạn:** quy tắc nối điều kiện với kết luận, và ngoại lệ chặn kết luận.

   **(9)** kind : 𝒫 → {concept, input}

   where: concept là thứ luật kết luận ra; input là dữ kiện người hỏi cung cấp.
   *Dùng lại ở:* (20).
4. **Dạng tổng quát của quy tắc.** Ý câu dẫn: *mọi quy tắc trong ℛ có chung dạng sau:*

   **(10)** r :  head(r) ← b₁(X) ∧ … ∧ bₘ(X) ∧ not ab_r(X),  head(r) ∈ { h(X), −h(X) }

   where: b₁ … bₘ là điều kiện; ab_r(X) đúng khi một ngoại lệ của r áp dụng; `not` là phủ định do thất bại; `−` là phủ định cổ điển của s(CASP) (trích nguồn s(CASP)); src(r) là phiên bản sinh ra r.
   *Dùng lại ở:* (11); (15); Example 2.
5. **Ngoại lệ thành luật chặn.** Ý câu dẫn: *mỗi quan hệ (s, exception_of, o) ∈ ℰ được dịch thành một luật chặn:*

   **(11)** ab_o(X) ← body_s(X) ∧ not ab_s(X),  src = phiên bản của s

   where: body_s là các điều kiện của quy tắc s. Nếu s là nút điều kiện thì src là phiên bản của đơn vị chứa nút.
   *Dùng lại ở:* (12); (21).

   **Câu giải thích:** s chỉ chặn o khi chính s không bị chặn, nên ngoại lệ lồng nhau tự xử lý được. Vì src là phiên bản của s, khi s hết hiệu lực thì luật chặn cũng rời khỏi (12).
6. **Example 2:**
   - Điều 151 viết theo (10) với head = needs_permit(X).
   - Quy tắc miễn của NĐ 219 Điều 7 khoản 13 điểm a viết theo (10) với head = −needs_permit(X), và nối với Điều 151 bằng (11).
   - Phải kết luận −needs_permit thì 4.2 mới ra "bị bác". Nếu chỉ chặn thì kết quả là "chưa đủ căn cứ".

**Chương trình theo ngày.**

7. **Mở đoạn:** tại ngày hỏi, chỉ dùng quy tắc của phiên bản đang hiệu lực và không bị cô lập.

   **(12)** Π_τ = { r ∈ ℛ ∖ 𝒬 : σ(src(r), τ) = in_force }

   *Dùng lại ở:* (21). Công thức này dùng lại (5), (7), (11).
8. **Example:** Π của ngày 01/06/2025 chứa quy tắc của NĐ 152; Π của ngày 01/10/2025 chứa quy tắc của NĐ 219.
9. **Câu nối:** 3.5 nói các thành phần trên được dựng từ chữ luật thế nào.

**Câu hỏi gợi ý:** Vị từ nào trong ví dụ 45 ngày là input, vị từ nào là concept? Một vị từ không có quy tắc nào thì `not` của nó luôn đúng; điều này làm ngoại lệ hỏng ra sao? Vì sao (12) không cần điều kiện τ ∈ [t_from, t_to) riêng?

### 3.5 Dựng KB
1. **Mở đoạn:** quá trình dựng chia thành hai giai đoạn, tám bước (trỏ **Hình 2**). Giai đoạn 1 chỉ dùng luật máy; giai đoạn 2 dùng LLM, và bước nào cũng có điều kiện chấp nhận.
   - Quy ước: mọi bước là một hàm 𝕂 → 𝕂; mỗi bước điền thêm thành phần của (3).
   - Bước do máy làm viết 𝓕, bước do LLM làm viết 𝓛.

**Giai đoạn 1, cấu trúc.** Dạng rút gọn (v2 §3): mỗi bước một gạch gồm tên, hàm, việc làm.

2. **Step 1, 𝓕_parse:** điền 𝒟, 𝒰 theo (1), (2). Mỗi đơn vị có một phiên bản [t_eff(d₀), ∞). Từ chối văn bản nếu số Điều lệch danh mục hoặc số thứ tự không liền nhau.
3. **Step 2, 𝓕_ref:** thêm quan hệ refers_to. Mỗi cụm dẫn chiếu ra đúng một trong ba: nối được; chờ văn bản đích; không giải được, kèm lý do.
4. **Step 3, 𝓕_deleg:** tính deleg(u) cho (5); gắn nhãn loại Điều. 𝒱_rule là các phiên bản thuộc Điều nội dung hoặc Điều định nghĩa.
5. **Step 4, 𝓕_exc:** thêm exception_of tường minh và nút điều kiện.
6. **Câu đầu ra:** sau giai đoạn 1 có 𝒟, 𝒰, 𝒱, quan hệ cấu trúc, Δ.

**Giai đoạn 2, tri thức.** Mỗi bước theo khuôn: câu dẫn (bước này nhận gì, trả gì) → hàm → where → bước làm gì → điều kiện chấp nhận → câu đầu ra (v2 §3).

7. **Step 5, 𝓛_prop:** mỗi v ∈ 𝒱_rule cho ra một tập mệnh đề. Điều kiện chấp nhận viết trong câu: một mệnh đề được nhận khi và chỉ khi mọi đoạn trích của nó là chuỗi con của ngữ cảnh v, và mọi âm tiết của lõi mệnh đề nằm trong các đoạn trích đó.
8. **Step 6, 𝓛_name:** mỗi mệnh đề nhận một tên vị từ trong 𝒫 và một kind (9). Tên tái dùng được nhận khi và chỉ khi nó nằm trong danh sách ứng viên và cùng kiểu đối số.
9. **Step 7, ngoại lệ ngầm** (đóng góp chính).

   **(13)** C = C_pred ∪ C_subj ∪ C_link

   where: C_pred là các cặp đơn vị dùng chung vị từ; C_subj là các cặp cùng kết luận mà chủ thể của một bên hẹp hơn (theo chỗ phải quyết 2); C_link là các cặp nối bằng refers_to hoặc details (8).
   *Dùng lại ở:* (14); Step 4 của 4.1.

   **(14)** 𝓛_imp : C → {a ▷ b, b ▷ a, none} × câu bằng chứng

   Điều kiện chấp nhận: nhận a ▷ b khi và chỉ khi câu bằng chứng là chuỗi con của ngữ cảnh a hoặc b, cạnh chưa có trong ℰ, và thêm cạnh không tạo vòng exception_of. Cạnh được nhận mang cờ llm.
   *Dùng lại ở:* Thuật toán 1.

   Sau đó đặt **Thuật toán 1** (dạng danh sách bước): Input là 𝒦 và C; Output là ℰ có thêm cạnh exception_of.
10. **Step 8, 𝓛_rule:** mỗi v ∈ 𝒱_rule cho ra các quy tắc theo (10), (11).

    **(15)** r được nhận ⇔ biên dịch được ∧ preds(r) ⊆ 𝒫_allowed(u_v) ∧ scan(r) = ∅

    where: 𝒫_allowed(u) là vị từ của u cộng vị từ của các đơn vị nối với u qua một concept chung; scan báo bốn loại lỗi (quy tắc không bao giờ kích hoạt, quy tắc trùng, vòng chặn, hai kết luận ngược nhau mà không có quan hệ chặn). Sửa tối đa 2 vòng; vẫn trượt thì r ∈ 𝒬 (5).
    *Dùng lại ở:* (5).
11. **Công thức chuỗi** cuối mục (v2 §2):

    **(16)** Build(d₀) = (𝓛_rule ∘ 𝓛_imp ∘ 𝓛_name ∘ 𝓛_prop ∘ 𝓕_exc ∘ 𝓕_deleg ∘ 𝓕_ref ∘ 𝓕_parse)(𝒦_∅),  𝒦_∅ = ({d₀}, ∅, ∅, ∅, ∅)

    Mỗi hàm là một khối trong Hình 2.
    *Dùng lại ở:* (4); Step 4 của 4.1 (chạy lại bốn hàm 𝓛 trên tập ảnh hưởng).

**Câu hỏi gợi ý:** Vì sao giai đoạn 1 không cần LLM? Ở mỗi bước có LLM, LLM chỉ được chọn hay được viết tự do, và cổng bỏ lọt lỗi gì? Mỗi nguồn cặp ở (13) bắt được loại ngoại lệ nào mà nguồn khác bỏ sót (thử với Điều 151 và Điều 154)?

---

## D. Section 4

### Đoạn mở Section 4
1. **Mở đoạn:** trên KB của Section 3, hệ giải hai bài toán (v2 §3, tách bài toán con):
   - **Problem 1:** cho 𝒦ᵢ₋₁ và dᵢ, tính 𝒦ᵢ theo (4).
   - **Problem 2:** cho câu hỏi q và ngày τ, trả kết luận kèm cây chứng minh.
2. Trỏ **Hình 3**: hai khối, trùng tên 4.1 và 4.2, cùng đọc KB của (3).

### 4.1 Cập nhật KB
1. **Mở đoạn:** nạp một văn bản dưới luật làm đổi KB qua bốn bước; phiên bản cũ chỉ bị đóng, không bị xoá.

   **(17)** Update(𝒦, d) = (𝓢ᵈ_affect ∘ 𝓢ᵈ_apply ∘ 𝓢ᵈ_read ∘ 𝓢ᵈ_link)(𝒦),  𝓢ᵈ : 𝕂 → 𝕂

   *Dùng lại ở:* (4); Thuật toán 2.
2. **Step 1, nối văn bản (𝓢_link):**
   - Mọi u ∈ 𝒰(d) nhận phiên bản đầu từ t_eff(d).
   - Thêm based_on (từ dòng "Căn cứ") và details (từ Điều 1).
   - Nếu Điều 1 không nêu số Điều: LLM chọn một u ∈ Δ, và lựa chọn được nhận khi và chỉ khi từ khoá phạm vi của d có trong chữ của u.
3. **Step 2, đọc chỉ thị (𝓢_read)**, theo khuôn "cơ chế có nhiều loại" (v2 §2). Mỗi loại một mục: tên và ký hiệu → khi nào xảy ra → định nghĩa.

   **(18)**
   - δ_close(u, t): mọi v của u′ ∈ sub(u) đang mở có t_to := t. Dùng cho bãi bỏ, hết hiệu lực cả văn bản.
   - δ_amend(u, text, t): δ_close(u, t), rồi thêm (u, text, [t, ∞), normal). Dùng cho sửa đổi, thay thế, thay cụm từ.
   - δ_pend(u, e): phiên bản của u có μ := pending, chờ sự kiện e.
   - δ_trig(v, t): μ := normal, t_from := t.
   - δ_susp(u, t): thêm phiên bản của u có μ = suspended từ t.
   - δ_topic(d′, k, t): với Chương c của d′ có tiêu đề chứa chủ đề k thì δ_close(c, t); Chương chung thì δ_susp.

   *Dùng lại ở:* T_d ở bước 3; Example.

   Sau danh sách, một câu: câu chỉ thị không khớp loại nào thì không áp, chỉ ghi lại.
4. **Step 3, áp vào KB (𝓢_apply):**
   - T_d = δₙ ∘ … ∘ δ₁, viết trong câu.
   - Câu giải thích: toán tử trên các đơn vị khác nhau giao hoán; hai toán tử trên cùng một đơn vị trong cùng văn bản gộp thành một phiên bản.
   - Điều kiện kích hoạt viết trong câu: v có μ = pending được δ_trig khi và chỉ khi d cùng loại văn bản (1) với mô tả, chứa mọi số hiệu mà mô tả nêu, và Điều 1 của d chứa mô tả (dài ít nhất 12 ký tự).
5. **Step 4, tập ảnh hưởng (𝓢_affect):**

   **(19)** A(d) = T(d) ∪ N(T(d)),  N(S) = { u : ∃ s ∈ S, (s, p, u) ∈ ℰ ∨ (u, p, s) ∈ ℰ, p ∈ {refers_to, details, exception_of} }

   where: T(d) là các đơn vị có phiên bản vừa mở hoặc vừa đóng.
   - Chạy lại Step 5, 6, 8 của 3.5 cho các phiên bản mới mở.
   - Chạy lại Step 7 cho các cặp của (13) có ít nhất một đầu thuộc A(d).
   - Câu đối chứng: dựng lại từ đầu bằng (16) phải ra cùng Π_τ (12).

   *Dùng lại ở:* Thuật toán 2.
6. **Thuật toán 2**, mã giả đánh số dòng: Input (𝒦, d); Output 𝒦′. Mỗi dòng gọi một bước ở trên. Đoạn sau thuật toán: câu chỉ thị lạ, kèm một ví dụ một dòng.
7. **Example:** NĐ 219 Điều 35 khoản 2 → δ_topic trên NĐ 152 → Điều 7 khoản 8 bị đóng ngày 07/08/2025.

**Câu hỏi gợi ý:** Áp sai một câu chỉ thị lạ thì những câu trả lời nào bị sai theo? Vì sao điều kiện kích hoạt cần cả vế thứ ba (NĐ 219 trích đúng số hiệu nhưng không phải văn bản đang được chờ)? Vì sao lan một bước là đủ?

### 4.2 Hỏi đáp theo ngày
1. **Mở đoạn:** câu trả lời chỉ dựa trên Π_τ (12), và mọi kết luận có cây chứng minh trỏ về điều luật.
2. **Step 1, đổi câu hỏi thành dữ kiện:**

   **(20)** 𝓛_q : q ↦ (F_q, φ),  được nhận ⇔ preds(F_q) ⊆ { p ∈ 𝒫 : kind(p) = input } ∧ kind(pred(φ)) = concept

   *Dùng lại ở:* (21).
3. **Step 2, kết quả:**

   **(21)** result(q, τ) =
   - out_of_scope, nếu (20) không nhận;
   - proved, nếu Π_τ ∪ F_q ⊢ φ;
   - rejected, nếu Π_τ ∪ F_q ⊢ −φ;
   - insufficient, trong các trường hợp còn lại.

   Câu giải thích: proved và rejected không cùng xảy ra, vì s(CASP) không nhận mô hình có cả φ lẫn −φ.
4. **Step 3, cây chứng minh:** s(CASP) trả cây; mỗi nút là một quy tắc r, ghi nhãn src(r), tức đơn vị và phiên bản, nên người đọc lần về được đúng điều luật.
5. **Thuật toán 3** (mã giả ngắn): Input (𝒦, q, τ); Output (result, cây).
6. **Example:** câu hỏi 45 ngày. Ngày 01/06/2025 ra proved; ngày 01/10/2025 ra rejected, vì quy tắc miễn của NĐ 219 kết luận −φ (Example 2). Chỉ ra nhánh khác nhau giữa hai cây.

**Câu hỏi gợi ý:** Người hỏi không khai đủ dữ kiện thì (21) ra gì? insufficient khác out_of_scope ở đâu? Cây cần hiện gì để một luật sư kiểm lại được?

---

## E. Tự kiểm trước khi gửi

- Mỗi công thức có câu dẫn kết thúc bằng dấu hai chấm, có where, và được nhắc lại bằng số ở chỗ "Dùng lại ở".
- Mỗi ký hiệu một nghĩa; tập và hàm có kiểu; hàm ghép được với nhau thì kiểu khớp nhau.
- Mỗi bước có LLM có một câu "chấp nhận khi và chỉ khi".
- Mỗi subsection chỉ 1–2 đoạn văn; phần còn lại là công thức, gạch đầu dòng, thuật toán.
- Câu cuối của mỗi subsection nối sang subsection sau.
