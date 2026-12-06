# Đề xuất hướng mới: kho văn bản có phiên bản + đọc có cổng máy (06/12/2026)

Viết cho chủ đề tài quyết định. Mọi mục là `[ĐỀ XUẤT]` trừ khi có nhãn khác; chưa có quyết định nào ở đây có hiệu lực. Nền bằng chứng: `docs/research/reports/llm_legal_kb_new_approach.md` (văn liệu, nhiều số mới đọc qua tóm tắt công cụ nên nhãn "chưa xác minh" được giữ nguyên) và `docs/research/post_mortem/post_mortem.md` (bài học hai hướng cũ). Chưa chạy hệ thống nào, chưa đo điểm nào trên gold: toàn bộ so sánh dưới đây là `[CHƯA ĐO]` trên dự án.

## 1. Một đoạn
Đặt ở trung tâm KB là **kho đơn vị văn bản có phiên bản theo ngày hiệu lực** (Điều/Khoản/Điểm), thứ mà các bước máy 1.1–1.5 và 2.2–2.4 đã dựng sẵn (`Store.snapshot(date)` ở `src/versions.py`, `versions.jsonl` 7,4 MB có chữ đầy đủ, cạnh dẫn chiếu, ngoại lệ, điều khoản giao, `details`/`overrides`). Câu hỏi đi qua: (1) lấy ngày sự kiện, (2) truy hồi trên ảnh chụp tại ngày đó rồi mở rộng bằng cạnh cấu trúc có sẵn (cha, dẫn chiếu, ngoại lệ, văn bản giao), (3) LLM đọc đúng chữ luật và trả nhãn kèm căn cứ, (4) cổng máy kiểm: căn cứ phải nằm trong đoạn đã đưa vào, nhãn trong tập đóng, số và ngày khớp văn bản. Hình thức hoá logic không còn là lõi: chỉ giữ cho phần tính được (ngày, ngưỡng, hạn, danh sách đóng) và giữ 1.6–1.9 làm **nhánh đối chứng** để luận văn đo thẳng "hình thức hoá thêm gì so với đọc văn bản".

## 2. Vì sao (bằng chứng, có nhãn)
- Cùng một tập, để LLM tự dịch luật sang Prolog không thắng ổn định việc đọc thẳng: SARA 100 ca, đọc thẳng hơn Prolog ở GPT-5 (76 so 53) và GPT-4.1 (48 so 39), thua ở o3 (56 so 75) `[ĐỌC TOÀN VĂN, Jurayj]`; DeonticBench đảo chiều theo miền `[QUA TÓM TẮT]`.
- Lọc phiên bản theo ngày là đòn bẩy lớn đo được: 24,35% → 86,96% `[QUA TÓM TẮT, Prior]`; eCFR Recall@1 2,80% → 30,90% và ngay cả có bằng chứng vàng mô hình mở tốt nhất 63,33% `[ĐỌC TOÀN VĂN, Yao]`.
- Hình thức hoá cả bộ luật chưa có tiền lệ thành công; Catala phủ ~15% một điều thuế Mỹ `[QUA TÓM TẮT]`; ở dự án: ~44% mục là `khac`/`khong_quy_tac` `[ĐÃ CHẠY, theo A99]`, ~61–67/110 câu thua vì KB không chứa `[phán đoán Opus, A100]`.
- Chưa từng đo baseline đọc thẳng điều luật trong dự án; luôn đáp "sai" đã được 59/110 (54%) nhãn, hơn hệ thống (12–19/110) `[ĐỌC TÀI LIỆU, A97/A100]`.
- **Không có bằng chứng** (văn liệu hay dự án) rằng hướng này sẽ cho điểm cao trên luật lao động Việt. Đây là giả thuyết cần đo ở mục 4, không phải kết luận.

