# Vietnamese legal NLP và kỹ thuật truy hồi văn bản luật (chỉ phương pháp và số đã công bố)

Ghi chú về cách làm và độ tin cậy (đọc trước):
- Ngày: 2026-12-06. Chỉ đọc bài báo, thẻ mô hình, trang tổ chức cuộc thi. KHÔNG tải hay đọc bộ dữ liệu, câu hỏi/đáp, trang tư vấn pháp luật, đề thi. Không chạy mã, không đo gì: không có mục nào là [ĐÃ CHẠY]. Số công bố của người khác là [CHƯA ĐO] trên dự án; phần suy luận là [ĐỀ XUẤT]. (Nếu người nhận cần nhãn riêng "đã đọc tài liệu", xin tự quyết; tôi không tự đặt nhãn ngoài bộ [ĐÃ CHẠY]/[ĐỌC MÃ]/[ĐỀ XUẤT]/[CHƯA ĐO].)
- Quy ước độ chắc: số trong bảng mà công cụ trả về không kèm câu nguyên văn được đánh dấu "(số từ bảng, chưa xác minh nguyên văn)"; chỉ chuỗi trong ngoặc kép mới là trích nguyên văn.
- CẢNH BÁO RÒ RỈ cho người đọc tiếp: tuyệt đối không mở dữ liệu, phụ lục hay kho mã của [ID bài trùng miền, đã gỡ] (bộ 231 cặp hỏi-đáp về luật lao động Việt trên Bộ luật Lao động 2019, trùng miền với bộ niêm phong) và của VLQA (3.129 bộ ba hỏi-điều-đáp). Các ghi chú này không chép câu hỏi/đáp nào.
- Công cụ đọc là WebFetch (một mô hình nhỏ tóm tắt trang). Trích dẫn trong ngoặc kép là chuỗi do công cụ trả về như nguyên văn; phần không có ngoặc kép là tóm tắt của công cụ, CHƯA đối chiếu với bản gốc. Với PDF nén (NeCo bản PDF, 2507.14619 PDF, SEA-BED PDF, ACL 2025.vlsp-1.20) công cụ không đọc được; tôi dùng bản HTML/ar5iv khi có, còn lại ghi "chưa xác minh".
- Lỗi của công cụ tìm kiếm đã phát hiện: nó gọi arXiv 2507.14619 là "VLSP 2025"; bản HTML cho thấy đó là SoICT Hackathon 2024 (xem Q1). Tóm tắt của WebSearch về các bài ALQAC 2024/2025 và COLIEE 2024 không có nội dung kỹ thuật; ghi ở Gaps.
- Cảnh báo về rò rỉ: bài NeCo@ALQAC 2023 tự thu thập hơn 400.000 cặp hỏi-đáp từ mục tư vấn của các trang pháp luật. Đây là ví dụ về điều dự án KHÔNG được làm (AGENT_RULES 8.4); chỉ ghi lại như một dữ kiện về phương pháp của người khác.

---

## Q1. ALQAC (2021-2025) và Zalo AI Challenge 2021: phương pháp, điểm số, đơn vị truy hồi

### Takeaway
Ở ALQAC/Zalo, đơn vị truy hồi là Điều (article) hoặc đoạn con của Điều; hệ thắng thường là kết hợp BM25/TF-IDF với mBERT/XLM-R (ensemble hoặc learning-to-rank), F2 vòng chung khảo 2023 khoảng 0,84-0,87. Phần QA (đúng/sai, trắc nghiệm) khó hơn nhiều và điểm dao động 0,55-0,86; bài ALQAC 2024/2025 dùng LLM chưa đọc được nội dung kỹ thuật.

