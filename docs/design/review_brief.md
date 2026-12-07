# Bản giao cho phiên review cuối (fable) và lập kế hoạch chi tiết

Soạn 07/12/2026, nhánh `quy_uoc_v3` (HEAD 5380810 lúc soạn). Đây là bản giao cho phiên review; `[v2]` đã bổ sung vòng 2 (mục V và Phụ lục R, soạn trên HEAD c48bf0a); chỉ tóm tắt và trỏ tới nguồn, không thay `docs/status.md` (trạng thái) hay `docs/decisions.md` (quyết định). Khi hai nơi lệch nhau thì theo mã, đĩa, rồi `decisions.md` Phần 0, rồi A105 (mục này).

Nhãn: `[ĐÃ CHẠY]` có lệnh/file, `[ĐỌC MÃ]`, `[ĐỌC CỦA AGENT]` người đọc là agent, `[ĐỀ XUẤT]`, `[CHƯA ĐO]`, `[CHỦ ĐỀ TÀI]` lời của chủ đề tài. Mọi số trên dev là: 110 câu, một bộ nhãn BLLĐ-2019, 1–2 lần chạy, nhiễu ±2, model rẻ `deepseek-v4.1-flash` (tên gửi đi; model thật phía sau không truy được, xem mục 3), dev đã bị nhìn nhiều lần.

File này là tài liệu VIẾT TAY thêm cho phiên review (`[THÊM]`, không thuộc vai nào trong CONTRIBUTING §6); sau phiên review nên gộp vào `status.md` hoặc xoá. `pipeline_redesign.html` cũng viết tay (không có nguồn md), nên sửa nhãn P4 ở A105 là sửa trực tiếp. Thư mục `kltn_pilot_p0` chỉ có trên máy Windows này, ngoài repo.

## V. VÒNG 2 (07/12): đọc mục này trước, rồi mới tới mục 0–11

Mục 0–11 là bản giao vòng 1, giữ nguyên số mục vì bản review vòng 1 trích theo đó; chỗ đã sửa ghi `[v2]`. Bản review vòng 1 (Fable 5.2) chép nguyên văn ở **Phụ lục R** cuối file. Lệch nhau thì theo: mã và đĩa, rồi `decisions.md` Phần 0, rồi A106, rồi mục V.

### V.0 Vòng 2 cần ra gì
1. Trả lời từng câu hỏi của chủ đề tài ở V.4 bằng lời đời thường, ngắn. Đây là phần vòng 1 chưa nhận được.
2. Thiết kế lại phần update engine theo sự thật ở V.2.
3. `[THÊM]` Đối chiếu số pilot (mục 4, 5) với `docs/research/` và `pilot_scripts/`, rồi xét lại phương án A/B/C. Số trên dev không chạy lại được vì cần gold.
4. Sửa kế hoạch K0–K11 theo V.2 và V.3. Chủ đề tài bảo không lấy mốc 15/12 làm giới hạn và chưa nêu hạn nào khác (V.1); `[THÊM]` vẫn xếp theo thứ tự rẻ nhất mà cho nhiều thông tin nhất, và đánh dấu đường tối thiểu.
5. Phiên review không sửa chữ prompt, không đọc hay suy đoán gold, không chạy `--llm live`, không commit.

### V.1 Chủ đề tài chốt thêm sau vòng 1 (`decisions.md` A106; chưa phải Phần 0)
- **Mốc bài báo:** "bỏ qa mốc này đi đừng lấy nó làm giới hạn". `docs/paper_milestones.md` (nộp 15/12) không còn là ràng buộc; file đó còn dựa trên chuỗi cũ và bộ 34 câu đã bỏ.
- **Vòng 2:** "cần, bổ sung mọi thứ cho t, viết file check sao cho đủ".
- **NĐ 38/2022:** "là t chủ động bỏ ra để test update engine đó." Việc kho thiếu nó là CÓ CHỦ Ý. Đề nghị "bổ sung NĐ 38/2022" ở câu 4 của review vòng 1, và đề xuất tương tự của agent, đều rút. `[THÊM]` Coi văn bản này như heldout: không tìm, không đọc, không đưa nội dung vào repo cho tới lúc đo.
  - Cái mất: tới lúc nạp, kho sai với câu hỏi lương tối thiểu kể từ khi NĐ 38/2022 có hiệu lực, và NĐ 90/2019 chồng NĐ 74/2024 từ 01/7/2024. Mọi phép đo lọc ngày hay truy hồi trước đó phải loại hoặc gắn cờ chủ đề lương tối thiểu.
- **ĐỔI cùng ngày (A107):** "thôi đổi ý rồi, nạp luôn đi, KB đánh version là được, để biết được là update engine có tác dụng". NĐ 38/2022 sẽ được nạp bằng cách dựng lại cả kho; lúc soạn CHƯA nạp (chờ file). Dòng "coi như heldout" ở trên không còn hiệu lực. Kỳ vọng ghi trước ở A107.
- **Luật 71/2025 và NĐ 371/2026** cũng không có trong kho; chủ đề tài CHƯA nói có chủ ý hay không. Đừng suy từ câu trả lời về NĐ 38.

### V.2 Update engine: mã hiện chưa nạp tăng dần được
- `[ĐỌC MÃ src/versions.py:180-183, 207-227]` Mỗi lần chạy tạo kho rỗng, đọc cả manifest, sắp văn bản theo (ngày hiệu lực, ngày ban hành, mã), rồi áp từng sự kiện. `--until` chỉ cắt đuôi. Không có đường đọc lại kho cũ để nạp thêm.
- `[ĐỌC MÃ, grep trong src/]` "Quan hệ chờ đích" chỉ được ghi ra `pending_links.jsonl`; không thấy chỗ nào đọc lại để nối khi đích xuất hiện.
- `[ĐỌC MÃ src/versions.py:120-138, chưa chạy]` `new_version` nối vào phiên bản cuối cùng đã thêm. Áp muộn một sự kiện có ngày sớm hơn nhiều khả năng cho khoảng hiệu lực sai.
- **Hệ quả cho K2 của vòng 1:** bỏ-một-văn-bản và hoán vị thứ tự nạp sẽ khớp theo cấu tạo, hoặc không diễn đạt được. K2 chưa chứng minh gì cho tới khi có đường "áp một sự kiện lên kho đã có".
- **Ca NĐ 38/2022 là ca "đến muộn":** ngày hiệu lực thuộc 2022, nạp khi kho đã tới 2026. Móc nối đã có: `ND_74-2024.D5.K2` đang chờ đích `38/2022/NĐ-CP` (thay thế, từ 01/7/2024) `[ĐÃ CHẠY pending_links.jsonl]`.
- Chỉ thêm một dòng manifest rồi dựng lại thì văn bản được sắp đúng chỗ theo ngày: đó là thử đọc chỉ thị trên văn bản chưa thấy, KHÔNG phải thử cập nhật tăng dần. Ngoài ra còn các bước 1.1, 1.2, 2.2 chạy trên văn bản mới (2.2 có LLM nên cache sẽ hụt); tôi chưa đọc `directives.Context.build` nên chưa biết 2.3–2.4 cần gì từ chúng.
- `[THÊM]` Câu hỏi cho vòng 2: "nạp tăng dần" được định nghĩa thế nào; phải viết mã gì; kỳ vọng nào ghi TRƯỚC khi mở NĐ 38 (AGENT_RULES 6.1), ví dụ: quan hệ chờ được nối, đơn vị của NĐ 90 được đóng (suy từ ghi chú manifest, có thể sai nếu chỉ thay một phần), kết quả nạp thêm bằng dựng lại; mã có phải đóng băng trước khi mở văn bản không (ca này chỉ dùng được một lần). `A107`: NĐ 38 sẽ nạp bằng dựng lại, trước khi có đường nạp thêm; việc còn lại cho vòng 2 là thiết kế đường đó và cách thử.

### V.3 Kiểm bản review vòng 1 (agent, 07/12; cùng họ model, không phải kiểm độc lập)
Mã: T = "Tóm tắt một trang"; P = gạch đầu dòng mục 1.2; M = mục 2; Đ = mục 5; K = mục 6 của Phụ lục R. "Ý kiến" nghĩa là chưa kiểm được bằng mã hay đĩa.

| Điểm | Kết quả | Nhãn, bằng chứng |
|---|---|---|
| T1 kho phiên bản đã có | Đúng: 9.217 đơn vị, 9.346 phiên bản, 260 cạnh. Vòng 1 có kể 2.2–2.4 ở mục 2 nhưng mục 4 và P1 viết như việc mới | `[ĐÃ CHẠY]` `docs/run_reports/versions/versions_report.txt` |
| T2 update engine không có cổng | Đúng. Yêu cầu khớp 100% đã có ở `PIPELINE_REVIEW` (C5, M4), bị rơi khỏi bảng G | `[ĐỌC TÀI LIỆU]` |
| T3 NĐ 90/2019 không bị đóng | Đúng: 123 đơn vị `effective_to` rỗng; NĐ 74/2024 có 27 đơn vị mở từ 01/7/2024. Nay là trạng thái "trước khi nạp" có chủ ý (V.1) | `[ĐÃ CHẠY]` `data/processed/versions/versions.jsonl` |
| T4 phương án C | Ý kiến. Độ dày: xem K7 | |
| T5 bốn ngưỡng vô nghĩa | Ý kiến, chưa kiểm | |
| T6 trích mỗi Điều 8 trường trái QD-005 | Đúng với chữ của mục 4; mục 10b sót | `[ĐỌC TÀI LIỆU]` |
| T7 giấu nhãn vô ích khi Claude soạn gold | Ý kiến | |
| T8 sáu việc chủ đề tài phải tự làm | Chờ chủ đề tài; xem lời chủ đề tài ở V.4 | |
| P1 bản ghi quy phạm chưa chứng minh giúp RAG | Đúng là chưa có phép đo trong mục 5 | `[ĐỌC TÀI LIỆU]` |
| P2 G4 kiểm hiệu lực là thừa | Ý kiến | |
| P3 G4 không bắt trích đúng chữ sai Điều | Ý kiến | |
| P4 nhánh đối chiếu là LLM xếp độ tin LLM | Ý kiến | |
| P5 một câu có nhiều ngày | Ý kiến | |
| P6 không có cổng cho bước xác định ngày | Đúng với bảng mục 10 | `[ĐỌC TÀI LIỆU]` |
| P7 mỗi Điều một lời gọi | Như T6 | |
| P8 độ phủ p10 46% nghĩa là có thể sót quy phạm | Ý kiến; số lấy từ mục 5, chưa kiểm lại | |
| M1 coi kho phiên bản là việc sẽ làm | Như T1 | |
| M2 lỗ chuỗi; Luật 71/2025 không có | Đúng: manifest không có dòng cho Luật 71/2025, chỉ có VBHN 125. NĐ 38: xem V.1 | `[ĐÃ CHẠY]` `manifest.csv` |
| M3 loại NĐ 90, 28 vì "theo BLLĐ 2012" có thể quá tay | Chờ chủ đề tài (chuyện dùng làm cặp tối thiểu trong gold). Riêng NĐ 90/2019 phải ở lại kho: nó là văn bản bị NĐ 38/2022 thay trong ca thử của chủ đề tài (V.1). | |
| M4 thay đổi ít và lệch chủ đề | Số khớp: NĐ 70 chạm 34, NĐ 219 chạm 95, đóng 739 và 972, BLLĐ thêm 1 đơn vị | `[ĐÃ CHẠY]` versions_report |
| M5 không nối đơn vị cũ–mới qua nghị định thay thế | Đúng: chỉ có 13 cạnh `replaces` mức đơn vị, từ NĐ 70 sang NĐ 152; 28→12→283 chỉ ở mức văn bản | `[ĐÃ CHẠY]` `version_edges.jsonl` |
| M6 người gán thứ hai qua ckey không chứng minh được | Ý kiến | |
| M7 ckey không tái lập | Ý kiến; chủ đề tài đã nói không cần cảnh báo ckey | |
| M8 chặn gọi live chỉ bằng ghi chú | Đúng: `build_client(d, "live", ...)` đặt cứng | `[ĐỌC MÃ src/sandbox_api.py:326]` |
| M9 thử phản thực sinh máy | Ý kiến | |
| M10 chạy lại nền trên dev cũ ít thông tin | Ý kiến | |
| M11 53 file cache chưa theo dõi | Máy Windows này không có file chưa theo dõi nào trong `data/llm_cache`; chưa rõ 53 file ở đâu | `[ĐÃ CHẠY git status]` |
| Đ1 bỏ hết người khỏi thước đo | Chờ chủ đề tài (V.4) | |
| Đ2 chưa hỏi người hướng dẫn | Chủ đề tài đã trả lời "chưa, cứ làm đi" (V.4, Q9) | |
| Đ3 một tuyến ckey | Chờ chủ đề tài | |
| Đ4 chưa có hạn nộp | Có `paper_milestones.md` (15/12) mà vòng 1 sót; chủ đề tài bỏ mốc (V.1) | `[ĐỌC TÀI LIỆU]` |
| K0 gỡ chặn quản trị | Việc đang bị luật chặn: agent soạn hay chấm gold (QD-009, AGENT_RULES 8, `.claude/CLAUDE.md`); trích mỗi Điều và bỏ mẫu câu (QD-005, 011, 012, 020; đóng băng 1.6–1.9 ở A78, A80, A82, A83); sửa prompt, `--llm live` | `[ĐỌC TÀI LIỆU]` |
| K1 điều tra kho | Cổng tổng khớp số trên đĩa. Chưa đếm "ca lọc khoảng xử lý sai" mà K7 cần | |
| K2 đối chứng cập nhật | Không chạy được như đã viết (V.2) | `[ĐỌC MÃ]` |
| K3 chấm lại nền | Đụng QD-009; A90–A94, A98 có ủy quyền một lần cho dev, chưa xét còn hiệu lực không | |
| K4 chẩn đoán nhiễm nguồn | Chưa kiểm | |
| K5 chỉ mục lọc ngày | Cổng "lọc và không lọc y hệt" sẽ trượt trên mã đúng nếu kho chỉ-BLLĐ gồm khoản 8a Điều 154 (có từ 01/01/2026) | `[ĐÃ CHẠY versions.jsonl]` |
| K6 cổng trích dẫn | Chưa kiểm | |
| K7 lớp áp dụng s(CASP) | Dừng khi dưới 10 ca nhưng không bước nào đếm số ca đó. 10 file dưới luật có chữ "chuyển tiếp", chỉ 6 có Điều mang tiêu đề chuyển tiếp (NĐ 12 Đ63, NĐ 135 Đ7, NĐ 219 Đ34, NĐ 28 Đ57, NĐ 283 Đ67, NQ 66.16 Đ18); 4 file còn lại chưa đọc | `[ĐÃ CHẠY git grep]` |
| K8 gold mới | Bị chặn như ở K0 | |
| K9 thử hai cách trích | Bị chặn như ở K0 | |
| K10 phản thực | Cần K9 | |
| K11 đóng băng và test | Bảng có nấc "thêm bản ghi quy phạm" cần K9, mà K9 không thuộc đường tối thiểu | `[ĐỌC TÀI LIỆU]` |

