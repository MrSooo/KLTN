# Xây dựng cơ sở tri thức/đồ thị tri thức bằng LLM (2023–2026): bằng chứng về lợi ích của cấu trúc, cách thất bại, thiết kế có provenance và cập nhật tăng dần

Ghi chú nhãn (tra 2026-12-06, WebSearch+WebFetch; chưa chạy thí nghiệm nào; không truy vấn nào chứa tên dự án/dữ liệu): [ĐỌC TÀI LIỆU] = rút từ trang đã mở qua WebFetch (mô hình nhỏ rút trích nên chữ trích có thể lệch nhẹ; số đọc từ bảng chưa đối chiếu PDF); [ĐỀ XUẤT] = suy luận của tôi; [CHƯA ĐO] = không có số đo; "chưa xác minh" = không có URL kèm trích nguyên văn (chỉ thấy tóm tắt tìm kiếm hoặc PDF không đọc được). Hầu hết số liệu do chính tác giả hệ thống tự báo, nhiều bài chấm bằng LLM-judge (mục 4).

---

## 1. Đối chứng RAG vs GraphRAG: tác vụ nào cấu trúc giúp, tác vụ nào thua, chi phí bao nhiêu

### Takeaway
Cấu trúc đồ thị thắng ở câu hỏi nhiều bước/tổng hợp toàn cục/"sensemaking" trên kho lớn, nhưng thua hoặc hòa RAG thường trên câu hỏi sự kiện đơn lẻ; chi phí lập chỉ mục và token lúc truy vấn cao hơn 1–2 bậc độ lớn. Một số tuyên bố thắng lớn (LightRAG, GraphRAG gốc) dựa trên LLM-judge và đã bị chỉ ra là phần lớn do thiên lệch đánh giá.

