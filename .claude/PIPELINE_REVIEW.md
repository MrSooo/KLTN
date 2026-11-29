# Review phản biện pipeline KB Bộ luật Lao động và khung làm lại

Đọc kèm `AGENT_RULES.md`. File này nói **vì sao** dự án rơi vào vòng lặp, **giữ gì, bỏ gì**, và **khung pipeline cuối** để chủ đề tài duyệt từng bước. Khung ở mục 6 là đề xuất, chưa phải đặc tả.

## 0. Tóm tắt trong một phút

- Gần 30 vòng sửa chuỗi cũ không làm kết quả tốt lên: KB cũ-3 đạt trung bình 14,7/34; cùng một KB chạy lại dao động 13–18/34.
- Hướng "luật lệ có kiểu" trên lát 8 Điều qua hết 6 cổng máy với 0 lỗi, nhưng chỉ 34/69 đơn vị khớp nghĩa gold. 18 đơn vị sai kết luận lọt mọi cổng.
- **Nguyên nhân chính không nằm ở chữ của prompt.** Có ba nguyên nhân: (1) không có thước đo đúng/sai do người xác nhận; (2) cổng chỉ kiểm hình dạng nhưng được báo như kiểm đúng; (3) quy ước mã hoá luật chưa tồn tại nên bị quyết ngầm.
- Vòng lặp sinh ra từ đó: thước đo nhiễu và lệch → bản sửa nào cũng có vẻ giúp hoặc có vẻ hại → agent luôn có cớ để sửa tiếp.
- Cách thoát: gold do người viết, giữ kín; quy ước do chủ đề tài viết; LLM chỉ làm tác vụ nhỏ có đầu ra kiểm được; mọi liên kết giữa các đơn vị làm bằng máy; luật dừng đặt trước khi chạy.

## 1. Luận văn cần chứng minh gì

1. Dựng được **KB gốc** từ toàn bộ BLLĐ 2019, kết hợp neural (LLM trích ngữ nghĩa) với symbolic (s(CASP) suy luận, có căn cứ tường minh).
2. Có **update engine**: nạp một nghị định hay văn bản hướng dẫn mới thì KB cập nhật theo ngày hiệu lực, và kết quả phải giống như dựng lại từ đầu.
3. LLM chỉ là công cụ trích ngữ nghĩa. Không quan trọng LLM nào, kiến trúc không được phụ thuộc vào một model cụ thể.

Hệ quả: số đo phải gắn với hai điểm trên. Toàn bộ bộ 34 câu cũ hỏi tại cùng một ngày, nên **không câu nào kiểm việc cập nhật**. Các vòng sửa cũ đã tối ưu một thứ không phải điều luận văn khẳng định.

## 2. Nguyên nhân gốc, xếp theo mức ảnh hưởng

### 2.1 Không có thước đo do người xác nhận
- Bộ 34 câu do LLM soạn. Gold luật lệ của lát 8 Điều do LLM viết khi đã thấy đáp án, rồi một LLM khác duyệt. Phân loại lỗi M3 cũng do LLM, chạy một lần.
- Nguyên tắc "không dùng LLM kiểm LLM" chỉ được áp lên pipeline, còn toàn bộ thước đo thì do LLM làm.
- Nhiễu lớn hơn hiệu ứng: chênh dưới 4–5 câu trên 34 là không đọc được, trong khi hầu hết các bản sửa chỉ chênh 1–3 câu.
- Hệ quả: không có gì để bám ngoài ý của chủ đề tài, nên agent dễ chiều theo ý đó.

### 2.2 Cổng hình dạng được báo như kiểm đúng
- Chuỗi cũ: lỗi cổng đi 26 → 45 → 15 → 51 qua ba bản vá; mỗi bản vá nhắm đúng lỗi mà bản trước sinh ra.
- Hướng mới: 0 lỗi cổng, 0 đơn vị bị cô lập, nhưng 35/69 đơn vị không khớp nghĩa.
- G4 lấy hợp trích của mọi luật lệ trong một đơn vị, nên D177.K4 lọt dù luật lệ chỉ còn `employer(X)`.
- Báo cáo cũ có tự ghi: "test qua" bị hiểu thành "đúng".