Mục 3 (bảng ngưỡng thay thế) và mục 4 (trả lời mục 11) của Phụ lục R: ý kiến, chưa kiểm; ngưỡng vẫn CHƯA đóng băng.

### V.4 Câu hỏi và lo ngại của chủ đề tài, nguyên văn (06/12 tối)
Vòng 1 chỉ chuyển một phần thành mục 11. Lỗi chính tả giữ nguyên.

- "1. Nếu từ bỏ c(sasp) thì đề tài còn suy luận tất định không?"
- "2. tính neuron symbolic của đề tài sẽ còn gì? Đặc biệt là tính symbolic"
- "3. pipeline mới dùng gì để giải quyết các vấn đề của 2 đợt pipeline trước?"
- "4. từ vựng cần người duyệt là sao? t sẽ đọc hàng ngàn khái niệm và duyệt xem có phải khái niệm rác không à?"
- "5. t đồng ý với việc dùng RAG"
- Q1: "đồng ý dùng rag, nhưng t chưa hiểu khi có câu hỏiv ào thì khi nào dùng rag khi nào dùng suy luận tất định?"
- Q2: "đồng ý, bộ gold này cũng đang có vấn đề trong thiết kế"
- Q3: "từ vựng là khái niệm sẽ dùng chung ở trên à? việc t duyệt sẽ giúp đỡ rác nhưng lỡ t duyệt ngu gây mất nghĩ thì sap"
- Q4: "suy luận nhiều bước là gì? l;à suy luận khả huỷ hả, bỏ đi thì đề tài mất khả năng trả lời caua hỏi ngoại lệ lồng nhau sao?"
- Q5: "VBPL cập nhật theo năm mà, cần gì cứ vinh vào cái BLLĐ 2012 vậy, dùng hẳn 2019 đi, sắp tới chắc chắn có VBHD cập nhật luật này, tình trạng nghị định gần đây cũng cho thấy rõ điều đó"
- Q6: "nạp cũng được, nhưng chắc chừa 1 2 văn bản nghị định 2027 để test vụ nạp sau này", rồi nói rõ "ý t là sẽ có 1 số vb nđ áp dung trog 2027"
- Q7: "dùng agent độc lập gán đi, nó gán còn chính xác hơn t gán thủ công"
- Q9: "chưa, cứ làm đi, t sẽ nộp lại cho người hướng dẫn chấm mà"
- Q10: "đọc qa mấy cái ngưỡng không hiểu gì hết, nên thôi theo đề xuất đi"
- "từ từ, t còn 1 thắc mắc, sao k để bộ suy luận casp giải trước nếu kiểm tra có sai thì mới dùng rag? nếu dùng rag luôn từ đầu thì k kiểm chứng được câu trả lời rồi nhỉ?" Về đề xuất "s(CASP) là người kiểm của RAG" chủ đề tài đáp: "t chưa chắc hãy hỏi fable".
- "không test tay nữa". Về cách chạy baseline P0 mà không đọc gold: "để fable luôn".
- Điều 58 Luật 64/2025/QH15, bản chủ đề tài dán (chưa đối chiếu bản gốc):
  > Điều 58. Áp dụng văn bản quy phạm pháp luật
  >
  > 1. Văn bản quy phạm pháp luật được áp dụng từ thời điểm bắt đầu có hiệu lực.
  >
  > 2. Văn bản quy phạm pháp luật được áp dụng đối với hành vi, sự kiện xảy ra tại thời điểm mà văn bản đó đang có hiệu lực. Trường hợp văn bản quy phạm pháp luật có quy định hiệu lực trở về trước thì áp dụng theo quy định đó.
  >
  > 3. Trường hợp các văn bản quy phạm pháp luật có quy định khác nhau về cùng một vấn đề thì áp dụng văn bản có hiệu lực pháp lý cao hơn.
  >
  > 4. Trường hợp các văn bản quy phạm pháp luật do cùng một cơ quan ban hành có quy định khác nhau về cùng một vấn đề thì áp dụng quy định của văn bản quy phạm pháp luật ban hành sau.
  >
  > 5. Việc áp dụng văn bản quy phạm pháp luật trong nước không được cản trở việc thực hiện điều ước quốc tế mà nước Cộng hòa xã hội chủ nghĩa Việt Nam là thành viên. Trường hợp văn bản quy phạm pháp luật trong nước và điều ước quốc tế mà nước Cộng hòa xã hội chủ nghĩa Việt Nam là thành viên có quy định khác nhau về cùng một vấn đề thì áp dụng quy định của điều ước quốc tế đó, trừ Hiến pháp.
  >
  > 6. Việc áp dụng pháp luật khác với quy định tại các khoản 1, 2, 3, 4 và 5 Điều này do Quốc hội quy định.
- Các câu còn lại tối 06/12 (đổi model, ckey là bên thứ ba, không hỏi lại hạn mức) đã nằm ở mục 9.

### V.5 Bản giao vòng 1 đã sót gì
1. `docs/paper_milestones.md` (nộp 15/12).
2. `docs/research/` không nằm trong danh sách đọc.
3. Không nói rõ kho phiên bản đã có.
4. Mục 10b sót xung đột QD-005; bảng mục 10 sót cổng update engine.
5. Nêu thiếu NĐ 38/2022 nhưng không nói kho đang giữ NĐ 90/2019 còn hiệu lực.
6. Không chép các câu hỏi của chủ đề tài (V.4).
7. Không nhắc `data/eval_dev/` còn bộ 34 câu và gold lát cũ (đã bỏ, KHÔNG mở).

### V.6 Danh sách đọc (mọi file được git theo dõi đều rơi vào một dòng)
**Đọc:**
| File | Vì sao |
|---|---|
| `README.md`, `CONTRIBUTING.md` | tổng quan, quy tắc |
| `.claude/*` | luật cứng, quy ước mẫu câu, sổ lỗi |
| `docs/status.md` | dòng 1–132; phần sau là lịch sử |
| `docs/decisions.md` | Phần 0 và chỉ mục V.7 |
| `docs/design/review_brief.md`, `docs/design/pipeline_redesign.html` | bản giao, sơ đồ thiết kế đề xuất |
| `docs/design/pipeline_design.md`, `docs/design/steps_1_1_to_1_5.md`, `docs/reference/directive_types.md` | mô hình dữ liệu, các bước máy, loại chỉ thị |
| `docs/overview.md` | có ví dụ cập nhật "NĐ giả 2027" (khoảng dòng 400–510); phần chuỗi cũ là lịch sử |
| `docs/llm_config.md` | model, tuyến |
| `docs/run_reports/versions/*` | số của kho phiên bản |
| `docs/research/reports/KB luật lai RAG symbolic.md`, `docs/research/research_notes/KB luật lai RAG symbolic/*` (gồm `pilot_scripts/`), `docs/research/post_mortem/*` | bằng chứng cho thiết kế đề xuất |

**Đọc nếu cần:**
| File | Vì sao |
|---|---|
| `docs/design/concept_selection.md`, `pattern_selection.md`, `question_answering.md`, `rule_assembly.md`, `scasp_compile.md`, `typed_rules.md` | thẻ của chuỗi hiện tại |
| `docs/reference/method.md`, `labor_code_survey.md`, `docs/roadmap.md` | một phần lỗi thời |
| `docs/research/findings/*`, `docs/research/proposal.md` (đã bị thay), hai báo cáo và hai thư mục ghi chú còn lại trong `docs/research/` | nghiên cứu trước |
| `PAPER_02/03/04`, `paper.tex`, `docs/HuongDan_VietLai_S3_S4.md`, `method_writing_guide.md`, `DRAFT_PAPER_METHODS_LATEX.pdf` | bài của nhóm, bản thảo |
| `docs/run_reports/*` còn lại, `src/*`, `tests/*`, `utils/*`, `data/raw/labor/*`, `data/subsets/*` | mã, dữ liệu, báo cáo |

**Bỏ qua:**
| File | Vì sao |
|---|---|
| `docs/paper_milestones.md` | mốc đã bỏ (A106) |
| `main.tex`, `samplepaper.tex`, `Scientific Paper Writing Cookbook*.md` | khuôn và hướng dẫn viết |
| `graphify-out/*`, `data/llm_cache/*`, `.gitignore`, `.gitattributes` | do công cụ sinh, cache, cấu hình git |
| `reference/teammate_y/*` | Bộ luật Dân sự bản tiếng Anh, chưa tích hợp |

**Không được mở:** `data/eval_dev/*` (đã bỏ, AGENT_RULES 9); gold và heldout ngoài repo; nhánh của đồng đội (có thể chứa dữ liệu đo).

### V.7 Chỉ mục `decisions.md` (A1–A64 là lịch sử, A65)
| Chủ đề | Mục |
|---|---|
| Luật làm việc, phạm vi, gỡ chuỗi cũ | A65, A66, A67, A69, A71 |
| Bước 1.1 | A68 |
| Bước 1.6 | A70, A72–A79 |
| Bước 1.7, 1.8, 1.9 | A80; A81, A82; A83, A84 |
| Hỏi đáp B1–B3 | A85–A89 |
| Gold, chấm, ủy quyền | A90–A94, A97, A98 |
| Chẩn đoán và sửa trên dev | A95, A96, A99, A100 (A101, A102 là gạch đầu dòng ngay trong mục A100) |
| Thiết kế lại | A103 (một phần bị đính chính), A104, A105, A106 |

## 0. Phiên review cần làm gì
1. Phản biện thiết kế ở mục 4 và các quyết định ở mục 5, kể cả chỗ chủ đề tài đã chốt (luật dự án: không chiều ý, nêu cái mất).
2. Chỉ ra điều tôi (agent) có thể đã hiểu sai hoặc bỏ sót, nhất là ở mục 3 (lỗi đã mắc) và mục 8 (chưa chắc).
3. Lập **kế hoạch chi tiết để một agent Sonnet chạy từng bước** (chủ đề tài chạy phần cần gold): mỗi bước theo khuôn thẻ `AGENT_RULES.md` mục 3 (đầu vào, đầu ra, ai làm, cổng, khi trượt, số đo, không làm), thứ tự, lệnh, điểm dừng cần advisor, điểm cần chủ đề tài duyệt, ngưỡng ghi TRƯỚC khi chạy.
4. Phiên review không được làm: sửa chữ prompt, đọc hay suy đoán gold, chạy `--llm live` trên pipeline, commit.

