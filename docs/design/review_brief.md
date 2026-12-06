# Bản giao cho phiên review cuối (fable) và lập kế hoạch chi tiết

Soạn 07/12/2026, nhánh `quy_uoc_v3` (HEAD 5380810 lúc soạn). Đây là bản giao dùng một lần cho một phiên review; chỉ tóm tắt và trỏ tới nguồn, không thay `docs/status.md` (trạng thái) hay `docs/decisions.md` (quyết định). Khi hai nơi lệch nhau thì theo mã, đĩa, rồi `decisions.md` Phần 0, rồi A105 (mục này).

Nhãn: `[ĐÃ CHẠY]` có lệnh/file, `[ĐỌC MÃ]`, `[ĐỌC CỦA AGENT]` người đọc là agent, `[ĐỀ XUẤT]`, `[CHƯA ĐO]`, `[CHỦ ĐỀ TÀI]` lời của chủ đề tài. Mọi số trên dev là: 110 câu, một bộ nhãn BLLĐ-2019, 1–2 lần chạy, nhiễu ±2, model rẻ `deepseek-v4.1-flash` (tên gửi đi; model thật phía sau không truy được, xem mục 3), dev đã bị nhìn nhiều lần.

File này là tài liệu VIẾT TAY thêm cho phiên review (`[THÊM]`, không thuộc vai nào trong CONTRIBUTING §6); sau phiên review nên gộp vào `status.md` hoặc xoá. `pipeline_redesign.html` cũng viết tay (không có nguồn md), nên sửa nhãn P4 ở A105 là sửa trực tiếp. Thư mục `kltn_pilot_p0` chỉ có trên máy Windows này, ngoài repo.

## 0. Phiên review cần làm gì
1. Phản biện thiết kế ở mục 4 và các quyết định ở mục 5, kể cả chỗ chủ đề tài đã chốt (luật dự án: không chiều ý, nêu cái mất).
2. Chỉ ra điều tôi (agent) có thể đã hiểu sai hoặc bỏ sót, nhất là ở mục 3 (lỗi đã mắc) và mục 8 (chưa chắc).
3. Lập **kế hoạch chi tiết để một agent Sonnet chạy từng bước** (chủ đề tài chạy phần cần gold): mỗi bước theo khuôn thẻ `AGENT_RULES.md` mục 3 (đầu vào, đầu ra, ai làm, cổng, khi trượt, số đo, không làm), thứ tự, lệnh, điểm dừng cần advisor, điểm cần chủ đề tài duyệt, ngưỡng ghi TRƯỚC khi chạy.
4. Phiên review không được làm: sửa chữ prompt, đọc hay suy đoán gold, chạy `--llm live` trên pipeline, commit.

Đọc theo thứ tự: `README.md`, `.claude/AGENT_RULES.md`, `.claude/PIPELINE_REVIEW.md`, `docs/status.md` (3 mục đầu), `docs/design/pipeline_redesign.html` (bản đầy đủ có sơ đồ), `docs/decisions.md` Phần 0 + A100–A105, mục này.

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
- Chuỗi mốc theo ngày: lương tối thiểu 90/2019→(38/2022 KHÔNG có)→74/2024; xử phạt 28/2020→12/2022→283/2026; lao động nước ngoài 152/2020→70/2023→219/2025 (và 371/2026 hiệu lực 15/11/2026, chưa có file). NĐ 90/2019 và NĐ 28/2020 ban hành theo BLLĐ 2012. Nên số mốc "sạch" dùng làm cặp tối thiểu ít hơn số chuỗi.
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
Pha: P0 đo lại + đếm đĩa + chạy lại baseline bằng model mới + bắt đầu soạn gold (G0, G1); P1 kho phiên bản + truy hồi + cổng trích dẫn (G2, G4); P2 trích quy phạm có vòng sửa + chủ đề tài đọc mẫu (G3); P3 gold mới + thử symbolic hẹp (G5–G8); P4 đóng băng, test một lần (G9). Dừng/hạ vai nếu: không câu nào qua mốc (bỏ tuyên bố "theo ngày" ở mức nhãn); G4 bắt <50% hoặc báo nhầm >10% (bỏ tuyên bố giá trị kiểm chứng); G3 lỗi nghĩa >5/100 (chỉ giữ chữ gốc cho RAG); symbolic không vượt G5 và không thắng G7 (hạ xuống vai truy vết, ghi kết quả âm).
Công suất: n=110 chỉ phát hiện chênh cặp cỡ 10 câu; nên đặt cổng "không kém về nhãn + lợi ích cụ thể ở tập con nhắm trúng" (trích dẫn, từ chối, cặp quanh mốc, câu có số).