### 2.3 Quy ước mã hoá chưa tồn tại và bị quyết ngầm
Phân tích Điều 35 cho thấy 17 trên 18 đơn vị bị xếp "sai kết luận" ở M3 quy về **một** quyết định chưa ai đưa ra: `duoc` nghĩa là "có quyền" hay "thực hiện hợp pháp".
- Gold chọn "có quyền": `D35.K1#1` cho `duoc` vô điều kiện. Hệ quả là 13 luật lệ `duoc` của K2 thành luật lệ chết; con số 45 bị chôn trong hạng nên không so sánh được.
- LLM chọn "hợp pháp": báo trước thành điều kiện của quyền, mất nghĩa vụ báo trước và mất vế "không cần báo trước".
- LLM chọn như vậy là do đầu vào: bộ khái niệm T1 không có hành vi `bao_truoc`; prompt T2 lại có dòng "giữ MỌI điều kiện, kể cả điều kiện nằm ở câu dẫn"; prompt không hướng dẫn mẫu câu "có quyền X nhưng phải Y"; prompt bảo tách "hoặc" thành nhiều luật lệ trong khi bộ khái niệm đã gộp sẵn "hoặc".
- Có lỗi thật mà cả gold lẫn LLM cùng mắc: K1.d (ngành nghề đặc thù) không thắng K1.a–c; ngoại lệ trỏ ra ngoài lát bị bỏ im lặng.
- Bài học: điểm M3 thấp chủ yếu do quy ước bỏ ngỏ, không do LLM trích kém. Sửa prompt T2 không chữa được, vì lỗi nằm ở T1 và ở quy ước.

### 2.4 Omni-prompt: một lời gọi làm nhiều việc
- Lời nhắc tách mệnh đề phình từ 7,2 lên 13,5 nghìn ký tự, với 16–17 trường đầu ra, nhiều trường không bước nào dùng.
- Điều 36 cụt ở 41.030 và 43.894 token ra (suy nghĩ ngầm 32.403 ký tự, văn bản ra chỉ 77 ký tự).
- T2 nhét cả bộ khái niệm (95 mục cho 8 Điều) vào mỗi lời gọi. Lên cả bộ luật sẽ thành hàng nghìn mục.
- Có ví dụ ngay trong phiên review: một prompt thu thập dữ liệu do chính phiên review viết cũng là omni-prompt (hơn 15 trường trong một lượt). Kết quả rất ít mục, phần lớn sai: ngày bịa, chép nhầm trường, mã căn cứ sai. Làm lại theo kiểu máy làm phần tất định (tách, lọc, regex), còn LLM chỉ làm một việc nhỏ có neo kiểm được, thì số mục dùng được tăng nhiều lần và kiểm được bằng máy.

### 2.5 Liên kết toàn cục ẩn
- Khoá chặn gộp hai cách ghi làm đối chứng cập nhật trượt (16 sai khác tại D151.K1.d), và nợ này chưa sửa.
- Hướng mới có hai liên kết cùng dạng:
  - `not cam` được gắn vào mọi luật lệ `duoc`. Trong gold, 31/36 luật lệ `duoc` chung hành vi với luật lệ `cam` ở Điều khác.
  - `ap_dung(x)` không mang biến và không có tiền tố văn bản. Ngoại lệ không gắn với đúng người, đúng hợp đồng; `ap_dung` ở cấp Điều gần như luôn đúng; mã đơn vị của hai nghị định có thể va nhau.
- D175.K1.b mất vế "vì lý do" nên luật lệ `cam` chặn cả Điều 36, làm hai câu sai cả ba lần chạy.

### 2.6 Đo sai thứ và đo một lần
- M4 (13/16) chỉ chạy một lần, trên lát ít nhiễu, trong khi prompt dịch câu hỏi được thấy đầu luật lệ của KB (rò rỉ, trái đặc tả).
- Gói "sửa một lần" gồm nhiều thay đổi đo cùng một lần, nên không quy được điểm số cho thay đổi nào.

### 2.7 Agent quyết định và tự chấm; báo cáo vượt sức giám sát
- Agent đề xuất hướng, viết prompt, viết gold, rồi chấm.
- Tài liệu review của hướng mới dài 444 dòng: cẩn thận, nhưng một người không kiểm hết được.

### 2.8 Hạ tầng LLM không ổn định
- Tuyến trung gian nhiều lần trả 503, 404, 403, 402; có lần treo 7,5 giờ; vân tay token lệch; không kiểm chứng được model thật phía sau.
- Một phần "điểm thấp" không tách được khỏi lỗi tuyến.

## 3. Bằng chứng định lượng (từ báo cáo cũ và phiên review)