`[v2]` Danh sách đọc đầy đủ ở mục V.6 (vòng 1 sót `docs/research/`).

## 1. Đề tài và điều phải chứng minh
- Luận văn (QD-001/002, `PIPELINE_REVIEW.md` §1): (1) dựng KB từ BLLĐ 45/2019 kết hợp neural (LLM trích) và symbolic (s(CASP)); (2) update engine: nạp văn bản hướng dẫn mới thì KB cập nhật theo ngày hiệu lực, kết quả phải giống dựng lại từ đầu; (3) LLM chỉ là công cụ, kiến trúc không phụ thuộc một model.
- `[CHỦ ĐỀ TÀI]` (A104): s(CASP) là kỳ vọng của chủ đề tài, không phải của thầy; "nếu không hợp bài toán thì đừng ép"; không cần thắng LLM, chỉ cần ngang; BLLĐ 2012 ngoài đề tài; gold do agent soạn, chủ đề tài duyệt; người hướng dẫn chấm sau.
- Hai bài chung nền của nhóm (PAPER_02/03/04) và hai bài cập nhật tri thức (KSE 2024, SN CS 2025, CHƯA đọc): xem `pipeline_redesign.html` §5 và ghi chú ở `docs/research/research_notes/KB luật lai RAG symbolic/`.

## 2. Pipeline hiện tại và vì sao hỏng
Chuỗi (`docs/status.md`, `docs/design/`): 1.1 parse, 1.2 tham chiếu chéo, 1.3 uỷ quyền, 1.4 loại Điều, 1.5 ngoại lệ (tất định, giữ, chưa đo lại); 1.6 chọn mẫu câu (LLM chọn một trong Q1–Q12/`khac` + khoảng chữ, `QUY_UOC.md`); 1.7 chọn khái niệm (gộp bằng LLM); 1.8 lắp luật; 1.9 biên dịch s(CASP); B1 dịch câu hỏi, B2 chạy s(CASP), B3 gán nhãn; 2.2–2.4 phiên bản theo ngày.

Số của chuỗi hiện tại, dev 110: đúng nhãn **12** (có căn cứ 12/110 = 10,9%; nhãn+Điều 8); trả lời 33–41 câu; ba lần chạy KB QUY_UOC v3 cùng 13/13/13 `[ĐÃ CHẠY]` (A101). QUY_UOC v3 làm sạch mệnh đề nhưng điểm đầu-cuối không đổi ngoài nhiễu.

Bốn lỗi chồng nhau (A100–A102, `[ĐÃ CHẠY]` đếm máy + `[ĐỌC CỦA AGENT]` ba người đọc Opus, đồng ý 82,7%, kappa 0,78; đó là đồng ý, không phải đúng):
1. Ép một đơn vị vào một mẫu làm mất ý: 1.6 làm mất 18 câu, làm sai 11.
2. Khái niệm là đoạn chữ thô: 93% atom chỉ ở 1 Điều, 45% có dấu hiệu rác, gộp LLM ước 66 đúng/190 sai trên 256 cặp (mẫu 48 dòng).
3. Luật vỡ khi lắp: 106/591 luật đứt hoặc cô lập.
4. B1 khớp đầu (op, A, X) chính xác: 28 câu có A hoặc X đúng nhưng đầu lệch. Nới khớp: đúng có căn cứ 12→15 nhưng câu trả lời sai 23→44.
Vá từng chỗ không nhấc điểm (xác suất qua cả chuỗi là tích). Chủ đề tài chốt 06/12: dựng lại, không vá KB cũ.

P4 (một thành phần ở B2) = **hoàn tất phủ định** kiểu thế giới đóng (điều kiện không được nêu thì coi là không thoả; `decisions.md:1226`). KHÔNG phải "suy luận nhiều bước" (nhãn đó trong `pipeline_redesign.html` ghi sai, đã sửa ở A105). Trên KB cũ P4 trả lời 12 câu, đúng nhãn 4, đúng lý do 1; tắt P4 thì đúng nghiêm 17→13 (`decisions.md:1248`).

