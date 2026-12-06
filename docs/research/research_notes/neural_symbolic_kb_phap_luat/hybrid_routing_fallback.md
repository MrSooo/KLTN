# Hệ lai thần kinh-ký hiệu phân tầng cho hỏi đáp pháp luật: định tuyến, dự phòng (fallback) giữa đường logic và đường văn bản/truy hồi

Ngày ghi: 2026-12-06. Phạm vi: bổ sung cho `docs/research/reports/llm_legal_kb_new_approach.md` và `research_notes/llm_legal_kb_new_approach/` (không làm lại SARA/DeonticBench/temporal-RAG; chỉ trích lại khi cần so sánh).

### Cách đọc nhãn (đọc trước)

- **[QUA TÓM TẮT (abstract)]**: chỉ mở trang `arxiv.org/abs/...` hoặc trang proceedings, thấy abstract/metadata. Không coi số là đã kiểm.
- **[QUA TÓM TẮT (thân bài, qua công cụ)]**: mở HTML/ar5iv của bài, nhưng nội dung đến tay tôi đã qua bộ tóm tắt của công cụ WebFetch (không phải tôi đọc từng dòng). Số trong bảng có thể sai chép; đã đánh dấu chỗ nghi ngờ. **Không có mục nào trong phiên này được gắn [ĐỌC TOÀN VĂN]**: không đọc được PDF (máy không có pdftotext/poppler), nên mọi thứ đều qua trung gian.
- **[SNIPPET]**: chỉ thấy trong kết quả tìm kiếm, chưa mở nguồn; không dùng làm bằng chứng.
- **[MANG TỪ GHI CHÚ CŨ]**: lấy từ ghi chú trước, chưa mở lại nguồn trong phiên này.
- **[TÍNH LẠI]**: số do tôi tự tính từ bảng; phụ thuộc độ đúng của bảng đã trích.
- **[ĐỀ XUẤT]** / **[SUY LUẬN]**: ý kiến của người ghi chú, không phải số đo.
- Đã xác minh tác giả/nơi đăng/năm/arXiv id bằng cách mở trang nguồn: xem "Bảng xác minh trích dẫn" ở cuối phần Q6. Hầu hết bài 2026 là bản preprint chưa bình duyệt; ghi rõ khi biết.
- Không dùng, không mở, không ghi bộ hỏi-đáp luật lao động Việt nào và không đọc gì liên quan tập đo giữ kín.

---

## Q1. Hệ nào định tuyến câu hỏi sang đường ký hiệu hay đường thần kinh, và quyết định định tuyến được đưa ra bằng cách nào?

### Takeaway
Cơ chế dự phòng phổ biến nhất trong tài liệu là **định tuyến theo thất bại thực thi** (không phân tích được/solver không trả đáp án thì quay về CoT), và nó **không bắt được bản hình thức hoá chạy được nhưng sai**. Các cách khác: bộ định tuyến là một LLM phân loại kiểu suy luận (Xu et al.), điểm phức tạp truy vấn + tải hệ thống (SymRAG), giữ đáp án LLM trừ khi nó nói "Uncertain" (Prove What You Can), cổng "đồng ý của mô hình quyết định" (Commit or Abstain), hoặc chia cố định lúc thiết kế theo từng yếu tố điều luật (Rulemapping). Không tìm thấy hệ pháp lý nào định tuyến theo kiểu câu hỏi trên văn bản luật rồi so với LLM thuần.

### Cited Findings: phân loại theo cái KÍCH HOẠT đường đi