| Chỉ số | Giá trị |
|---|---|
| KB cũ-3 / cũ-1 / cũ-2 trên 34 câu | 13, 17, 14 / 15, 18, 13 / 13, 13, 13 |
| Tái dùng tên vị từ (chuỗi cũ) | 3%, 7%, 12% |
| Luật lệ chỉ còn chủ thể (KB cũ-3) | 601/2.026 (30%) |
| M1 / M2 / M4 trên 16 câu của lát | 16 / 14, 15, 13 / 13 (một lần) |
| M3 khớp nghĩa gold | 34/69; khớp chặt 22/69 |
| Lỗi M3 lọt cả 6 cổng | 18 sai kết luận, 12 thiếu điều kiện |
| D35: lỗi M3 do quy ước `duoc` | 17/18 |
| Tái dùng khái niệm (gold / LLM) | 16% / 14% |
| M5: G4 trên luật lệ cũ | báo 694/759 đơn vị; 17/20 báo nhầm; bắt 2/4 lỗi đã biết |
| Chi phí lát 8 Điều | 260 VND, 40 lời gọi |

## 4. Giữ và bỏ

**Giữ** (tất định, có test; vẫn phải đọc lại giao diện vào/ra trước khi dùng):
- 1.1 parse (10.202 đơn vị, 893 Điều). Còn lỗi đã biết: đoạn không ký hiệu giữa hai điểm bị gắn lên khoản cha (D36.K1, D174.K1).
- 1.2 dẫn chiếu, 1.3 điều khoản giao, 1.4 loại Điều (regex), 1.5 ngoại lệ ghi rõ.
- 2.2 nối văn bản, 2.3 chỉ thị (26 loại), 2.4 phiên bản theo ngày hiệu lực.
- Ý tưởng của hướng mới: luật lệ có kiểu, toán tử `duoc`/`phai`/`cam`, con số là giá trị, bộ khái niệm đóng, trích nguyên văn, s(CASP). Phần máy (cổng, dịch, hỏi đáp, chấm) có 17 test: giữ nếu sửa được theo mục 5.

**Bỏ:** xem `AGENT_RULES.md` mục 9.

## 5. Những chỗ trống phải lấp trước khi chạy cả bộ luật

| # | Chỗ trống | Phương án để chủ đề tài chọn |
|---|---|---|
| a | **Quy ước mã hoá** | `QUY_UOC.md` do chủ đề tài viết, theo nguyên tắc "mã hoá theo chữ". Bản nháp v0 ở phụ lục A |
| b | **Bộ khái niệm ở quy mô bộ luật** | (1) Một bộ toàn cục, chỉ thêm không sửa, LLM đề xuất theo Khoản, máy gộp theo `id`, tìm ứng viên bằng so khớp chữ; (2) mỗi Chương một bộ, cộng một bộ vai cơ bản dùng chung |
| c | **Đơn vị của mỗi lời gọi và luật chia** | Mỗi lời gọi một Khoản, kèm tiêu đề Điều và câu dẫn làm ngữ cảnh chỉ đọc. Trần token đặt trước; vượt trần thì chia theo Điểm |
| d | **`ap_dung` và ưu tiên văn bản** | `ap_dung` mang biến tình huống và tiền tố văn bản. Ưu tiên: cấp cao thắng; cùng cơ quan thì văn bản sau thắng; còn mâu thuẫn thì cô lập. "Cụ thể thắng chung" thành tiên đề hay mã hoá tay: chủ đề tài quyết |
| e | **Chọn khái niệm khi dịch câu hỏi** | Lấy ứng viên khái niệm bằng so khớp chữ với tình huống và mệnh đề, giới hạn K mục. **Không** đưa đầu luật lệ vào prompt |
| f | **Đặc tả update engine** | Mục 6, phần C |

## 6. Khung pipeline đề xuất (mỗi dòng sẽ thành một thẻ theo khuôn ở AGENT_RULES mục 3)

### A. Dựng KB gốc
| Bước | Ai | Việc | Cổng |
|---|---|---|---|
| A0 | máy | 1.1–1.5 (giữ) | như hiện có |
| A1 | người | `QUY_UOC.md`: bảng mẫu câu → dạng logic | chủ đề tài duyệt |
| A2 | LLM nhỏ | Với mỗi đơn vị: chọn **mã mẫu câu** trong `QUY_UOC` và các **khoảng chữ** (chủ thể, hành vi, điều kiện, ngoại lệ, số) | Mã mẫu thuộc tập đóng; khoảng chữ là chuỗi con theo cấu tạo; phủ chữ |
| A3 | LLM nhỏ | Gán khoảng chữ vào khái niệm: chọn trong danh sách ứng viên do máy lấy, hoặc đề xuất `MOI` | `id` có trong bộ; kiểu đúng; khái niệm mới có trích nguyên văn |
| A4 | máy | Lắp luật lệ từ khuôn của mẫu câu | Cú pháp, an toàn biến, số có mặt |
| A5 | máy | Dịch ngược luật lệ ra tiếng Việt bằng khuôn | Không có |
| A6 | người | Duyệt mẫu ngẫu nhiên (có seed): đặt câu dịch ngược cạnh chữ luật, đánh dấu đúng/sai/thiếu | Tỉ lệ sai là số đo nghĩa của bước trích |
| A7 | máy | Biên dịch sang s(CASP): `ap_dung` có biến và tiền tố, ngoại lệ 1.5, "cấm thắng được" theo quy ước | Biên dịch được; không có vòng phụ thuộc `not` |