### Cited Findings
- ALQAC 2023 là kỳ thứ ba, đi kèm KSE 2023; hai nhiệm vụ: truy hồi văn bản luật (macro-F2 là thước chính) và hỏi đáp pháp luật — [ALQAC 2023 (tóm tắt WebSearch)](https://sites.google.com/view/ALQAC2023). Trang ALQAC 2025 nói người dự thi được dùng bất kỳ LLM và mô hình tiền huấn luyện nào — [ALQAC 2025](https://sites.google.com/view/ALQAC-2025) (lời của công cụ tìm kiếm, chưa tự đọc trang).
- NOWJ1@ALQAC 2023 (truy hồi): tiền xử lý bằng RDRSegmenter, chia Điều thành "titles, clauses and sub-clauses"; điểm BM25, TF-IDF, QLD cộng đặc trưng từ mBERT (cosine, XGBoost, LightGBM); LightGBM learning-to-rank trên 6 đặc trưng. Kết quả: public test P=R=F2=0,9400 (hạng 1); private test tốt nhất P=0,8636, R=0,8348, F2=0,8358 (hạng 2). Kết luận của họ: "ensemble architectures have a significant performance in the retrieval task." QA: tốt nhất private 0,6545 (phân loại câu), và "the performance of multilingual BERT on legal question answering task is not impressive." — [NOWJ1 (ar5iv)](https://ar5iv.labs.arxiv.org/html/2309.09070)
- NeCo@ALQAC 2023 (truy hồi, đơn vị là từng Điều): "Before applying BM25, the index of the law article is concatenated at the beginning of the content." Điểm = α·BM25 + (1−α)·mBERT sau chuẩn hoá min-max, ngưỡng θ chọn trên tập kiểm; lấy 100 Điều có BM25 cao nhất. Private F2-macro: 0,8661 (P 0,9000, R 0,8621; hạng 1 truy hồi), run chỉ dùng mBERT 0,8206. Recall BM25 trên tập huấn luyện: top1=94, top5=98, top10=99, top50=99, top100=100 (đơn vị trong bài; không rõ là % hay số câu). QA riêng tư: AIEPU 0,8637 (cao nhất), NeCo run 2 0,7000, NOWJ1 0,6545. QA đúng/sai và trắc nghiệm: BM25 tìm văn bản rồi phân loại cặp văn bản với ngưỡng 0,1 và 0,5 cho các đáp án "tất cả/không đáp án nào". — [NeCo (ar5iv)](https://ar5iv.labs.arxiv.org/html/2309.05500)
- Miko Team ALQAC 2022: "Our method is based on the XLM-RoBERTa model"; hạng 1 truy hồi, hạng 3 QA; không có điểm số trong abstract — [arXiv 2211.02200](https://arxiv.org/abs/2211.02200). (Chi tiết "BM25 + RoBERTa" chỉ đến từ tóm tắt của WebSearch, chưa xác minh.)
- UIT-DarkCow, ALQAC 2024: hạng 3 truy hồi, hạng 2 LQA; bài "Top 2 at ALQAC 2024: Large Language Models (LLMs) for Legal Question Answering" (Int. J. Asian Language Processing, DOI 10.1142/s2717554524500103). Chưa đọc được phương pháp — [Crossref](https://api.crossref.org/works/10.1142%2FS2717554524500103).
- Bài trên tập Legal Text Retrieval Zalo 2021 (arXiv 2412.00657, BKAI): đơn vị truy hồi là đoạn: "Documents were split along their hierarchy (chapters, sections, articles, clauses), and each passage kept its domain, title, and header as context" (tóm tắt công cụ). Bảng (Legal Zalo 21, MRR@10 / R@10 / R@100): BM25 51,53 / 48,43 / 72,33; vietnamese-bi-encoder 80,69 / 66,93 / 80,11; BGE-M3 64,43 / 57,28 / 75,28; ColBERT tinh chỉnh 84,15 / 67,93 / 80,84. Cross-encoder không được đánh giá. (Số từ bảng, chưa xác minh nguyên văn.) — [arXiv 2412.00657](https://arxiv.org/html/2412.00657v1)
- Cùng bài: bi-encoder tinh chỉnh trên tập Zalo không vượt vietnamese-bi-encoder về MRR@10 (79,31 và 80,03 so với 80,69); trên tập ngoài miền (Zalo Wiki QA 2019) BM25 45,33 so với BGE-M3 76,69 — [arXiv 2412.00657](https://arxiv.org/html/2412.00657v1)
- SoICT Hackathon 2024 (KHÔNG phải Zalo 2021, KHÔNG phải ALQAC; kho 261.446 đoạn luật riêng của cuộc thi đó): BM25 và dense retrieval; BM25Okapi Exist@90 = 0,8071, vietnamese-bi-encoder tiền huấn luyện = 0,8670, bi-encoder tinh chỉnh = 0,9760 ("about 97%"); cross-encoder MRR@10 PhoRanker 0,5584 → 0,7911 sau khai thác negative bán-khó. Đây là SoICT Hackathon 2024 chứ không phải VLSP 2025 hay ALQAC. Phân đoạn từ bằng pyvi nhưng "reports no ablation or measured effect". Không dùng LLM trong pipeline. — [arXiv 2507.14619 (HTML)](https://arxiv.org/html/2507.14619v1)
- Một bài sinh viên về truy hồi luật Việt cho RAG (nhắc benchmark Zalo): BM25 (k1=1,2, b=0,65, có bỏ stopword), bi-encoder BKAI, hybrid 0,5/0,5 sau chuẩn hoá về [0,1], LLM rerank bằng LLaMA 3 70B. Recall@1/10/100 trên dữ liệu đã xử lý: BM25 0,65/0,73/0,89; bi-encoder 0,74/0,93/0,97; hybrid 0,78/0,95/0,98; LLM rerank 0,86/0,98/0,98. Chia chunk chồng lấp dưới 256 token; chunk được ánh xạ về Điều đầy đủ. Dữ liệu là "Legal Library" tự thu thập (không phải Zalo); điểm chưa đối chiếu độc lập; không có F2. "data with 'appropriate transformations (removing stop words, overlapped chunking...)' produced 'significantly better metrics.'" — [arXiv 2409.13699](https://arxiv.org/html/2409.13699v1)
- VLSP 2025 MLQA-TSR (biển báo giao thông, đa phương thức; đơn vị truy hồi là Điều của QCVN 41:2024 và Luật 36/2024): F2 tốt nhất 64,55%, hạng 2 61,13%, baseline 12,76%; QA accuracy tốt nhất 86,30%. Cách tốt nhất: cắt vùng biển báo bằng LLM rồi nhúng CLIP; rerank có Jina Reranker. "retrieval remains the harder subtask" (kết luận tóm tắt). Đây là miền hẹp (biển báo), không so sánh trực tiếp với luật lao động. — [arXiv 2510.20381](https://arxiv.org/html/2510.20381v1)
- VLSP 2025 DRiLL (FPT.AI): hai giai đoạn, giai đoạn 1 kết hợp sparse và dense, giai đoạn 2 cross-encoder bge-reranker-v2-m3; hạng 2 public, hạng 3 private. Chỉ đến từ tóm tắt WebSearch; PDF không đọc được — [ACL 2025.vlsp-1.20](https://preview.aclanthology.org/anlp-naacl/2025.vlsp-1.20.pdf) (chưa xác minh chi tiết).
- VLQA (statute corpus 59.636 Điều, 2.162 văn bản; "These articles serve as the basic unit for the retrieval task"): Zero-shot R@10/R@100 — BM25 0,6139/0,8232; BGE-m3 0,7814/0,9348. Ở k=2: BM25 Recall@2 0,3835, F2 0,3368; BGE-m3 Recall@2 0,5442, F2 0,4783; mBERT tinh chỉnh Recall@2 0,6257. Precision dưới 0,40 ở mọi mô hình. (Số từ bảng, chưa xác minh nguyên văn.) — [arXiv [ID đã gỡ]](https://arxiv.org/html/[ID đã gỡ]v1)
- COLIEE 2023 Task 3 (luật dân sự Nhật, đơn vị là Điều), điểm F2: CAPTAIN 0,764 (ensemble Tohoku BERT + monoT5), JNLP 0,753 (BM25 + monoT5), NOWJ 0,735 (BM25 chọn ứng viên, mBERT rerank), HUKB 0,679, TF-IDF nhấn mạnh thực thể 0,660, BM25+TF-IDF 0,570. "The top four systems use ensemble settings for the various IR modules, including the LLM-based ranking model." (Bài ghi 0,757 ở kết luận, 0,764 ở Bảng 3; số từ bảng, chưa xác minh nguyên văn.) — [COLIEE 2023 overview](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/)

### Inferences
- [ĐỀ XUẤT] Mọi hệ mạnh đều giữ Điều (hoặc Điều + đoạn con có tiêu đề) làm đơn vị đích cuối; ghép đoạn nhỏ về Điều cha là phổ biến. Phù hợp với cấu trúc Điều/Khoản/Điểm của dự án.
- [ĐỀ XUẤT] Mẹo rẻ, đã được dùng ở vòng thắng: gắn số/tên Điều vào đầu văn bản trước khi lập chỉ mục BM25 (NeCo). Chưa có ablation đo riêng.
- [ĐỀ XUẤT] Số F2 của các bài ALQAC không so sánh được với nhau và không so với KB của dự án: khác tập kiểm, khác kho luật, khác thước đo; ALQAC chỉ yêu cầu liệt kê Điều liên quan, không yêu cầu trả lời "có/không/không đủ căn cứ" kèm trích Khoản/Điểm.

### Gaps
- Chưa đọc được bài tổng quan ALQAC 2021-2025 (chỉ có trang Google Sites qua tóm tắt tìm kiếm); chưa đọc bài nào của ALQAC 2024/2025 (UIT-DarkCow bị chặn sau DOI).
- Chưa tìm thấy bài tổng quan hay bài thi chính thức của Zalo AI Challenge 2021 legal retrieval; số về Zalo 2021 chỉ đến qua bài của bên thứ ba (2412.00657, thẻ BKAI).
- Điểm "recall top-k BM25" của NeCo không rõ đơn vị.
- ACL VLSP 2025 DRiLL và các bài .19/.17/.22/.23/.24 chưa đọc được (PDF).

---

## Q2. Bài báo LLM/RAG tiếng Việt về luật 2023-2026: closed-book so với RAG; điểm yếu đã biết

### Takeaway
Rất ít bài đo trực tiếp closed-book và RAG trên luật Việt, và hầu như không bài nào đo riêng lỗi trích dẫn số Điều hay lỗi văn bản hết hiệu lực. Thứ có sẵn: VLegal-Bench cho thấy LLM yếu ở dự đoán Điều/Khoản (tối đa khoảng 42-44%) và ở "legal schema recall" (dưới 28%); VLQA cho thấy câu trả lời trôi chảy vẫn chứa lỗi sự kiện.

### Cited Findings
- VLegal-Bench: 10.450 mẫu, 22 tác vụ, 5 mức nhận thức theo Bloom. Task 3.1 (dự đoán Điều/Khoản): văn bản nói tốt nhất 43,83% nhưng Bảng 3 ghi tối đa 41,67% (CMC-AI-Legal-32B), tức bài tự mâu thuẫn. "Task 1.5 (Legal Schema Recall) emerges as a universal bottleneck, with all models scoring below 28%." "Of the 23 models evaluated, 16 achieve 0.00 Y-F1 score" (Task 3.4, phát hiện xung đột). Bài nói mô hình khó theo dõi việc sửa đổi: "Models must comprehend how amendments and new statutes supersede prior provisions." Bảng chính chỉ là zero-shot; công cụ không thấy số RAG so với closed-book (phần cuối 32.927 ký tự chưa đọc). Công cụ nói bài "không bàn rõ" văn bản hết hiệu lực hay lỗi trích dẫn như một chế độ lỗi. Ghi nhận trùng dữ liệu: "We observe potential overlap in only 2% of the sampled instances" (100 mẫu). — [VLegal-Bench v3](https://arxiv.org/html/2512.14554v3)
- VLQA (3.129 bộ ba hỏi-điều-đáp; GPT-4o-mini, GPT-4o, Qwen2.5, Llama 3/3.1, DeepSeek-V3): mọi lần chạy LLM đều có Điều truy hồi được đưa vào, bài KHÔNG có điều kiện closed-book. Đánh giá người trên 100 mẫu: đầu ra "might contain inaccurate or hallucinated elements, ultimately leading to unreliable conclusions"; GPT-4o-mini hay chép lại nguyên văn Điều thay vì trả lời; Qwen2.5-14B điểm tự động cao hơn nhưng bị người chấm thấp hơn PhoBERT. Zero-shot GPT-4o-mini ROUGE-1 0,6975, BERTScore 0,8314. — [VLQA](https://arxiv.org/html/[ID đã gỡ]v1)
- Bài lao động Việt song ngữ (231 cặp, kho 953 Điều; Qwen3-8B sinh, GPT-4o-mini dịch và NLI): kho chứa cả Bộ luật Lao động 2019 lẫn bản hợp nhất 2026, nên truy hồi có thể trả về hai phiên bản của cùng một Điều; "have not completed a provision-by-provision review" việc sửa đổi 2025 có đổi quy tắc ở đáp án chuẩn hay không; 136/231 bản ghi có ít nhất một nguồn mở rộng chạm văn bản sau 2024. Cổng trích dẫn kiểu luật (Điều được trích có nằm trong top-k đã truy hồi không) rồi NLI bằng LLM; bước sửa chỉ tăng "citation preservation" 0,022-0,034. Đánh giá người không khớp chẩn đoán tự động. Đơn vị truy hồi: "Each article is treated as a single retrieval chunk" (Qdrant, BGE-M3 1024 chiều). — [[ID bài trùng miền, đã gỡ] (HTML)](https://arxiv.org/html/[ID đã gỡ])
- Đơn giản hoá Điều luật bằng GPT-4o, Claude 3 Opus, Gemini 1.5 Pro, Grok-1 (60 Điều, không truy hồi, tức closed-book): lỗi gồm hallucination (Grok-1 28, Claude 3 Opus 23, GPT-4o 11, Gemini 9) và hiểu sai; "Cross-reference failure (2.2) was zero for all models"; bài không báo cáo lỗi văn bản hết hiệu lực hay lỗi trích dẫn thành loại riêng. Thông tin chỉ có bài làm trên 60 Điều từ Bộ luật Hình sự/Dân sự/Luật Đất đai, không phải luật lao động. — [arXiv 2604.16270](https://arxiv.org/html/2604.16270)
- VLSP 2025 LegalSLM (mô hình nhỏ; trắc nghiệm kiến thức pháp lý, NLI pháp lý, tam đoạn luận; thước chính là accuracy) — đội MinLegal hạng 2 điểm trung bình 0,7947 (khoảng 150 mẫu public-test mỗi tác vụ). Tác vụ này không có truy hồi. Chỉ từ tóm tắt WebSearch — [Overview 2025.vlsp-1.21](https://aclanthology.org/2025.vlsp-1.21/)
- VLSP 2025: mô hình Qwen tinh chỉnh CoT cho pháp luật Việt có tác vụ "legal citation usefulness" (tóm tắt WebSearch, chưa xác minh) — [ACL 2025.vlsp-1.22](https://aclanthology.org/2025.vlsp-1.22/)

### Inferences
- [ĐỀ XUẤT] "LLM kém về văn bản hết hiệu lực và trích Điều sai" là có cơ sở gián tiếp (VLegal-Bench Task 1.5 và 3.1; bài lao động song ngữ nêu rủi ro phiên bản), nhưng KHÔNG có bài nào đo trực tiếp tỉ lệ trích sai số Điều của LLM tiếng Việt. Khi viết luận văn chỉ nên nói "chưa có số công bố".
- [ĐỀ XUẤT] Bài lao động song ngữ là bằng chứng gần nhất cho thiết kế "cổng máy kiểm trích dẫn" (rule-based: Điều trích có nằm trong tập truy hồi không) mà vẫn giữ LLM ngoài vòng chấm; phần NLI của họ lại dùng LLM (GPT-4o-mini), tức là kiểu bị loại bởi K5.

### Gaps
- Không tìm thấy bài đo closed-book so với RAG trên luật Việt với cùng mô hình. VLegal-Bench có "ReAct với công cụ tìm kiếm" nhưng bảng tôi đọc chỉ có zero-shot; 32.927 ký tự cuối chưa đọc.
- Chưa tìm thấy bài nào về VinaLLaMA / VLegal / ViLLM-pháp-lý; không có số cho các mô hình Qwen/Llama tinh chỉnh pháp luật Việt ngoài CMC-AI-Legal-32B (chỉ như nêu ở VLegal-Bench).
- Không tìm thấy số đo lỗi trích Điều/Khoản/Điểm của LLM tiếng Việt.

---

## Q3. Kỹ thuật truy hồi cho văn bản luật: BM25 / dense / hybrid / phân cấp / ngữ cảnh / tham chiếu chéo / rerank / tách từ

### Takeaway
Trên tiếng Việt, dense tinh chỉnh và hybrid thường hơn BM25 thuần ở top đầu (MRR/Recall@10), nhưng BM25 vẫn mạnh ở recall sâu và không cần mô hình; hybrid + rerank bằng LLM cho kết quả cao nhất trong bài sinh viên đo được. Bằng chứng cho mở rộng tham chiếu chéo và truy hồi phân cấp trên luật Việt gần như bằng không: chỉ có bằng chứng định tính từ luật nước khác.

### Cited Findings
- BM25 so với dense (số đã dẫn ở Q1): Zalo 2021 R@10 BM25 48,43, bi-encoder tinh chỉnh 68,02 (theo [2412.00657](https://arxiv.org/html/2412.00657v1)); VLQA R@10 BM25 0,6139 so với BGE-m3 0,7814 (theo [VLQA](https://arxiv.org/html/[ID đã gỡ]v1)). Với BGE-m3 lai (hybrid) bằng RRF trên luật lao động song ngữ, hybrid KHÔNG hơn dense: R@5 dense 0,358, hybrid RRF 0,350, sparse học 0,032 (truy vấn Anh sang Việt) — [[ID bài trùng miền, đã gỡ]](https://arxiv.org/html/[ID đã gỡ]). Hybrid 0,5/0,5 sau chuẩn hoá trong bài sinh viên lại hơn từng thành phần (R@10 0,95 so với BM25 0,73 và bi-encoder 0,93) — [arXiv 2409.13699](https://arxiv.org/html/2409.13699v1). Hai kết quả mâu thuẫn do khác dữ liệu, khác mô hình và khác ngôn ngữ truy vấn.
- Thẻ AITeamVN/Vietnamese_Embedding (tinh chỉnh từ BGE-M3, ~300.000 bộ ba, Apache 2.0, độ dài 2048; "Our model was not trained on this dataset" đối với benchmark pháp luật): trên Legal Zalo 2021 (tập huấn luyện công khai), Acc@1/Acc@10/MRR@10: Vietnamese_Embedding 0,7274/0,9568/0,8181; BGE-M3 0,5682/0,8921/0,6822; vietnamese-bi-encoder BKAI 0,7109/0,9299/0,7951; Vietnamese_Reranker 0,7944/0,9740/0,8672 (số từ bảng, chưa xác minh nguyên văn). — [HF card](https://huggingface.co/AITeamVN/Vietnamese_Embedding). Đây là số do chính tác giả mô hình công bố, chưa có đối chứng độc lập; có khả năng một phần dữ liệu Zalo chồng lấn trong tập huấn luyện mà thẻ không nêu nguồn.
- Thẻ bkai vietnamese-bi-encoder: PhoBERT-base-v2, Apache-2.0, tối đa 256 token, huấn luyện trên MS MARCO và SQuAD v2 dịch cộng 80% tập huấn luyện Zalo 2021; Acc@1 73,28, Acc@10 93,59, MRR@10 80,73 trên 20% còn lại; "INPUT TEXT MUST BE ALREADY WORD-SEGMENTED!" (pyvi, underthesea, RDRSegment) — [HF card](https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder)
- VN-MTEB (EACL 2026 Findings; 41 tập dữ liệu dịch từ MTEB; trung bình truy hồi trên 15 tập): m-e5-large-instruct 40,88; bge-m3 39,84; m-e5-large 37,65; Vietnamese-Embedding 34,18; vietnamese-bi-encoder 25,37; sup-SimCSE-VN-phobert 12,03; gte-Qwen2-7B-instruct 46,05 (cao nhất trong bảng); số từ bảng, chưa xác minh nguyên văn. Bài không đánh giá mô hình API của OpenAI/Cohere/Gemini. Dữ liệu là bản dịch máy của benchmark tiếng Anh, không phải văn bản luật. — [VN-MTEB](https://arxiv.org/html/2507.21500v1)
- BGE-M3: MIT; tối đa 8192 token; ba chế độ dense, sparse (từ vựng), multi-vector; khuyến nghị "hybrid retrieval + re-ranking" với bge-reranker-v2; số MIRACL/MKQA chỉ ở dạng ảnh nên không trích được — [HF card](https://huggingface.co/BAAI/bge-m3)
- Rerank bằng LLM: bài sinh viên cho R@1 từ 0,78 (hybrid) lên 0,86 và MAP@10 từ 0,93 lên 0,98 khi dùng "Active Retrieval" (Llama 3 70B) — [arXiv 2409.13699](https://arxiv.org/html/2409.13699v1). COLIEE 2023 Task 3: các hệ tốt nhất đều dùng ensemble có mô hình xếp hạng dựa trên mô hình ngôn ngữ (monoT5/BERT) — [COLIEE 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/). LegalMALR (luật Trung Quốc): viết lại truy vấn nhiều góc nhìn rồi LLM rerank zero-shot; có tập CSAID 118 truy vấn khó; chỉ đọc abstract, chưa có số — [arXiv 2601.17692](https://arxiv.org/abs/2601.17692).
- Ngữ cảnh cho chunk (contextual retrieval của Anthropic): failure rate top-20 từ 5,7% xuống 3,7% (Contextual Embeddings), 2,9% (cộng Contextual BM25), 1,9% (cộng rerank). Nguyên văn: "Contextual Embeddings reduced the top-20-chunk retrieval failure rate by 35%". Ngữ cảnh do Claude 3 Haiku sinh bằng lời nhắc có toàn văn tài liệu; số là của Anthropic, không phải luật, không phải tiếng Việt — [Anthropic](https://www.anthropic.com/engineering/contextual-retrieval). Với luật, một biến thể tất định (gắn tiêu đề Chương/Mục/Điều làm ngữ cảnh) đã được dùng trong NeCo (số Điều ở đầu văn bản) và trong 2412.00657 ("each passage kept its domain, title, and header as context"), chưa có ablation tách riêng cho thao tác đó.
- Tham chiếu chéo: CRAwLeR (luật Đan Mạch/Ba Lan) đo truy hồi chunk có tham chiếu chéo, Recall@10 tốt nhất khoảng 55% và 59%, nhưng không tách hiệu ứng của mở rộng tham chiếu: "Even when the target is retrieved in the top ten, labelled context chunks routinely outrank it." — [CRAwLeR](https://arxiv.org/abs/2606.21676). Không có bài về tiếng Việt.
- Tách từ tiếng Việt cho BM25: trong bài ALQAC của NOWJ, RDRSegmenter được dùng trước BM25/TF-IDF nhưng không có ablation. Kết quả tìm kiếm tóm tắt một bài AAAI về truy hồi Điều luật Việt "word-based segmentation, with VNCoreNLP..." cho kết quả tốt nhất (trang AAAI bị chặn, chưa xác minh số). Bài 2507.14619 dùng pyvi nhưng không đo hiệu ứng. Tôi không tìm thấy so sánh trực tiếp underthesea so với VnCoreNLP cho BM25. Bài chống tách từ: "Is word segmentation necessary for Vietnamese sentiment classification?" (ngữ cảnh phân loại cảm xúc, không phải truy hồi) — [arXiv 2301.00418](https://arxiv.org/pdf/2301.00418).
- Truy hồi phân cấp (luật → chương → Điều → Khoản): trong tài liệu đã đọc, chỉ có việc tách theo thứ bậc rồi giữ tiêu đề cha làm ngữ cảnh (2412.00657) và NOWJ1 chia Điều thành tiêu đề/Khoản/tiểu khoản rồi vẫn xếp hạng cấp Điều. Không có bài nào đo truy hồi hai tầng (lấy chương trước, rồi Điều) cho luật Việt.

### Inferences
- [ĐỀ XUẤT] Kết hợp rẻ nhất có bằng chứng hỗ trợ: BM25 với tiền tố "Điều X + tiêu đề + tiêu đề chương" + (tùy chọn) nhúng qua API + hợp nhất bằng RRF hoặc chuẩn hoá tuyến tính + rerank bằng LLM với cổng máy kiểm. Từng thành phần có số công bố riêng lẻ, nhưng KHÔNG có bài nào đo cả chuỗi trên luật lao động; cần đo đầu cuối theo yêu cầu của dự án.
- [ĐỀ XUẤT] Mâu thuẫn hybrid hơn/không hơn dense nghĩa là phải đo trên chính KB, không thể mượn số.
- [ĐỀ XUẤT] Với kho nhỏ (một bộ luật, khoảng vài trăm Điều), Anthropic nói tài liệu dưới 200.000 token có thể đưa thẳng vào lời nhắc, bỏ RAG (nguyên văn: "smaller than 200,000 tokens"); điều này làm yếu động cơ phức tạp hoá truy hồi nếu chỉ một bộ luật, nhưng vướng K1/K3 (cập nhật theo ngày hiệu lực, không gắn một LLM) cần cân nhắc riêng.

### Gaps
- Không có ablation tách hiệu ứng tách từ (RDRSegmenter/VnCoreNLP/underthesea/pyvi) lên BM25 cho luật Việt; không có số cho tokenization bằng âm tiết (unigram/bigram) so với từ ghép.
- Không có số cho mở rộng tham chiếu chéo "theo quy định tại Điều X" trên luật Việt. Ba tuyên bố chỉ thấy trong tóm tắt của công cụ tìm kiếm, không có URL ánh xạ rõ, nên KHÔNG dùng làm dữ kiện (chưa xác minh): (a) một nhiệm vụ luật Nhật dùng BM25 bigram ký tự top-10 rồi mở rộng theo tham chiếu chéo; (b) một đồ thị luật liên bang Đức với khoảng 22.000 tham chiếu nội bộ; (c) SEARCHFIRESAFETY (ACL 2026, có thể là aclanthology.org/2026.acl-long.2112, chưa xác nhận) nói graph-guided retrieval cải thiện, không thấy mức cải thiện.
- Không có số truy hồi phân cấp hai tầng trên luật Việt; không tìm thấy bài COLIEE nào (2024/2025) với số chi tiết, chỉ có COLIEE 2023.
- Chưa đọc được bài AAAI về truy hồi Điều luật Việt và bài EACL Findings 2026 (110) (quá lớn/bị chặn).

---

## Q4. Cái nào chạy được với Python stdlib + gọi API; giấy phép và độ sẵn có

### Takeaway
BM25 tự viết, chuẩn hoá điểm, RRF, tìm kiếm cosine trên vector đã lưu cache, rerank qua API đều làm được bằng stdlib. Phần không làm được trong mã dự án: VnCoreNLP (Java), pyvi/underthesea (thư viện ngoài), tinh chỉnh bi-encoder/cross-encoder, chạy BGE-M3 cục bộ. Mô hình Việt nguồn mở nói chung rộng rãi về giấy phép nhưng không có API chính thức; độ phủ tiếng Việt của API thương mại chưa xác minh.

### Cited Findings
- Giấy phép: BGE-M3 MIT; Vietnamese_Embedding Apache 2.0; bkai vietnamese-bi-encoder Apache 2.0 (xem Q3). Bản của AITeamVN và bkai yêu cầu phân đoạn từ (bkai) hoặc dài 2048 token (AITeamVN) khi chạy cục bộ.
- BGE-M3 trên Hugging Face hiển thị "Inference Providers", nhưng trang "does not describe pricing or access terms"; có thể chạy cục bộ qua FlagEmbedding/sentence-transformers — [HF BGE-M3](https://huggingface.co/BAAI/bge-m3). Dự án dùng API hộp cát (ckey) nên độ sẵn có mô hình nhúng qua tuyến đó chưa kiểm.
- Độ phủ tiếng Việt của API thương mại: kết quả tìm kiếm tóm tắt SEA-BED (arXiv 2508.12243): embed-multilingual-v3.0 khoảng 80,7 trên tiếng Việt, text-embedding-3-small khoảng 71,6 (thước đo và tác vụ không rõ; PDF không đọc được, chưa xác minh). Google nêu text-multilingual-embedding-002 được đánh giá với danh sách ngôn ngữ có tiếng Việt (chưa tự mở trang). VN-MTEB không đánh giá mô hình API nào. — [SEA-BED](https://arxiv.org/pdf/2508.12243); [VN-MTEB](https://arxiv.org/html/2507.21500v1)
- Anthropic ghi rằng contextual retrieval "is uniquely possible at low cost with Claude, thanks to the special prompt caching feature" (tóm tắt tìm kiếm của trang Anthropic; nguyên văn từng chữ chưa kiểm).

### Inferences
- [ĐỀ XUẤT] Tách từ thay thế bằng stdlib: băm âm tiết (unigram + bigram) hoặc từ điển tối thiểu tự viết; chưa có số công bố; phải đo trên KB.
- [ĐỀ XUẤT] Nhúng qua API với cache theo (văn bản, mô hình, phiên bản) trong tệp JSON, cosine bằng vòng lặp Python: khả thi với vài trăm đến vài nghìn đơn vị. Cập nhật tăng dần = chỉ nhúng đơn vị mới/đổi; bằng với dựng lại nếu khoá cache là băm nội dung.
- [ĐỀ XUẤT] Tinh chỉnh bi-encoder/cross-encoder (kiểu 2412.00657, 2507.14619) vi phạm K4 (cần PyTorch) và cần dữ liệu huấn luyện hỏi-đáp, vướng điều cấm của dự án về dữ liệu hỏi-đáp công khai.

### Gaps
- Không xác minh được mô hình nhúng nào mà tuyến API của dự án hỗ trợ; không xác minh giá hay giới hạn.
- Không có số công bố độc lập, đọc trực tiếp, về chất lượng tiếng Việt cho OpenAI/Gemini/Voyage/Cohere trên văn bản luật.

---

## Q5. Hợp / không hợp ràng buộc (K1-K5)

Các nhãn dưới đây là [ĐỀ XUẤT] dựa trên Q1-Q4, không phải số đo.

| Kỹ thuật | K1 cập nhật theo ngày hiệu lực, tăng dần = dựng lại | K2 có/không/không đủ căn cứ + trích Điều/Khoản/Điểm | K3 không gắn một LLM | K4 chỉ stdlib | K5 đầu ra LLM qua cổng máy |
|---|---|---|---|---|---|
| BM25 tay (đơn vị Điều/Khoản, tiền tố số Điều + tiêu đề cha) | Hợp: chỉ mục dựng được từ KB, có thể sinh lại tất định | Hợp (đơn vị đích khớp cấp Điều/Khoản) | Hợp (không dùng LLM) | Hợp | Không áp dụng |
| Tách từ bằng VnCoreNLP/pyvi/underthesea | Hợp | Không đổi | Hợp | Không hợp (Java/thư viện ngoài); thay bằng âm tiết unigram+bigram | Không áp dụng |
| Nhúng dense qua API + cache | Hợp nếu khoá cache là băm nội dung + mô hình; tăng dần = dựng lại | Hợp | Hợp nếu bộ nhúng thay được và cache ghi tên mô hình; ràng buộc "gắn một mô hình nhúng" cần ghi | Hợp (cosine tự viết, không vector DB) | Không áp dụng (nhúng không sinh văn bản) |
| Hybrid RRF/chuẩn hoá điểm | Hợp | Hợp | Hợp | Hợp | Không áp dụng; số hybrid mâu thuẫn giữa các bài, phải đo |
| Rerank bằng LLM | Hợp nếu đầu vào chỉ là các đơn vị đã lọc theo ngày hiệu lực | Hợp nếu đầu ra chỉ là xếp hạng id đơn vị | Hợp nếu lời nhắc không phụ thuộc một nhà cung cấp; cache lệ thuộc PROMPT_VERSION | Hợp (qua API) | Hợp nếu id đầu ra phải thuộc tập ứng viên (cổng máy); không dùng LLM khác để duyệt |
| LLM đọc để trả lời | Hợp nếu chỉ được cho đoạn của đúng phiên bản hiệu lực | Hợp nếu trích dẫn do máy đối chiếu với đoạn đã đưa vào | Hợp nếu có cổng; rủi ro: đầu ra trôi chảy mà sai (VLQA) | Hợp (qua API) | Chỉ hợp nếu mỗi trích dẫn được máy kiểm; NLI bằng LLM-khác (như bài lao động song ngữ) KHÔNG hợp |
| Mở rộng tham chiếu chéo "theo Điều X" (regex trên KB) | Hợp: đồ thị dựng tất định từ văn bản, có thể sinh lại theo ngày | Hợp, giúp tìm Điều không trùng bề mặt | Hợp | Hợp | Không áp dụng; chưa có số trên luật Việt |
| Ngữ cảnh chunk tất định (chương/mục/tiêu đề Điều làm tiền tố) | Hợp | Hợp | Hợp | Hợp | Không áp dụng |
| Ngữ cảnh chunk bằng LLM (contextual retrieval kiểu Anthropic) | Chỉ hợp nếu sinh ngữ cảnh được cache theo băm nội dung + PROMPT_VERSION; nếu không, sinh lại không tất định nên "tăng dần = dựng lại" không đảm bảo | Hợp | Rủi ro K3: bản của Anthropic phụ thuộc prompt caching của Claude | Hợp (qua API) | Cần cổng máy cho ngữ cảnh sinh ra (chỉ chứa chuỗi có trong văn bản) |
| Tinh chỉnh bi-encoder/ColBERT/cross-encoder; learning-to-rank LightGBM | Không hợp: phải huấn luyện lại khi KB đổi, mất tính "tăng dần = dựng lại" | Không đổi | Hợp | Không hợp (PyTorch, XGBoost) | Không áp dụng |
| Thu thập hỏi-đáp từ trang tư vấn để làm giàu dữ liệu (NeCo) | Không đổi | Không đổi | Không đổi | Hợp | Không hợp ràng buộc dự án (AGENT_RULES 8.4; có thể trùng gold) |
| Truy hồi phân cấp hai tầng (chương rồi Điều) | Hợp | Hợp | Hợp | Hợp | Chưa có bằng chứng trên luật Việt; chỉ là một ứng viên thiết kế |

Về K2, đầu ra "không đủ căn cứ": không bài nào đã đọc (ALQAC, VLQA, VLegal-Bench, bài lao động song ngữ) đo việc từ chối trả lời/thiếu căn cứ; không có số công bố tiếng Việt cho lớp đáp án này [CHƯA ĐO].

Lưu ý tổng hợp: thước đo của ALQAC/Zalo (F2 liệt kê Điều) khác thước đo đầu cuối của dự án; các số ở Q1-Q3 chỉ cho biết hướng, không phải dự báo điểm.