## 3. Thiết kế (giữ / thêm / bỏ)
**Giữ nguyên:** 1.1–1.5, 2.2–2.4, `checks`, `graph`, viewer, bộ chấm `question_answering_score.py` (thêm cột, không đổi cột cũ), `llm_client`/cache/trace, luật gold kín.
**Thêm (mã tất định trừ hai chỗ LLM):**
1. `as_of`: ngày τ lấy tất định từ trường `ngay_hoi` của đầu vào chấm (PIPELINE_REVIEW mục 7; gold có ngày hỏi, A91); thiếu thì ngày mặc định QD-015. Không có bước LLM trích ngày (bớt một bước LLM, đúng bài học post-mortem).
2. `retrieve`: BM25 tự viết (stdlib) trên ảnh chụp tại ngày τ, đơn vị = Điều/Khoản/Điểm kèm tiêu đề Điều và câu dẫn; thử thêm embedding qua API đã cache (như 1.7) như một cánh so sánh, không mặc định. Mở rộng theo cạnh có sẵn: cha và anh em, `refers_to`, `exception_of`, điều khoản giao và văn bản `details`/`overrides`. Cả hai là hàm tất định của (câu hỏi, τ, kho).
3. `read`: LLM đọc các đơn vị đã chọn, trả đúng lược đồ pred hiện có (PIPELINE_REVIEW mục 7: `nhan` ∈ `ket_luan_duoc | bi_bac | chua_du_can_cu | khong_tra_loi | loi`, `can_cu: [mã đơn vị]`, thêm `ly_do` ngắn), để bộ chấm giữ nguyên. Chữ prompt `read` do chủ đề tài duyệt (AGENT_RULES 1) và thử 5 đầu vào bịa trước khi chạy hàng loạt (4.10). Cổng máy: nhãn thuộc tập đóng; mọi `can_cu` ∈ tập đã đưa vào; con số/ngày dẫn trong lý do phải có trong chữ của căn cứ. Không LLM kiểm LLM.
4. Mô-đun tất định hẹp (chỉ sau khi có số đo cho thấy cần): so ngưỡng số/ngày/hạn, danh sách đóng.
**Bỏ khỏi vai trung tâm:** 1.6–1.9 và B1–B3 (giữ mã làm nhánh đối chứng A, không sửa thêm). **Chạm quyết định của chủ đề tài:** PIPELINE_REVIEW mục 1 viết luận văn "neural + symbolic với s(CASP)"; hướng này đổi vai s(CASP) từ lõi sang đối chứng/mô-đun hẹp, và QD-011 chọn (a) thành lịch sử. Đổi hay không là việc của chủ đề tài (Phần 0 `docs/decisions.md`).

**Update engine (phần luận văn QD-001):** nạp văn bản mới = 2.2–2.4 (đã có) → ảnh chụp tại mọi τ đổi đúng chỗ. Kiểm bằng máy, không cần gold: băm toàn bộ ảnh chụp và chỉ mục truy hồi sau "nạp tăng dần" so với "dựng lại từ đầu" tại mọi mốc ngày; phải bằng nhau. Không bài nào trong văn liệu đã công bố phép đo này `[CHƯA ĐO]` trên dự án.

## 4. Bậc thang baseline GHI TRƯỚC (chủ đề tài chạy chấm; agent không đọc gold)
Cùng bộ chấm, cùng 110 câu dev, in kèm trong MỌI bảng điểm. Mỗi mốc chạy 3 lần cho bước có LLM, báo cả ba số. Số chính cũ vẫn là "đúng có căn cứ" (hai chiều, A96) và KHÔNG đổi; thêm cột (không thay cột): nhãn đúng thuần; "đúng có căn cứ một chiều" (căn cứ hệ thống phải bằng hoặc nằm DƯỚI đơn vị gold, không tính trích cha rộng); phân bố cấp trích dẫn (Điều/Khoản/Điểm); tỉ lệ `chua_du_can_cu` (gold chỉ 4/110 ở dev; LLM thiếu ngữ cảnh hay từ chối nhiều); mẫu số.

**Mẫu số ghi trước (trước khi thấy số):** 110 câu dev, trong đó 19 có căn cứ gold rỗng và 20 ngoài kho (A97). Mọi bảng báo hai dòng: "110 câu" và "chỉ câu có căn cứ gold nằm trong kho (91 câu; 81 câu chỉ BLLĐ)". Sàn hằng số: dev "sai" 59/110 = 54%, test "sai" 53/111 = 48% (A99): hai tập khác sàn, không so điểm dev với test mà không trừ sàn.