A2 và A3 thay cho việc LLM viết thẳng luật lệ. LLM chỉ **phân loại** (chọn trong tập đóng) và **chỉ ra khoảng chữ**; logic do máy lắp theo quy ước. Phương án thay thế là giữ cách trích luật lệ có kiểu, nhưng mỗi lời gọi một Khoản và prompt nhỏ. Phương án này ít lời gọi hơn, nhưng mang lại đúng loại lỗi đã thấy ở M3. **Chủ đề tài chọn**; nên thử cả hai trên cùng một Chương trước khi chạy cả bộ luật.

### B. Hỏi đáp
| Bước | Ai | Việc |
|---|---|---|
| B1 | LLM nhỏ | (tình huống, mệnh đề) → `phi` và dữ kiện, chỉ dùng khái niệm ứng viên do máy lấy (mục 5e) |
| B2 | máy | Chạy s(CASP) với `phi` và `-phi` trên Π_τ |
| B3 | máy | Gán nhãn: `ket_luan_duoc`, `bi_bac`, `chua_du_can_cu`, `khong_tra_loi` (khi phụ thuộc luật lệ bị cô lập hoặc ngoài phạm vi), `loi`; in căn cứ |

### C. Update engine
| Bước | Ai | Việc |
|---|---|---|
| C1 | máy | Nạp văn bản mới qua 2.2–2.4 (giữ) |
| C2 | máy | Lập tập đơn vị có **đầu vào prompt** thay đổi: đơn vị đổi chữ, cộng đơn vị có câu dẫn hay tiêu đề đổi |
| C3 | LLM | Trích lại **chỉ** các đơn vị đó. Đơn vị khác dùng cache cùng khoá |
| C4 | máy | Biên dịch lại Π_τ cho mỗi mốc τ. Mọi liên kết được tính lại ở bước này |
| C5 | máy | Đối chứng: chạy tăng dần và dựng lại từ cache phải ra cùng Π_τ ở mọi mốc. Việc này tất định vì luật lệ là hàm của khoá cache |
| C6 | máy | Hỏi đáp theo τ: chọn luật lệ có phiên bản nguồn hiệu lực tại τ |

Mỗi luật lệ mang mã phiên bản của đơn vị nguồn. Liên kết giữa các đơn vị không nằm trong đầu ra của LLM, nên không có liên kết ẩn kiểu khoá chặn gộp.

## 7. Giao diện chấm với gold kín

Agent chỉ xây phần này, không thấy gold.

**Đầu vào** (`eval_input.jsonl`, chủ đề tài cung cấp):
```json
{"mid": "X-001", "tinh_huong": "<câu hỏi tình huống tiếng Việt>", "menh_de": "<một khẳng định có/không>", "ngay_hoi": null}
```

**Đầu ra** (`eval_pred.jsonl`, hệ thống ghi):
```json
{"mid": "X-001", "nhan": "ket_luan_duoc | bi_bac | chua_du_can_cu | khong_tra_loi | loi", "can_cu": ["BLLD_45-2019.D115.K1.a"], "trace": "traces/qa/X-001.json"}
```

Ví dụ **bịa**, chỉ để thử đường ống, không có trong gold:
- tinh_huong: "Anh B làm việc theo hợp đồng không xác định thời hạn và sắp kết hôn."
- menh_de: "Anh B được nghỉ việc riêng 03 ngày hưởng nguyên lương khi kết hôn."

Mã căn cứ có dạng `BLLD_45-2019.D<điều>[.K<khoản>[.<điểm>]]`, điểm đ viết là `dd`. `ngay_hoi = null` nghĩa là dùng ngày mặc định do chủ đề tài đặt.

## 8. Lộ trình và luật dừng (ngưỡng do chủ đề tài điền trước khi chạy)