## 3. Lỗi quy trình đã mắc (đừng lặp lại)
- ~30 vòng sửa chuỗi cũ không tiến; thước do LLM soạn và LLM chấm; cổng hình dạng báo như kiểm đúng; omni-prompt; liên kết toàn cục ẩn (`PIPELINE_REVIEW.md` §2).
- Sửa nhiều thứ một vòng, sửa theo câu sai, chỉnh chữ prompt theo kết quả dev (1.6 `chon-mau-4` soạn sau chẩn đoán trên dev, A101; hai bản lời nhắc "cực" ở pilot): trái AGENT_RULES 2.2, 2.3, 8.3.
- 03–04/12: "30 câu gold sai nằm sau lever 'luật không nói X'" và "trần ≈ 50/110" là đọc sai cột của người đọc; đã rút (A100 đính chính).
- 06/12 (A104): "mọi câu dev hỏi ngày 2024–2026" sai (thực 2019–2026); trộn hai bộ nhãn (số "43 ngoài kho" thuộc bộ kia; đúng là 20); "trần 92% nếu cực hoàn hảo" là đếm vòng tròn; hàm dựng văn bản bỏ sót câu dẫn của Điều.
- 07/12 (phiên này, đã bắt kịp): nhãn P4 sai trong HTML; suýt ghi "BLLĐ có sửa đổi" từ so chuỗi 9 Điều (diff mức từ: chỉ 1 Điều đổi nội dung); công cụ shell nuốt một nửa dấu `\` làm hỏng regex bộ chấm trong lúc viết (đã sửa, thử trên chuỗi mẫu).
- Số của model: các script pilot cũ KHÔNG lưu model máy chủ báo (`pilot_scripts/base_llm.py`, hàm `call`), nên các số "deepseek" của pilot không truy lại được model thật; 1.6 có khoá cache mang tên danh nghĩa `deepseek-v4.1-flash` trong khi bản ghi ghi tuyến thật `dungcsnd113/gemini-flash-3.8` (`docs/status.md`, mục 01/12). Máy Windows nhà từng báo lỗi RAM (30/11).
- Dev đã bị nhìn nhiều lần (A95): chỉ là mốc tham chiếu, không phải thước nghiệm thu.

## 4. Thiết kế đề xuất (CHƯA phải Phần 0; sơ đồ ở `pipeline_redesign.html`)
Lõi: **RAG có lọc theo ngày trên kho có phiên bản làm trục; trích quy phạm theo vai làm lớp cấu trúc; cổng tất định; s(CASP) có điều kiện.**

A. Dựng kho: giữ 1.1–1.5; kho đơn vị Điều/Khoản/Điểm có khoảng hiệu lực [từ, đến), không xoá bản cũ; chỉ mục BM25 Điều+Khoản, **bắt buộc lọc theo ngày τ trước khi xếp hạng**; trích quy phạm theo vai (nguồn, loại, chủ thể, hành vi, điều kiện tất cả/một trong, ngoại lệ, cờ đóng, số), một lời gọi mỗi Điều (câu dẫn + mục con cùng lúc), mọi ô là khoảng chữ khớp từng byte; từ vựng đóng nhỏ (vai, đại lượng kèm đơn vị, thuật ngữ Điều 3; sinh tất định, chủ đề tài duyệt; hành động KHÔNG vào từ vựng). Bỏ: mẫu đóng Q1–Q12 làm điểm vào, khái niệm toàn cục, gộp LLM/cosine, LLM kiểm LLM.
B. Hỏi đáp: xác định ngày τ (không rõ thì gắn cờ, không đoán) → truy hồi lọc ngày → **nhánh 1: RAG đọc đơn vị + bản ghi quy phạm, trả nhãn + căn cứ + đoạn trích nguyên văn (đây là nhãn được báo cáo)** → **cổng G4 tất định** (đoạn trích là chuỗi con nguyên văn; đơn vị còn hiệu lực tại τ; số và đơn vị đo khớp văn bản) → nhánh 2 đối chiếu rẻ (đóng sách hoặc diễn đạt khác) chỉ để xếp mức tin cậy → nhánh 3 (có điều kiện) cho câu có số/điều kiện đóng: LLM chọn quy phạm và phán điều kiện bằng lựa chọn đóng, máy tính kết luận/s(CASP) dựng cây chứng minh, **không ghi đè nhãn**.
C. Cập nhật: trích chỉ dẫn sửa đổi (loại, đơn vị đích, ngày hiệu lực; mỗi trường khoảng chữ khớp byte) → không đoán, hàng chờ người nếu không xác định → đóng khoảng cũ, mở bản mới, không xoá → chỉ trích lại tập bị chạm → so với dựng lại toàn bộ (tương đương mới phát hành). `[CHƯA ĐO]`; mã tính tập tác động đã gỡ ở A69.
Vai s(CASP) `[ĐỀ XUẤT agent; chủ đề tài mới hỏi "sao không để s(CASP) giải trước", chưa nhận đề xuất]`: người kiểm của RAG; chỉ được đứng trước ở lớp hẹp (số, ngày, điều kiện đóng) nếu qua G5. Lý do không để s(CASP) trả lời trước rồi RAG dự phòng: lúc chạy không có tín hiệu báo s(CASP) sai (24/41 câu pipeline cũ trả lời sai mà "tự tin", `decisions.md:1228`); cấu hình đó đo được 76–78/110 so với RAG một mình 94.

## 5. Số đo nền (dev 110, một bộ nhãn BLLĐ-2019; phạm vi: chỉ BLLĐ 81, ngoài kho 20, cần văn bản hướng dẫn 9; có căn cứ BLLĐ 91; nhãn sai 59 / đúng 47 / không đủ 4)
| Cấu hình | Nhãn đúng | Nhãn + Điều trích |
|---|---|---|
| Chuỗi symbolic hiện tại | 12 | 8 |
| Luôn đáp "sai" | 59 | — |
| RAG BM25 top-3 Điều | 94–95 | 62–63 |
| LLM đóng sách | 96–97 | 45 |
| Symbolic có cấu trúc trả lời rồi RAG lo phần còn lại | 76–78 | — |

`[ĐÃ CHẠY]` (pilot `docs/research/research_notes/KB luật lai RAG symbolic/pilot_thuc_nghiem.md`, script ở `pilot_scripts/`): truy hồi Điều đủ căn cứ top-3/5/10 = 65/71/75 trên 91 (Khoản top-5 56/91); symbolic có cấu trúc phủ 62–72 câu, đúng 63–69% so với RAG ≈91–92% cùng tập, trích dẫn không thắng RAG; bước chọn cực bất ổn (hai lời nhắc: "không" 56/91 và 14/91, trùng 41/91); trích quy phạm 220 Điều: 220/220 JSON, 817 quy phạm, 97,4% khoảng chữ khớp byte (độ phủ ký tự trung vị 82%, p10 46%), 306 có điều kiện, 155 có số, 37 có ngoại lệ, 44 cờ đóng, **chưa người đọc nghĩa**; sửa đổi giả định n=16 do agent viết: RAG trên văn bản đã sửa 14/16, nhánh cấu trúc 4–10/14 (không dùng kết luận). RAG và đóng sách đồng ý 92/110, đúng 88 (96%); symbolic với RAG đồng ý 39–55% câu, đúng 95–96%.
Cỡ mẫu: n=110 từ khoảng 74 tình huống (chưa đối chiếu trên đĩa): phải bootstrap theo tình huống; McNemar chính xác b=10, c=2 → p=0,039 `[TÍNH TAY]`.
Văn liệu `[ĐỌC TÀI LIỆU]` (phần lớn preprint 2026, có bài chỉ đọc tóm tắt): không có hệ logic nào thắng LLM mạnh ở nhãn đúng/sai luật thành văn; symbolic thắng ở phép tính số và nhiễu loạn; lọc theo ngày một mình đưa kết quả theo ngày từ 24–40% lên 87% (luật Đức), 0% lên 83–87% (thuế Pháp); phiên bản hoá đơn vị luật đã có người làm (de Martim, luatdo); kiểm nạp tăng dần so với dựng lại: chưa thấy công bố (tìm kiếm hạn chế).

## 6. Dữ liệu trên đĩa (`data/raw/labor/manifest.csv`, 18 văn bản)
- BLLĐ 45/2019 (220 Điều) + 17 văn bản ngoài BLLĐ (thư mục `dev` là nhóm tài liệu, KHÔNG phải gold): ND 90/2019, ND 28/2020, ND 135/2020, TT 10/2020, ND 145/2020, ND 152/2020, TT 11/2020, TT 09/2020, ND 12/2022, TT 18/2021, ND 70/2023, TT 19/2023, ND 74/2024, ND 219/2025, VBHN 125/2025 (BLLĐ hợp nhất theo Luật 71/2025, hiệu lực 1/1/2026), NQ 66.16/2026 (hiệu lực 15/4/2026, thời hạn đến 28/02/2027), ND 283/2026 (10/9/2026).
- `[ĐÃ CHẠY]` diff mức từ BLLĐ 2019 và VBHN 125/2025: 9 Điều khác chữ, chỉ **Điều 154 đổi nội dung** (thêm khoản 8a, Luật 71/2025); 42, 73, 125, 143, 217, 219, 220 là định dạng/chú thích/chữ ký; Điều 185 ghi "điều 189" thành "điều 89" (nghi lỗi chép, chưa kết luận). Phần đầu VBHN liệt kê đúng một văn bản sửa đổi, nên trong phạm vi bản hợp nhất ngày 27/8/2025 BLLĐ có 1 mốc; sau ngày đó chưa biết.
- Chuỗi mốc theo ngày: lương tối thiểu 90/2019→(38/2022 KHÔNG có; `[v2]` cố ý giữ ngoài kho, V.1)→74/2024; xử phạt 28/2020→12/2022→283/2026; lao động nước ngoài 152/2020→70/2023→219/2025 (và 371/2026 hiệu lực 15/11/2026, chưa có file). NĐ 90/2019 và NĐ 28/2020 ban hành theo BLLĐ 2012. Nên số mốc "sạch" dùng làm cặp tối thiểu ít hơn số chuỗi.
- Văn bản NĐ áp dụng trong 2027: CHƯA có trên đĩa `[CHỦ ĐỀ TÀI] 07/12`; là ca thử nạp thật khi có. Thử cơ chế trước bằng nạp tuần tự rồi so với dựng lại.
- Điều 58 Luật 64/2025/QH15 (chủ đề tài dán 07/12, chưa đối chiếu bản gốc): khoản 2 áp dụng theo thời điểm hành vi/sự kiện, hồi tố chỉ khi văn bản ghi → τ là ngày sự việc, không phải ngày hỏi; khoản 3 cấp cao hơn thắng; khoản 4 cùng cơ quan thì ban hành sau thắng; khoản 5 điều ước quốc tế (trừ Hiến pháp); khoản 6 ngoại lệ do Quốc hội quy định. Không có "cụ thể thắng chung" (Ω "Specificity" của P04 không có căn cứ ở đây). Thứ bậc các loại văn bản ở điều khác, chưa có. Chưa cài vào mã (QD-013).

## 7. Gold: vấn đề và thiết kế lại
Vấn đề `[ĐÃ CHẠY]` trên dev (test không đọc): chỉ 4 nhãn "không đủ" nên lớp này không đo được; 20 câu ngoài kho gold hầu như gán đúng/sai và đóng sách đúng 16/20 bằng kiến thức đời thường (RAG 11/20); 29/110 câu thuộc thời BLLĐ 2012 nhưng chấm theo nhãn "nếu áp BLLĐ 2019" (nhãn đổi 2 câu, căn cứ đổi 23); ngày hỏi dev 2019–2026 (13/16/19/14/18/21/3/6); 74 tình huống cho 110 câu, 26/30 tình huống lẫn nhãn, một nguồn duy nhất `[chưa đối chiếu trên đĩa]`; chưa có độ đồng thuận gán nhãn nào. Nguồn gold là một trang hỏi đáp công khai: model có thể đã thấy.
Thiết kế lại `[ĐỀ XUẤT agent]`; chủ đề tài mới đồng ý Q2 ("gold đang có vấn đề") và Q7 (agent gán, 4 điều kiện bên dưới), CHƯA duyệt từng mục sau: ba tập con báo riêng (lõi; ranh giới theo ngày; không-đủ/ngoài-kho); gắn nhãn theo cặp (tình huống, τ) kèm mã phiên bản căn cứ, **ghi ngày sự việc** (hoặc ghi rõ ngày hỏi trùng ngày sự việc, theo Điều 58 khoản 2); cặp tối thiểu (hai ngày hai bên mốc), câu "không đổi", câu bẫy; viết đối nghịch ≥30 câu "không đủ căn cứ"; nguồn thứ hai viết từ văn bản luật, không thu thập hỏi đáp pháp luật; căn cứ ở ba mức, chấm tập (precision, recall, F2); bảng nhiều cột; baseline bắt buộc (luôn sai, luôn đúng, chỉ-mệnh-đề, đóng sách, RAG không lọc ngày, RAG lọc ngày, oracle Điều, chỉ symbolic); ≥60 cặp tối thiểu (ước, chưa tính công suất).
Điều kiện `[CHỦ ĐỀ TÀI] 07/12 "ừ"` cho người gán: (1) agent gán chỉ thấy luật + tình huống; (2) người gán thứ hai NGOÀI họ Claude; (3) chủ đề tài tự đọc mọi ca bất đồng + mẫu ngẫu nhiên ca đồng ý; (4) ghi rõ "agent soạn, chủ đề tài duyệt". Đụng AGENT_RULES §8 (agent không đọc gold) và `.claude/CLAUDE.md` ("mọi kiểm nghĩa do chủ đề tài làm"): đổi là quyết định Phần 0, chưa ghi.

## 8. Chưa chắc / rủi ro (để review soi)
- Mọi số baseline: dev đã bị nhìn, 1–2 lần, một model rẻ, tuyến thật không rõ. Kết luận "symbolic thua" có thể đổi với model mạnh hơn.
- Đúng nghĩa của 817 quy phạm; cờ "đóng"; độ phủ p10 46%.
- Trần thật của bước chọn cực `[CHƯA ĐO]` (con số 89–92% đã rút).
- s(CASP) thêm gì ngoài lọc ngày: chưa có bằng chứng; kịch bản âm là kết quả trung thực hợp lệ nếu cổng đóng băng trước và test chạy một lần.
- Tính mới hẹp: chỉ đứng được sau khi gold thiết kế lại; không có cơ sở nói "vượt LLM+RAG" hay "vượt nhóm"; hai bài cập nhật của nhóm chưa đọc; vài điểm số học bất thường trong ba bài (ví dụ ô Loại 1 Bảng 1 PAPER_03 ứng 21,2/22 câu) là câu hỏi cho người hướng dẫn, chưa hỏi `[CHỦ ĐỀ TÀI] 07/12: cứ làm`.
- Đóng sách bị phồng do nhiễu nguồn gold; RAG và đóng sách cùng họ model nên sai tương quan.
- Gold do Claude soạn mà hệ chạy bằng Claude: điểm có thể bị thổi lên; cần nói trong luận văn.
- Đổi sang một model (mục 9) làm yếu bằng chứng cho QD-002 (kiến trúc không phụ thuộc model).
- Tái dựng văn bản hợp nhất bằng LLM sai nhiều (Prior et al., NLLP 2025: khớp tuyệt đối 50,3% sửa đổi một bước, 20,51% nhiều bước) `[ĐỌC TÀI LIỆU]`: lỗi cộng dồn có thật.
- Điều 185 trong VBHN ("89"); BLLĐ sau 27/8/2025 chưa biết có sửa đổi nào.

## 9. Hạ tầng LLM và quyết định model
- `[CHỦ ĐỀ TÀI] 07/12`: ckey đổi sang **`tranhieu13102003/claude-opus-5.5`**, không dùng deepseek nữa; không hỏi lại hạn mức, không cần cảnh báo.
- `[ĐÃ CHẠY]` một lời gọi qua `llm_client._call_ckey` (giao thức Anthropic Messages, `api.base_url = https://api.xah.io`, khoá `CKEY_API_KEY` trong biến môi trường): trả JSON đúng, 43 token vào, 9 ra, 13 VND; máy chủ báo lại đúng id đã gửi (không chứng minh model thật phía sau). Hai id (opus và deepseek) đều được báo lại đúng id đã gửi.
- `[ĐÃ CHẠY]` 07/12 theo lời chủ đề tài "đổi đi": `docs/llm_config.md` đã đổi `api.model = tranhieu13102003/claude-opus-5.5`, kèm ghi chú ckey là dịch vụ trung gian của BÊN THỨ BA, KHÔNG phải API Claude chính thức của Anthropic (ID chỉ là tên tuyến, không chứng minh model thật). `run_all --llm off` rồi `--llm replay` (cùng `--viewer --tests`) đều XONG 12/12, 22 bộ test OK. Đổi model đổi khoá cache: bản ghi cũ của `sandbox_api` (1.6, B1) không trúng với cấu hình mới (1.6 chưa nối `run_all` nên test không chạm); muốn dựng lại KB cũ để so phải dùng cấu hình cũ (git). CẢNH BÁO dựng lại 1.6/B1 cũ từ cache: `pattern_selection.api_model()` đọc thẳng dòng `^api.model` (profile `--llm-run` không áp cho nó) và khoá cache có model, nên với `api.model` mới `xuat` rồi `sandbox_api` sẽ hụt cache cả 954 lô và gọi LIVE Opus. Muốn dựng lại KB cũ phải tạm đặt `api.model = deepseek-v4.1-flash` (lấy từ git, commit trước A105) TRƯỚC `xuat`, rồi trả lại. `[ĐỌC MÃ]` src/pattern_selection.py:692-697; runbook 1.6 chưa chạy lại sau khi đổi. Không dùng `--llm-run ckey` cho việc mới: `ckey.ten.model` và `ckey.hop_cat.model` vẫn là deepseek, `ckey.api.model_du_phong` là tuyến Gemini; profile đó giữ làm lịch sử. Kế hoạch phải kiểm tuyến thật ghi trong trace (`model_bao`, chi phí).
- P0 đã chuẩn bị, ngoài repo: `C:\Users\TusPC\Documents\kltn_pilot_p0\` (`recall.py`, `base_llm.py` đã vá: model từ `PILOT_MODEL`, gold từ `GOLD_DEV_DIR`, lưu `model_bao`; `cham_nen.py` chấm theo bộ nhãn BLLĐ-2019, chỉ in số tổng, đếm bản ghi lỗi). Đã thử đường ống bằng 2 câu tổng hợp; CHƯA chạy trên gold thật (chủ đề tài chạy; nay chủ đề tài nói không test tay nữa). `GOLD_DEV_DIR` cần đúng hai file `dap_an_dev.jsonl`, `chan_doan_dev.jsonl` (gold nằm ngoài repo, trước đây ở máy Mac).
- Phiên review chạy trên MÁY KHÁC (chủ đề tài 07/12): `kltn_pilot_p0` (có đường dẫn tuyệt đối của máy Windows này trong bản vá), gold và khoá `CKEY_API_KEY` không đi theo repo; dùng repo đã push, dựng `data/processed/` lại bằng `run_all --llm off`.
- Luật cứng: không `--llm live` trên pipeline khi chủ đề tài chưa bảo; mọi đầu ra LLM qua cổng máy; không LLM kiểm LLM; đổi chữ prompt đã chạy thì nâng `PROMPT_VERSION`; khoá API chỉ ở biến môi trường; không commit, không `Co-Authored-By`.

## 10. Kế hoạch khung và cổng (bản đời thường; ngưỡng CHƯA đóng băng, Q10)
`[CHỦ ĐỀ TÀI]` Q10 "theo đề xuất" nhưng chủ đề tài nói không hiểu ngưỡng; agent ghi "tạm, chưa đóng băng" và viết lại dưới đây. Phiên review đề xuất ngưỡng cuối; chủ đề tài đọc hiểu rồi mới đóng băng.
| Cổng | Đo gì, nói đời thường | Ngưỡng đề xuất | Hiện tại |
|---|---|---|---|
| G0 | Mọi baseline chấm trên cùng một bộ nhãn, khoảng tin cậy tính theo tình huống (không coi 110 câu là độc lập) | Không kết luận nào dựa trên số tạm | Chưa có bootstrap theo tình huống |
| G1 | Đếm trên đĩa: bao nhiêu câu qua mốc sửa đổi, ngoài kho, rỗng căn cứ, tình huống bị tách dev/test | Có báo cáo đếm | Chưa |
| G2 | Truy hồi có lọc ngày không tệ hơn nền | Không thấp hơn 65/71/75 trên 91 trong nhiễu | Nền có, chưa lọc ngày |
| G3 | Trích quy phạm: chữ có thật (khớp byte), phủ, số mục vào=ra; chủ đề tài đọc 100 quy phạm | 100% khoảng được nhận khớp byte; lỗi nghĩa ≤5/100 | 97,4% chưa vòng sửa; chưa người đọc |
| G4 | Cổng trích dẫn tất định bắt được câu trích sai mà không báo nhầm | Bắt ≥50% câu trích sai; báo nhầm ≤10% câu đúng | Chưa chạy |
| G5 | Nhánh s(CASP) phải hơn đối chiếu rẻ (RAG đồng ý đóng sách: 96% đúng ở độ phủ 84%) | Hơn có ý nghĩa, hoặc nhận là không thêm gì về nhãn | Trượt: 39–55% phủ |
| G6 | Cực đúng/sai ổn định khi đổi cách diễn đạt | Trùng ≥90% qua ≥3 cách | 45% (41/91) |
| G7 | Sửa đổi giả định (đổi số/ngày/ngưỡng) trên câu có số: symbolic so RAG | Chênh cặp có ý nghĩa, cần vài chục câu chủ đề tài viết | n=16 agent viết, không đủ |
| G8 | Gold thời gian mới ≥60 cặp tối thiểu + ≥30 câu "không đủ" | "KB theo ngày" chỉ được nói hơn "RAG lọc ngày" nếu thắng có ý nghĩa ở nhóm lật nhãn; không thì nhận bộ lọc ngày là đủ | Chưa có gold |
| G9 | Test chạy một lần, ngưỡng đóng băng trước | Không chỉnh sau khi nhìn | — |
| GU `[v2]`, từ `PIPELINE_REVIEW` C5/M4 và GU của review vòng 1 | Nạp thêm một văn bản vào kho đã có phải cho cùng kho với dựng lại từ đầu | 100% (theo `PIPELINE_REVIEW` C5, M4) | Chưa có đường nạp thêm (V.2) |
Pha: P0 đo lại + đếm đĩa + chạy lại baseline bằng model mới + bắt đầu soạn gold (G0, G1); P1 truy hồi trên kho phiên bản + cổng trích dẫn (G2, G4; `[v2]` kho phiên bản đã có, xem V.3 T1); P2 trích quy phạm có vòng sửa + chủ đề tài đọc mẫu (G3); P3 gold mới + thử symbolic hẹp (G5–G8); P4 đóng băng, test một lần (G9). Dừng/hạ vai nếu: không câu nào qua mốc (bỏ tuyên bố "theo ngày" ở mức nhãn); G4 bắt <50% hoặc báo nhầm >10% (bỏ tuyên bố giá trị kiểm chứng); G3 lỗi nghĩa >5/100 (chỉ giữ chữ gốc cho RAG); symbolic không vượt G5 và không thắng G7 (hạ xuống vai truy vết, ghi kết quả âm).
Công suất: n=110 chỉ phát hiện chênh cặp cỡ 10 câu; nên đặt cổng "không kém về nhãn + lợi ích cụ thể ở tập con nhắm trúng" (trích dẫn, từ chối, cặp quanh mốc, câu có số).

## 10b. Thiết kế mới đụng Phần 0 và các bước đóng băng ở đâu (chủ đề tài phải gỡ trước khi kế hoạch chạm vào)
- QD-011 đã chọn (a) mẫu câu Q1–Q12 làm điểm vào; thiết kế mới bỏ điểm vào này. QD-012 (bộ khái niệm toàn cục) và QD-020 (`QUY_UOC.md` v1) thành lỗi thời nếu duyệt.
- QD-013 (cụ thể thắng chung / ưu tiên) và QD-015 (ngày mặc định): liên quan Điều 58 khoản 2 (τ là ngày sự việc). QD-014 (cấm thắng được), QD-016 (Chương III trước), QD-017/018/019 (ngưỡng, trần token) cần xét lại.
- 1.6–1.9 đang ĐÓNG BĂNG theo A78, A80, A82, A83 (prompt `chon-mau-4`, `src/pattern_selection.py`, `src/concept_selection.py`...): mọi thay đổi ở mục 4 là quyết định của chủ đề tài và phải ghi `decisions.md`; đổi chữ prompt thì nâng `PROMPT_VERSION`.

- `[v2]` QD-005 (không omni-prompt, ít trường) đụng lời gọi trích "mỗi Điều, 8 trường" ở mục 4.

## 11. Câu hỏi cụ thể cho phiên review
0. So hai thứ tự: "s(CASP) trước, RAG dự phòng" (ý chủ đề tài) và "RAG trước, s(CASP) kiểm" (đề xuất agent). Chủ đề tài muốn được phản biện chỗ này; đừng coi đề xuất agent là đã chốt. Dữ liệu ủng hộ đề xuất: mục 4.
1. Thứ tự P0–P4 và ngưỡng ở mục 10 có đúng và đủ không; ngưỡng nào vô nghĩa với n này?
2. Khung "RAG trục + s(CASP) người kiểm" có đứng được như một luận văn neural-symbolic, hay nên đổi hẳn khung (so sánh có kiểm soát; hay giữ symbolic làm lõi cho lớp hẹp)? Cái mất của mỗi hướng.
3. Một model (Claude) cho mọi việc: gold, trích, trả lời, kiểm. Tương quan và cách giảm với điều kiện (2) ở mục 7; QD-002 chứng minh bằng gì.
4. Update engine: ca thử nào đủ chứng minh "nạp tăng dần == dựng lại" khi chưa có văn bản 2027; thứ tự nạp tuần tự 17 văn bản có hợp lý; lỗ hổng chuỗi (thiếu NĐ 38/2022, NĐ 371/2026). `[v2]` NĐ 38/2022 thiếu là cố ý (V.1, V.2).
5. Gold mới: ai viết, bao nhiêu, kiểm độc lập thế nào khi người gán thứ hai phải ngoài họ Claude và chủ đề tài duyệt; cách giữ test kín khi agent là người soạn (sửa AGENT_RULES §8 thế nào cho an toàn).
6. Từ vựng đóng: ai duyệt gì, mặc định Giữ hay Bỏ, quy mô thật (Điều 3 BLLĐ có 9 khoản; số mục vai và đại lượng chưa đo).
7. Điều 58 (nếu bản dán đúng): cài thế nào, vào bước nào, đo bằng cặp nào.
8. Bước nào tôi nên làm trước để tránh lặp lỗi mục 3: thứ tự rẻ-nhất-có-thông-tin (P0 đếm đĩa trước khi tốn LLM?).
9. Chủ đề tài không muốn tự chạy tay các bước có gold (07/12). Kế hoạch phải cho agent chạy được bước chấm mà không đọc gold: dựa trên cơ chế có sẵn (`KLTN_HELDOUT_DIR`, chế độ `"heldout": true` của `src/sandbox_api.py`, bộ chấm chỉ in số tổng; A85–A88), và nói rõ phần nào vẫn bắt buộc chủ đề tài làm.

---

## Phụ lục R. Bản review vòng 1 (Fable 5.2), chép nguyên văn

Chữ của phiên review, không sửa. Kết quả kiểm ở mục V.3. Các tiêu đề bên dưới là của bản review.

<!-- BAT DAU PHU LUC R -->
# Phản biện thiết kế A105 và kế hoạch chạy từng bước

Phiên review theo `docs/design/review_brief.md` (commit `c48bf0a`, nhánh `quy_uoc_v3`), 07/12/2026, model Fable 5.2.
File này chưa commit, nằm ngoài nhánh `quy_uoc_v3` (để ở gốc working tree `main`). Sau khi đọc nên gộp vào `docs/status.md` hoặc xoá.

Nhãn: `[ĐỌC MÃ]` kèm file:dòng; `[ĐỌC BÁO CÁO]` số lấy từ file do mã sinh trong repo; `[ĐỌC TÀI LIỆU]` lấy từ tài liệu viết tay trong repo, tôi không kiểm lại; `[TÍNH TAY]`; `[ĐỀ XUẤT]`; `[CHƯA ĐO]`; `[TRÍ NHỚ]` kiến thức của tôi, phải đối chiếu văn bản gốc.

## Phiên này đã làm gì và không làm gì

- Đã đọc: `README.md`, `.claude/AGENT_RULES.md`, `.claude/PIPELINE_REVIEW.md`, `docs/status.md` (3 mục đầu), `docs/design/pipeline_redesign.html` (bản bỏ thẻ HTML), `docs/decisions.md` Phần 0 và A85–A89, A100–A105, `review_brief.md`, `data/raw/labor/manifest.csv`, `docs/run_reports/versions/versions_report.txt`, diff của commit.
- Không làm: không chạy mã, không chạy test, không gọi LLM, không sửa prompt, không commit, không mở gold. Không đọc `docs/research/` (báo cáo, ghi chú, `pilot_scripts/`), nên mọi số pilot bên dưới là `[ĐỌC TÀI LIỆU]`.
- Người review cũng là một model họ Claude, giống agent soạn thiết kế. Đây không phải phản biện độc lập về họ model.
- Trong repo có `data/eval_dev/blld_questions.json` và `data/eval_dev/typed_rules_gold/` (tôi chỉ thấy tên file, không mở). Theo tên thì đây là bộ 34 câu và gold lát 8 Điều đã bỏ (AGENT_RULES §9), nhưng bản giao không nói. Nên ghi rõ trong bản giao để phiên sau không mở nhầm.

## Tóm tắt một trang

1. **Kho có phiên bản đã có sẵn, không phải việc mới của P1.** `versions_report.txt` ghi 9.217 đơn vị, 9.346 phiên bản, 260 cạnh cập nhật trên đủ 18 văn bản, kèm 15 mốc kiểm đạt `[ĐỌC BÁO CÁO]`. Việc mới của P1 chỉ là chỉ mục lọc ngày và cổng trích dẫn.
2. **Tuyên bố (2) của luận văn (update engine) không có cổng nào trong G0–G9.** Đây là phần tất định, không cần gold, không phụ thuộc model, và là phần dễ bảo vệ nhất. Tôi đề nghị đưa nó lên đầu, trước mọi lời gọi LLM.
3. **Kho hiện có một lỗ làm sai hiệu lực theo ngày.** NĐ 74/2024 "đóng 0" đơn vị và không có sự kiện nào đóng NĐ 90/2019 `[ĐỌC BÁO CÁO]`. Tôi suy ra: từ 01/7/2022 trở đi kho vẫn coi mức lương tối thiểu của NĐ 90/2019 là còn hiệu lực. Lọc ngày trên kho này sẽ trả mức lương cũ cho câu hỏi năm 2023 và trả hai nghị định cùng lúc cho câu hỏi năm 2025. Cần kiểm trên đầu ra `versions/` trước khi dựng chỉ mục.
4. **Thứ tự s(CASP) và RAG: tôi đề nghị phương án thứ ba.** s(CASP) đứng trước, nhưng chỉ để quyết "văn bản nào, phiên bản nào áp dụng cho sự việc này" (Điều 58, điều khoản chuyển tiếp, hiệu lực có điều kiện). RAG đọc phần đã chọn rồi trả lời. Lý do ở mục 1.
5. **Bốn ngưỡng vô nghĩa hoặc không đo được với thiết kế hiện tại:** G2 (lọc ngày không đổi gì trên dev), G4 (mẫu số gần bằng 0 với model mạnh), G6 (đo nhầm thứ), G8 (hai vế so sánh là một). G5 và G7 thiếu công suất. Chi tiết và bản thay ở mục 3.
6. **Lời gọi trích "mỗi Điều, 8 trường" trái QD-005 và AGENT_RULES 4.1, 4.2.** Mục 10b của bản giao không liệt kê xung đột này.
7. **Gold do Claude soạn thì giấu nhãn với agent Claude không có tác dụng.** Cùng model, cùng văn bản luật, agent dựng hệ tự suy lại được nhãn. Phải niêm cả câu hỏi test tới lúc chạy một lần trên commit đã đóng băng.
8. **Kế hoạch này cần chủ đề tài tự làm ít nhất 6 việc đọc và duyệt** (mục 5). Việc nào không làm thì tuyên bố tương ứng phải bỏ; không có cách cho agent làm thay.

## 1. Phản biện thiết kế (mục 4 của bản giao)

### 1.1 Thứ tự s(CASP) và RAG (câu 0)

Bằng chứng cho "RAG trước" yếu hơn bản giao trình bày, nhưng kết luận "không để nhánh symbolic của pilot trả lời trước" vẫn đứng.

- Số 76–78 so với 94 đo một nhánh do agent dựng trong pilot, trong đó LLM chọn quy phạm và phán điều kiện, máy kết luận `[ĐỌC TÀI LIỆU]`. Nó không đo s(CASP). Lỗi chính là bước chọn cực do LLM làm (56/91 so với 14/91 giữa hai lời nhắc).
- Trên dev này LLM đóng sách được 96–97, RAG được 94–95 `[ĐỌC TÀI LIỆU]`. Nghĩa là thước nhãn không đo việc đọc luật. Số 94 không chứng minh RAG tốt; nó chứng minh câu hỏi dễ với trí nhớ của model. Chỉ cột trích dẫn (62–63 so với 45 so với 8) phụ thuộc vào luật.
- Lập luận "lúc chạy không có tín hiệu báo s(CASP) sai" đúng cho nhánh trả lời nội dung. Nó không đúng cho việc chọn phiên bản áp dụng, vì việc đó kiểm được bằng máy.

Ba phương án và cái mất của mỗi phương án:

| Phương án | Được | Mất |
|---|---|---|
| A. s(CASP) trả lời nội dung trước, RAG dự phòng (ý chủ đề tài) | Đúng kỳ vọng "symbolic là lõi" | Số pilot 76–78 so với 94; không có tín hiệu từ chối; phải dựng lại lớp biểu diễn đã hỏng bốn chỗ; rủi ro kết quả âm lớn ở cuối |
| B. RAG trước, s(CASP) kiểm ở lớp hẹp (đề xuất agent) | Nhãn cao trên dev; ít việc | s(CASP) gần như chắc thành kết quả âm (mục 3, G5 và G7); luận văn dễ bị gọi là "RAG có siêu dữ liệu"; tuyên bố (1) của QD-001 thành phụ |
| C. s(CASP) quyết phiên bản áp dụng, RAG trả lời nội dung `[ĐỀ XUẤT]` | s(CASP) đứng trước ở chỗ nó tất định và kiểm được; gắn thẳng vào tuyên bố (2); có cây chứng minh "áp dụng văn bản X vì…"; bộ luật nhỏ, người đọc hết được | Lớp này có thể mỏng: nếu kho chỉ có vài ca chuyển tiếp thì Python lọc khoảng là đủ và s(CASP) thừa `[CHƯA ĐO]`; không đáp ứng kỳ vọng "symbolic suy luận nội dung luật" |

Vì sao tôi nghiêng về C: kho đã chứa đúng loại quy tắc có ngoại lệ mà lập trình logic làm tốt. `manifest.csv` ghi NĐ 12/2022 "chuyển tiếp: áp dụng văn bản có lợi cho người vi phạm", NĐ 283/2026 "hiệu lực có điều kiện (Điều 66 khoản 2, 3)", NQ 66.16/2026 "áp dụng thay văn bản khác, có thời hạn, tự hết khi có văn bản thay", NĐ 152/2020 "hết hiệu lực theo chủ đề hai lần". 10 trong 17 văn bản dưới luật có ít nhất một chỗ ghi "chuyển tiếp" (`git grep -c 'chuyển tiếp'` trên `data/raw/labor`, đã chạy). Lọc ngày thuần không xử lý được các ca này. C có thể kết hợp với B: nhánh số của B vẫn thử, nhưng không còn là chỗ duy nhất s(CASP) có mặt.

Tôi không chắc C đủ dày. Bước K1 bên dưới đếm số ca trước khi quyết.

### 1.2 Các điểm khác của thiết kế

- **Bản ghi quy phạm chưa có bằng chứng là giúp RAG.** Nhánh 1 đọc "đơn vị + bản ghi quy phạm". Chưa có phép đo nào so RAG có và không có bản ghi `[CHƯA ĐO]`. Nếu không giúp, cả P2 (trích 817 quy phạm, người đọc 100) chỉ phục vụ nhánh 3 có điều kiện. Nên đo phép so này trước khi tốn công đọc.
- **Cổng G4 kiểm "đơn vị còn hiệu lực tại τ" là kiểm thừa.** Truy hồi đã lọc theo τ nên mọi đơn vị đưa cho model đều còn hiệu lực. Cổng chỉ có tác dụng khi model trích từ trí nhớ một đơn vị ngoài tập truy hồi, hoặc ở nhánh đối chứng không lọc ngày.
- **Cổng G4 không bắt được lỗi trích dẫn phổ biến nhất.** Lỗi thường gặp là trích đúng nguyên văn một Điều không liên quan. So chuỗi con không thấy lỗi đó.
- **Nhánh 2 (đồng ý với đóng sách) là dùng LLM để xếp độ tin của LLM.** Nó không vi phạm chữ của luật 2.5 vì không dùng làm số đo, nhưng số "96% ở độ phủ 84%" phụ thuộc việc đóng sách nhớ được nguồn gold. Trên gold viết mới từ văn bản luật, số này sẽ khác `[CHƯA ĐO]`.
- **Một ngày τ cho một câu hỏi là giản lược.** Tình huống lao động thường có nhiều ngày (ký hợp đồng, vi phạm, chấm dứt). Điều 58 khoản 2 gắn việc áp dụng vào thời điểm hành vi `[ĐỌC TÀI LIỆU, bản dán chưa đối chiếu]`. Gold mới nên ghi ngày của từng sự kiện, và đánh dấu câu có hơn một ngày liên quan.
- **Không có cổng cho bước xác định τ.** Cả đường hỏi đáp phụ thuộc τ, nhưng G0–G9 không đo nó.
- **Trích quy phạm mỗi Điều một lời gọi** với nguồn, loại, chủ thể, hành vi, điều kiện, ngoại lệ, cờ đóng, số là 8 trường cho nhiều quy phạm một lượt. AGENT_RULES 4.2 đặt trần khoảng 5 trường, 4.1 cấm lời gọi làm nhiều việc, QD-005 là quyết định Phần 0. PIPELINE_REVIEW mục 5c đề xuất "mỗi lời gọi một Khoản, câu dẫn làm ngữ cảnh chỉ đọc", và mục 6 khuyên thử cả hai cách trên một Chương. Phép thử đó chưa làm cho sơ đồ mới.
- **Độ phủ p10 = 46%** `[ĐỌC TÀI LIỆU]` nghĩa là ở một phần mười số Điều, hơn nửa chữ không nằm trong ô nào. Đọc 100 quy phạm đã trích không tìm ra quy phạm bị bỏ sót. Lỗi K1 của chuỗi cũ (37 câu có đơn vị quyết định không có mệnh đề) là lỗi bỏ sót. Cần đọc từ phía luật: lấy mẫu Điều, người liệt kê quy phạm, so với bản trích.

## 2. Điều agent có thể đã hiểu sai hoặc bỏ sót (mục 3 và 8 của bản giao)

1. **Coi kho phiên bản là việc sẽ làm.** Mục 4.A và P1 mô tả "kho đơn vị có khoảng hiệu lực" như phần mới. 2.2–2.4 đã làm việc này và QD-008 giữ chúng.
2. **Lỗ chuỗi được ghi như ghi chú, không như lỗi đúng sai.** Bản giao viết "38/2022 KHÔNG có". Hệ quả trên kho (điểm 3 ở tóm tắt) không được nêu. Tương tự, Luật 71/2025 (văn bản sửa Điều 154) không có trong `manifest.csv`; kho chỉ có bản hợp nhất. Nên thay đổi duy nhất của BLLĐ đi vào kho bằng so bản hợp nhất, không bằng đọc chỉ thị sửa đổi. Vậy update engine ở cấp luật chưa có ca thật nào.
3. **"NĐ 90/2019 và NĐ 28/2020 ban hành theo BLLĐ 2012 nên số mốc sạch ít hơn" có thể là loại quá tay.** Một nghị định ban hành theo luật cũ nhưng còn hiệu lực trong năm 2021 vẫn là luật áp dụng tại τ thuộc 2021. Kho ghi NĐ 28/2020 hết hiệu lực 17/01/2022 `[ĐỌC BÁO CÁO]`. Loại hay giữ là quyết định của chủ đề tài, nhưng lý do "ban hành theo luật 2012" tự nó chưa đủ.
4. **Số thay đổi ở cấp đơn vị ít và lệch chủ đề.** Sự kiện có "chạm" đơn vị: NĐ 70/2023 chạm 34, NĐ 219/2025 chạm 95. Hai nghị định xử phạt và NĐ 283 thay nguyên văn bản (đóng 739 và 972 đơn vị). BLLĐ có 1 đơn vị mới `[ĐỌC BÁO CÁO]`. Vậy "thích nghi theo ngày" sẽ được đo gần như hoàn toàn trên nghị định về lao động nước ngoài, xử phạt và lương tối thiểu, không trên BLLĐ. Luận văn phải nói thẳng điều này; QD-004 ghi phạm vi KB gốc là BLLĐ.
5. **Cặp tối thiểu qua văn bản thay thế cần nối đơn vị cũ với đơn vị mới.** Khi NĐ 12/2022 thay NĐ 28/2020, mã đơn vị hai bên khác nhau. Tôi chưa thấy tài liệu nào nói kho nối "mức phạt cho hành vi X" giữa ba nghị định xử phạt `[CHƯA ĐO]`.
6. **Điều kiện (2) của gold không kiểm được qua ckey.** Người gán thứ hai "ngoài họ Claude" nếu gọi qua ckey thì tên tuyến không chứng minh model thật, như chính `llm_config.md` ghi. Một LLM làm người gán thứ hai cho ra "độ đồng ý giữa hai model", không phải độ đồng thuận gán nhãn.
7. **Rủi ro tái lập của ckey nặng hơn mức bản giao ghi.** Nếu tuyến đổi model phía sau, số trong luận văn không ai chạy lại được, kể cả tác giả. Chủ đề tài đã nói không cần cảnh báo về ckey; tôi ghi một lần ở đây vì nó chạm QD-002 và lần chạy test cuối.
8. **Cảnh báo "hụt cache thì gọi LIVE Opus" chỉ nằm trong tài liệu.** `pattern_selection.api_model()` đọc thẳng `^api.model` `[ĐỌC MÃ src/pattern_selection.py:692-697]` và `sandbox_api` dựng client ở chế độ `live` `[ĐỌC MÃ src/sandbox_api.py:78, 326]`. Một agent Sonnet không đọc ghi chú sẽ gọi 954 lô. Nên chặn bằng mã: có cờ "chỉ cache", hụt một lô thì dừng.
9. **Sửa đổi giả định n=16 khó thắng dù tăng n.** Khi văn bản đã sửa nằm trong ngữ cảnh, RAG chỉ việc đọc nó (14/16). Văn liệu cho thấy symbolic hơn khi quy tắc đổi trái với điều model nhớ. Phép thử nên là luật phản thực: đổi con số trong đơn vị luật thành giá trị không có thật, đặt dữ kiện nằm giữa giá trị cũ và mới, nhãn lật theo cấu tạo. Sinh bằng máy từ khuôn nên cỡ mẫu lớn, không do Claude viết nghĩa.
10. **Chạy lại baseline bằng Opus trên dev cũ cho ít thông tin.** Dev đã bị nhìn, 29 câu thuộc thời 2012, đóng sách ngang RAG. Nó không trả lời được "symbolic có thua với model mạnh không" vì nhánh symbolic cũng phải chạy lại. Giá trị còn lại là chẩn đoán nhiễm nguồn, qua baseline "chỉ mệnh đề".
11. **53 file cache chưa theo dõi, chưa rõ nguồn** (`status.md` mục 07/12) vẫn để ngỏ.

## 3. Ngưỡng G0–G9: cái nào vô nghĩa, bản thay đề xuất

Chủ đề tài nói chưa hiểu ngưỡng, nên mỗi dòng có một câu đời thường. Tất cả là `[ĐỀ XUẤT]`; chủ đề tài sửa rồi mới đóng băng.

| Cổng | Vấn đề của bản hiện tại | Bản thay |
|---|---|---|
| G0 | Dùng được. | Thêm: báo độ rộng khoảng tin cậy. Với 110 câu từ khoảng 74 tình huống, khoảng 95% của một tỉ lệ quanh 85% rộng cỡ ±7 đến ±8 điểm `[TÍNH TAY, ước]`. Hai cấu hình chênh dưới 10 câu thì ghi "không phân biệt được". RAG 94–95 và đóng sách 96–97 thuộc loại này. |
| G1 | Dùng được, nên làm đầu tiên. | Thêm đếm từ kho: số đơn vị có từ 2 phiên bản chữ, theo văn bản; số quan hệ chờ đích (hiện 36); số điều khoản chuyển tiếp. |
| G2 | Vô nghĩa trên dev: kho chỉ-BLLĐ có một mốc đổi, lọc ngày không đổi kết quả. Khi nạp 17 văn bản thì kho khác, không so được với 65/71/75. | G2a (kiểm mã): trên kho chỉ-BLLĐ, bật và tắt lọc ngày phải cho danh sách y hệt. G2b (đo): trên gold mới, tỉ lệ câu mà top-k chứa đúng phiên bản của đơn vị căn cứ. |
| G3 | "100% khoảng được nhận khớp byte" đúng theo định nghĩa (khoảng không khớp thì không được nhận). "≤5/100" chưa nói đơn vị đếm. 5/100 cho khoảng tin cậy 2,2% đến 11,2% `[TÍNH TAY, Wilson]`: qua cổng vẫn có thể sai 1 trong 9. | Báo tỉ lệ bị loại và độ phủ. Định nghĩa lỗi: một quy phạm sai nếu bất kỳ ô nào sai nghĩa. Thêm chiều bỏ sót: người đọc 20 Điều ngẫu nhiên từ phía luật. Với phần sẽ biên dịch sang s(CASP) (155 quy phạm có số): đọc toàn bộ, không lấy mẫu. |
| G4 | Với model mạnh, trích bịa chữ rất hiếm nên "bắt ≥50% câu trích sai" có mẫu số gần 0; phần lớn trích sai là sai Điều, cổng không thấy. | Coi G4 là kiểm mã: tiêm lỗi nhân tạo (đổi 1 ký tự trong đoạn trích, đổi mã sang phiên bản đã đóng, đổi con số) thì cổng phải bắt 100%. Trên đầu ra thật: báo tỉ lệ gắn cờ ở nhánh không lọc ngày, chỉ mô tả, không đặt ngưỡng. |
| G5 | Mốc 96% ở 84% đo trên dev bị nhiễm; n≈110 không phát hiện chênh dưới 10 điểm. Gần chắc ra "không kết luận được". | Đo lại mốc trên gold mới. Ghi trước: "không kết luận được" thì xử như trượt, s(CASP) nội dung về vai truy vết. |
| G6 | Thiết kế mới lấy cực từ trường `loai` qua bảng, không để LLM chọn. "Ba cách diễn đạt" của lời nhắc là ba prompt, mỗi prompt cần duyệt và nâng phiên bản. Trùng nhau cũng không có nghĩa là đúng. | Đo hai thứ: (a) cùng prompt chạy 3 lần, trường `loai` trùng bao nhiêu; (b) người gán `loai` cho 50 quy phạm không thấy đầu ra, so với máy. |
| G7 | "Vài chục câu" thiếu công suất: muốn thắng có ý nghĩa cần khoảng 12 cặp lệch với tỉ lệ 10:2 `[TÍNH TAY, McNemar chính xác p=0,039]`. Nếu RAG đúng 90% thì cần hơn 100 câu. | Dùng luật phản thực sinh máy (mục 2 điểm 9), n ≥ 200. Ngưỡng: nhánh số sai ít hơn RAG ít nhất 10 câu trên cùng tập; không thì ghi "không hơn". |
| G8 | "KB theo ngày" và "RAG lọc ngày" trong thiết kế mới là một thứ. | So các nấc: kho chỉ bản mới nhất; kho mọi phiên bản không lọc; có lọc ngày; thêm lớp áp dụng (phương án C); thêm bản ghi quy phạm. Tuyên bố của luận văn là mức tăng giữa các nấc trên nhóm cặp lật nhãn. |
| G9 | Dùng được. | Thêm: ghi mã commit đóng băng trước khi mở niêm test; câu hỏi test cũng niêm. |

Cổng còn thiếu `[ĐỀ XUẤT]`:

- **GU, cập nhật:** nạp tăng dần và dựng lại phải cho cùng kho tại mọi mốc. Ngưỡng 100%, đây là kiểm mã.
- **Gτ, ngày:** trên gold mới, hệ lấy đúng ngày sự việc hoặc gắn cờ "không rõ" đúng chỗ.
- **GM, model:** chạy lại nguyên cấu hình đóng băng với một họ model khác, không đổi cổng, không đổi prompt. Báo cả hai số. Đây là bằng chứng duy nhất khả thi cho QD-002.
- **GA, từ chối:** trên tập "không đủ căn cứ" (≥30 câu), tỉ lệ từ chối đúng.

## 4. Trả lời các câu hỏi ở mục 11 của bản giao

- **Câu 0.** Mục 1.1.
- **Câu 1.** Mục 3. Thứ tự pha: đưa cập nhật tất định và điều tra kho lên trước mọi lời gọi LLM (K1, K2). Gold là việc dài nhất vì chờ người, phải bắt đầu ngay ở K0.
- **Câu 2.** Khung B một mình khó đứng như luận văn neural-symbolic: phần symbolic có xác suất cao là kết quả âm. Khung so sánh có kiểm soát thuần phụ thuộc gold, mà gold là mắt xích yếu nhất. Tôi đề nghị trục là kho có phiên bản cộng lớp áp dụng tất định cộng update engine có đối chứng; hỏi đáp là bộ đo với các nấc ở G8; nhánh số là thí nghiệm phụ, chấp nhận kết quả âm.
- **Câu 3.** Tương quan có ba tầng: Claude viết câu hỏi mà Claude thấy tự nhiên; Claude gán nhãn; Claude trả lời. Giảm bằng: câu phản thực và cặp tối thiểu sinh từ khuôn (trí nhớ không giúp); một lát câu do người viết (30 câu) để so điểm giữa hai lát; người gán thứ hai là người; GM cho QD-002.
- **Câu 4.** Ca thử khi chưa có văn bản 2027: (a) bỏ-một-văn-bản: dựng 17 rồi nạp văn bản thứ 18, làm 18 lần; (b) đổi thứ tự nạp, gồm cả nạp văn bản cũ sau văn bản mới; so băm kho tại mọi mốc. Cần định nghĩa "giống": kho tất định bằng nhau từng byte; phần trích LLM bằng nhau với cùng cache. Dao động giữa hai lần gọi LLM là số đo riêng, không thuộc tuyên bố này. Lỗ chuỗi: bổ sung NĐ 38/2022, Luật 71/2025, NĐ 371/2026 nếu lấy được; chưa lấy được thì ghi bản ghi "đã bị thay bởi văn bản ngoài kho từ ngày D" để kho đóng đúng khoảng.
- **Câu 5.** Phiên soạn gold tách hẳn phiên dựng hệ, chỉ thấy văn bản luật. File nằm ngoài repo. Test: niêm cả câu hỏi lẫn nhãn. Sửa AGENT_RULES §8: thêm vai "agent soạn gold" không được đụng mã pipeline, và vai "agent dựng" không được mở thư mục gold; ghi rõ đây là luật, không phải rào kỹ thuật, vì agent có quyền shell đọc được mọi file trên máy. Muốn có rào thật thì chấm ở nơi agent không có quyền đọc (tài khoản hệ điều hành khác, hoặc một workflow CI riêng giữ gold làm bí mật và chỉ in số tổng).
- **Câu 6.** Điều 3 có 9 khoản là phần nhỏ. Mặc định "Giữ" khiến mọi mục chủ đề tài không kịp đọc đều lọt; tôi đề nghị mặc định "Bỏ" cho mục xuất hiện ở dưới 2 Điều, "Giữ" cho phần còn lại, và đếm quy mô (K1) trước khi hứa "duyệt toàn bộ".
- **Câu 7.** Cài ở lớp áp dụng (K7), trước truy hồi. Chỉ cài sau khi chủ đề tài đối chiếu bản gốc Điều 58. Đo bằng cặp cùng sự việc, hai ngày hai bên mốc, và ca chuyển tiếp của NĐ 12/2022 và NĐ 283/2026.
- **Câu 8.** Thứ tự K1 → K2 → K3 ở mục 6: ba bước đầu không gọi LLM, không cần gold.
- **Câu 9.** Agent chạy được bước chấm qua `KLTN_HELDOUT_DIR` và bộ chấm chỉ in số tổng. Thêm ba ràng buộc: bộ chấm từ chối tập con; ghi sổ mỗi lần chấm; hạn số lần chấm mỗi pha ghi trước. Không có ba điều này, chấm lặp trên các tập con sẽ lộ nhãn từng câu. Phần chủ đề tài vẫn phải làm: mục 5.

## 5. Điều tôi không đồng ý với chủ đề tài

1. **"Không muốn tự chạy tay các bước có gold" và "agent gán gold".** Hai điều này cộng lại bỏ hết người khỏi thước đo, đúng nguyên nhân gốc 2.1 và 2.7 của PIPELINE_REVIEW. Tối thiểu chủ đề tài phải tự làm: (a) đối chiếu Điều 58 với bản gốc; (b) đọc toàn bộ luật của lớp áp dụng; (c) đọc 155 quy phạm có số nếu giữ nhánh số; (d) đọc mọi ca hai người gán bất đồng và một mẫu ca đồng ý; (e) viết 30 câu lát người; (f) ghi Phần 0 và đóng băng ngưỡng. Việc nào không làm thì bỏ tuyên bố tương ứng.
2. **"Cứ làm" khi chưa hỏi người hướng dẫn về hai bài KSE 2024 và SN CS 2025.** Phần tôi đề nghị làm trục (cập nhật có phiên bản) chính là chủ đề của hai bài đó. Hỏi trước rẻ hơn viết lại sau.
3. **Một tuyến ckey cho mọi việc.** Mục 2 điểm 6 và 7. Ít nhất lần chạy test đóng băng và lần GM nên đi qua một API chính thức.
4. **Chưa có hạn nộp trong tài liệu nào tôi đọc.** Không có hạn thì không cắt được phạm vi. Mục 6 có đánh dấu đường tối thiểu.

## 6. Kế hoạch từng bước cho agent Sonnet

Quy ước chung: mỗi bước một thẻ, chủ đề tài duyệt thẻ rồi mới viết mã (AGENT_RULES §3). Lệnh có sẵn: `python -I src/run_all.py --llm off --viewer --tests`, `python -I tests/test_<module>.py` (Windows thêm `-X utf8`). Tên script mới là `[ĐỀ XUẤT]`. Bước ghi "LLM" phải thử 5 đầu vào, in trace, chờ chủ đề tài đọc (4.10), chạy 3 lần (6.2), và chỉ chạy khi chủ đề tài cho `--llm live`. "Advisor" là điểm dừng hỏi advisor trước khi báo kết quả. Đường tối thiểu: K0, K1, K2, K5, K6, K7, K8, K11.

```
Bước: K0 Gỡ chặn quản trị
Mục đích: Phần 0 và luật khớp với hướng mới trước khi viết mã.
Đầu vào: review này; review_brief.md mục 10b.
Đầu ra: decisions.md Phần 0 (mở lại QD-011, QD-012, QD-020; quyết QD-013, QD-015; nới hay giữ QD-005 cho lời gọi trích);
        AGENT_RULES §8 bản mới; hạn nộp; ngưỡng đóng băng ở mục 3. Dùng bởi: mọi bước sau.