**Ba điều khoản chống rò rỉ cột:**
1. **L3 rò căn cứ:** đưa đơn vị gold vào thì `can_cu` khớp gold gần như chắc chắn. Mọi so sánh có L3 chỉ dùng cột **nhãn thuần**, không dùng "đúng có căn cứ".
2. **Trích cha rộng:** khớp tiền tố hai chiều thưởng cho việc trích cả Điều; hệ đọc dễ hưởng hơn hệ cũ. So sánh giữa nhánh (L2/L2+ với L5) dùng cột một chiều làm đồng-số-chính.
3. **L0 chỉ có nghĩa ở cột nhãn:** hằng số "sai" không có căn cứ nên được 0 ở cột có căn cứ.
| Mốc | Mô tả | Cho biết gì |
|---|---|---|
| L0 | Hằng số "sai" (và hằng số "đúng"); câu `khong_tra_loi` | Sàn: thắng được sàn chưa |
| L1 | LLM đóng sách (không đưa luật) | LLM tự biết bao nhiêu; đo luật cũ lẫn phiên bản |
| L2 | BM25 tại τ → LLM đọc (hệ đề xuất, chưa mở rộng cạnh) | Hệ tối thiểu |
| L2+ | L2 cộng mở rộng cạnh cấu trúc | Cạnh có đáng không |
| L3 | **Đơn vị gold** → LLM đọc (cận trên của hướng đọc) | Nếu L3 thấp: vấn đề ở đọc/nhãn/gold, không ở truy hồi |
| L4 | Cả BLLĐ (256 KB) trong ngữ cảnh → LLM đọc (nếu model cho phép) | Có cần truy hồi không |
| L5 | Hệ cũ (KB hình thức hoá, 12–13/110) | Đối chứng A |
L3 và việc khớp "đơn vị gold" cần gold nên do chủ đề tài chạy hoặc ủy quyền riêng từng lần (ủy quyền A93/A100 không tự mở rộng sang phiên này).

**Luật dừng → cột dùng (ngưỡng do chủ đề tài điền TRƯỚC khi chạy; nhiễu một lần chạy ~±2 câu ≈ ±2 điểm trên 110):**
| Luật | Cột dùng |
|---|---|
| L2 ≤ L0 + [ĐIỀN] và L3 ≤ L0 + [ĐIỀN] → bài toán nằm ở nhãn/gold/phạm vi, không phải KB: dừng, đọc 20 ca cùng chủ đề tài, không dựng thêm | **nhãn thuần** (có L3 và L0) |
| L3 − L2 ≥ [ĐIỀN] → điểm nghẽn là truy hồi: việc kế tiếp chỉ là truy hồi (cạnh, embedding, rerank) với cổng "chọn đúng đơn vị" | **nhãn thuần**, rồi cột một chiều cho phần "chọn đúng đơn vị" |
| L3 cao, L2 gần L3, L5 thấp hơn rõ → hướng đọc thắng hình thức hoá trên bộ này: đóng băng L2+ làm hệ chính | **cột một chiều** + nhãn thuần, trên cả hai mẫu số |
| `chua_du_can_cu` của hệ > [ĐIỀN]% (gold 4/110) → coi là lỗi từ chối thừa, xử lý trước khi so điểm | tỉ lệ `chua_du_can_cu` |
- Mỗi lần đo chỉ đổi MỘT thứ; cột mới thêm cạnh cột cũ; không sửa chữ prompt theo câu sai.
- Test (còn tối đa 3 lần chạy): lần 1 = chỉ sau khi hệ chính đóng băng và L2/L2+/L3 đã đo trên dev; lần 2 dành cho bản cuối; lần 3 dự trữ. Dev đã nhiễm từ A95/A100, nên điểm dev chỉ dùng chọn hướng, không dùng khẳng định cải thiện.