| Mốc | Nội dung | Điều kiện qua | Nếu không qua |
|---|---|---|---|
| M0 | `QUY_UOC.md` v1; thẻ cho A, B, C; sửa `ap_dung`; giao diện chấm. Không gọi LLM | Chủ đề tài duyệt | Sửa thẻ |
| M1 | A trên **một Chương** (đề xuất Chương III, hợp đồng lao động), chạy 3 lần; duyệt người 40 luật lệ | Tỉ lệ sai do người đánh dấu ≤ [ĐIỀN]; tỉ lệ cụt ≤ 10% | Phân loại lỗi theo tầng; sửa một vòng; nếu vẫn không qua thì dừng và báo |
| M2 | A trên toàn BLLĐ | Tỉ lệ trượt cổng ≤ [ĐIỀN]; duyệt người 60 luật lệ ngẫu nhiên | Như M1 |
| M3 | B trên gold: chủ đề tài chạy phần dev; phần test chỉ chạy **một lần** | Báo số như nó là, kèm khoảng của 3 lần dựng | Không sửa prompt theo câu sai |
| M4 | C với các ca nghị định thật (ví dụ thay nghị định lương tối thiểu vùng, NĐ 145/2020 cho thời hạn báo trước của ngành đặc thù) | C5 khớp 100%; câu hỏi theo τ đổi đúng chỗ | Lỗi C5 là lỗi tất định: sửa mã, không sửa prompt |

Chấp nhận kết quả xấu ở mỗi mốc. Mục tiêu là số đo trung thực và biết lỗi nằm ở tầng nào, không phải điểm cao.

## 9. Câu hỏi chủ đề tài cần quyết ở M0
1. A2–A3 (chọn mẫu câu và khoảng chữ) hay trích luật lệ có kiểu theo Khoản?
2. Bộ khái niệm: một bộ toàn cục chỉ thêm, hay mỗi Chương một bộ?
3. "Cụ thể thắng chung" và ưu tiên giữa `phai`, `-phai`, `cam`: tiên đề máy, hay mã hoá tay trong quy ước?
4. Ngày mặc định cho câu hỏi không có ngày.
5. Các ngưỡng ở mục 8.

---

## Phụ lục A. Bản nháp `QUY_UOC.md` v0 (chủ đề tài sửa và duyệt)

Nguyên tắc: mỗi đơn vị chỉ mã hoá điều chữ của nó nói. Hệ quả nằm ở Điều khác (ví dụ "trái pháp luật" ở Điều 39) thì mã hoá ở Điều đó.

| Mã | Mẫu câu | Dạng logic | Ví dụ |
|---|---|---|---|
| Q1 | "A có quyền X [khi Z]" | `duoc(A, X) :- Z` | D35.K1: `duoc(A, don_phuong_cham_dut(H)) :- hop_dong(H, A, C)` |
| Q2 | "… nhưng phải Y" / "A phải Y [khi Z]" | `phai(A, Y) :- thuc_hien(A, X), Z` | D35.K1: `phai(A, bao_truoc(H)) :- thuc_hien(A, don_phuong_cham_dut(H)), not ap_dung(d35_k2, …)` |
| Q3 | "Ít nhất N <đơn vị> nếu Z" (dưới câu dẫn Q2) | Mức tối thiểu của nghĩa vụ, số so sánh được | D35.K1.a: `bao_truoc_toi_thieu(H, 45, ngay) :- hop_dong_khong_xac_dinh_thoi_han(H)` |
| Q4 | "… không cần Y trong trường hợp Z" | `-phai(A, Y) :- Z` | D35.K2.d: `-phai(A, bao_truoc(H)) :- bi_quay_roi_tinh_duc(A)` |
| Q5 | "A không được X" / "cấm X" | `cam(A, X) :- Z` | D37 |
| Q6 | "trừ trường hợp quy định tại W" | `not ap_dung(w, <biến tình huống>)` | D35.K2.a |
| Q7 | "Đối với [nhóm riêng] thì … theo quy định của Chính phủ" | Điều khoản giao. Các luật lệ chung thêm `not <nhóm riêng>`; nội dung lấy từ văn bản lấp | D35.K1.d: thêm `not nganh_nghe_dac_thu(H)` vào K1.a–c |
| Q8 | Định nghĩa ("X là …") | Khái niệm `ket_luan` hoặc `khong_quy_tac` | D3 |
| Q9 | Câu dẫn thuần, chỉ giới thiệu danh sách | `khong_quy_tac`; nội dung của nó đi vào luật lệ của các điểm con | |

Gặp mẫu câu không có trong bảng: đánh dấu `chua_co_quy_uoc`, không tự mã hoá.