Ai làm: người (chủ đề tài). Agent chỉ soạn diff đề xuất.
Cổng: không có.
Khi trượt: bước nào đụng quyết định chưa ghi thì không chạy.
Số đo: không có.
Rủi ro đã biết: bỏ qua bước này là lặp lỗi "quyết ngầm" (PIPELINE_REVIEW 2.3).
Không làm: agent không tự ghi Phần 0.
```

```
Bước: K1 Điều tra kho
Mục đích: biết có bao nhiêu mốc đổi theo ngày thật trước khi tốn LLM hay soạn gold.
Đầu vào: data/processed/versions/ (dựng bằng run_all --llm off), manifest.csv.
Đầu ra: docs/run_reports/census/census_report.txt: theo từng văn bản, số đơn vị có ≥2 phiên bản chữ, có đổi con số hay không;
        danh sách quan hệ chờ đích; văn bản không bao giờ bị đóng dù đã bị thay ngoài kho; số điều khoản chuyển tiếp,
        hiệu lực có điều kiện, hiệu lực có thời hạn. Dùng bởi: K5, K7, K8.
Ai làm: máy.
Cổng: (hình dạng) tổng khớp versions_report: 9.217 đơn vị, 9.346 phiên bản, 260 cạnh.
Khi trượt: tổng lệch thì dừng, báo, không sửa versions.py.
Số đo: các số đếm ở trên.
Rủi ro đã biết: "đổi con số" dò bằng regex, có báo nhầm.
Không làm: không gọi LLM, không đọc gold, không sửa 2.2–2.4.
Luật dừng ghi trước: dưới 30 đơn vị đổi con số hoặc điều kiện thì hạ mục tiêu cặp tối thiểu, hoặc chủ đề tài bổ sung văn bản.
Advisor: trước khi báo. Chủ đề tài: quyết xử lý lỗ NĐ 38/2022, Luật 71/2025, NĐ 371/2026.
```

```
Bước: K2 Đối chứng cập nhật tất định (cổng GU)
Mục đích: chứng minh nạp tăng dần cho cùng kho với dựng lại, trên phần không có LLM.
Đầu vào: 18 văn bản, mã 2.2–2.4.
Đầu ra: docs/run_reports/update_equivalence/report.txt: với mỗi cách nạp, băm kho tại từng mốc. Dùng bởi: K11, luận văn.
Ai làm: máy.
Cổng: (kiểm mã) bỏ-một-văn-bản 18 lần và ≥20 hoán vị thứ tự nạp có seed: băm bằng nhau 100%.
Khi trượt: ghi đơn vị lệch và cặp văn bản gây lệch; không phát hành; đây là lỗi mã, sửa mã có test.
Số đo: số cách nạp khớp trên tổng.
Rủi ro đã biết: 2.2 có dùng LLM (README) nên phải chạy --llm replay; nếu kết quả phụ thuộc thứ tự nạp theo thiết kế thì ghi rõ
        thứ tự nào được coi là chuẩn.