## 5. Thí nghiệm đầu (thứ tự; chi phí ước, chưa đo)
1. **E0 (không LLM, không gold):** viết thẻ `docs/design/` cho `retrieve`/`read` theo khuôn AGENT_RULES mục 3; test tất định cho `snapshot(τ)` + truy hồi (băm giống nhau khi dựng lại); kiểm incremental == rebuild trên các văn bản có sẵn. Chi phí: mã nhỏ, chạy giây.
2. **E0b (song song E0, không LLM, không gold):** bộ câu hỏi "lật đáp án theo sửa đổi" (kiểu Yao) sinh tất định từ `versions` (đáp án là hàm của ngưỡng số ở hai phiên bản). Lý do đưa lên sớm: gold dev chỉ có 9/110 câu cần văn bản hướng dẫn, nên dev gần như không đo nửa thứ hai của luận văn (cập nhật theo ngày, QD-001 phần 2); phép so băm và bộ lật đáp án là cách đo duy nhất ở phần đó. Chạm AGENT_RULES 8.5 (ví dụ tổng hợp chỉ để test đường ống, không báo độ chính xác): chủ đề tài quyết bộ này có được coi là số đo không.
3. **E1 (chủ đề tài chấm):** L0, L1, L3, L2 trên dev, 3 lần, một model rẻ qua ckey trước; kèm prompt `read` đã duyệt và thử 5 đầu vào bịa. Cỡ vài trăm lượt gọi mỗi mốc.
4. **E2:** L2+ và L4; hai model khác nhau cho `read` để kiểm K3. **L4 tốn khoảng 110 × 3 × ~100k token vào (ước từ 256 KB văn bản BLLĐ, `[CHƯA ĐO]` số token thật)**: ghi giá trước khi chạy, chủ đề tài duyệt (ckey được phép chạy, báo giá sau; `--llm live` vẫn cấm).
5. **E3 (chỉ khi E1 cho phép):** mô-đun tất định hẹp (ngưỡng/ngày/hạn/danh sách đóng).

## 6. Luật làm việc mới (từ post-mortem, mỗi luật kèm lỗi nó bắt)
1. Ghi bậc thang baseline và sàn hằng số trước khi dựng bất cứ gì; in ở mọi bảng điểm (bắt: hệ thua hằng số mà không ai thấy).
2. Oracle một chiều ngay ngày đầu (bắt: đo sai S1a làm lạc cả vòng).
3. Chỉ số mới = thêm cột, không thay cột (bắt: đổi định nghĩa).
4. Thử đầu cuối trên ~20 câu chủ đề tài tự viết trước khi chạy cả kho (bắt: độ phủ biểu diễn kém).
5. Đo nhiễu (kể cả nhiễu dựng lại) trước khi đặt ngưỡng giữ/hoàn (bắt: 9→12→13 không quy được).
6. Mỗi lần đo đổi một thứ; chạy lại một bước LLM cũng tính là một thay đổi.
7. Ghi số dòng người duyệt đã sửa; 0 dòng thì ghi "không độc lập".
8. Không nhập đầu ra qua cổng khi chưa đọc mẫu có seed (bắt: 12/50 qua cổng, ~3 rác).
9. Tính lại bằng script mọi cận trên/số hạ tầng trước khi ghi (bắt: "30 câu", "35–50 giây").
10. Tách một phần dev cho chẩn đoán, phần còn lại không ai đọc.
11. Mỗi bước tối đa một báo cáo một trang, và phải trả lời "bước này thêm gì so với bậc thang dưới nó".

## 7. Hướng dự phòng
Nếu E1 cho L3 thấp (đọc không ra nhãn gold dù có đúng đơn vị): vấn đề là ngữ nghĩa nhãn/gold hoặc phạm vi; dừng và xem 20 ca cùng chủ đề tài trước mọi thứ khác. Nếu L2+ thua L5: giữ hệ cũ và đóng góp là phép đo trung thực + update engine có kiểm băm, báo cáo âm tính theo QD-010.

## 8. Điều tôi không chắc / không đồng ý
- Chưa biết L1–L4 trên luật lao động Việt; mọi bằng chứng là luật nước ngoài hoặc truy hồi khác miền. Có thể L2 cũng chỉ ~25–35% vì gold chứa nhiều câu nhiều bước, ngoài kho (20/110), căn cứ rỗng (19/110).
- LLM đọc điều luật trả "chưa đủ căn cứ" đúng đến đâu: không có số công bố.
- Luật mở rộng cạnh có thể kéo nhiễu vào ngữ cảnh; đo ở L2+.
- **Nhiễm dữ liệu ở L1/L4:** văn liệu có một bộ hỏi-đáp công khai về BLLĐ 2019 cỡ gần với gold. Nếu gold cùng nguồn crawl thì điểm đóng-sách và đọc-trực-tiếp có thể bị thổi phồng. Việc đối chiếu nguồn là của chủ đề tài; agent không mở bộ đó.
- Gold dev đã bị đọc ở A95/A100: số dev không dùng để khẳng định cải thiện.
- Tôi không đồng ý với việc coi hình thức hoá là mặc định của luận văn khi chưa có bậc thang baseline; đồng thời không khẳng định nó sai (kết luận hai hướng cũ là "cách dựng toàn cục trước khi biết câu hỏi" chứ không phải "neural-symbolic sai", post-mortem).