### Cited Findings
- RAG vs GraphRAG (Han et al., arXiv 2502.11371): "RAG performs better on single-hop questions and those requiring fine-grained details"; "GraphRAG is more effective for multi-hop and reasoning-intensive questions". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.11371v2)
- Cùng bài, số F1/Acc (Llama 3.1-70B): HotpotQA RAG 63.88 vs Community-GraphRAG(Local) 64.60 vs HippoRAG2 64.93; NQ RAG 68.18 vs 65.44 (GraphRAG thua); MultiHop-RAG RAG 65.77 vs 71.17, "Integration" (kết hợp RAG+GraphRAG) 77.62; NovelQA (Llama 3.1-8B) RAG 57.12 vs 53.03. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.11371v2)
- Token truy hồi trung bình trên MultiHop-RAG: RAG 3,631; GraphRAG 9,770; Integration 13,401. Thời gian dựng: RAG 135; KG-GraphRAG 7,702; Community-GraphRAG 5,560 (đơn vị bài không nêu trong phần đã đọc). Trích: "KG-GraphRAG incurs the highest construction time due to the use of LLMs for triplet extraction." [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.11371v2)
- GraphRAG-Bench / "When to use Graphs in RAG" (Xiang et al., ICLR 2026, arXiv 2506.05690): "Basic RAG is comparable to or outperforms GraphRAG in simple fact retrieval tasks" (Obs.1); "GraphRAG models show a clear advantage in complex reasoning, Contextual Summarize, and creative generation" (Obs.2). [ĐỌC TÀI LIỆU] — [arXiv HTML v3](https://arxiv.org/html/2506.05690v3)
- Cùng bài, truy hồi sự kiện (tập novel, GPT-4o-mini): RAG không rerank 58.76, có rerank 60.92, MS-GraphRAG 49.29, HippoRAG2 60.14 (độ chính xác). [ĐỌC TÀI LIỆU] — [arXiv HTML v3](https://arxiv.org/html/2506.05690v3)
- Cùng bài, token mỗi truy vấn (tập novel): RAG thường 879; HippoRAG2 1,008; RAPTOR 3,441; Fast-GraphRAG 4,204; MS-GraphRAG local 38,707; LightRAG 100,832; MS-GraphRAG global 331,375. Bài ghi GraphRAG "incurs non-trivial token overhead" ở truy vấn (Obs.8); số token/thời gian dựng ở phụ lục G.3 không đọc được. [ĐỌC TÀI LIỆU] — [arXiv HTML v3](https://arxiv.org/html/2506.05690v3)
- HippoRAG 2 (Gutiérrez et al., ICML 2025), F1 trung bình 7 bộ (Llama-3.3-70B): HippoRAG 2 59.8; NV-Embed-v2 (RAG nhúng thuần) 57.0; GraphRAG 49.6; RAPTOR 48.8; LightRAG 6.6. GraphRAG và LightRAG thấp hơn NV-Embed-v2 trên NQ (46.9 và 16.6 vs 61.9) và PopQA. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.14802). Lưu ý: số LightRAG 6.6 cực thấp có thể do cách tái hiện của nhóm HippoRAG; chưa có nguồn độc lập.
- Chi phí lập chỉ mục (MuSiQue, 11,656 đoạn; bảng 12 HippoRAG 2): HippoRAG 2 9.2M token vào + 3.0M token ra, 99.5 phút; GraphRAG 115.5M token vào, 277.0 phút; LightRAG 68.5M vào, 235.0 phút; RAPTOR 1.7M vào, 100.5 phút; NV-Embed-v2 không tốn LLM, 12.1 phút. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.14802)
- Bài HippoRAG 2 giải thích GraphRAG/LightRAG/RAPTOR kém trên QA đơn/đa bước do nhiễu do LLM sinh ra: "introduce[s] less LLM-generated noise, which deteriorates the performance of these methods in single and multi-hop QA tasks" (đây là khẳng định chung, không có phân tích riêng từng phương pháp). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.14802)
- Microsoft GraphRAG gốc (Edge et al., arXiv 2404.16130): "RAG fails on global questions directed at an entire text corpus"; tuyên bố thắng vector RAG "comprehensiveness win rates between 72-83% (p<.001)" trên Podcast, nhưng đo bằng "a second LLM to judge" trên "global sensemaking questions" do LLM sinh; chỉ hai kho; tác giả thừa nhận "More work is needed to understand how performance generalizes". Cấp cộng đồng gốc (C0) dùng "over 97% fewer tokens" so với tóm tắt toàn bộ nguồn; lập chỉ mục Podcast 281 phút. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2404.16130)
- LightRAG (arXiv 2410.05779): thắng NaiveRAG 84.8% vs 15.2% (tổng, miền Legal của UltraDomain), nhưng đối đầu GraphRAG chỉ 52.8% vs 47.2% (Legal), Mix gần 50/50; judge là GPT-4o-mini, không kiểm chứng người. Chi phí truy hồi: GraphRAG "610,000 tokens" vs LightRAG "fewer than 100 tokens" cho keyword; GraphRAG "hundreds of API calls" vs "single API call". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2410.05779)
- Phản bác phương pháp luận (arXiv 2506.06331): với khung đánh giá sửa lệch vị trí/độ dài/lần chạy, "LightRAG originally outperforms NaiveRAG with a win rate of 72% vs. 28%" nhưng sau sửa "NaiveRAG slightly outperforms LightRAG"; "the performance gains become much more moderate or even vanish"; kiểm tra hai bản LightRAG giống hệt cho "AA has a win rate of 90%, while BB has a win rate of only 10%". Tác giả tự thừa nhận khung của họ "may still have flaws". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2506.06331v1)
- "Do We Still Need GraphRAG?" (arXiv 2604.09666, RAGSearch) [ĐỌC TÀI LIỆU, trang abs, diễn giải]: agentic search cải thiện đáng kể RAG dày và "narrows the performance gap to GraphRAG"; "GraphRAG remains advantageous for complex multi-hop reasoning" và ổn định hơn khi chi phí offline được chia đều — [arXiv abs](https://arxiv.org/abs/2604.09666)
- Khung thống nhất 12 phương pháp (Zhou et al., PVLDB 18(13), arXiv 2503.04338): chỉ có tóm tắt tìm kiếm (K-Means đơn giản đủ tốt để tổ chức cộng đồng; biến thể VGraphRAG, CheapRAG) — [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc], chưa mở bản gốc. — [arXiv](https://arxiv.org/abs/2503.04338v1)
- RAPTOR (Sarthi et al., arXiv 2401.18059): QuALITY 62.4% ("a 2% and 5.1% improvement over DPR and BM25"); QASPER F1 53.1/55.7/36.6 (GPT-3/GPT-4/UnifiedQA); tăng tuyến tính chi phí xây ("linear token scaling"). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2401.18059)
- KGGen/MINE: xem mục 3.

### Inferences
- [ĐỀ XUẤT] Mọi bài đều nhất trí ở một điểm: câu hỏi "tra một dữ kiện ở một chỗ" không hưởng lợi từ đồ thị; lợi ích (nếu có) nằm ở nối nhiều đoạn hoặc tổng hợp toàn kho. Hệ nhẹ nhất giữ được lợi ích nối nhiều bước là HippoRAG 2 (chi phí lập chỉ mục ~1/12 GraphRAG theo bảng của chính họ), không phải các biến thể cộng đồng + tóm tắt.
- [ĐỀ XUẤT] Con số thắng lớn của GraphRAG/LightRAG nên bị coi là chưa được xác lập, vì nguồn đo là LLM-judge so cặp và có bài độc lập cho rằng lợi thế biến mất khi kiểm soát thiên lệch.

### Gaps
- Bài 2604.09666: chỉ đọc trang abs (không có số liệu); bài 2502.11371 đọc bản v2, đã có v3 (3/2026) có thể khác số.
- Paradigm "LLM as KB" / ghi chú có cấu trúc (structured notes): không được nghiên cứu riêng trong lượt này (chỉ có Mem0/A-Mem ở mục 2); người viết báo cáo không nên coi là đã bao phủ.
- Chi phí lập chỉ mục của GraphRAG-Bench (phụ lục G.3) và số lần gọi LLM tuyệt đối của GraphRAG gốc: chưa xác minh.
- Chưa có bài độc lập nào lặp lại số LightRAG 6.6 F1 của HippoRAG 2.

---

## 2. Ngữ cảnh dài vs RAG vs KB: khi nào chỉ cần nhét văn bản liên quan vào prompt

### Takeaway
Khi văn bản liên quan vừa trong cửa sổ và có tính "tự chứa" (mạch lạc), nhét thẳng vào prompt thường bằng hoặc hơn RAG chia đoạn; RAG/KB có lợi khi kho quá lớn, thông tin rời rạc, hoặc cần chi phí/độ trễ thấp. Dữ liệu trí nhớ tác tử cho thấy toàn bộ ngữ cảnh vẫn có độ chính xác cao nhất, đồ thị/bộ nhớ chỉ thắng về chi phí.

### Cited Findings
- Li et al., "Long Context vs. RAG for LLMs" (arXiv 2501.01880): "Overall, LC correctly answers 56.3% of the questions, while RAG provides correct answers to 49.0%"; "LC correctly answers more than 2,000 questions that RAG misses, while RAG exclusively answers almost 1,300"; "Summarization-based retrieval performs comparably to LC, while chunk-based retrieval lags behind"; RAG tốt hơn ở nguồn hội thoại và câu hỏi chung; "The most frequent mistake made by RAG is its failure to retrieve the relevant context". Bộ sinh: GPT-4o và GPT-4-Turbo; lọc câu hỏi bằng GPT-4o. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2501.01880v1)
- Cùng bài kết luận: "LC generally outperforms RAG for tasks involving well-structured, dense contexts"; "retrievers cannot be simply replaced by long-context LLM in searching". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2501.01880v1)
- Tổng hợp tìm kiếm: LaRA (11 LLM) kết luận lựa chọn tối ưu phụ thuộc "a complex interplay of model capabilities, context length, task type, and retrieval characteristics"; nghiên cứu 20 mô hình cho rằng ngữ cảnh dài hơn không tăng đều hiệu năng RAG, chỉ vài mô hình mới nhất giữ được độ chính xác trên 64k token. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [LaRA](https://arxiv.org/html/2502.09977v1), [Long Context RAG Performance](https://arxiv.org/pdf/2411.03538)
- Mem0 trên LOCOMO (Chhikara et al., arXiv 2504.19413): điểm J (LLM-judge) toàn ngữ cảnh 72.90 ± 0.19; Mem0g 68.44; Mem0 66.88; RAG tốt nhất 60.97; Zep 65.99; A-Mem 48.38; LangMem 58.10; OpenAI 52.90. Ngữ cảnh truy hồi mỗi truy vấn: Mem0 1,764 token vs toàn ngữ cảnh 26,031; độ trễ tổng p95 1.440 s vs 17.117 s. Bài nói toàn ngữ cảnh "still achieves the highest J score (approximately 73%)". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2504.19413v1)
- Mem0 tự công bố số mới (PyPI, 4/2026: LoCoMo 71.4 → 91.6) là số của chính nhà phát triển, chưa kiểm chứng độc lập. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [PyPI mem0ai](https://pypi.org/project/mem0ai/2.0.0/)

### Inferences
- [ĐỀ XUẤT] Kết quả hội tụ: "đưa đúng văn bản nguồn vào prompt" là đường cơ sở (baseline) mạnh nhất về độ chính xác; mọi KB phải thắng nó ở độ chính xác hoặc ở chi phí/độ phủ khi kho vượt cửa sổ. Một KB chỉ có lý do tồn tại về độ chính xác nếu việc truy hồi văn bản bị lỗi (không tìm đúng đoạn), đúng với kết luận "failure to retrieve the relevant context".
- [ĐỀ XUẤT] Đối với kho nhỏ-vừa (vài trăm điều khoản), phép so sánh phải gồm cả "oracle context" (đưa đúng đoạn cần) để tách lỗi truy hồi khỏi lỗi suy luận.

### Gaps
- Không tìm thấy so sánh trực tiếp "KB cấu trúc vs đưa đoạn nguồn đúng vào prompt" trên văn bản quy phạm/hợp đồng (chưa xác minh; tôi cố ý không tra tập pháp luật theo ràng buộc đề bài).
- Mem0: tên mô hình judge không nêu trong phần đã đọc.

---

## 3. Chất lượng trích xuất, lan truyền lỗi, độ phủ lược đồ, kiểm soát merge thực thể

### Takeaway
Trích xuất bằng LLM khá chính xác ở mức triple đơn lẻ khi tự báo, nhưng số liệu thường do LLM-judge; lỗi thật nằm ở mất chi tiết, trộn thực thể sai/thiếu, và nhiễu chép từ từng đoạn riêng lẻ. Ràng buộc lược đồ tăng độ chính xác, giảm độ phủ.

### Cited Findings
- KGGen (Mo et al., NeurIPS 2025, arXiv 2502.09956): MINE-1 66.07% vs GraphRAG 47.80% vs OpenIE 29.84%. MINE-1 gồm 100 bài do LLM sinh, mỗi bài 15 sự kiện; điểm do một LLM chấm nhị phân trên đồ thị con; đồng thuận với chấm tay 90.2% trên 60 cặp (tương quan 0.80); mô hình judge không nêu. Kiểm tay 100 triple: hợp lệ KGGen 98%, OpenIE 55%, GraphRAG 0% (số này đáng ngờ, có thể do GraphRAG không xuất triple đúng định dạng; cần đối chiếu PDF). MINE-2 (WikiQA) KGGen và GraphRAG "comparable". Thay đổi theo mô hình trích xuất: Claude Sonnet 3.5 73%, GPT-4o 66%, Gemini 2.0 Flash 44% (bảng 1). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.09956v2)
- KGGen gộp thực thể: nhúng S-BERT, k-means (cụm 128), LLM chọn trùng lặp và bí danh chính tắc; hạn chế tự nêu: "over or under de-duplication of entities and relations"; chống gộp nhầm bằng prompt giữ phân biệt (ví dụ "Type 1 diabetes" vs "Type 2 diabetes"). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.09956v2)
- AutoSchemaKG (Bai et al., ACL 2026 long, arXiv 2505.23628): không lược đồ định trước; ATLAS 900M+ nút, 5.9B cạnh [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc]; bài tự báo "precision, recall, and F1 scores of the triples in our KG exceed 90% in most cases" nhưng người chấm là DeepSeek-V3 (LLM-judge), không phải người; khớp lược đồ 92% (phần mở đầu) vs 95% (tóm tắt) mâu thuẫn nội bộ, cách đo không giải thích rõ. QA: trên MuSiQue Full-KG EM/F1 31.8/47.3 thấp hơn HippoRAG2 37.2/48.6; không có ablation bỏ "concept"; lợi ích khái niệm hoá "small and inconsistent". Chi phí ~78,400 GPU-giờ (Llama-3-8B). Lưu trữ: triple kèm văn bản nguồn và ID đoạn trong JSON. [ĐỌC TÀI LIỆU] — [arXiv HTML v3](https://arxiv.org/html/2505.23628v3)
- Text2KGBench (Mihindukulasooriya et al., ISWC 2023, arXiv 2308.02357): trích xuất theo ontology; Wikidata-TekGen 10 ontology/13,474 câu, DBpedia-WebNLG 19 ontology/4,860 câu; 7 độ đo gồm hiệu năng trích fact, tuân thủ ontology và "LLM hallucinations"; baseline Vicuna-13B, Alpaca-LoRA-13B "room for improvement". [ĐỌC TÀI LIỆU] — [arXiv abs](https://arxiv.org/abs/2308.02357). Số điểm cụ thể không đọc được (chưa xác minh). Một bài CEUR 2025 cho rằng bộ này có hạn chế về chất lượng dữ liệu và tính chặt chẽ ontology và đưa ra bản sửa Text2KGBench-LettrIA — [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] [CEUR Vol-4041](https://ceur-ws.org/Vol-4041/paper3.pdf); không mở được nội dung.
- iText2KG (Lairgi et al., WISE 2024, arXiv 2409.03284): trích xuất tăng dần, zero-shot, 4 mô-đun (Document Distiller, Incremental Entity Extractor, Incremental Relation Extractor, Graph Integrator); lập luận rằng cách làm LLM trước đó tạo thực thể dư thừa; kho mã đã đổi thành ATOM. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [arXiv abs](https://arxiv.org/abs/2409.03284v1), [GitHub](https://github.com/AuvaLab/itext2kg). Chưa mở bài, không có số.
- Entity resolution cho graph RAG ("Less is More: Denoising Knowledge Graphs", arXiv 2510.14271): LightRAG và MS GraphRAG "rely on string-matching heuristics to merge similar entities, leaving many duplicates unresolved"; blocking theo loại thực thể tốt hơn theo ngữ nghĩa/cấu trúc; "Simple direct merging often surpasses synonym linking"; "as long as entities are not over-merged, the denoising step is effective" (cảnh báo gộp quá tay); mức giảm thực thể đúng 40.00% do thiết lập ngưỡng, quan hệ giảm 26.14–61.58%; hiệu quả QA là tỷ lệ thắng LLM-judge chỉ ~50–58% (HippoRAG trên Legal 50.00/50.00, không lợi); tác giả thừa nhận "Triple reflection depends on LLM prompting and the LLM-as-judge setup, which can introduce calibration bias". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2510.14271v1)
- RAPTOR: khoảng "4% of the summaries contained minor hallucinations" (6/150 nút) và "did not propagate to parent nodes"; kết luận chỉ từ mẫu nhỏ. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2401.18059)
- HippoRAG 2 Phụ lục E: "Triple filtering and the graph search algorithm are the two main sources of errors"; bài không có phân tích riêng về lỗi OpenIE. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.14802)
- Thất bại do trích xuất cục bộ theo đoạn: MemGraphRAG ("extraction LLMs handling chunks independently, which creates semantic contradictions once the graph is merged"), LinearRAG (lỗi hai tầng, không cơ chế đối chiếu toàn kho), XGraphRAG (một thực thể gộp từ 11 thực thể thô với kiểu và mô tả rỗng, do đổi chủ ngữ/đại từ). [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [MemGraphRAG](https://arxiv.org/pdf/2606.00610), [LinearRAG](https://arxiv.org/pdf/2510.10114), [XGraphRAG](https://arxiv.org/pdf/2506.13782)
- Mất chi tiết khi nén thành triple (số lượng, ràng buộc thời gian, thuộc tính): chỉ thấy lời tóm tắt tìm kiếm về một bài EMNLP 2026 Findings. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.2253.pdf); không mở được PDF nên chưa xác minh nguồn.
- Lược đồ ràng buộc vs OpenIE: một tìm kiếm không thấy đối chứng trực tiếp; các bài rời rạc nói lược đồ lớn vượt cửa sổ ngữ cảnh, tỉa lược đồ tăng recall giảm precision (lâm sàng), bước kiểm chứng giảm dương tính giả 54.6% đổi lại recall, kiểm tra coreference giảm "subject hallucination" 65.2% → 1.6%. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [financial triplets](https://arxiv.org/html/2602.11886v1), [clinical schema-constrained](https://arxiv.org/pdf/2605.15467); nhận định chung chỉ mang tính hướng.
- Khảo sát: Bian 2025 chia hai mô hình, theo lược đồ (nhấn mạnh cấu trúc, chuẩn hoá, nhất quán) và không lược đồ (linh hoạt, khám phá mở) [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [arXiv 2510.20345](https://arxiv.org/html/2510.20345v1).

### Inferences
- [ĐỀ XUẤT] Mọi con số "precision/recall > 90%" của hệ LLM–KG hiện có là do LLM-judge đo hoặc đo trên văn bản do LLM sinh (MINE-1), không phải gold người trên văn bản thật; không dùng được làm bằng chứng cho độ chính xác trích xuất trên văn bản quy phạm.
- [ĐỀ XUẤT] Gộp thực thể là điểm lỗi tự nhận ở cả KGGen lẫn bài ER; gộp thừa nghiêm trọng hơn gộp thiếu với văn bản mà từng chi tiết có hiệu lực pháp lý khác nhau (đề xuất: tuyệt đối không gộp tự động bằng ngưỡng nhúng).
- [ĐỀ XUẤT] "Phần trăm nội dung nguồn biểu diễn được dưới một lược đồ cố định" không được bài nào đo trực tiếp trong những gì tôi đọc; chỉ có tín hiệu gián tiếp (mất chi tiết khi nén thành triple; lược đồ lớn vượt ngữ cảnh).

### Gaps
- Độ phủ lược đồ (fraction của nội dung nguồn biểu diễn được): chưa xác minh, không tìm thấy bài đo trực tiếp.
- Số điểm Text2KGBench (F1, tỷ lệ vi phạm ontology, tỷ lệ hallucination): chưa xác minh.
- Chưa mở bài iText2KG nên không có số so sánh.
- Bài EMNLP-Findings 2253 và CEUR Vol-4041/paper3: chưa đọc được nội dung.

---

## 4. Phương pháp đánh giá: ablation, oracle, gold người, thanh nhiễu, lỗi thường gặp

### Takeaway
Phần lớn bài GraphRAG/KB đo bằng LLM-judge so cặp, một lần chạy hoặc vài kho; các lỗi phổ biến (thiên lệch vị trí, độ dài, lần chạy; câu hỏi do LLM sinh từ chính tóm tắt kho; judge cùng họ với bộ sinh) đã được ghi nhận có thể làm lợi thế biến mất.

### Cited Findings
- Thiên lệch vị trí trong judge: RAG vs GraphRAG bài 2502.11371: "changing the order of the two methods significantly affects the predictions"; "the LLMs make completely opposite decisions depending on the order". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.11371v2)
- Bài 2506.06331: ba thiên lệch (vị trí, độ dài: "LLMs tend to perceive the longer answer as having a higher quality"; lần chạy: "LLMs can produce different win rate results when comparing two GraphRAG methods multiple times"); cách sửa: đánh giá cả AB và BA, M=25 lần chạy, báo trung vị/phân vị (box plot); câu hỏi sinh từ tóm tắt "overly broad and vague". [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2506.06331v1)
- LightRAG xử lý vị trí bằng cách "alternate the placement of each answer" nhưng không có chấm người và không có lặp lần chạy được báo cáo trong phần đã đọc. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2410.05779)
- Mem0 chạy judge 10 lần mỗi phương pháp và báo trung bình ± 1 độ lệch chuẩn (ví dụ 66.88 ± 0.15) — là ví dụ hiếm có thanh nhiễu; nhưng đó là nhiễu của judge, không phải nhiễu của việc xây lại bộ nhớ; chỉ một benchmark (LOCOMO), loại hạng mục "adversarial" vì thiếu đáp án. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2504.19413v1)
- Đo ngược: GraphRAG-Bench (2506.05690) dùng điểm so với tham chiếu và Evidence Recall theo gold evidence, tách các giai đoạn (dựng đồ thị, truy hồi, sinh), chứ không coi pipeline là hộp đen; phần có dùng judge cho Answer Accuracy không xác định được trong phần đã đọc. [ĐỌC TÀI LIỆU] — [arXiv HTML v3](https://arxiv.org/html/2506.05690v3)
- Tự ưu ái của LLM-judge: bài "Are LLM Evaluators Really Narcissists?" cho rằng tự ưu ái đo được một phần là nhiễu đo lường, 44% thí nghiệm thực ra không có hoặc âm sau chuẩn hoá baseline; bài khác báo cáo thiên lệch gây hại vẫn còn khi mô hình tự sinh câu sai; judge có xu hướng ưu ái đầu ra cùng họ. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [arXiv 2601.22548](https://arxiv.org/pdf/2601.22548v3), [arXiv 2504.03846](https://arxiv.org/html/2504.03846v3). Không dùng LLM kiểm LLM làm số chính là đồng quan điểm với K5.
- Tái hiện khó vì nhiều thành phần đổi cùng lúc (DOTRAG, arXiv 2605.18760) — [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [arXiv](https://arxiv.org/pdf/2605.18760).
- Ablation có số trong HippoRAG 2: bỏ nút đoạn văn, recall@5 trung bình từ 87.1 xuống 81.0; bỏ bộ lọc triple xuống 86.4 (recall@5, không phải F1 cuối). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.14802)
- Hạn chế của MINE tự nêu: kho đến "up to 5M tokens", chuyên ngành y/tài chính "may lack" kiến thức. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.09956v2)

### Inferences
- [ĐỀ XUẤT] Khung đánh giá đáng tin cho bài toán có đáp án đúng/sai: (i) điểm đúng/sai so gold có căn cứ, không qua judge; (ii) baseline "đưa đúng đoạn nguồn vào prompt" (oracle) và baseline BM25 thuần; (iii) ablation tắt từng thành phần của KB; (iv) lặp lại nhiều lần với độ lệch chuẩn/khoảng tin cậy; (v) tách tập tinh chỉnh và tập đo để không chỉnh trên tập kiểm.
- [ĐỀ XUẤT] "Chỉnh theo tập kiểm" và "chạy một lần" không được bài nào tự thú nhận trong phần tôi đọc; đây là lỗi tôi suy từ khoảng trống (nhiều bài chỉ báo một số điểm không kèm khoảng tin cậy), không phải trích dẫn.

### Gaps
- Không tìm thấy khảo sát định lượng về mức độ phổ biến của "tuning on the test set" trong tài liệu KB-QA (chưa xác minh).
- Chưa xác minh judge dùng trong GraphRAG-Bench cho Answer Accuracy (phụ lục F không đọc được).

---

## 5. Thiết kế giữ provenance và cập nhật tăng dần rẻ

### Takeaway
Hầu hết hệ giữ liên kết từ triple/nút về đoạn nguồn, nhưng cập nhật tăng dần của các hệ có cộng đồng/tóm tắt (GraphRAG) vẫn tốn kém hoặc chỉ gần đúng; các hệ chỉ-hợp-nhất-thêm (LightRAG, HippoRAG-kiểu) cập nhật rẻ nhưng không có đảm bảo "tăng dần = xây lại từ đầu".

### Cited Findings
- MS GraphRAG 1.0: lệnh `update` "computes the deltas between an existing index and newly added content"; trước đó "an evolving dataset needed complete re-indexing every time new information was acquired"; nhưng "Adding brand new content can alter the community structure such that much of an index needs to be re-computed"; bộ nhớ đệm LLM làm lần chạy lại "often significantly faster and cheaper" (không số); lưu trữ giảm: parquet 80%, tổng đĩa 43%. [ĐỌC TÀI LIỆU] — [Microsoft Research blog](https://www.microsoft.com/en-us/research/blog/moving-to-graphrag-1-0-streamlining-ergonomics-for-developers-and-users/)
- LightRAG: gộp bằng hợp tập nút và cạnh ("taking the union of the node sets"), không báo độ trễ hay độ chính xác sau cập nhật; ước tính GraphRAG cần "around 1,399 × 2 × 5,000 tokens" để dựng lại báo cáo cộng đồng. Không có phép kiểm "cập nhật tăng dần == xây lại" trong phần đã đọc. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2410.05779)
- Mem0: LLM chọn ADD / UPDATE / DELETE / NOOP cho mỗi sự kiện ứng viên ("creation of new memories when no semantically equivalent memory exists"; xoá bộ nhớ "contradicted by new information"); kết quả phụ thuộc phán đoán LLM nên cập nhật không tất định; bộ nhớ lưu ~7k token/hội thoại (Mem0), ~14k (Mem0g). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2504.19413v1)
- HippoRAG 2: nút đoạn văn trong đồ thị làm tăng recall (87.1 so với 81.0 khi bỏ), tức đồ thị gắn đoạn nguồn; chi phí lập chỉ mục đã nêu ở mục 1. Về tính cập nhật tăng dần: tiêu đề "non-parametric continual learning" nhưng chưa tìm được số đo cập nhật. [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.14802)
- AutoSchemaKG: triple lưu cùng văn bản nguồn và siêu dữ liệu, mỗi đoạn có ID duy nhất để truy vết; không mô tả cách trả lời liên kết ngược về đoạn lúc truy vấn. [ĐỌC TÀI LIỆU] — [arXiv HTML v3](https://arxiv.org/html/2505.23628v3)
- KGGen: OpenIE bị loại khỏi MINE-2 vì "cannot link relations to source text"; (tức provenance là điều kiện để đánh giá RAG). [ĐỌC TÀI LIỆU] — [arXiv HTML](https://arxiv.org/html/2502.09956v2) (lời thuật lại của người trích xuất, không nguyên văn)
- iText2KG: kiến trúc tăng dần có "Incremental Entity Extractor/Relation Extractor", lập luận gộp thực thể không cần hậu xử lý; chưa mở bài để xác minh cơ chế đảm bảo nhất quán. [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [arXiv abs](https://arxiv.org/abs/2409.03284v1)
- Chi phí GraphRAG tăng vì phải tính lại cộng đồng (tài liệu bên thứ ba). [chưa xác minh: chỉ thấy tóm tắt tìm kiếm, chưa mở bản gốc] — [leanopstech blog](https://leanopstech.com/blog/graphrag-cost/) (nguồn không chính thức).

### Inferences
- [ĐỀ XUẤT] Phương án khớp K1: coi mỗi văn bản/điều khoản là bản ghi có phiên bản và khoảng hiệu lực; KB là hàm tất định của (tập bản ghi, bản prompt, mô hình) và mỗi bản ghi trích xuất độc lập, lưu cache theo băm nội dung. Khi đó cập nhật tăng dần chỉ trích xuất lại bản ghi đổi, và "tăng dần == xây lại" kiểm được bằng so sánh băm đầu ra. Các bước toàn cục (cộng đồng GraphRAG, gộp thực thể theo cụm k-means, tóm tắt cây RAPTOR) phá tính chất này và nên bị tránh hoặc tính lại tất định.
- [ĐỀ XUẤT] Provenance tối giản: mỗi mệnh đề lưu (id văn bản, điều/khoản/điểm, khoảng ký tự), và kiểm máy rằng trích dẫn nằm trong nguồn; chính cách AutoSchemaKG lưu ID đoạn và HippoRAG 2 dùng nút đoạn là tiền lệ.

### Gaps
- Không có số đo nào so sánh cập nhật tăng dần với xây lại từ đầu về chất lượng cuối cùng (cho GraphRAG, LightRAG, HippoRAG 2, iText2KG): chưa xác minh.
- Chưa tìm thấy nguồn chính thức về cập nhật tăng dần cho HippoRAG 2.

---

## 6. Hợp / không hợp ràng buộc (K1–K5)

### Takeaway
[ĐỀ XUẤT] Không hướng nào hợp đủ cả năm ràng buộc nguyên bản. Hợp nhất là thiết kế trích xuất độc lập theo từng văn bản, giữ nguyên văn và vị trí nguồn, kiểm bằng máy; các thiết kế cần bước toàn cục hoặc sinh văn bản tự do không kiểm được (tóm tắt cộng đồng, nút tóm tắt, quyết định ADD/UPDATE/DELETE của LLM) vi phạm K1 hoặc K5.

Quy tắc chấm (thống nhất mọi hàng): K4 xét có dựng lại được bằng stdlib + BM25/API nhúng không (Leiden, UMAP/GMM, k-means là bước ngoài stdlib, nêu rõ); không xét repo gốc import gì. K5 xét đầu ra LLM của hệ này có kiểm máy được không (span nguồn tồn tại, lược đồ, ontology), tách riêng với việc bằng chứng gốc của bài dùng LLM-judge (cột ghi chú).

### Cited Findings
Bảng là phán đoán của tôi từ cơ chế đã đọc ở mục 1–5, không phải số đo.

| Hướng | K1 | K2 | K3 | K4 | K5 | Ghi chú (kể cả bằng chứng gốc) |
|---|---|---|---|---|---|---|
| Chunk-RAG + BM25 (+rerank) | Hợp, nhưng IDF của BM25 là thống kê toàn kho: tăng dần == xây lại chỉ khi tính lại IDF trên toàn tập (rẻ, tất định) | Hợp nếu đoạn = Điều/Khoản | Hợp | Hợp | Hợp (đầu ra là đoạn nguồn thật) | Baseline mạnh ở mục 1 và 2 |
| Đưa đoạn nguồn đúng vào prompt | Hợp | Hợp | Hợp | Hợp | Hợp | Chính xác nhất khi truy hồi đúng (mục 2); tốn token |
| MS GraphRAG | Không hợp: thêm nội dung có thể buộc tính lại "much of an index" | Không hợp: tóm tắt cộng đồng mất vị trí nguồn | Hợp | Không hợp: cộng đồng cần Leiden, không có trong stdlib | Không hợp: báo cáo cộng đồng là văn bản tự do không kiểm máy được | Bằng chứng gốc bằng LLM-judge (mục 4) |
| LightRAG | Hợp một phần: gộp bằng hợp tập, chưa có phép kiểm tăng dần == xây lại | Hợp một phần (nếu giữ ID đoạn) | Hợp | Hợp một phần: đồ thị và truy hồi từ khoá dựng được bằng stdlib, cần API nhúng | Hợp một phần: triple có thể kiểm span, nhưng mô tả thực thể do LLM sinh thì không | Bằng chứng gốc LLM-judge, bị phản bác (2506.06331); gộp thực thể bằng khớp chuỗi |
| HippoRAG/HippoRAG 2 | Hợp một phần: triple trích độc lập mỗi đoạn; cạnh đồng nghĩa là kNN toàn kho, phải tính lại toàn tập (rẻ, tất định) | Hợp một phần: nút đoạn văn dẫn về đoạn nguồn | Hợp | Hợp: PPR là lặp luỹ thừa thuần, nhúng qua API | Hợp một phần: triple kèm đoạn nguồn, kiểm span được | Bảng chính dùng F1/recall so gold, không phụ thuộc judge; lợi ích ở multi-hop |
| RAPTOR | Không hợp: tóm tắt theo cụm toàn tập, thêm nút đổi cụm | Không hợp: tóm tắt mất vị trí Điều/Khoản | Hợp | Không hợp: UMAP/GMM ngoài stdlib | Không hợp: nút tóm tắt tự do, ~4% có chi tiết ảo | QA đo bằng F1/EM, nhưng tóm tắt không kiểm máy |
| KGGen | Không hợp: gộp theo cụm k-means + LLM toàn kho | Không hợp: không dẫn nguồn trong phần đã đọc | Hợp | Không hợp: k-means, S-BERT, DSPy | Hợp một phần: triple kiểm được nếu giữ span, gộp thực thể thì không | MINE bằng LLM-judge, over/under de-dup tự nhận |
| AutoSchemaKG | Hợp một phần: triple độc lập + ID đoạn; bước khái niệm hoá toàn kho | Hợp một phần: ID đoạn có, liên kết lúc truy vấn không mô tả | Hợp | Hợp một phần: khái niệm hoá cần nhúng; quy mô 78,400 GPU-giờ không dựng lại được | Hợp một phần: triple kiểm span, khái niệm do LLM sinh không kiểm | Chấm triple bằng DeepSeek-V3; không ablation khái niệm |
| iText2KG | chưa xác minh (tăng dần theo thiết kế, chưa đọc bài) | chưa xác minh | Hợp | Hợp một phần: LangChain/Neo4j là chi tiết cài đặt, ý tưởng dựng lại được | chưa xác minh | Chưa mở bài |
| Schema-first kiểu Text2KGBench | Hợp: trích xuất theo câu, độc lập | Hợp một phần: cần thêm span nguồn | Hợp | Hợp: kiểm ontology là mã thường | Hợp: tuân thủ ontology và span là kiểm máy | Độ phủ lược đồ chưa đo |
| Agentic memory (Mem0) | Không hợp: ADD/UPDATE/DELETE là phán đoán LLM, không tất định | Không hợp: không dẫn Điều/Khoản | Hợp | Hợp một phần: nhúng + lưu trữ dựng được | Không hợp: quyết định cập nhật không kiểm máy | Toàn ngữ cảnh 72.90 vs Mem0 66.88 (J, LLM-judge) |

### Inferences
- [ĐỀ XUẤT] Với K1 và K5 cùng lúc, bước cần đồng thuận toàn tập (cộng đồng, cụm, cây tóm tắt) làm hỏng "tăng dần == xây lại" hoặc sinh văn bản không kiểm được; nên giữ trích xuất trong phạm vi một văn bản, cache theo băm nội dung, và chỉ cho phép bước toàn kho nếu tất định và tính lại được hoàn toàn.
- [ĐỀ XUẤT] Mọi so sánh phải gồm (a) BM25 thuần, (b) đưa đúng đoạn nguồn, (c) KB; KB chỉ có giá trị nếu thắng (a) và (b) bằng chấm so gold có kiểm máy, lặp lại để có thanh nhiễu. Mục 1 cho thấy chênh lệch thường nhỏ hơn nhiễu judge.
- [ĐỀ XUẤT] Câu hỏi "có/không/không đủ căn cứ" trên một điều khoản thuộc loại tra dữ kiện đơn lẻ, nơi tài liệu cho thấy RAG chunk bằng hoặc hơn đồ thị (mục 1); lợi ích của cấu trúc (nếu có) nằm ở nối nhiều điều khoản. [CHƯA ĐO] trên dữ liệu của dự án.

### Gaps
- Bảng chưa dựa trên chạy hay đọc mã của hệ thống nào; K4 chấm theo mô tả cơ chế (chưa xác minh bằng mã).
- Độ phủ của lược đồ cố định đối với nội dung nguồn không có bài đo trực tiếp (mục 3), là điểm mấu chốt cho hướng schema-first.