Không làm: không sửa prompt 2.2; không gọi live.
Advisor: nếu có lệch.
```

```
Bước: K3 Chấm lại nền trên một bộ nhãn (cổng G0)
Mục đích: mọi số nền có khoảng tin cậy theo tình huống.
Đầu vào: pred đã có của các cấu hình cũ (ngoài repo), gold dev qua KLTN_HELDOUT_DIR.
Đầu ra: bảng số tổng kèm khoảng bootstrap theo tình huống. Dùng bởi: K4, K11.
Ai làm: máy; agent chạy bộ chấm chỉ in số tổng.
Cổng: bộ chấm từ chối tập con; mỗi lần chấm ghi một dòng vào sổ trong thư mục giấu.
Khi trượt: không tìm được mã tình huống trên đĩa thì dừng, hỏi chủ đề tài.
Số đo: nhãn đúng, nhãn+căn cứ, độ rộng khoảng.
Rủi ro đã biết: agent chính đã thấy gold dev (A100); số chỉ là mốc tham chiếu.
Không làm: không in theo câu; không chạy trên test.
```

```
Bước: K4 Chẩn đoán nhiễm nguồn bằng model mới (không thuộc đường tối thiểu)
Mục đích: biết thước dev cũ đo trí nhớ đến mức nào.
Đầu vào: 110 câu dev; api.model hiện hành.
Đầu ra: bốn số: luôn sai, chỉ-mệnh-đề (không tình huống, không luật), đóng sách, RAG top-3. Dùng bởi: phần hạn chế của luận văn.
Ai làm: LLM, một tác vụ mỗi lời gọi; prompt cần duyệt; trần token ghi trong thẻ.
Cổng: (hình dạng) JSON hợp lệ, nhãn trong tập đóng; trace có model_bao.
Khi trượt: trượt cổng >20% hoặc cụt >10% thì dừng (AGENT_RULES §10).
Số đo: bốn số, 3 lần chạy, báo cả ba.
Rủi ro đã biết: tuyến thật không kiểm được.
Không làm: không dùng số này để chọn thiết kế; không chỉnh prompt theo kết quả.
Chủ đề tài: cho phép --llm live.
```

```
Bước: K5 Chỉ mục lọc ngày (cổng G2a)
Mục đích: truy hồi chỉ trả đơn vị còn hiệu lực tại τ.
Đầu vào: kho versions; τ.
Đầu ra: hàm truy hồi BM25 Điều+Khoản có tham số τ; test. Dùng bởi: K6, K9, K10, K11.
Ai làm: máy.
Cổng: (kiểm mã) trên kho chỉ-BLLĐ, có và không lọc cho danh sách y hệt với mọi τ ≥ 01/01/2021;
        trên kho 18 văn bản, không đơn vị nào ngoài khoảng [từ, đến) xuất hiện.
