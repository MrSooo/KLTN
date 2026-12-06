# Hỏi đáp có/không trên văn bản luật thành văn: RAG / LLM đọc điều luật so với hình thức hoá thành logic

Phạm vi và mức xác minh (đọc trước):
- Tôi KHÔNG tra, không tải bộ câu hỏi/đáp pháp luật, đề thi, trang tư vấn, hay dữ liệu tiếng Việt. Chỉ đọc bài báo và số liệu các bài tự báo cáo.
- Các số dưới đây đọc qua công cụ WebFetch (tóm tắt bằng mô hình nhỏ, không phải đọc PDF trực tiếp). Các trích dẫn "..." là chuỗi mà công cụ trả về như nguyên văn; số trong bảng được công cụ chép lại. Chưa tự đối chiếu từng ô với PDF. Đáng ngờ thì ghi rõ, và nhãn "chưa xác minh" nghĩa là chưa đọc được nguồn chính.
- Ba PDF (DeonticBench bản PDF, COLIEE 2024 Task 4 slide, Blair-Stanek 2302.06100) không đọc được ở dạng nhị phân; DeonticBench đọc được qua bản HTML, hai cái còn lại thì không.
- Nhãn: [ĐÃ ĐỌC NGUỒN CHÍNH QUA FETCH] / [CHỈ TỪ SNIPPET TÌM KIẾM] / [TÍNH LẠI CỦA TÔI].
- Mọi số COLIEE đều trên bộ nhỏ (74–109 câu), nên 1 câu = 0,9–1,4 điểm %. [TÍNH LẠI CỦA TÔI]: với n=74, p=0,9 thì khoảng tin cậy 95% xấp xỉ ±7 điểm; xếp hạng sát nhau không có ý nghĩa thống kê.

---

## 1. COLIEE Task 3 (truy hồi điều luật) và Task 4 (entailment có/không), 2022–2026

### Takeaway
Task 4 thực chất là bài "đọc điều luật cho sẵn rồi trả lời Y/N": điều luật liên quan được cung cấp, nên đây là trần "gold article", và người thắng là LLM + prompt (0,78 năm 2023 lên 0,90 năm 2025 lên 0,963 năm 2026), không có hệ nào dùng logic hình thức. Task 3 (truy hồi) ở mức F2 ~0,74–0,84 và do BERT/cross-encoder ensemble + LLM lọc hậu xử lý thắng; không có số đầu-cuối (retrieve rồi đọc) nào trong các bài đã đọc.