## 10b. Thiết kế mới đụng Phần 0 và các bước đóng băng ở đâu (chủ đề tài phải gỡ trước khi kế hoạch chạm vào)
- QD-011 đã chọn (a) mẫu câu Q1–Q12 làm điểm vào; thiết kế mới bỏ điểm vào này. QD-012 (bộ khái niệm toàn cục) và QD-020 (`QUY_UOC.md` v1) thành lỗi thời nếu duyệt.
- QD-013 (cụ thể thắng chung / ưu tiên) và QD-015 (ngày mặc định): liên quan Điều 58 khoản 2 (τ là ngày sự việc). QD-014 (cấm thắng được), QD-016 (Chương III trước), QD-017/018/019 (ngưỡng, trần token) cần xét lại.
- 1.6–1.9 đang ĐÓNG BĂNG theo A78, A80, A82, A83 (prompt `chon-mau-4`, `src/pattern_selection.py`, `src/concept_selection.py`...): mọi thay đổi ở mục 4 là quyết định của chủ đề tài và phải ghi `decisions.md`; đổi chữ prompt thì nâng `PROMPT_VERSION`.

## 11. Câu hỏi cụ thể cho phiên review
0. So hai thứ tự: "s(CASP) trước, RAG dự phòng" (ý chủ đề tài) và "RAG trước, s(CASP) kiểm" (đề xuất agent). Chủ đề tài muốn được phản biện chỗ này; đừng coi đề xuất agent là đã chốt. Dữ liệu ủng hộ đề xuất: mục 4.
1. Thứ tự P0–P4 và ngưỡng ở mục 10 có đúng và đủ không; ngưỡng nào vô nghĩa với n này?
2. Khung "RAG trục + s(CASP) người kiểm" có đứng được như một luận văn neural-symbolic, hay nên đổi hẳn khung (so sánh có kiểm soát; hay giữ symbolic làm lõi cho lớp hẹp)? Cái mất của mỗi hướng.
3. Một model (Claude) cho mọi việc: gold, trích, trả lời, kiểm. Tương quan và cách giảm với điều kiện (2) ở mục 7; QD-002 chứng minh bằng gì.
4. Update engine: ca thử nào đủ chứng minh "nạp tăng dần == dựng lại" khi chưa có văn bản 2027; thứ tự nạp tuần tự 17 văn bản có hợp lý; lỗ hổng chuỗi (thiếu NĐ 38/2022, NĐ 371/2026).
5. Gold mới: ai viết, bao nhiêu, kiểm độc lập thế nào khi người gán thứ hai phải ngoài họ Claude và chủ đề tài duyệt; cách giữ test kín khi agent là người soạn (sửa AGENT_RULES §8 thế nào cho an toàn).
6. Từ vựng đóng: ai duyệt gì, mặc định Giữ hay Bỏ, quy mô thật (Điều 3 BLLĐ có 9 khoản; số mục vai và đại lượng chưa đo).
7. Điều 58 (nếu bản dán đúng): cài thế nào, vào bước nào, đo bằng cặp nào.
8. Bước nào tôi nên làm trước để tránh lặp lỗi mục 3: thứ tự rẻ-nhất-có-thông-tin (P0 đếm đĩa trước khi tốn LLM?).
9. Chủ đề tài không muốn tự chạy tay các bước có gold (07/12). Kế hoạch phải cho agent chạy được bước chấm mà không đọc gold: dựa trên cơ chế có sẵn (`KLTN_HELDOUT_DIR`, chế độ `"heldout": true` của `src/sandbox_api.py`, bộ chấm chỉ in số tổng; A85–A88), và nói rõ phần nào vẫn bắt buộc chủ đề tài làm.