Khi trượt: sửa mã.
Số đo: không có số đo chất lượng ở bước này (G2b chờ gold mới).
Rủi ro đã biết: lỗ NĐ 90/2019 (K1) làm kết quả sai mà cổng vẫn đạt.
Không làm: không embedding; không gộp khái niệm.
```

```
Bước: K6 Cổng trích dẫn tất định (cổng G4)
Mục đích: bắt trích dẫn không có thật, đã hết hiệu lực, hoặc sai con số.
Đầu vào: câu trả lời (nhãn, mã đơn vị, đoạn trích), kho, τ.
Đầu ra: hàm cổng trả đạt hoặc lý do trượt; test tiêm lỗi. Dùng bởi: K11.
Ai làm: máy.
Cổng: (kiểm mã) ba loại lỗi tiêm (đổi 1 ký tự; mã đơn vị đã đóng; đổi con số) bị bắt 100%; câu trả lời hợp lệ dựng tay không bị gắn cờ.
Khi trượt: sửa mã.
Số đo: tỉ lệ gắn cờ trên đầu ra thật, chỉ mô tả.
Rủi ro đã biết: không bắt được trích đúng chữ nhưng sai Điều; báo cáo phải nói rõ.
Không làm: không dùng LLM trong cổng.
```

```
Bước: K7 Lớp áp dụng theo thời gian bằng s(CASP) (phương án C)
Mục đích: với một ngày sự việc, quyết văn bản và phiên bản nào áp dụng, có cây chứng minh.
Đầu vào: kho versions; census K1; Điều 58 bản đã đối chiếu; các điều khoản chuyển tiếp trong kho.
Đầu ra: bộ luật s(CASP) viết tay, mỗi luật kèm câu tiếng Việt và mã đơn vị nguồn; hàm chọn Π_τ. Dùng bởi: K5 (thay lọc khoảng thuần), K11.
Ai làm: người duyệt từng luật; agent soạn; máy chạy.
Cổng: (hình dạng) biên dịch được, không vòng phụ thuộc not; (nghĩa) chủ đề tài đọc toàn bộ luật; ca thử do chủ đề tài viết trước khi chạy.
Khi trượt: luật nào chưa được đọc thì không vào bộ.
Số đo: số ca trong gold mới mà kết quả khác lọc khoảng thuần; đúng bao nhiêu.
Rủi ro đã biết: lớp có thể quá mỏng. Luật dừng ghi trước: K1 đếm dưới 10 ca mà lọc khoảng thuần xử lý sai thì không dựng lớp này,
        ghi lý do, s(CASP) chỉ còn nhánh số.