### Cited Findings
- Task 4 cung cấp điều luật sẵn: "This task provides the relevant Civil Code articles and requires only the entailment decision (Y/N)." (COLIEE 2026, Task 4 của team DU) — [arXiv 2607.11400 HTML](https://arxiv.org/html/2607.11400). Lưu ý: tóm tắt tìm kiếm của overview 2025 lại viết "built on retrieved civil code statutes" ([Springer overview](https://link.springer.com/article/10.1007/s12626-026-00199-9)); hai mô tả hơi lệch nhau, chưa đọc đặc tả chính thức của task để chốt (chưa xác minh phần "gold hay retrieved" cho từng năm).
- COLIEE 2023 Task 4 (101 câu, công thức R04): JNLP3 0,7822 (79/101) là người thắng chính thức; baseline luôn trả lời "No" 0,5149 (52/101). "The best runs by team JNLP used LLMs in a straightforward way." JNLP dùng zero-shot, chọn 1 trong 56 prompt có độ chính xác cao nhất trên dữ liệu, mô hình declare-lab/flan-alpaca-xxl. Các dòng có dấu * (TRLABS_*, AMHR02* 0,8119) nằm ở phần "external services with non-reproducible outputs" và không tính chính thức; công cụ tóm tắt không chắc về dấu * của AMHR02, nên coi AMHR02 0,8119 là không rõ trạng thái. — [Overview COLIEE 2023, PMC11026282](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/)
- COLIEE 2023: "it is not clear in what way the GPT-based generative AIs could handle logical reasoning"; không có hệ logic/symbolic nào; gần nhất là thành phần rule-based của KIS kết hợp BERT, và TRLABS prompt GPT-4 theo khung IRAC/TREACC (không chính thức). — cùng nguồn trên.
- COLIEE 2023 Task 3 (100 câu): CAPTAIN F2 0,764 / P 0,733 / R 0,800 (tổng kết trong bài lại ghi 0,757, lệch với bảng 0,764); CAPTAIN dùng ensemble các checkpoint, Tohoku BERT (JP) và monoT5 (EN). — cùng nguồn.
- COLIEE 2024 Task 3 (109 câu): JNLP.constr-join* F2 0,7408; CAPTAIN.bjpAllMonoT5 0,7335; TQM-run1 0,7171 ("best run without LLMs"). — [bài TQM, arXiv 2404.00947](https://arxiv.org/html/2404.00947v1). COLIEE 2024 Task 4: chưa xác minh (slide tổng kết `COLIEE2024_task4summary.pdf` là PDF nén, không đọc được).
- COLIEE 2025 Task 3 (bảng trong bài của team NOWJ, có thể không đủ mọi đội): JNLP_RUN1 F2 0,8365 (P 0,8037 / R 0,8744); CAPTAIN.H2 0,8301; NOWJ.H2 0,7702. JNLP: ensemble nhiều checkpoint BERT rồi LLM hậu xử lý (Mistral prompting, RankLLaMA); CAPTAIN: ensemble BERT + lọc bằng Flan-T5. — [NOWJ@COLIEE 2025, arXiv 2509.08025](https://arxiv.org/html/2509.08025v1)
- COLIEE 2025 Task 4: KIS3 0,9041 (66/74), CAPTAIN2 0,8219, JNLP002 0,8082, UA2 0,7808, KLAP.H2 0,7671, NOWJ 0,7397 (hạng 6), RUG_V1 0,6575, AIIRLLaMA 0,6027, baseline 0,5068 (37/74). "The COLIEE 2025 benchmark includes 1,206 training samples and 74 testing samples." — cùng bài NOWJ. Số đội: bài NOWJ nói 10 đội/30 run, overview Springer nói "11 teams ... 29 runs ... top accuracy score of 0.9041, where the solution uses an LLM coupled with a prompt engineering approach" ([Springer](https://link.springer.com/article/10.1007/s12626-026-00199-9)); hai nguồn lệch số đội/run.
- Phương pháp KIS 2025 (người thắng): theo bài NOWJ@COLIEE 2026, KIS "achieved top performance primarily by leveraging effective few-shot prompting strategies with a Japanese LLM" ([arXiv 2607.16603, qua tóm tắt tìm kiếm](https://arxiv.org/pdf/2607.16603); chỉ từ snippet). Có bản ghi Crossref "KIS: COLIEE 2025 Task 4 Solver Using Japanese LLM" ([Crossref](https://api.crossref.org/works/10.1007%2FS12626-026-00209-W)); chưa đọc nội dung bài đó.
- COLIEE 2026 Task 4 (82 câu): DU1/DU2 96,3% (79/82) hạng 1/33 bài nộp của 11 đội; JNLP-3 và IAIrun2 95,1%; DU3 93,9%. Hệ DU: "cross-architecture ensemble of nine models from three families" (mô hình open-weight). — [arXiv 2607.11400](https://arxiv.org/html/2607.11400)
- Retrieval vs đọc: ở Task 3 hệ NOWJ "relies on retrieval and ensemble scoring, with no LLM reading" (bi-encoder lấy ứng viên + cross-encoder xếp lại); ở Task 4 hệ LLM dùng in-context learning, truy hồi chỉ để chọn ví dụ few-shot. — [arXiv 2509.08025](https://arxiv.org/html/2509.08025v1)
- Cách chấm trích dẫn ở COLIEE Task 3: F2 / precision / recall trên tập điều luật trả về (cấp Điều), chưa thấy chấm ở cấp khoản/điểm. (suy ra từ bảng kết quả trong các bài trên)

### Inferences
- Bộ Task 4 đang bão hoà gần trần (0,90 → 0,963) nhờ LLM + prompt khi ĐÃ có điều luật; đây là bằng chứng trực tiếp rằng "LLM đọc đúng điều luật" đủ tốt cho câu hỏi dạng bar exam Nhật. Nhưng test chỉ 74–82 câu và nhiều năm có thể rò rỉ dữ liệu huấn luyện LLM (câu bar exam công khai); đừng coi 0,963 là năng lực trên luật mới.
- Điểm yếu của cả chuỗi nằm ở truy hồi: F2 ~0,74–0,84 ở Task 3 với bộ điều luật đóng. Không có số đầu-cuối (truy hồi rồi đọc) trong các nguồn đã đọc; mức suy giảm so với gold phải tự đo.
- Không có hệ symbolic nào thắng hoặc thậm chí tham gia đáng kể ở COLIEE 2023–2026 theo các bài đã đọc.

### Gaps
- Kết quả Task 4 2024 (PDF slide không đọc được); đặc tả chính thức "gold vs retrieved" của Task 4 từng năm; bảng xếp hạng đầy đủ 2025 Task 3; Task 3 2026; 2022. Chưa đọc bài KIS 2025 và JNLP.

---

## 2. SARA và các bài tiếp theo: prompting trực tiếp vs LLM→Prolog

### Takeaway
Có ít nhất hai đối chiếu "cùng một bộ" (Jurayj–Holzenberger–Van Durme 2025/AAAI-26 trên SARA 100 ca tính thuế; DeonticBench 2026 trên 5 bộ con): hình thức hoá thành Prolog KHÔNG thắng đều. Nó chỉ thắng rõ khi có Prolog dịch tay cho điều luật (gold) cộng ví dụ truy hồi, còn khi để LLM tự dịch điều luật thì nhiều mô hình thua trả lời trực tiếp.

### Cited Findings
- SARA gốc: "a hand-constructed Prolog-based system, designed to fully solve the task" và "Straightforward application of machine reading models exhibits low out-of-the-box performance on our questions" — [Holzenberger et al. 2020, arXiv 2005.05257](https://arxiv.org/abs/2005.05257). Số cụ thể (Prolog tay 100% trên ví dụ của họ theo tóm tắt tìm kiếm; BERT thấp) chưa kiểm trong bảng gốc.
- GPT-3 (text-davinci-003) trên SARA vượt kết quả công bố trước, nhưng trên điều luật tự soạn mà mô hình chưa thấy, "GPT-3 performs poorly at answering straightforward questions"; GPT-3 có kiến thức trước không hoàn hảo về luật thật — [Blair-Stanek, Holzenberger, Van Durme, ICAIL 2023, arXiv 2302.06100](https://arxiv.org/abs/2302.06100) (chỉ qua tóm tắt tìm kiếm; PDF không đọc được; không có số trong ghi chú này, chưa xác minh số).
- SARA, tính thuế bằng số (100 ca), zero-shot, KHÔNG có Prolog gold, đúng/100 (Table 2): Direct vs LLM→Prolog (Parsed): GPT-4.1 48 vs 39; DeepSeek-R1 74 vs 38; GPT-5 76 vs 53; o3 56 vs 75; DeepSeek-V3 22 vs 11; Qwen-32b 13 vs 2; Llama-70b 9 vs 1; R1-70b 43 vs 2. Chỉ o3 có Parsed > Direct. Sinh Prolog có thể rơi vào "abstain" (không chạy được hoặc quá 10 s). — [Jurayj et al., arXiv 2508.21051 v2](https://arxiv.org/html/2508.21051v2) và [v3](https://arxiv.org/html/2508.21051v3). Baseline: luôn từ chối tốn $270; luôn đoán $0 đúng 5/100.
- Có Prolog dịch tay cho điều luật + ví dụ ca đã parse (Table 4): GPT-4.1 few-shot 87/100, GPT-5 86, o3 81, DeepSeek-V3 78; ví dụ chọn theo xếp hạng 87 vs ví dụ ngẫu nhiên 71 (GPT-4.1, Table 3). Tác giả: "because these results require the additional work of manually translating all statutes and a set of representative cases, they are not directly comparable to those in Table 2." Đây là điều kiện "gold hình thức hoá" chứ không phải LLM tự dịch. — cùng nguồn.
- Từ chối làm tăng độ chính xác trên ca được trả lời, giảm độ phủ (tính từ đếm trong bảng, [TÍNH LẠI CỦA TÔI do công cụ tính]): o3 Direct 56/100 đúng, phủ 100%; o3 Parsed 75 đúng, phủ 90%, ~83% đúng trên ca trả lời; GPT-5 few-shot 86/9/5 (đúng/sai/từ chối). — [arXiv 2508.21051 v3](https://arxiv.org/html/2508.21051v3)
- Giới hạn tự thừa nhận: bản dịch tay "formalize certain types of facts in one particular way where several may be viable"; "a constraining assumption to deliver this strong performance"; chỉ 9 mục luật thuế trong SARA, 100 ca số; không thử luật khác. — cùng nguồn v3.
- DeonticBench (6.232 tác vụ: thuế liên bang, hành lý hàng không, di trú, luật nhà ở cấp bang): mô hình trả lời trực tiếp hoặc viết Prolog chạy được bằng SWI-Prolog. "Prolog" = tốt hơn của few-shot và zero-shot, so với "Direct" (Table 2, tập khó): Housing: Prolog thắng cả 8 mô hình (ví dụ GPT-5.1 46,8 vs 18,4); Airline: Prolog thắng cả 8 (o3 90,8 vs 37,8); SARA Numeric: Prolog thắng 5/8, Direct thắng Claude Sonnet 4.5 (41,2 vs 21,9), Gemini 2.5 Flash (30,5 vs 2,7), Qwen3-235B (32,1 vs 8,7); SARA Binary (có/không): Direct thắng 6/8 (Claude 70,0 vs 43,9 zero-shot Prolog; Prolog thắng GPT-4.1 40,5 vs 30,3); USCIS-AAO hỗn hợp. Kết luận: không có mô hình hay chế độ nào "consistently best across domains or settings". Khoảng tin cậy thường ±10 đến ±19 điểm. Prolog cho nhiều từ chối hơn, Direct cho nhiều trả lời sai hơn (Figure 2). — [DeonticBench, arXiv 2604.04443](https://arxiv.org/html/2604.04443) (phần cuối trang 32k ký tự chưa đọc). "Although training improves Prolog generation quality, current RL methods still fail to solve these tasks reliably."
- IRC §121 (một điều luật thuế): tóm tắt tìm kiếm báo prompt ngôn ngữ tự nhiên đạt "100 percent rule coverage" còn prompt có Prolog 66% (GPT-4o dịch Prolog) — [arXiv 2511.11954](https://arxiv.org/pdf/2511.11954v1) (chỉ snippet; bản HTML trả 404; chưa xác minh).
- Hợp đồng bảo hiểm: GPT-4o không mã hoá được hợp đồng đơn giản thành logic, o1-preview làm được — [arXiv 2410.09904](https://arxiv.org/html/2410.09904v1) (chỉ snippet; chưa xác minh).
- BLT (Blair-Stanek & Van Durme): "best publicly available LLMs like GPT-4 and Claude currently perform poorly on basic legal text handling"; GPT-3.5-turbo tinh chỉnh trên SARA nhị phân 54,3% (150/276) lên 60,9% (168/276); GPT-4-turbo trả về điều luật gốc thay vì bản đã sửa trong prompt 4,4% (1.000 prompt); độ chính xác trung bình giảm khi prompt dài (GPT-4o 50,1% ở 128k). — [arXiv 2311.09693 v3](https://arxiv.org/html/2311.09693v3). Cảnh báo của tác giả: GPT-4o/Claude-3.5 có thể đã thấy dữ liệu test.
- Logic-LM, SatLM, ASP cho luật/thuế: tôi KHÔNG tìm được bảng số trên văn bản luật; chưa xác minh. "LLMs provide unstable answers to legal questions" của Blair-Stanek: chưa đọc.

### Inferences
- Không có đối chiếu cùng tập nào cho thấy LLM tự dịch điều luật sang Prolog thắng ổn định trả lời trực tiếp bằng mô hình mạnh. Lợi thế chỉ thấy rõ ở các miền tính toán số / quy tắc nhiều điều kiện (thuế, hành lý, nhà ở), và rõ nhất khi có bản dịch gold.
- Với câu hỏi có/không dạng "SARA Binary" (gần nhất với loại bài toán của dự án), Direct thắng 6/8 mô hình.
- Hình thức hoá làm đổi lỗi từ "sai chắc chắn" thành "từ chối", điều có ích cho K2 (insufficient evidence) nhưng cái giá là bản dịch tay (không tự động hoá được).
- Chất lượng LLM→Prolog dao động cực mạnh theo mô hình (Table 2: o3 75, GPT-4.1 39, Qwen-32b 2), nghĩa là ngược lại với K3 (không gắn một LLM).

### Gaps
- Không có bảng GPT-4 trơn trên SARA entailment (có/không) với số cụ thể trong bài đã đọc; Logic-LM/SatLM/ASP trên luật; "unstable answers" chưa đọc; PDF 2302.06100 không đọc được.

---

## 3. Đóng sách vs RAG vs điều gold; LegalBench, LegalBench-RAG, LLeQA, LawBench/JEC-QA, bar Nhật/Hàn

### Takeaway
Bằng chứng định lượng sạch nhất cho "closed-book / retrieved / gold" là Housing Statute QA (câu hỏi có/không về luật nhà ở Mỹ): điều gold cho điểm cao hơn retrieved, và truy hồi từ vựng (BM25) rất yếu (recall@10 nhóm "tìm được ít nhất 1 điều gold" 40,8%) nhưng điểm trả lời vẫn gần retrieved tốt hơn nhiều. Phần còn lại của câu hỏi (LegalBench, LLeQA, LawBench/JEC-QA, bar Nhật/Hàn) tôi không lấy được số kiểm chứng.

### Cited Findings
- Housing Statute QA (6.853 cặp, ~2 triệu đoạn, có/không, tối đa 10 điều liên quan): Table 3, Recall@10: BM25 18,3 (cận dưới: tìm đủ mọi điều gold) đến 40,8 (cận trên: tìm ít nhất 1); E5-large-v2 24,4 đến 50,6. "Standard lexical retrievers such as BM25 struggle ... because of low lexical overlap". — [Zheng et al., arXiv 2505.03970](https://arxiv.org/html/2505.03970v1)
- Độ chính xác trả lời Housing Statute QA, GPT-4o-mini (Table 34): không đoạn 48,18; pseudo-passage 68,51; đoạn truy hồi (E5-mistral-7b + structured reasoning) 71,71; đoạn gold 77,98. Llama-3-8B-Instruct (Table 33): không đoạn 58,81; BM25 top-1 68,22, top-10 66,43; E5-mistral top-1 70,26, top-10 66,81; pseudo-passage 70,23; gold 75,27. Top-10 thấp hơn top-1 ở mọi hàng của Llama (nhiều đoạn gây nhiễu). — cùng nguồn (Appendix I).
- Query expansion kiểu suy luận có cấu trúc: Recall@10 +10,27 (BM25), +2,16 (E5-large-v2) so với baseline; không lợi cho E5-mistral đã mạnh. — cùng nguồn.
- "Legal reward models for grounding and abstention": mục tiêu hệ thống "ground their reasoning in retrieved evidence and abstain when that evidence is insufficient"; cấu hình tốt nhất "up to 25.6 percentage points" so với baseline, +16,2 điểm trên Housing Statute QA (abstract không nói phần nào do từ chối). — [arXiv 2609.14739](https://arxiv.org/abs/2609.14739) (chỉ abstract).
- STARA/LaborBench (khảo sát luật bang, câu Boolean): RAG chuẩn 70%, STARA 83%, sau khi sửa nhãn "STARA's actual accuracy is 92%"; Lexis+ AI 64%, Westlaw AI 58%. Lưu ý: 83% lên 92% do chính tác giả tái đánh giá nhãn gốc (lỗi bỏ sót của luật sư DOL), không phải đo độc lập. — [arXiv 2603.03300](https://arxiv.org/abs/2603.03300) (chỉ abstract).
- LegalBench-RAG: 6.858 cặp hỏi-đáp trên kho >79 triệu ký tự, chú thích tay bởi chuyên gia luật, đo bước truy hồi bằng đoạn văn bản tối thiểu — [Pipitone & Alami, arXiv 2408.10343](https://arxiv.org/abs/2408.10343). Số recall (RCTS + text-embedding-3-large: recall 26,30% tại k=8; thêm Cohere reranker 24,34%) chỉ lấy từ bài thứ cấp [StrucChunk, arXiv 2610.26313](https://arxiv.org/pdf/2610.26313) qua snippet; chưa xác minh với bảng gốc.
- LLeQA: 1.868 câu hỏi luật Bỉ (tiếng Pháp), kho 27.942 điều luật, có đáp án dài và trích dẫn điều khoản; mô hình retrieve-then-read — [Louis et al., arXiv 2309.17050](https://arxiv.org/abs/2309.17050). Không lấy được số truy hồi/sinh/trích dẫn; chưa xác minh.
- LawBench dùng JEC-QA làm nhiệm vụ 1-2 (độ chính xác); JEC-QA có 28.641 câu trắc nghiệm kèm 79.433 điều liên quan — [JEC-QA, arXiv 1911.12011](https://arxiv.org/pdf/1911.12011). CLaw: "most contemporary LLMs significantly struggle to faithfully reproduce legal provisions" — [arXiv 2509.21208](https://arxiv.org/html/2509.21208v1) (snippet). Không tìm được số closed-book vs có điều luật cho JEC-QA/LawBench; chưa xác minh.
- Bar exam Nhật, Hàn, LegalBench (rule-application, rule-recall, interpretation): không tra được số trong lượt này; chưa xác minh.

### Inferences
- Gold-article là trần có thật và không phải 100%: 75–78% ở Housing; khoảng trống retrieved so với gold ở đó: 77,98 - 71,71 = ~6,3 điểm (GPT-4o-mini) và 75,27 - 70,26 = ~5,0 điểm (Llama, top-1) [TÍNH LẠI CỦA TÔI], dù recall@10 chỉ 25–50%. Gợi ý (không chứng minh) rằng câu có/không có thể trả lời được một phần bằng prior của mô hình hoặc bằng điều luật gần đúng; nên xét kỹ độ nhiễu của nhãn khi đo.
- Closed-book không bằng 0 đáng kể: 48–59% với câu có/không (mức baseline đoán xấp xỉ 50%); vì vậy chỉ số duy nhất "đúng/sai" mà không đo căn cứ sẽ che mất chất lượng truy hồi (khớp với quy tắc 'đúng có căn cứ' của dự án).
- Nhiều đoạn hơn không luôn tốt hơn (top-10 < top-1).

### Gaps
- LegalBench số cụ thể; LegalBench-RAG bảng gốc; LLeQA số; JEC-QA/LawBench closed-book vs RAG; bar exam Nhật/Hàn; tác động riêng của ngoại lệ, tham chiếu chéo và đa điều khoản (BLT chỉ cho thấy lỗi bản sửa đổi 4,4% và suy giảm theo độ dài prompt; chưa thấy thí nghiệm tách riêng ngoại lệ hay cross-reference).

---

## 4. Từ chối trả lời / "không đủ thông tin" và cách chấm trích dẫn

### Takeaway
Từ chối được đánh giá rõ nhất ở pipeline Prolog (từ chối khi chương trình không chạy hoặc hai lần suy luận không đồng ý: chính xác trên ca đã trả lời tăng, độ phủ giảm); ở nhánh LLM-đọc-điều-luật, bằng chứng về "insufficient information" chỉ ở mức mục tiêu (reward model) và chưa thấy số. COLIEE Task 4 chỉ có nhãn Y/N, không có nhãn "không đủ thông tin".

### Cited Findings
- Cơ chế từ chối: chương trình Prolog không "execute into the proper format" hoặc "hangs beyond a pre-allocated time limit" (10 s) tính là từ chối; câu trả lời chỉ nhận khi hai lần suy luận độc lập đồng ý; mỗi từ chối bị tính $270 — [arXiv 2508.21051 v3](https://arxiv.org/html/2508.21051v3).
- Trong DeonticBench, Prolog sinh nhiều từ chối hơn, Direct sinh nhiều câu sai hơn (Figure 2) — [arXiv 2604.04443](https://arxiv.org/html/2604.04443).
- Housing Statute QA gắn tới 10 điều gold mỗi câu, tính recall cận dưới/cận trên; COLIEE Task 3 chấm F2/P/R trên tập điều. — nguồn mục 1 và 3.

### Inferences
- Trích dẫn cấp Điều/Khoản/Điểm không được chấm ở các benchmark đã đọc (chỉ cấp Điều hoặc đoạn); phải tự đo ở cấp khoản/điểm.

### Gaps
- Không có số đo "đúng khi đủ căn cứ, từ chối khi thiếu" trên văn bản luật cho LLM-đọc-điều luật trong nguồn đã đọc; bài reward model chỉ có abstract.

---

## 5. Có bài nào so hình thức hoá với LLM đọc trực tiếp trên CÙNG một tập không?

### Takeaway
Có, hai bài (Jurayj et al. 2025; DeonticBench 2026), đều trên thuế/quy tắc số học của Mỹ, và kết quả hỗn hợp. Không có đối chiếu như vậy trên câu có/không về văn bản luật hành chính dạng trích Điều/Khoản/Điểm, hay trên bộ COLIEE; COLIEE không có hệ symbolic nào.

### Cited Findings
- Xem mục 2 (số cụ thể). Tóm lại: Direct > Parsed ở 8/9 mô hình của Table 2 (trừ o3), Prolog gold + few-shot đạt 81–87/100 (nhưng không so sánh trực tiếp được), DeonticBench Prolog thắng Housing/Airline cả 8 mô hình, Direct thắng SARA Binary 6/8.

### Inferences
- Không tồn tại đối chiếu cùng tập cho văn bản luật lao động / Việt Nam trong nguồn đã đọc; phải tự đo nếu cần.

### Gaps
- Logic-LM, SatLM, ASP/s(CASP) trên luật thành văn; "LLMs provide unstable answers"; hầu hết 2023–2025 Blair-Stanek.

---

## Hợp / không hợp ràng buộc

Ghi chú: đây là đánh giá của tôi dựa trên bằng chứng ở trên, không phải số đo trên dự án. [ĐỀ XUẤT]

| Ràng buộc | A. LLM đọc điều luật truy hồi (RAG, BM25/embedding API) | B. Hình thức hoá thành Prolog/ASP/s(CASP) ở trung tâm |
|---|---|---|
| K1 KB cập nhật theo ngày hiệu lực, cập nhật gia tăng == dựng lại | Hợp: điều luật là đơn vị văn bản, thêm/bớt bản theo ngày hiệu lực không đụng thành phần khác; lưu ý rủi ro BLT: LLM có thể trả về điều gốc thay vì bản sửa (GPT-4-turbo 4,4%), nên phải ép chỉ đưa đúng phiên bản hiệu lực vào ngữ cảnh. | Không hợp / rủi ro: mỗi sửa đổi phải dịch lại cả chuỗi tham chiếu chéo; bản dịch gold là thủ công và "formalize certain types of facts in one particular way"; chưa có thí nghiệm luật sửa đổi. |
| K2 có/không/không đủ căn cứ + trích Điều/Khoản/Điểm | Hợp một phần: trích dẫn sinh ra trực tiếp từ đoạn đưa vào; từ chối cần cổng máy (chưa có số đo). | Hợp một phần: từ chối tự nhiên (không chạy/không đồng ý), nhưng độ phủ mất 5–10% và trích dẫn cấp khoản/điểm phụ thuộc cách dịch. |
| K3 không gắn một LLM | Hợp: COLIEE 2023–2026 người thắng đa dạng (flan-alpaca, LLM Nhật, ensemble open-weight 9 mô hình). | Không hợp: chất lượng dịch dao động 1–75/100 theo mô hình (Table 2). |
| K4 chỉ stdlib Python, BM25/embedding qua API, không vector DB | Hợp: BM25 + API; lưu ý BM25 yếu ở Housing (recall@10 40,8% tối đa) nên cần mở rộng truy vấn hoặc embedding API. | Không hợp nếu dùng SWI-Prolog/clingo/s(CASP) (ngoài stdlib); viết bộ luật nhỏ bằng Python thuần thì làm được nhưng không có bằng chứng ở nguồn đã đọc. |
| K5 đầu ra LLM qua cổng máy, không dùng LLM-judge-of-LLM làm số chính | Hợp: so khớp nhãn Y/N, kiểm trích dẫn có nằm trong điều đã đưa vào bằng máy. STARA cho thấy nhãn gold có thể sai (83 lên 92% do tác giả sửa nhãn); cần nhãn người duyệt. | Hợp mạnh nhất về kiểm máy (chạy được hay không), nhưng bản thân bản dịch Prolog vẫn là đầu ra LLM chưa được kiểm đúng nghĩa. |

Kết luận ngắn [ĐỀ XUẤT]: với bằng chứng hiện có, đặt LLM-đọc-điều-luật (đúng phiên bản hiệu lực, có từ chối bằng cổng máy) ở trung tâm là phương án hợp ràng buộc hơn; hình thức hoá chỉ nên là mô-đun tuỳ chọn cho các quy tắc tính toán số đã dịch tay và kiểm kỹ, chưa có bằng chứng để đặt ở trung tâm. Cần tự đo: đối chiếu gold-article và retrieved trên tập phát triển của dự án (khoảng trống ~5–6 điểm ở Housing chỉ là tham khảo).