**A. Lỗi phân tích/thực thi, rồi quay về CoT (Logic-LM).**
- Logic-LM (Pan, Albalak, Wang, Wang; Findings of EMNLP 2023, ACL id 2023.findings-emnlp.248): "For these un-executable cases, we fall back on using chain-of-thought to predict the answer." Bộ giải không trả đáp án khi công thức ký hiệu sai ngữ pháp; có thêm mô-đun tự sửa dùng thông báo lỗi của solver. [QUA TÓM TẮT (thân bài, qua công cụ)] — [ar5iv 2305.12295](https://ar5iv.labs.arxiv.org/html/2305.12295); [ACL Anthology](https://aclanthology.org/2023.findings-emnlp.248/)
- Table 3 (trước → sau tự sửa), tỷ lệ công thức thực thi được (Exe_Rate) / độ đúng khi thực thi được (Exe_Acc): GPT-4: PrOntoQA 100/83,2; ProofWriter 99,0/79,6; FOLIO 79,9→85,8 / 80,4→79,9; LogicalDeduction 100/87,6; AR-LSAT 32,6→39,8 / 60,0→58,8. Mô hình yếu hơn (cột "GPT-3.5" của Table 3): FOLIO 66,7→84,3; AR-LSAT 11,3→21,8. Tác giả: trên bài thật do chuyên gia soạn (FOLIO, AR-LSAT) "GPT-4's performance is notably less promising"; tự sửa tăng Exe_Rate nhưng độ đúng "tends to stagnate". [QUA TÓM TẮT (thân bài, qua công cụ)] — cùng nguồn. Lưu ý: không chắc cột "GPT-3.5" ở Table 3 là ChatGPT hay text-davinci-003 (đối chiếu số cho thấy khả năng là davinci); không dùng riêng cột này.
- Table 2 (Standard / CoT / Logic-LM, độ đúng %): GPT-4: PrOntoQA 77,40/98,79/83,20; ProofWriter 52,67/68,11/79,66; FOLIO 69,11/70,58/78,92; LogicalDeduction 71,33/75,25/87,63; AR-LSAT 33,33/35,06/43,04. ChatGPT: 47,40/67,80/61,00; 35,50/49,17/58,33; 45,09/57,35/62,74; 40,00/42,33/65,67; 20,34/17,31/26,41. text-davinci-003: 51,80/83,00/85,00; 36,16/48,33/71,45; 54,60/57,84/61,27; 41,33/48,33/62,00; 22,51/22,51/25,54. [QUA TÓM TẮT (thân bài, qua công cụ)] — cùng nguồn.
- **Phân tích lại từ Table 2 (xem Q2)**: số "39,2% / 18,4%" trong abstract tôi không tái lập được từ bảng; xem tính lại ở Q2.

**B. Lỗi thực thi hoặc bất đồng giữa hai lần chạy, rồi từ chối trả lời (abstain).** [MANG TỪ GHI CHÚ CŨ] (Jurayj, Holzenberger, Van Durme; AAAI 2026; arXiv 2508.21051): chương trình Prolog không chạy được, hoặc quá 10 giây, hoặc hai lần suy luận không đồng ý thì từ chối. Phiên này chỉ mở lại trang abstract để xác minh metadata: [arXiv 2508.21051](https://arxiv.org/abs/2508.21051) ("Accepted to AAAI 2026"; v3 5/2/2026) [QUA TÓM TẮT (abstract)]. Bài 2605.16052 cũng xác nhận "the Prolog pipeline lets the system abstain when generated code fails verification… substantially reduce[s] errors even though correct-decision rates don't improve over Direct QA" [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2605.16052](https://arxiv.org/html/2605.16052).

**C. solver trả unsat/unknown thì không phát kết luận; không có đường dự phòng sang LLM (L4L).** "L4L" (Chen, Cai, Hou, Dong; arXiv 2511.21033 v2, 5/3/2026; không nêu nơi đăng; luật hình sự Trung Quốc, Z3, GPT-5.2 cho cả pipeline): nếu solver trả unsat hoặc unknown, "the pipeline does not produce a verdict"; lõi unsat quay lại cho LLM tự hình thức hoá sửa đến khi nhất quán hoặc hết điều luật ứng viên. Điều luật chung (general provisions) kém điều cụ thể: F1 39,08 so với 31,14 cho GPT-5.2 ở LeCaRDv2. [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2511.21033v2](https://arxiv.org/html/2511.21033v2). Không nhầm hai loại số: RMSE tháng tù (12,72 so với 14,54 GPT-5.2 ở LeCaRDv2; 23,04 so với 28,48 ở LEEC) khác với "sentencing error" của bảng ablation (8,30 so với 8,78); tôi không trộn.

**D. Bộ định tuyến là LLM, phân loại kiểu suy luận cho từng câu con (Xu et al.).** "Adaptive LLM-Symbolic Reasoning via Dynamic Logical Solver Composition" (Xu, Beckmann, Valentino, Freitas; arXiv 2510.06774, 8/10/2025; chưa thấy nơi đăng): LLM phân rã câu hỏi, gắn nhãn LP/FOL/CSP/SMT; Router (cũng là LLM được nhắc) chọn solver (Pyke, Prover9, MiniZinc, Z3); khi không có solver phù hợp, "the Router will instantiate a neural solver modules with LLM" (dự phòng sang mô-đun thần kinh); CoT chỉ là baseline, không phải một tuyến. Tập hỗn hợp: GPT-4o 92,1 (CoT 70,7 khi có gợi ý định tuyến, 65,1 khi không); DeepSeek-V3.1 73,4; mô hình nhỏ trước/sau tinh chỉnh: Llama-3.1-8B 8,0→41,0; Qwen-2.5-7B 12,6→50,1. Độ đúng định tuyến: GPT-4o 98,0; DeepSeek-V3.1 99,3; Qwen-2.5-7B 97,7; Qwen-2.5-Coder-7B 92,9; Llama-3.1-8B 76,8. Định tuyến ngẫu nhiên kéo GPT-4o từ 92,1 xuống 29,0. [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2510.06774v1](https://arxiv.org/html/2510.06774v1). Bài trên bài toán suy luận hình thức tổng quát (PrOntoQA, ProofWriter, FOLIO, LogDed7, TRECtrials), không phải luật thành văn.

**E. Điểm phức tạp truy vấn + tải hệ thống (SymRAG).** Hakim, Adil, Velasquez, Song, NeSy 2025 (PMLR 284, tr. 540-564): định tuyến mỗi truy vấn sang đường symbolic/neural/hybrid dựa trên đặc trưng ngôn ngữ-cấu trúc và tải hệ thống; thử 2.000 truy vấn HotpotQA và DROP với Llama-3.2-3B và Mistral-7B; báo 97,6-100,0% exact match. [QUA TÓM TẮT (abstract)] — [PMLR](https://proceedings.mlr.press/v284/hakim25a.html). **Cờ đỏ**: 97,6-100% EM trên HotpotQA bằng mô hình 3B/7B không khớp các kết quả đã biết của bộ đó; chưa tìm cách tái lập; không dùng làm số tham chiếu. Kết quả tìm kiếm còn nói: chỉ symbolic thì 31,6% trên DROP [SNIPPET].

**F. Giữ đáp án LLM trừ khi LLM nói "Uncertain"; bộ chứng minh chỉ sửa các ca Uncertain (Prove What You Can).** Canoğlu và Qara (arXiv 2611.10319v1, 6/11/2026; chưa bình duyệt): LLM xuất cây chứng minh + nhãn thô; nếu định dạng hỏng thì gọi sửa một lần, vẫn hỏng thì dùng CoT (xảy ra 2/4.085 lượt); mỗi dẫn xuất được prover kiểm, dẫn xuất sai bị bỏ (không bị coi là bằng chứng chống mô hình); "Confident raw True/False verdicts are returned unchanged"; chỉ ca Uncertain mới được thử chứng minh giả thuyết và phủ định của nó; không chứng minh được thì vẫn Uncertain. Trung bình trên năm LLM (chỉ thấy tên ba: Gemini 3.1 Flash-Lite, GPT-5 Nano, Grok 4.3; hai mô hình còn lại tôi không thấy, nên không kết luận về độ mạnh của cả nhóm): FOLIO hybrid 88,4 so với Standard/CoT 80,0/80,9, Logic-LM 83,1; ProverQA 78,8 so với 65,4/65,0, Logic-LM 73,9; ProofWriter 96,8 so với 83,2/87,0, **autoformalization thuần 97,2 hơn hybrid**; PrOntoQA 100 so với 95,2/99,5. [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2611.10319](https://arxiv.org/html/2611.10319). Bài về suy luận logic tổng quát; không phải luật.

**G. Mô hình quyết định đồng ý thì nhận, không thì từ chối (Commit or Abstain).** Demir (arXiv 2610.29961, 21/10/2026, "under review"): mở rộng CaseHOLD bằng điều kiện bỏ trống (thay đáp án đúng ở 1.670/5.314 mục); khi không có đáp án đúng, LLM sinh văn bản vẫn chọn một đáp án ở 38-86% mục, mô hình quyết định thận trọng nhất 30%; trên CaseHOLD chuẩn, mô hình quyết định ngang LLM tốt nhất (88,1% so với 88,2%) với 1/55 chi phí; "Accepting an LLM's answer only when a decision model agrees halves its wrong citations." [QUA TÓM TẮT (abstract)] — [arXiv 2610.29961](https://arxiv.org/abs/2610.29961). Ngưỡng đồng ý cụ thể chưa thấy (cần thân bài).

**H. Một lần gọi kiểm chứng thêm để bắt mâu thuẫn đầu vào.** Sadowski và Chudziak (arXiv 2609.05928, 5/9/2026, nhận ICTAI 2026): các mô hình mạnh từ chối khi thiếu sự kiện nhưng "compute through injected contradictions", trả đáp án của đầu vào sạch ở 63-76% ca mà không báo mâu thuẫn; khi được hỏi ở chế độ "verify" thì bắt được phần lớn; "contradiction gate" (một lần gọi thêm) thu lại phần lớn ca bỏ sót, giá là mất tối đa ~5 điểm độ chính xác trên ca sạch. [QUA TÓM TẮT (abstract)] — [arXiv 2609.05928](https://arxiv.org/abs/2609.05928).

**I. Chia cố định lúc thiết kế theo yếu tố điều luật (Rulemapping), gần nhất với thiết kế phân tầng của đề tài.** von Cossel (arXiv 2605.16280, ngày nộp trên trang 10/4/2026 nhưng mã 2605 chỉ tháng 5/2026: **mã và ngày không khớp, cần kiểm lại**; Max Planck Institute for Comparative and International Private Law; chưa bình duyệt): luật sư dựng cây logic yếu tố cấu thành (AND/OR/XOR, có phủ định); tầng ký hiệu **quyết định lá nào giao cho LLM và lá nào tính tất định** (ví dụ thời hiệu tính từ ngày), gộp chân trị từ dưới lên gốc; LLM chỉ xét các lá "open-textured" (ví dụ "suited to disturb the public peace"), mỗi lá có ngữ cảnh chọn lọc từ bình luận/án lệ; đầu ra có/không được phân tích và kiểm trước khi đẩy lên. Bài toán: § 130(1) no. 1 StGB trên 868 bài đăng (đồng thuận người không chuyên). Precision 0,80-0,86, recall 0,82-0,89 cho cấu hình tốt; nhắc không giới hạn: 0,34-0,49 precision. Mistral Large: Rulemapping P 0,86/R 0,89, Long-Context P 0,49/R 0,69, Zero-Context P 0,35/R 0,89. GPT-4o: 0,83/0,84 so với 0,34/0,99 (long). Mô hình yếu/lệch hiệu chỉnh: DeepSeek V3 P 0,48/R 0,91 (báo quá tay), OSS 120B P 0,75/R 0,50, **GPT-5 mini P 0,73/R 0,14 (báo thiếu)**. Tập chuyên gia chỉ 102 hàng/9 dương tính: kết quả rất lệch (GPT-5 mini P 0,00/R 0,00). Không có đường dự phòng. [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2605.16280](https://arxiv.org/html/2605.16280).

**J. Định tuyến cho bài toán lập kế hoạch (không phải luật), đáng biết về nguyên lý.** "When Planning Problems Become Hard for LLMs" (Debnath, Adedigba, Mallipeddi; arXiv 2610.26964, 18/10/2026): theo abstract, hiệu quả định tuyến lai giữa LLM và bộ lập kế hoạch ký hiệu phụ thuộc nhiều vào **hiệu chỉnh theo kết quả quan sát của chính LLM đích** hơn là vào điểm độ khó cấu trúc nào được chọn; đổi tên vị từ làm thành công lập kế hoạch giảm 67,5%→40,0% (từ chối 0%). [QUA TÓM TẮT (abstract)] — [arXiv 2610.26964](https://arxiv.org/abs/2610.26964). Hai bài định tuyến khác (PRISM arXiv 2509.24377; định tuyến trên thiết bị biên arXiv 2609.35833) chỉ thấy trong kết quả tìm kiếm [SNIPPET]; không dùng.

**K. Hệ KHÔNG có định tuyến dù tên nghe như có.**
- ProSLM (Vakharia, Kufeldt, Meyers, Lane, Gilpin; accepted NeSy 2024, Springer LNAI vol. 14980, 2024; arXiv 2409.11589, nộp 17/9/2024; metadata đã xác minh trên [trang arXiv](https://arxiv.org/abs/2409.11589)): GPT-3.5 làm bộ sinh và bộ dịch (Anh→Prolog, Prolog→Anh), SWI-Prolog lùi chuỗi cho ngữ cảnh; kiểm tra từng sự kiện của câu trả lời LLM bằng truy vấn Prolog. **Không có định tuyến/dự phòng, không bộ dữ liệu chuẩn, không số đo**: chỉ bốn ví dụ định tính trên KB tay về UCSC; tự nhận "One clear limitation is having an incomplete KB, which then will make ProSLM return an inaccurate answer." [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv HTML 2409.11589v1](https://arxiv.org/html/2409.11589v1). Kết luận cho ghi chú: ProSLM **không** là bằng chứng số liệu cho hybrid.
- Faithful CoT (Lyu, Havaldar, Stein, Zhang, Rao, Wong, Apidianaki, Callison-Burch; IJCNLP-AACL 2023, tr. 305-329): hai giai đoạn dịch → solver, mọi câu đều đi qua cả hai; không có đường dự phòng theo mô tả; metadata xác nhận từ [ACL Anthology](https://aclanthology.org/2023.ijcnlp-main.20/) (trang không có abstract); mô tả "SOTA few-shot trên 7/10 bộ, 95+ trên 6" chỉ từ kết quả tìm kiếm [SNIPPET] (tìm kiếm trả [arXiv 2301.13379](https://arxiv.org/abs/2301.13379v3)).
- LINC (Olausson, Gu, Lipkin, Zhang, Solar-Lezama, Tenenbaum, Levy; EMNLP 2023 Main, Outstanding Paper, tr. 5153-5176): LLM làm bộ phân tích ngữ nghĩa sang FOL + prover; "StarCoder+ (15.5B) with LINC outperforms GPT-3.5 and GPT-4 with CoT on ProofWriter by absolute 38% and 10%"; GPT-4 + LINC hơn CoT 26% trên ProofWriter, "comparable" trên FOLIO; hai cách "distinct and complementary failure modes". [QUA TÓM TẮT (abstract)] — [arXiv 2310.15164](https://arxiv.org/abs/2310.15164). Không có định tuyến; đáng chú ý vì **lỗi bổ sung nhau** là cơ sở của việc kết hợp.
- SatLM (Ye, Chen, Dillig, Durrett; NeurIPS 2023): LLM viết đặc tả khai báo, prover tự động suy ra đáp án; hơn PAL 23% trên tập con GSM khó; SOTA trên LSAT và BoardgameQA. [QUA TÓM TẮT (abstract)] — [arXiv 2305.09656](https://arxiv.org/abs/2305.09656). Không có định tuyến.
- STAR (Rajasekharan, Zeng, Padalkar, Gupta; EPTCS 385, 2023, tr. 274-287, trong Proceedings ICLP 2023; arXiv 2302.03780): LLM phân tích ngữ nghĩa ra vị từ, ASP suy luận; lợi rõ hơn ở LLM nhỏ (theo tìm kiếm); **không liên quan đến luật** (tìm kiếm không thấy mảng statute). Metadata đã xác minh trên [trang arXiv](https://arxiv.org/abs/2302.03780); nội dung "lợi hơn ở LLM nhỏ" [SNIPPET].
- PROLEG: bài "Can Legislation Be Made Machine-Readable in PROLEG?" (Zin, Wehnert, Kong, Nguyen, Fungwacharakorn, Xue, Araszkiewicz, Goebel, Satoh, Nguyen; arXiv 2601.01477, 4/1/2026): một lời nhắc duy nhất biến Điều 6 GDPR thành quy tắc if-then và mã PROLEG, **chuyên gia pháp lý kiểm và sửa** rồi mới chạy; không số liệu. [QUA TÓM TẮT (abstract)] — [arXiv 2601.01477](https://arxiv.org/abs/2601.01477).

### Inferences
- **[SUY LUẬN] Định tuyến theo "chạy được hay không" chỉ bắt lỗi cú pháp, không bắt lỗi ngữ nghĩa.** GPT-4 trên PrOntoQA có Exe_Rate 100% nên dự phòng không bao giờ kích hoạt, nhưng Logic-LM 83,2 so với CoT 98,79 (Table 2): đường ký hiệu chạy trơn mà thua 15,6 điểm. Để không thua LLM thuần cần **tín hiệu thứ hai**: so khớp với đáp án trực tiếp (kiểu Commit or Abstain, hay "hai lần chạy đồng ý" của Jurayj) hoặc kiểm tính nhất quán bằng máy.
- **[SUY LUẬN] Định tuyến theo kiểu truy vấn có tiền lệ chỉ ở logic tổng quát (Xu et al.) và RAG tổng quát (SymRAG, cờ đỏ); chưa có trên văn bản luật.** Số 98% độ đúng định tuyến của Xu et al. chỉ cho bốn nhãn logic hình thức; Llama-8B chỉ 76,8%.
- **[SUY LUẬN] Rulemapping là mẫu "phân tầng tĩnh" gần nhất với thiết kế đề tài**: tầng ký hiệu giữ cấu trúc + phần tất định (ngày, ngưỡng), LLM chỉ xử lý nhận định mở. Điểm yếu: cây do luật sư dựng tay; mô hình yếu thất thường (GPT-5 mini R 0,14).

### Gaps
- Không tìm thấy hệ pháp lý nào có bảng "hybrid-với-dự-phòng so với LLM thuần so với ký hiệu thuần" trên **câu có/không/không đủ căn cứ kèm trích điều khoản** cho văn bản luật hành chính (xem "Chưa ai làm").
- Ngưỡng/quy tắc đồng ý cụ thể của Commit or Abstain, và công thức điểm phức tạp của SymRAG: chưa đọc thân bài.

---

## Q2. Số liệu công bố: hybrid-có-dự-phòng so với LLM thuần so với ký hiệu thuần; theo độ mạnh mô hình; khi nào kết quả đảo chiều?

### Takeaway
Biến quyết định chiều của kết quả là **AI hình thức hoá điều luật** và **mô hình mạnh đến đâu**. (1) Khi quy tắc luật do **người** mã hoá và LLM chỉ dịch ca (2605.16052), Prolog thắng rõ ở tính số, nhất là mô hình yếu, nhưng mô hình mạnh vẫn thắng ở entailment bằng trả lời trực tiếp. (2) Khi **LLM tự dịch điều luật** (Jurayj), đường ký hiệu thua trả lời trực tiếp ở hầu hết mô hình, và mô hình yếu sập (Qwen-32b: 2/100). (3) Ở logic tổng quát, lợi thế của Logic-LM so với CoT **co lại theo độ mạnh mô hình** (tính lại: +8,0 / +9,1 / +4,9 điểm cho ChatGPT / text-davinci-003 / GPT-4).

### Cited Findings

**Logic-LM: lợi thế co lại khi mô hình mạnh hơn [TÍNH LẠI từ Table 2, qua công cụ].** Trung bình đơn giản trên năm bộ (Standard / CoT / Logic-LM):
- ChatGPT: 37,67 / 46,79 / 54,83 (Logic-LM hơn CoT 8,04; hơn Standard 17,16).
- text-davinci-003: 41,28 / 52,00 / 61,05 (hơn CoT 9,05; hơn Standard 19,77).
- GPT-4: 60,77 / 69,56 / 74,49 (hơn CoT **4,93**; hơn Standard 13,72).
- Con số "39,2% hơn Standard và 18,4% hơn CoT" của abstract [MANG TỪ GHI CHÚ CŨ, cũng thấy qua công cụ] **không tái lập được** từ Table 2 bằng hiệu tuyệt đối trung bình (khoảng 17-20 và 8-9); có thể là tính tương đối hoặc một cách gộp khác; **chưa xác minh**, không trích số này như điểm phần trăm.
- Đảo chiều: GPT-4 trên PrOntoQA: CoT 98,79 > Logic-LM 83,20 (Exe_Rate 100%). Cũng ChatGPT trên PrOntoQA: CoT 67,80 > Logic-LM 61,00.
- **Bức tranh phủ so với độ chính xác của hình thức hoá chọn lọc [TÍNH LẠI + SUY LUẬN]**: GPT-4 trên AR-LSAT chỉ ~32,6% mục thực thi được, độ đúng khi thực thi 60,0%, độ đúng gộp 43,04. Suy ngược: phần phải dự phòng (67,4%) có độ đúng ~34,8% (gần CoT 35,06). Trên FOLIO (Exe 79,9%, Exe_Acc 80,4, gộp 78,92): phần dự phòng ~73,0%. Các số suy ngược này phụ thuộc Exe_Acc và Exe_Rate lấy từ hai bảng khác nhau; ghi là suy luận.

**Jurayj et al. (SARA, 100 ca số, LLM tự dịch điều luật sang Prolog, zero-shot)** [MANG TỪ GHI CHÚ CŨ]: Direct so với Prolog tự dịch: GPT-5 76/53; GPT-4.1 48/39; o3 56/75 (chỉ o3 thắng); DeepSeek-R1 74/38; Qwen-32b 13/2; Llama-70b 9/1. Với bản Prolog điều luật **dịch tay** + ví dụ: GPT-5 86, GPT-4.1 87, o3 81, DeepSeek-V3 78 nhưng "not directly comparable" (cần công người). Số trong bảng 2605.16052 Table 5 trùng khớp (GPT-5 Direct 76/24 so với Prolog 53/13; R1 74/26 so với 38/10) [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2605.16052](https://arxiv.org/html/2605.16052).

**Kordjamshidi, Aslan, Seshadri, Barrett, Santus (Bloomberg/MSU), arXiv 2605.16052, 15/5/2026, chưa bình duyệt: "Reasoners or Translators?" [QUA TÓM TẮT (thân bài, qua công cụ)].** Hybrid = LLM dịch **ca** sang sự kiện Prolog, solver chạy trên **quy tắc luật do người mã hoá**; baseline = LLM đọc toàn bộ điều luật và trả lời trực tiếp. Tập SARA (276 entailment: 176 train/100 test; 100 số: 80/20) và SARA+ (nhiễu quy tắc/số/diễn đạt lại, do GPT-5.2 sinh rồi người kiểm).
- Mô hình mạnh: Gemini 3 Pro entailment Direct 94,85 so với Prolog 86,80 (**Direct thắng**); số: 81,25 so với 87,5 (Prolog thắng).
- Mô hình yếu: GPT-4o số Direct 10,42 so với Prolog 82,30; GPT-4.1 41,67 so với 81,30; Llama-3.1-405B 8,3 so với 71,9 (**Prolog thắng lớn**).
- Tác giả: "Prolog-based reasoning significantly outperforms Direct QA on numerical inference when using the same LLMs as translators"; entailment cho mô hình mạnh, Direct vẫn dẫn; lợi mô hình tiên phong ~1-5% (tác giả nói, tôi không tái lập).
- Độ bền: GPT-5 entailment Direct từ 98 (SARA_En) xuống 73 (SARA_En^rc), Prolog giữ 95 ở cả bốn biến thể; trên tập con đơn giản SARA_Ee, Direct ngang hoặc hơn.
- Rò rỉ dữ liệu: độ đúng Direct entailment tương quan với mức nhiễm (Gemini 3 Pro 90,5-92,0%; GPT-5.2 67,1-73,0%; Claude Sonnet 4.5 55,7-61,0%; GPT-4.1 30,8-37,0%; GPT-4o 24,5-29,0%); tương quan với hiệu năng Prolog "weak". Chỉ là tương quan, tác giả nói không chứng minh nhân quả.
- Cảnh báo: Table 3 của bài dùng MSE cho số, không so với độ đúng; SARA+ do GPT-5.2 sinh; tôi chưa thấy số của chính 2605.16052 cho GPT-5/o3 trực tiếp so với Jurayj (có thể khác tập chia).

**Sadowski và Chudziak (KES 2025, arXiv 2506.16335): "Explainable Rule Application via Structured Prompting" [QUA TÓM TẮT (thân bài, qua công cụ)].** Tác vụ hearsay (LegalBench; 4 ví dụ few-shot, 95 test). Bước: nhận diện thuật ngữ (LLM) → trích vị từ (LLM) → áp quy tắc (solver SMT). F1: o1 0,929 so với few-shot 0,714 và CoT 0,767; o3-mini 0,867 so với 0,740/0,658; **nhưng** Claude 3.7 Sonnet 0,701 < few-shot 0,782; GPT-4o mini 0,657 < 0,699; Llama 3.3 70B 0,651 và DeepSeek V3 0,713 cũng dưới few-shot. Tức lợi ích **chỉ xuất hiện ở mô hình suy luận**; chiều ngược với 2605.16052 (mô hình yếu hưởng lợi nhiều nhất) vì khác thiết kế (ở đây LLM làm hai bước trích, lỗi trích lan truyền). Cờ: bài tự nói tăng 14,5 điểm cho o1 nhưng 0,929 − 0,714 ≈ 21,5; dòng "SD Direct" của o3-mini có thể sao chép từ dòng o1. Định nghĩa vị từ do nhà khoa học máy tính viết, không phải luật sư.

**DeonticBench (Dou, Brena, Deo, Jurayj, Zhang, Holzenberger, Van Durme; arXiv 2604.04443, 6/4/2026)** [QUA TÓM TẮT (abstract) phiên này; chi tiết bảng MANG TỪ GHI CHÚ CŨ]: 6.232 tác vụ; tốt nhất tập khó 44,4% trên SARA Numeric, 46,6 macro-F1 trên Housing. Chi tiết (ghi chú cũ): SARA Binary (có/không) Direct thắng 6/8 mô hình; Airline Prolog few-shot o3 90,8 so với Direct 37,8 nhưng zero-shot 18,5; "no model or mode consistently best". — [arXiv 2604.04443](https://arxiv.org/abs/2604.04443).

**Rulemapping** (xem Q1-I): mô hình mạnh được lợi lớn về precision (0,80-0,86 so với 0,34-0,49); mô hình yếu/lệch cho kết quả thất thường (GPT-5 mini R 0,14; DeepSeek V3 P 0,48). [QUA TÓM TẮT (thân bài, qua công cụ)].

**Xu et al.** (Q1-D): mô hình nhỏ chưa tinh chỉnh gần như không dùng được hệ định tuyến (Llama-3.1-8B 8,0); "most errors are invalid formalization" [QUA TÓM TẮT (thân bài, qua công cụ)].

**Tổng hợp ngược chiều từ miền không phải luật.**
- Amonkar, Kayan, Lai, Le Bras, Zhang, "A Reality Check of Language Models as Formalizers on Constraint Satisfaction Problems" (arXiv 2505.13252; v1 19/5/2025, v6 19/8/2026): 4 bộ, 6 LLM, 2 ngôn ngữ hình thức; LLM-làm-bộ-hình-thức-hoá "underperforms LLM-as-solver in 15 out of 24 model-dataset combinations" dù dễ kiểm chứng hơn. [QUA TÓM TẮT (abstract)] — [arXiv 2505.13252](https://arxiv.org/abs/2505.13252).
- He và Wang, "When Do Symbolic Solvers Enhance Reasoning in Large Language Models?" (arXiv 2512.03272, 2/12/2025): lợi chỉ khi bài "requires limited implicit reasoning but has a large search space"; GPT-4o tốt hơn ở suy diễn nông; solver giúp mạnh ở CSP cần quay lui; CodeLlama-13B với ví dụ khai báo có thể hơn GPT-4o trên Zebra khó. [QUA TÓM TẮT (abstract)] — [arXiv 2512.03272](https://arxiv.org/abs/2512.03272v1).
- Đánh giá chéo hai nhóm bài: "mô hình yếu hưởng lợi nhất" đúng khi **luật đã được người mã hoá** (2605.16052) hoặc khi tác vụ là tìm kiếm nặng (He-Wang; LINC StarCoder+), sai khi **LLM tự hình thức hoá** (Jurayj Qwen-32b 2/100; Xu et al. mô hình nhỏ chưa tinh chỉnh).

### Bảng đảo chiều (tóm tắt)

| Nguồn | Ai hình thức hoá luật/quy tắc | Mô hình yếu | Mô hình mạnh | Chiều | Nhãn |
|---|---|---|---|---|---|
| Logic-LM (tính lại Table 2) | LLM dịch từng bài logic | ChatGPT: +8,0 so với CoT | GPT-4: +4,9; PrOntoQA −15,6 | lợi co lại; đảo ở một bộ | [QUA TÓM TẮT (thân bài)] [TÍNH LẠI] |
| Jurayj SARA số | LLM dịch điều luật | Qwen-32b 2 so với Direct 13 | GPT-5 53 so với 76; o3 75 so với 56 | Direct thắng 8/9 mô hình | [MANG TỪ GHI CHÚ CŨ] |
| 2605.16052 | người mã hoá quy tắc, LLM dịch ca | GPT-4o số 10,42→82,30 | Gemini 3 Pro entail 94,85→86,80; số 81,25→87,5 | ký hiệu thắng số, yếu thắng nhiều nhất; Direct thắng entail mạnh | [QUA TÓM TẮT (thân bài)] |
| 2506.16335 hearsay | người định nghĩa vị từ; LLM trích | GPT-4o mini 0,657 < 0,699 | o1 0,929 > 0,714 | chỉ mô hình suy luận hưởng lợi | [QUA TÓM TẮT (thân bài)] |
| Rulemapping | luật sư dựng cây | GPT-5 mini R 0,14; V3 P 0,48 | Mistral Large P 0,86/R 0,89 | mô hình mạnh hưởng lợi, yếu thất thường | [QUA TÓM TẮT (thân bài)] |
| Xu et al. | LLM tự hình thức hoá | Llama-8B 8,0 (định tuyến 76,8%) | GPT-4o 92,1 so với CoT 70,7 | cần mô hình đủ mạnh | [QUA TÓM TẮT (thân bài)] |
| LINC | LLM dịch | StarCoder+ 15,5B +38 so với GPT-3.5 CoT | GPT-4 +26 ProofWriter, ngang FOLIO | mô hình nhỏ cộng solver ≥ GPT-4 CoT ở ProofWriter | [QUA TÓM TẮT (abstract)] |
| Prove What You Can | LLM dịch + prover kiểm dẫn xuất | trung bình năm LLM (chỉ thấy tên ba) | n/a | hybrid ≥ CoT (FOLIO +7,5; ProverQA +13,8) [TÍNH LẠI]; ProofWriter autoformalization thuần 97,2 > hybrid 96,8 | [QUA TÓM TẮT (thân bài)] |
| Amonkar et al. CSP | LLM sinh chương trình | n/a | formalizer thua solver 15/24 | đảo | [QUA TÓM TẮT (abstract)] |

### Inferences
- **[SUY LUẬN]** Kết quả "mô hình yếu hưởng lợi lớn" đòi hỏi quy tắc **không do mô hình yếu tự hình thức hoá**. Với đề tài (KB hình thức hoá bằng LLM mạnh một lần, cache, kiểm bằng máy; người dùng hỏi bằng mô hình bất kỳ), cấu hình giống 2605.16052 hơn giống Jurayj, nhưng chỉ khi chất lượng hình thức hoá được kiểm độc lập.
- **[SUY LUẬN]** Không có số nào cho câu hỏi có/không/không-đủ-căn-cứ trên văn bản luật hành chính. Số tốt nhất cho "không thua nhiều" là Logic-LM (+4,9 điểm với GPT-4, tính lại), Prove What You Can (hybrid ≥ CoT), và các cổng từ chối (Commit or Abstain halves wrong citations; contradiction gate ≤5 điểm), nhưng đều là logic tổng quát, thuế/số, hoặc CaseHOLD, không phải truy vấn "khoản/điểm" kiểu Bộ luật Lao động.
- **[SUY LUẬN]** Từ chối đổi lỗi thành "không đủ căn cứ"; cách tính điểm phụ thuộc nhãn vàng có ca "không đủ căn cứ" hay không (Jurayj: Prolog từ chối nhiều hơn, Direct sai nhiều hơn).

### Gaps
- Bảng thân bài của Prove What You Can chỉ xem 100k/183k ký tự đầu; không biết đầy đủ cấu hình "mô hình yếu/mạnh".
- Con số 39,2%/18,4% của Logic-LM chưa tái lập; có thể do cách gộp. Không biết "GPT-3.5" của Table 3 là mô hình nào.
- Không có mẫu 2605.16052 với o3/GPT-5 trực tiếp cạnh Prolog trên cùng chia dữ liệu như Jurayj.

---

## Q3. Hình thức hoá chọn lọc (một phần điều luật) và hình thức hoá lười (on-demand) có bộ nhớ đệm

### Takeaway
Có thiết kế **chọn lọc theo yếu tố** (Rulemapping: LLM chỉ ở lá mở; Machina Pauliana: chỉ Điều 42; L4L: hình thức hoá điều luật ứng viên theo từng ca), và có bằng chứng độc lập rằng hình thức hoá **không đơn điệu có lợi** (FORGE) và **không duy nhất** (Vernie-Grabmair), nên cần cổng kiểm. Hình thức hoá lười có bộ nhớ đệm **cho luật** chưa thấy; hai bài gần nhất (WiCER, Datalog REPL) không phải luật.

### Cited Findings
- **FORGE (Musallam; ICML 2026 listing; OpenReview nPr4T27Ejm; không có arXiv id):** "Measuring the Formalization Spectrum for Verifiable Legal Reasoning": bốn mức (zero-shot, chain-of-code, trình thông dịch quy tắc biên dịch + LLM trích sự kiện, trích theo ontology + áp quy tắc tất định) chạy trên cùng một runtime; tác vụ: thuế, entailment, diversity jurisdiction, Contract NLI. Kết luận: "formalization is useful but not monotonically beneficial"; tính số gắn chặt hợp với trình thông dịch biên dịch và schema tay; entailment/chuyển giao hợp với trích có ontology + giao diện tất định. Mọi thành phần ghi là tay-chế; phổ đo "decision-boundary designs" chứ không phải hình thức hoá tự động. Không có số trong abstract. [QUA TÓM TẮT (abstract)] — [ICML listing](https://icml.cc/virtual/2026/80597).
- **Rulemapping** (Q1-I): phân chia lá tất định/lá LLM do tầng ký hiệu quyết định lúc thiết kế. [QUA TÓM TẮT (thân bài, qua công cụ)].
- **Machina Pauliana** (Boven, Behnke, Graus; arXiv 2610.26241, nộp 19/10/2026; nhận JURIX 2026): mô hình Điều 42 Luật phá sản Hà Lan; lõi ký hiệu viết bằng Catala (pair programming), mô-đun thần kinh cấu trúc sự kiện thành đầu vào boolean/ngày và phân giải thuật ngữ mở bằng án lệ; cắt/gán nhãn án lệ có precision/recall cao trên 100 bản án gold; trên 10 ca gán tay "handles most criteria reasonably but struggles with the knowledge requirement"; độ sâu truy hồi không có tác dụng định lượng rõ. [QUA TÓM TẮT (abstract)] — [arXiv 2610.26241](https://arxiv.org/abs/2610.26241). Chọn **một điều luật** để hình thức hoá là bản chất của chọn lọc.
- Catala §121 (chỉ ~15% của §121 mã hoá được; Catala trọn 6 phạm vi 27 điều của trợ cấp gia đình Pháp): [MANG TỪ GHI CHÚ CŨ], chưa mở lại phiên này. Catala, OpenFisca, Blawx là động cơ một đường (luật mã hoá chạy hoặc không), **không có định tuyến/dự phòng sang văn bản** theo các mô tả đã thu thập [MANG TỪ GHI CHÚ CŨ].
- **L4L** (Q1-C): hình thức hoá điều luật ứng viên theo từng ca bằng autoformalizer; kết luận chỉ phát khi thỏa ràng buộc; điều khoản chung kém hơn điều khoản cụ thể. Chi phí mỗi ca: ~10,33 lượt gọi LLM, 107,36 s, ~$0,0819 (Table 8). [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2511.21033v2](https://arxiv.org/html/2511.21033v2). Không có bộ nhớ đệm giữa các ca theo mô tả.
- **Hình thức hoá không duy nhất:** Vernie và Grabmair, "By Their Fruits You Will Know Them" (arXiv 2605.25186; EMNLP 2026 proceedings; 24/5/2026, sửa 17/9/2026): mười điều khoản EU, chín LLM tiên phong; dùng SAT solver liệt kê ca mà hai hình thức hoá bất đồng; kết luận "behavioral divergence … essentially uncorrelated with structural agreement". [QUA TÓM TẮT (abstract)] — [arXiv 2605.25186](https://arxiv.org/abs/2605.25186).
- **Cổng kiểm tính trung thực của hình thức hoá:** Amrollahi, Lopez, Barrett, "Faithful Autoformalization via Roundtrip Verification and Repair" (arXiv 2604.25031; 27/4/2026, v3 21/9/2026): hình thức hoá → dịch ngược → hình thức hoá lại → kiểm tương đương logic; Texas Transportation Code và Parks and Wildlife Code, Claude Opus 4.6 và GPT-5.2; quy tắc trượt kiểm tương đương có "NLI drift" cao hơn 1,4-2,5 lần so với quy tắc qua; sửa theo phạm vi dùng chẩn đoán tốt nhất. [QUA TÓM TẮT (abstract)] — [arXiv 2604.25031](https://arxiv.org/abs/2604.25031). Ghi chú: cổng này dùng LLM (dịch ngược) nên **không đạt K5 "máy kiểm"** nếu dùng làm số chính; chỉ phần kiểm tương đương logic là tất định.
- **Biên dịch mù mất sự kiện (không phải luật):** WiCER (Huerta, arXiv 2605.07068, 8/5/2026): biên dịch wiki mù đạt 2,14-2,32 trên 5 so với RAG 3,46, tỷ lệ hỏng nặng 53-60%; vòng lặp kiểu CEGAR (thử thăm dò → tìm sự kiện bị bỏ → ghim) thu lại 80% chất lượng (3,24 so với 3,47 toàn ngữ cảnh), giảm 55% hỏng nặng; công lớn nhất đến từ chẩn đoán có đích (+0,95) không phải ghim chung (+0,16). [QUA TÓM TẮT (abstract)] — [arXiv 2605.07068](https://arxiv.org/abs/2605.07068).
- **Bộ nhớ đệm ký hiệu cho tác tử (không phải luật):** Lima và Pinheiro, "Cache the Knowledge, Not Just the Prompt: Dynamic Datalog…" (arXiv 2611.29709; 22/11/2026; AICCC 26): REPL Datalog cho phép thêm/bớt quy tắc, sự kiện suy ra tự cập nhật; tác tử tái dùng quan hệ đã lưu ở 179/180 ca; ít token hơn SQL/Python 23-82%. [QUA TÓM TẮT (abstract)] — [arXiv 2611.29709](https://arxiv.org/abs/2611.29709). Ngoài ra kết quả tìm kiếm nhắc xây đồ thị tri thức theo yêu cầu truy vấn có tái dùng (MuSiQue/HotpotQA/2Wiki) và CacheRAG; **chỉ thấy snippet, chưa mở**, không dùng [SNIPPET].

### Inferences
- **[SUY LUẬN]** Ba kỹ thuật tái dùng được cho thiết kế "hình thức hoá lười có cache": (i) quyết định lá nào tất định lá nào LLM lúc thiết kế (Rulemapping); (ii) cổng kiểm đã hình thức hoá bằng tương đương logic/đối chiếu hai bản (Vernie-Grabmair, Amrollahi); (iii) chẩn đoán có đích để vá chỗ mất thay vì biên dịch mù (WiCER). Chưa có bài nào làm ba thứ này cho **một bộ luật** và đo chi phí cache.
- **[SUY LUẬN]** Rủi ro của hình thức hoá lười: một điều hình thức hoá lúc có câu hỏi có thể khác khi hình thức hoá lúc khác (Vernie-Grabmair: bản hình thức hoá khác nhau cho quyết định khác nhau); nên cache theo băm (điều, phiên bản prompt, mô hình) và coi bản đã cache là cố định.

### Gaps
- Không tìm thấy bài đo hiệu ứng phủ một phần của hình thức hoá lên độ chính xác đầu cuối trên một bộ luật (xem "Chưa ai làm").
- FORGE: không đọc được thân bài và bảng số (chỉ trang ICML).

---

## Q4. Vai trò thần kinh và ký hiệu theo bước trong tài liệu (bảng tái dùng)

### Takeaway
Phân vai ổn định qua các hệ: LLM làm **ngữ nghĩa** (trích sự kiện từ văn bản tự do, gán vị từ, xử lý khái niệm mở, diễn đạt), phần ký hiệu làm **cấu trúc, suy luận, kiểm chứng và giải thích bằng vết**. Điểm khác nhau chính là ai viết quy tắc (người, LLM, hay LLM rồi chuyên gia duyệt) và bước kiểm nào dùng máy.

### Bảng vai trò (mỗi ô kèm nguồn)

| Bước | Vai trò thần kinh (LLM) | Vai trò ký hiệu/tất định | Ví dụ và nguồn | Nhãn |
|---|---|---|---|---|
| Trích cấu trúc văn bản (Điều/Khoản/Điểm, tham chiếu, ngày) | Chỉ khi cấu trúc mờ | regex/phân tích cú pháp, đồ thị liên kết | Prior et al. dùng regex cho ngày "as-of" (ghi chú cũ); Rulemapping tính thời hiệu tất định từ ngày | [MANG TỪ GHI CHÚ CŨ]; [QUA TÓM TẮT (thân bài)] 2605.16280 |
| Trích sự kiện từ ca/câu hỏi tự do | Có (dịch ca sang vị từ/boolean/số/ngày) | Kiểm kiểu và miền giá trị, phân tích cú pháp xác nhận | 2605.16052 (ca→Prolog), Sadowski (trích thuật ngữ, vị từ), Rulemapping (có/không ở lá) | [QUA TÓM TẮT (thân bài)] |
| Hình thức hoá điều luật thành quy tắc | Đề xuất (LLM một lần) hoặc chỉ phụ trợ | Biên dịch/kiểm cú pháp; con người duyệt; kiểm chéo hai bản | PROLEG-GDPR (một lời nhắc rồi chuyên gia duyệt); Jurayj (LLM tự dịch: thua Direct); Catala/Machina Pauliana (người viết, LLM phụ) | [QUA TÓM TẮT (abstract)] 2601.01477; [MANG TỪ GHI CHÚ CŨ] |
| Xử lý khái niệm mở (open-textured) | Có (phán đoán một lá) | Đóng khung: quyết định lá nào, giới hạn đầu ra, kiểm hợp lệ | Rulemapping (lá "suited to disturb the public peace"); Machina Pauliana (thuật ngữ mở thành đầu vào boolean) | [QUA TÓM TẮT (thân bài)]; [MANG TỪ GHI CHÚ CŨ] |
| Suy luận/áp quy tắc | Không (hoặc chỉ khi dự phòng) | solver: Prolog, Z3/SMT, ASP, Prover9 | L4L (Z3), 2605.16052 (Prolog), Sadowski (SMT), Xu et al. (Pyke/Prover9/MiniZinc/Z3) | [QUA TÓM TẮT (thân bài)] |
| Liên kết/định tuyến | LLM phân loại kiểu suy luận hoặc đánh giá | Quy tắc định tuyến, thất bại thực thi, điểm phức tạp, cổng nhất quán | Xu et al. (Router LLM), SymRAG (điểm), Logic-LM (thất bại thực thi), Commit or Abstain | xem Q1 |
| Kiểm chứng đầu ra | Không dùng LLM kiểm LLM (K5) | solver unsat/unknown → từ chối; kiểm dẫn xuất bằng prover; SAT liệt kê bất đồng giữa hai hình thức hoá | L4L (unsat core), Prove What You Can (prover loại dẫn xuất sai), Vernie-Grabmair | [QUA TÓM TẮT] |
| Từ chối/không đủ căn cứ | Có thể (verify call) | Quy tắc từ chối: không thực thi, quá giờ, bất đồng | Jurayj (abstain), contradiction gate (2609.05928) | [QUA TÓM TẮT] |
| Giải thích | Diễn đạt lại vết | Vết chứng minh/cây quy tắc là bản giải thích | ProSLM (mục tiêu: lùi chuỗi → ngữ cảnh); Faithful CoT ("explanation faithful vì đáp án đến từ chạy chuỗi"); L4L (kết quả solver không lộ trực tiếp cho người dùng, qua LLM diễn đạt) | [QUA TÓM TẮT] |

Nguồn cho các ô trên đã nêu ở Q1-Q3; bảng là tổng hợp của người ghi chú **[SUY LUẬN]**, không phải bảng của bài nào. Lưu ý: bài "NeuroSymbolic AI for Legal AI-TRISM" (Tilwani, Saxena, Padia, Parthasarathy, Gaur; arXiv 2606.15646, mục ghi 5/4/2026 không khớp mã số 2606: **cần kiểm lại ngày**) là bài vị thế; **phần được đo là "purely neural"** (RASOR, CUAD: ảo giác từ ~75% xuống dưới 40%; độ đúng 52% so với 38%); phần ký hiệu chỉ đề xuất, nên **không dùng làm bằng chứng cho hybrid**. [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2606.15646](https://arxiv.org/html/2606.15646).

### Gaps
- Không có bài nào đo riêng đóng góp của từng bước trong bảng (ablation theo bước) trên luật thành văn, trừ L4L (bỏ suy luận hình thức: sai số án 8,30 → 20,87 tháng; G-F1 xuống 25,29%) [QUA TÓM TẮT (thân bài, qua công cụ)] và Sadowski (SD-Direct không SMT: o1 0,835 so với 0,929).

---

## Q5. Cập nhật 2025-2026: lợi thế hình thức hoá có co lại với mô hình suy luận mạnh hơn không? Bằng chứng mạnh nhất hai phía

### Takeaway
Hai phía đều có bằng chứng, đo ở những chỗ khác nhau. **Cho** (hình thức hoá/ký hiệu có giá trị kể cả với mô hình mạnh): độ bền trước nhiễu quy tắc, độ trôi mô hình, lỗi chuỗi ngoại lệ, khả năng bắt mâu thuẫn. **Chống**: trên bài suy luận nông hoặc câu có/không, trả lời trực tiếp bằng mô hình tiên phong ngang hoặc hơn; LLM tự dịch điều luật thường tệ hơn trả lời trực tiếp; bài hình thức hoá thua solver ở CSP. Cả hai phía đều chủ yếu là preprint 2026 chưa bình duyệt.

### Cited Findings: CHO

- **Độ bền trước biến đổi quy tắc/số:** 2605.16052 SARA+: GPT-5 entailment Direct giảm 98 → 73 dưới nhiễu quy tắc+ca; Prolog giữ 95 ở cả bốn biến thể; tác giả: "externalizing reasoning largely eliminates the generalization gap". Điểm Direct tương quan với mức nhiễm dữ liệu. SARA+ do GPT-5.2 sinh. [QUA TÓM TẮT (thân bài, qua công cụ)] — [arXiv 2605.16052](https://arxiv.org/html/2605.16052).
- **Sụp đổ chuỗi ngoại lệ và trôi mô hình:** Simpson, Kozak, Doake, "Confidently Wrong: Exception Chain Collapse in Frontier LLM Rule Evaluation" (arXiv 2607.23386; 25/7/2026; working paper v3.13.0; **bài của chính nhà bán hệ Aethis, không phải nghiên cứu độc lập**): 225 kịch bản, bốn miền quy định; giữa tháng 3 và 4/2026 một số ô lỗi tự đóng dưới cùng alias mô hình (GPT-5.4 bảo hiểm xây dựng 96,6% → 100% cùng lời nhắc); mở rộng đối kháng 20 kịch bản: engine SMT 20/20, một trong bốn cấu hình tiên phong 20/20, ba cấu hình còn lại (gồm mô hình mạnh nhất của Anthropic) sai cùng một ca khoảng trống phủ; 949 ca LegalBench giữ lại, engine chính xác hơn có ý nghĩa cả ba mô hình (McNemar gộp p ≤ 0,003; lợi tới +41 điểm trên tác vụ nhiều điều kiện chọn lọc). [QUA TÓM TẮT (abstract)] — [arXiv 2607.23386](https://arxiv.org/abs/2607.23386). Cần đọc kỹ ai viết các mã hoá quy tắc ("LLMs write rules from authoritative sources") và tác vụ nào được chọn trước khi dùng.
- **Bắt mâu thuẫn bằng một bước verify (mô hình tiên phong tính qua mâu thuẫn):** 2609.05928 (Q1-H). [QUA TÓM TẮT (abstract)].
- **Abstain giảm sai:** Jurayj và 2605.16052 (từ chối làm giảm lỗi dù không tăng đúng); Commit or Abstain (giảm một nửa trích dẫn sai). 
- **Điều kiện cuối nhận đầu ra "đã chứng minh":** Prove What You Can, hybrid ≥ CoT trên hai bộ khó ở mô hình rẻ (Q1-F). [QUA TÓM TẮT (thân bài, qua công cụ)].
- **Mô hình nhỏ + solver ≥ mô hình lớn CoT** (LINC; He-Wang CodeLlama-13B với ví dụ khai báo vượt GPT-4o trên Zebra khó). [QUA TÓM TẮT (abstract)].

### Cited Findings: CHỐNG

- **Trả lời trực tiếp ngang/hơn ở mô hình mạnh:** Gemini 3 Pro entailment Direct 94,85 > Prolog 86,80 (2605.16052); Jurayj GPT-5 76 > 53, DeepSeek-R1 74 > 38; DeonticBench SARA Binary Direct thắng 6/8 mô hình. [QUA TÓM TẮT / MANG TỪ GHI CHÚ CŨ].
- **Lợi thế Logic-LM co khi mô hình mạnh hơn** (+8,0/+9,1 → +4,9; PrOntoQA đảo). [TÍNH LẠI, Q2].
- **Hình thức hoá thua solver trực tiếp ở CSP:** Amonkar et al. (15/24). **Solver chỉ giúp khi suy luận ẩn ít, không gian tìm kiếm lớn:** He-Wang. [QUA TÓM TẮT (abstract)].
- **Hình thức hoá không duy nhất, bất đồng giữa chín LLM tiên phong ở mười điều EU:** Vernie-Grabmair; **trượt kiểm tương đương dẫn tới NLI drift cao hơn 1,4-2,5 lần:** Amrollahi et al. [QUA TÓM TẮT (abstract)].
- **Rò rỉ dữ liệu có thể phóng đại cả hai phía:** 2605.16052; DeonticBench/SARA đã là tập công khai. 
- **Hình thức hoá một đạo luật bị thu hẹp:** Catala §121 ~15% [MANG TỪ GHI CHÚ CŨ]. IRC §121 (Yadamsuren, Platt, Diaz; arXiv 2511.11954, 15/11/2025, preprint, không ghi nơi đăng): GPT-4o phát hiện mâu thuẫn ở 1/3 chiến lược (33%); lời nhắc ngôn ngữ tự nhiên đạt "100% rule coverage" so với Prolog 66%; chỉ 3 chiến lược [QUA TÓM TẮT (abstract)] — [arXiv 2511.11954](https://arxiv.org/abs/2511.11954). Hợp đồng bảo hiểm: Kant, Kant, Nabi, Carlson, Ma, "Equitable Access to Justice: Logical LLMs Show Promise" (arXiv 2410.09904, 13/10/2024, không ghi nơi đăng): GPT-4o không mã hoá được hợp đồng bảo hiểm đơn giản, o1-preview làm được [QUA TÓM TẮT (abstract)] — [arXiv 2410.09904](https://arxiv.org/abs/2410.09904); bài tiếp theo cùng nhóm (số 9 ca, Prolog không hướng dẫn thường tệ hơn trực tiếp) là Kant, Nabi, Kant, Scharrer, Ma, Nabi, "Towards Robust Legal Reasoning: Harnessing Logical LLMs in Law" (arXiv 2502.17638, 24/2/2025, không ghi nơi đăng) [QUA TÓM TẮT (abstract)] — [arXiv 2502.17638](https://arxiv.org/abs/2502.17638); chi tiết 9 ca [MANG TỪ GHI CHÚ CŨ]. Lưu ý: ghi chú cũ gộp hai bài này và hai bài có danh sách tác giả khác nhau.

### Inferences
- **[SUY LUẬN]** Hai phía không mâu thuẫn nếu tách tiêu chí: độ đúng trên mục chuẩn sạch (Direct mạnh) và độ bền/kiểm chứng/giải thích (ký hiệu mạnh). Đề tài có mục tiêu "gần ngang LLM, được thêm tất định + giải thích + kiểm chứng" khớp bên "cho".
- **[ĐỀ XUẤT]** Câu hỏi Bộ luật Lao động có/không phần lớn nông và nặng diễn giải; lớp logic nên trả lợi chủ yếu ở ngưỡng, ngày, ngoại lệ chuỗi (đúng chỗ sụp đổ chuỗi ngoại lệ và SARA+ chỉ ra), còn lại để truy hồi + LLM. Điều này ủng hộ phân tầng chọn lọc, nhưng **chưa có số đo cho tiếng Việt hoặc cho điều luật hành chính nhiều Khoản/Điểm**.
- **[ĐỀ XUẤT] Hiệu chỉnh kỳ vọng "thua ít" (sửa sau khi duyệt):** +4,9 điểm của Logic-LM so với CoT là mức lợi trên **câu đố logic sạch**, không phải ngân sách tổn thất cho luật. Bằng chứng gần nhất với bài toán của đề tài (câu có/không trên điều luật) cho chiều ngược: entailment của 2605.16052, Gemini 3 Pro Direct 94,85 so với Prolog 86,80 (đường logic thua ~8,05 điểm [TÍNH LẠI]); DeonticBench SARA Binary (ghi chú cũ): Direct thắng 6/8 mô hình, ví dụ Claude 70,0 so với Prolog zero-shot 43,9 (thua ~26,1 điểm [TÍNH LẠI]) [MANG TỪ GHI CHÚ CŨ]. Nên với câu có/không, đường hình thức **thuần** thua trả lời trực tiếp của mô hình mạnh khoảng **8 đến 26 điểm**; đó là khoảng cách mà dự phòng hoặc tín hiệu thứ hai phải thu hồi. Logic-LM chỉ cho thấy biên có thể đạt của thiết kế dự phòng trên logic sạch, không phải trên điều luật. Không dùng 39,2%/18,4% (chưa tái lập được).
- **[ĐỀ XUẤT]** Nên đo hai chế độ trong đề tài: (1) hybrid-có-dự-phòng và (2) LLM thuần cùng mô hình, và báo cáo cả tỷ lệ "không đủ căn cứ" (cách tính điểm phụ thuộc nhãn vàng có ca "không đủ căn cứ" hay không).

### Gaps
- Chưa có phép đo trực tiếp "hybrid-có-dự-phòng so với LLM thuần" với mô hình suy luận 2026 (GPT-5.x, Claude 4.x-5.x, Gemini 3) trên **văn bản luật dạng điều khoản** (chỉ thuế/số học SARA).
- Các số của Aethis chưa kiểm độc lập; chưa mở thân bài.

---

### Bảng xác minh trích dẫn (tác giả, nơi đăng, năm, id: đã mở trang nguồn trong phiên này)

| Bài | Tác giả (đã đối chiếu trên trang) | Nơi đăng/năm | arXiv/ID | Ghi chú |
|---|---|---|---|---|
| Logic-LM | Liangming Pan, Alon Albalak, Xinyi Wang, William Wang | Findings of EMNLP 2023 | 2305.12295; ACL 2023.findings-emnlp.248 | |
| Faithful CoT | Qing Lyu, Shreya Havaldar, Adam Stein, Li Zhang, Delip Rao, Eric Wong, Marianna Apidianaki, Chris Callison-Burch | IJCNLP-AACL 2023, tr. 305-329 | 2301.13379 | trang ACL không có abstract |
| LINC | Olausson, Gu, Lipkin, Zhang, Solar-Lezama, Tenenbaum, Levy | EMNLP 2023 Main (Outstanding Paper), tr. 5153-5176 | 2310.15164 | |
| SatLM | Xi Ye, Qiaochu Chen, Isil Dillig, Greg Durrett | NeurIPS 2023 | 2305.09656 | |
| ProSLM | Priyesh Vakharia, Abigail Kufeldt, Max Meyers, Ian Lane, Leilani Gilpin | accepted NeSy 2024; Springer LNAI vol. 14980, 2024 | 2409.11589 | trang arXiv mở; số trang 291-304 chỉ từ tìm kiếm, chưa xác minh |
| Jurayj et al. | William Jurayj, Nils Holzenberger, Benjamin Van Durme | AAAI 2026 | 2508.21051 | |
| DeonticBench | Dou, Brena, Deo, Jurayj, Zhang, Holzenberger, Van Durme | arXiv 6/4/2026; không ghi nơi đăng | 2604.04443 | |
| Reasoners or Translators? | Parisa Kordjamshidi, Samer Aslan, Madhavan Seshadri, Leslie Barrett, Enrico Santus | arXiv 15/5/2026 | 2605.16052 | tên bài trên trang: "Contamination-aware Evaluation and Neuro-Symbolic Robustness in Tax Law" |
| Explainable Rule Application via Structured Prompting | Albert Sadowski, Jarosław A. Chudziak | KES 2025 | 2506.16335 | |
| Solving versus Verifying | Albert Sadowski, Jarosław A. Chudziak | ICTAI 2026 (nhận) | 2609.05928 | |
| L4L (Towards Trustworthy Legal AI through LLM Agents and Formal Reasoning) | Chen Linze, Cai Yufan, Hou Zhe, Dong Jin Song | arXiv v2 5/3/2026 | 2511.21033 | không nêu nơi đăng |
| Adaptive LLM-Symbolic Reasoning… | Lei Xu, Pierre Beckmann, Marco Valentino, André Freitas | arXiv 8/10/2025 | 2510.06774 | kết quả tìm kiếm có gợi ý một bản EACL 2026; **chưa xác minh**, đừng ghi nơi đăng |
| SymRAG | Safayat Bin Hakim, Muhammad Adil, Alvaro Velasquez, Houbing Herbert Song | NeSy 2025, PMLR 284 tr. 540-564 | 2506.12981 | cờ đỏ số liệu |
| Prove What You Can | Ada Canoğlu, Sadiq Qara | arXiv 6/11/2026 | 2611.10319 | |
| Commit or Abstain? | M. Mikail Demir | arXiv 21/10/2026, under review | 2610.29961 | |
| Rulemapping | Oskar von Cossel | arXiv 10/4/2026 | 2605.16280 | |
| When Planning Problems Become Hard… | Mayukh Debnath, Adeyinka Adedigba, Rammohan Mallipeddi | arXiv 18/10/2026 | 2610.26964 | |
| Reality Check of LMs as Formalizers on CSPs | Rikhil Amonkar, Ceyhun Efe Kayan, Qimei Lai, Ronan Le Bras, Li Zhang | arXiv v1 19/5/2025, v6 19/8/2026 | 2505.13252 | |
| When Do Symbolic Solvers Enhance Reasoning… | Zhiyuan He, Dingmin Wang | arXiv 2/12/2025 | 2512.03272 | |
| A Comparative Study of Neurosymbolic AI Approaches… | Michael K. Chen | NeSy 2025 (nhận) | 2508.03366 | chỉ abstract; không dùng số |
| FORGE | Mohamed Adel Musallam | ICML 2026 listing; OpenReview | không có arXiv | |
| Confidently Wrong | Paul Simpson, John Kozak, Lisa Doake | arXiv 25/7/2026 | 2607.23386 | bài của nhà bán Aethis |
| By Their Fruits You Will Know Them | Julius Vernie, Matthias Grabmair | EMNLP 2026 (Proceedings) | 2605.25186 | |
| Faithful Autoformalization via Roundtrip… | Daneshvar Amrollahi, Jerry Lopez, Clark Barrett | arXiv 27/4/2026, v3 21/9/2026 | 2604.25031 | |
| Can Legislation Be Made Machine-Readable in PROLEG? | May-Myo Zin, Sabine Wehnert, Yuntao Kong, Ha-Thanh Nguyen, Wachara Fungwacharakorn, Jieying Xue, Michał Araszkiewicz, Randy Goebel, Ken Satoh, Le-Minh Nguyen | arXiv 4/1/2026 | 2601.01477 | |
| WiCER | Juan M. Huerta | arXiv 8/5/2026 | 2605.07068 | |
| Cache the Knowledge… Dynamic Datalog | Bruno Rucy Carneiro Alves de Lima, Victor Henrique Cabral Pinheiro | AICCC 26 | 2611.29709 | |
| Towards Robust Legal Reasoning (Kant et al.) | Manuj Kant, Sareh Nabi, Manav Kant, Roland Scharrer, Megan Ma, Marzieh Nabi | arXiv 24/2/2025 | 2502.17638 | không ghi nơi đăng |
| NeuroSymbolic AI for Legal AI-TRISM | Deepa Tilwani, Yash Saxena, Ankur Padia, Srinivasan Parthasarathy, Manas Gaur | arXiv | 2606.15646 | **ngày 5/4/2026 trên trang không khớp mã 2606**; bài vị thế, phần đo là thuần thần kinh |

**Đã mở trang abstract ở lượt xác minh cuối (metadata đúng như đã ghi trong thân bài):** ProSLM 2409.11589; STAR 2302.03780 (EPTCS 385 tr. 274-287, ICLP 2023); Machina Pauliana 2610.26241 (Daan Boven, Gregor Behnke, David Graus; JURIX 2026); IRC §121 2511.11954 (Borchuluun Yadamsuren, Steven Keith Platt, Miguel Diaz; preprint); hợp đồng bảo hiểm 2410.09904 (Manuj Kant, Manav Kant, Marzieh Nabi, Preston Carlson, Megan Ma); "Closing the Loop" 2606.23913 (Armin Heydari, Torben Leowald; arXiv 22/6/2026, chưa có nơi đăng, kiến trúc/đề xuất, chưa đo: mô tả "provable correctness cho phần tính toán, structural guarantees cho phần mở"). Chỉ metadata và abstract; thân bài không đọc.

**Chưa mở trong phiên này (chỉ dùng như [MANG TỪ GHI CHÚ CŨ] hoặc [SNIPPET])**: Catala (ICFP 2021); PRISM 2509.24377; định tuyến biên 2609.35833; Neuro-Symbolic AI for Korean Criminal Law 2607.19740 (chỉ thấy tiêu đề); 2507.09751; 2410.13284; 2607.08456. Bài về ANGELIC/Bộ luật Dân sự Nhật (bắt gặp qua một tài liệu Google Docs không rõ tác giả/nơi đăng): **không xác minh được bài gốc**, không gắn vào id nào (ban đầu dễ nhầm với 2511.21033, nhưng đó là L4L). Không dùng.

**Cảnh báo chung:** (i) hầu hết nguồn 2026 chưa bình duyệt; (ii) số trích bằng công cụ có thể sai chép; (iii) không có bài nào ở đây dùng dữ liệu luật Việt.

---

## Chưa ai làm

Mỗi mục là khoảng trống theo các tìm kiếm tôi đã chạy, **không khẳng định là không tồn tại**.

1. **[CHƯA TÌM THẤY] Đo hybrid-có-dự-phòng trên câu có/không/không-đủ-căn-cứ kèm trích điều khoản trên một bộ luật hành chính nhiều Điều/Khoản/Điểm, so với LLM thuần cùng mô hình.** Tìm: "neurosymbolic legal question answering LLM answer set programming statutes fallback to LLM"; "neuro-symbolic legal reasoning hybrid LLM Prolog compared to LLM only accuracy abstain unparsable fall back direct answer"; "LLM Catala OpenFisca rules as code hybrid retrieval benefits eligibility question answering evaluation". Chỉ thấy thuế/số học (SARA), CaseHOLD, hearsay, một tội danh.
2. **[CHƯA TÌM THẤY] Đường cong phủ so với độ chính xác của hình thức hoá chọn lọc trên cả một bộ luật** (phần trăm điều khoản hình thức hoá được so với độ đúng đầu cuối). Tìm: "selective formalization only part of statute LLM autoformalization lazy on-demand legal rules caching". Gần nhất: Logic-LM (phủ theo Exe_Rate, bài logic), Rulemapping (một tội), FORGE (phổ thiết kế, tay-chế).
3. **[CHƯA TÌM THẤY] Hình thức hoá lười theo câu hỏi, có bộ nhớ đệm và cố định theo băm, cho luật.** Tìm: "query-driven on-demand knowledge construction LLM compile rules at query time cache symbolic reuse". Gần nhất nhưng không phải luật: WiCER, Datalog REPL, đồ thị tri thức theo yêu cầu [SNIPPET].
4. **[CHƯA TÌM THẤY] Định tuyến theo kiểu câu hỏi (ngưỡng/ngày/ngoại lệ so với nặng diễn giải) trên văn bản luật, đo so với LLM thuần.** Tìm: "adaptive routing between symbolic solver and chain-of-thought LLM reasoning hybrid router"; "confidence-based routing LLM answer vs formal verification neurosymbolic selective prediction abstain legal". Định tuyến có đo chỉ ở logic tổng quát (Xu et al.), RAG tổng quát (SymRAG, số nghi ngờ), lập kế hoạch.
5. **[CHƯA TÌM THẤY] Dự phòng bằng hai tín hiệu (thất bại thực thi + bất đồng với đáp án trực tiếp) có đo tổn thất độ đúng so với LLM thuần trên luật.** Tìm cùng các truy vấn mục 4 và "Logic-LM fallback chain-of-thought when symbolic solver fails execution rate". Có từng mảnh (Logic-LM, Jurayj, Commit or Abstain) chưa ghép.
6. **[CHƯA TÌM] Luật tiếng Việt về hybrid ký hiệu-thần kinh có định tuyến/dự phòng, và StatuteBench-style work.** Không chạy truy vấn nào cho hai ý này (cố ý tránh tiếng Việt về luật lao động để không chạm tập niêm phong; "StatuteBench" bỏ sót). Đây là chưa tìm, không phải chưa thấy; không suy ra là không có.
7. **[CHƯA TÌM THẤY] Bài tái lập độc lập số của Aethis/"exception chain collapse" và SymRAG.** Tìm: "reasoning models vs Logic-LM neuro-symbolic comparison 2025" và đọc kết quả tìm kiếm liên quan; chỉ thấy bài gốc.
8. **[CHƯA TÌM THẤY] Bài ANGELIC / Bộ luật Dân sự Nhật gốc** ("matches a baseline LLM" trên câu có/không). Tìm: "ANGELIC domain models Japanese Civil Code bar exam yes/no questions LLM neuro-symbolic contestable explanations" chỉ ra một Google Docs không rõ tác giả; không xác minh.