Không làm: không để LLM viết luật vào bộ mà không qua người đọc; không mã hoá "cụ thể thắng chung" khi chưa có căn cứ văn bản.
Advisor: sau khi soạn luật. Chủ đề tài: đối chiếu Điều 58, đọc luật, viết ca thử.
```

```
Bước: K8 Gold mới
Mục đích: có thước đo cho theo ngày, từ chối và căn cứ.
Đầu vào: văn bản luật; census K1; khuôn câu được duyệt.
Đầu ra (ngoài repo): ba tập (lõi; cặp theo ngày; không đủ hoặc ngoài kho) và lát 30 câu do người viết; mỗi câu có ngày sự việc,
        nhãn, mã phiên bản căn cứ; chia dev và test theo tình huống, hai câu của một cặp cùng tập; test niêm cả câu hỏi. Dùng bởi: K9–K11.
Ai làm: phiên agent soạn (tách biệt, chỉ thấy luật); người gán thứ hai là người; chủ đề tài phân xử.
Cổng: (hình dạng) lược đồ, mã đơn vị có trong kho, phiên bản hiệu lực tại ngày ghi; (nghĩa) kappa nhãn và Jaccard căn cứ trên 40–50 câu phân tầng.
Khi trượt: kappa thấp thì sửa hướng dẫn gán, gán lại mẫu mới; không sửa từng câu cho khớp.
Số đo: cỡ từng tập, kappa, Jaccard, số ca phân xử.
Rủi ro đã biết: Claude soạn, Claude trả lời; lát người viết là đối chứng.
Không làm: không thu thập hỏi đáp từ web; agent dựng hệ không mở thư mục này; không đưa chữ gold vào repo.
Chủ đề tài: duyệt khuôn câu, viết 30 câu, đọc ca bất đồng và mẫu ca đồng ý.
```

```
Bước: K9 Trích quy phạm: thử hai cách trên Chương III (không thuộc đường tối thiểu)
Mục đích: quyết có cần bản ghi quy phạm không, và trích theo Điều hay theo Khoản.
Đầu vào: Chương III BLLĐ; hai prompt chờ duyệt (mỗi Điều; mỗi Khoản có câu dẫn làm ngữ cảnh chỉ đọc).
Đầu ra: bản ghi quy phạm hai cách; bản dịch ngược tiếng Việt bằng khuôn. Dùng bởi: K10; nhánh RAG có bản ghi ở K11.
Ai làm: LLM trích; máy kiểm; người đọc.
Cổng: (hình dạng) khớp byte, phân hoạch, số mục; (nghĩa) chủ đề tài đọc 40 quy phạm mỗi cách và 10 Điều từ phía luật để tìm bỏ sót.
Khi trượt: lỗi nghĩa vượt ngưỡng đã đóng băng thì chỉ giữ chữ gốc cho RAG.
Số đo: tỉ lệ loại, độ phủ, tỉ lệ sai và tỉ lệ sót do người đánh dấu, 3 lần chạy.
Rủi ro đã biết: lời gọi mỗi Điều trái QD-005 nếu K0 chưa nới.
Không làm: không chạy 220 Điều trước khi có kết quả Chương III; không sửa prompt quá một vòng.
Luật dừng ghi trước: trên dev gold mới, RAG có bản ghi không hơn RAG không có bản ghi thì không trích cả bộ luật cho nhánh 1.
```

```
Bước: K10 Nhánh số và phép thử phản thực (cổng G7; không thuộc đường tối thiểu)
Mục đích: đo s(CASP) có hơn RAG khi con số trong luật bị đổi trái trí nhớ model.
Đầu vào: quy phạm có số đã được người đọc (K9); khuôn sinh câu phản thực.
Đầu ra: ≥200 cặp sinh máy; kết quả hai nhánh. Dùng bởi: luận văn.
Ai làm: máy sinh câu; LLM chọn quy phạm và điền dữ kiện bằng lựa chọn đóng; s(CASP) kết luận.
Cổng: khuôn sinh câu do chủ đề tài duyệt; nhãn lật theo cấu tạo, người kiểm 20 cặp.
Khi trượt: nhánh số không hơn RAG ≥10 câu thì ghi kết quả âm, không vá.
Số đo: đúng trên cặp, bảng lệch McNemar.
Rủi ro đã biết: nhãn sinh từ khuôn có thể sai ở ca biên (đúng bằng ngưỡng).
Không làm: không dùng bản ghi quy phạm để sinh nhãn của chính phép thử.
```

```
Bước: K11 Đóng băng và test một lần (cổng G8, G9, GM, GA, Gτ)
Mục đích: số cuối của luận văn.
Đầu vào: commit đóng băng; gold test niêm.
Đầu ra: bảng các nấc: bản mới nhất; mọi phiên bản không lọc; lọc ngày; thêm lớp áp dụng; thêm bản ghi quy phạm; cùng đóng sách và luôn sai.
Ai làm: máy và LLM; chạy ở nơi agent dựng không đọc được gold.
Cổng: mã commit và ngưỡng ghi vào decisions.md trước khi mở niêm; trace có model_bao.
Khi trượt: báo như ra, không chạy lại, không chỉnh.
Số đo: nhãn, độ phủ, F2 căn cứ, từ chối đúng, đúng τ; riêng nhóm cặp lật nhãn; khoảng bootstrap theo tình huống; lặp lại với họ model thứ hai.
Rủi ro đã biết: tuyến ckey không tái lập được.
Không làm: không dùng kết quả test để sửa gì.
Chủ đề tài: mở niêm, chạy hoặc bấm chạy, ký số.
```

## 7. Điều tôi không chắc

- Suy luận về NĐ 90/2019 dựa trên dòng "đóng 0" của báo cáo; tôi chưa mở đầu ra `versions/` để xem `effective_to` của từng đơn vị.
- Lớp áp dụng (phương án C) có đủ ca để đáng dùng s(CASP) hay không: `[CHƯA ĐO]`, K1 trả lời.
- Thời gian hiệu lực của NĐ 90/2019 và việc NĐ 38/2022 thay nó từ 01/7/2022 là `[TRÍ NHỚ]`.
- Tôi không đọc `pilot_scripts/` nên không kiểm được cách tính các số pilot, kể cả cách chấm câu có căn cứ gold rỗng.
- Ước lượng độ rộng khoảng tin cậy ở G0 và cỡ mẫu ở G7 là tính tay với giả định đơn giản.
- Tôi không biết hạn nộp, nên không biết đường tối thiểu có vừa thời gian không.
- `status.md` tôi chỉ đọc 50 dòng đầu; `decisions.md` chỉ đọc Phần 0, A85–A89 và A100–A105.
<!-- HET PHU LUC R -->
