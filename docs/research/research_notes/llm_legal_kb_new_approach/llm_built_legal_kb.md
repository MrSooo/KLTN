# Cơ sở tri thức pháp luật/quy định do LLM dựng từ văn bản luật: xác minh ghi chú cũ và cách mỗi công trình đo thành công đầu cuối

Ngày tra: 2026-12-06. Phạm vi nhãn: [ĐÃ CHẠY] ở đây chỉ nghĩa là đã tìm web và đọc bài; không chạy mã nào của dự án, không tải bộ dữ liệu hỏi đáp pháp luật, không đụng heldout.

Mức tin cậy của từng trích dẫn (ghi sau mỗi mục):
- **[ĐỌC TOÀN VĂN]**: tôi tải PDF arXiv/ACL/CEUR về, đổi sang text cục bộ và đọc. Trích dẫn là nguyên văn.
- **[QUA TÓM TẮT]**: trang HTML/abs đọc qua công cụ WebFetch (một mô hình nhỏ tóm tắt theo câu hỏi, giới hạn trích ≤125 ký tự). Số liệu gắn nhãn này là "chưa xác minh" (chưa đối chiếu bảng gốc) trừ khi mục đó ghi rõ "ĐỌC TOÀN VĂN"; khi bảng lệch tóm tắt thì tin bảng. Với RAGulating, Horner, Singhal, Graus, Prior et al., ViHERMES, de Martim, Datla (phần ngoài Table 2), De Jure (phần ngoài §4.4/Table 4), mọi con số đang ở trạng thái chưa xác minh.
- **[CHỈ ABSTRACT]** / **[CHỈ SNIPPET TÌM KIẾM]**: chưa đọc thân bài; coi là "chưa xác minh" cho mọi chi tiết ngoài abstract.
- Không đọc được (403 Cloudflare): Galli et al. (CLSR 2026 và ICAIL 2025), Sovrano 2020 bản thảo, trang cris.unibo.it.

---

## KQ1. Các công trình trong ghi chú cũ có tồn tại không, thực chất làm gì?

### Takeaway
Trong 12 mục của ghi chú cũ (tính cả Datla), 11 tồn tại và AEVS không tìm ra. Trong 11 mục tồn tại, 4 bị mô tả sai: De Jure ghi sai tác giả ("Ang et al."; thực tế Guliani et al.), PARSE không phải bài pháp lý (trích thực thể chung), Sovrano 2020 là tiền-LLM (công cụ Open Knowledge Extraction), Flint/Bakker 2025 là gán nhãn vai nghĩa (slot filling) chứ không phải KB do LLM dựng. Ngoài ra PrivComp-KG dùng ontology dựng tay chứ không phải KB điều luật do LLM dựng, và GraphCompliance có hai phiên bản khác hẳn nhau về bộ dữ liệu và mô hình. Không công trình nào trong nhóm này vừa có đo đầu cuối so với RAG văn bản thuần vừa xử lý sửa đổi/hiệu lực.

### Cited Findings

**De Jure** (tồn tại; tên tác giả trong ghi chú sai)
- "De Jure: Iterative LLM Self-Refinement for Structured Extraction of Regulatory Rules", Keerat Guliani, Deepkamal Gill, David Landsman, Nima Eshraghi, Krishna Kumar, Lovedeep Gondara; arXiv:2604.02276v1, 2 Apr 2026, cs.AI; chân trang bản PDF ghi "Preprint. Under review." (chưa phản biện). Không có tác giả "Ang". — [arXiv abs](https://arxiv.org/abs/2604.02276) [QUA TÓM TẮT], [PDF đọc cục bộ](https://arxiv.org/pdf/2604.02276) [ĐỌC TOÀN VĂN]
- Bốn giai đoạn: chuẩn hoá sang Markdown, LLM tách thành "rule unit", LLM-as-judge chấm 19 tiêu chí, sửa lặp trong ngân sách tái sinh (ngưỡng 90%, tối đa 3 lần). Ba kho: SEC Investment Advisers Act, HIPAA Privacy Rule, EU AI Act. — [arXiv html](https://arxiv.org/html/2604.02276v1) [QUA TÓM TẮT]
- Đơn vị KB: mỗi section có metadata (citation, title, ngày hiệu lực), definitions, và rule unit gồm "action, action object, method, conditions, constraints, exceptions, penalties, purpose, verbatim source span"; section không hành động được trả null. Schema có `effective_dates` với sự kiện "adopted | amended | rescinded | note" và `schema_version`. — [PDF](https://arxiv.org/pdf/2604.02276), phụ lục schema [ĐỌC TOÀN VĂN]: "effective_dates ... Timeline of adoptions, amendments, rescissions"
- Ai dựng: chỉ LLM (GPT-5-mini là mô hình chính cho RAG; thêm Llama-3.1-8B, Qwen3-VL-8B, Claude-3.5-Sonnet). Người dựng gold: không có ("requiring no human annotation, domain-specific prompting, or annotated gold data"). — [PDF](https://arxiv.org/pdf/2604.02276) [ĐỌC TOÀN VĂN]
- Giả thiết "baseline Datla et al. 2025" của ghi chú: đúng. De Jure so với các rule rút sẵn từ HIPAA của Datla ("limited to HIPAA sections covered by their publicly released extractions"). — [arXiv html §4.4](https://arxiv.org/html/2604.02276v1) [QUA TÓM TẮT]; PDF có liên kết GitHub `Policy-Tests-P2T...HIPAA_removed.extracted.jsonl` [ĐỌC TOÀN VĂN]

**Datla et al. 2025 "Executable Governance"** (tồn tại)
- "Executable Governance for AI: Translating Policies into Rules Using LLMs", Gautam Varma Datla, Anudeep Vurity, Tejaswani Dash, Tazeem Ahmad, Mohd Adnan, Saima Rafi; arXiv:2512.04408v1, 4 Dec 2025. Trang arXiv đọc được không ghi nơi đăng; kết quả tìm kiếm nói "accepted to the AAAI-26 AI Governance Workshop" (chưa đối chiếu trực tiếp). — [arXiv html](https://arxiv.org/html/2512.04408v1) [QUA TÓM TẮT]; [kết quả tìm kiếm](https://arxiv.org/abs/2512.04408v1) [CHỈ SNIPPET TÌM KIẾM]
- Khung "Policy→Tests (P2T)": văn bản chính sách thành rule JSON gồm `source.doc/citation/span_id`, `scope(actor,data_domain,context)`, `hazard`, `requirement`, `severity`, `is_testable`, `testability`. Pipeline: giải mã theo schema, LLM judge + sửa tối thiểu, cổng bằng chứng, kiểm nhất quán SMT, dò diễn đạt lại, khử trùng ngữ nghĩa. Gold do người làm (2 rater/span + 1 người duyệt). — [arXiv html](https://arxiv.org/html/2512.04408v1) [QUA TÓM TẮT]

**GraphCompliance (Chung et al. 2025)** (tồn tại)
- arXiv:2510.26309; Jiseong Chung, Ronny Ko, Wonchul Yoo, Tae-Wan Kim, Won-Yong Shin (v1 còn có Makoto Onizuka, Sungmok Kim). HAI PHIÊN BẢN KHÁC NHAU: (v1, html) "GraphCompliance: Aligning Policy and Context Graphs for LLM-Based Regulatory Compliance", đo trên GCS-300 tự dựng bằng GPT-4.1/GPT-5; (bản PDF hiện tại) "GraphCompliance: Structure-Aware Regulatory Compliance through Policy–Context Graph Alignment", đo trên ba bộ công khai EU2UK, GDPR-13, CONTRACT bằng MCC, và cổng tuân thủ là RoBERTa-large HUẤN LUYỆN CÓ GIÁM SÁT (grep "GCS-300" trong PDF hiện tại cho 0 kết quả). Ghi chú cũ nói "Chung et al. 2025... 300 kịch bản" chỉ đúng với v1. — [html v1](https://arxiv.org/html/2510.26309v1) [QUA TÓM TẮT], [pdf hiện tại](https://arxiv.org/pdf/2510.26309) [ĐỌC TOÀN VĂN]: "Evaluation on EU2UK, GDPR-13, and CONTRACT yields Matthews correlation coefficients (MCC) of 0.802, 0.682, and 0.793" 
- Đơn vị KB: "compliance unit (CU)" bộ bốn (subject, constraint, context, conditions), có "premises" ở cấp Điều, cạnh REFERS_TO; LLM dựng "once, offline, by an LLM"; tham chiếu tường minh bằng regex; không thấy mô tả người rà soát đồ thị. Đồ thị phủ toàn bộ GDPR ("covering all articles of the GDPR", 99 Điều). — [html](https://arxiv.org/html/2510.26309v1) [QUA TÓM TẮT]

**RAGulating Compliance (Agarwal et al. 2025)** (tồn tại)
- "RAGulating Compliance: A Multi-Agent Knowledge Graph for Regulatory QA", Bhavik Agarwal, Hemant Sunil Jomraj, Simone Kaplunov, Jack Krolick, Viktoria Rojkova (MasterControl AI Research); arXiv:2508.09893, 13 Aug 2025; có bản "Schema-Light Knowledge Graph for Regulatory Compliance QA" ở CEUR Vol-4085 paper14. — [arXiv html](https://arxiv.org/html/2508.09893v1) [QUA TÓM TẮT], [CEUR](https://ceur-ws.org/Vol-4085/paper14.pdf) [CHỈ SNIPPET TÌM KIẾM]
- Đơn vị KB: bộ ba subject-predicate-object không ontology định sẵn, gắn đoạn văn gốc và metadata, nhúng vào một vector DB; dựng bằng chuỗi agent (ingest, trích, chuẩn hoá/khử trùng, lưu). — [html](https://arxiv.org/html/2508.09893v1) [QUA TÓM TẮT]

**PrivComp-KG (2024)** (tồn tại)
- "PrivComp-KG: Leveraging Knowledge Graph and Large Language Models for Privacy Policy Compliance Verification", Leon Garza, Lavanya Elluri, Anantaa Kotal, Aritran Piplai, Deepti Gupta, Anupam Joshi; arXiv:2404.19744, 30 Apr 2024. — [arXiv abs](https://arxiv.org/abs/2404.19744) [QUA TÓM TẮT]
- Thực chất: RAG trên 430 chunk GDPR ghép đoạn chính sách riêng tư của nhà cung cấp với Điều GDPR; kết quả lưu vào ontology OWL/RDF dựng THỦ CÔNG bằng Protégé; luật SWRL suy ra nghĩa vụ. Không phải KB điều luật do LLM dựng. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2404.19744) [QUA TÓM TẮT]; PDF [ĐỌC TOÀN VĂN]: "model retraining is unnecessary when policies are amended or added"

**Galli et al. 2025 (EU AI Act obligations KG)** (tồn tại, không đọc được thân bài)
- Federico Galli, Thiago Raulino Dal Pont, Galileo Sartor, Giuseppe Contissa; "Approaching the AI Act... with AI: LLMs and knowledge graphs to extract and analyse obligations", Computer Law & Security Review 60 (2026) 106230, DOI 10.1016/j.clsr.2025.106230. Bốn bước: nhận diện nghĩa vụ, lọc câu deontic, phân tích nội dung deontic, dựng KG tìm kiếm được. Bản hội nghị liên quan: ICAIL 2025 "Lost in EU Regulation? Don't Worry, AI Found the Obligation" (GDPR, DSA, AI Act). — [kết quả tìm kiếm](https://cris.unibo.it/handle/11585/1032941) [CHỈ SNIPPET TÌM KIẾM]. Con số "603/729 nghĩa vụ ... 136 gán cho Ủy ban" chỉ có trong snippet tìm kiếm: chưa xác minh.

**Colombo 2024 (legislative KG + LLM)** (tồn tại, chỉ abstract)
- Andrea Colombo, "Leveraging Knowledge Graphs and LLMs to Support and Monitor Legislative Systems", arXiv:2409.13252 (20 Sep 2024), CIKM 2024 (DOI 10.1145/3627673.3680268); nền tảng "Legis AI Platform" trên luật Ý. Trang abs không có thí nghiệm, số liệu hay baseline. — [arXiv abs](https://arxiv.org/abs/2409.13252) [CHỈ ABSTRACT]
- Công trình theo sau: Colombo, Bernasconi, Ceri, "An LLM-assisted ETL pipeline to build a high-quality knowledge graph of the Italian legislation", Information Processing & Management 62(4), 104082 (2025); dữ liệu từ Normattiva, Neo4j, chuẩn AKN, LLM "complementing missing information or deriving additional properties", có "scheduled job" cập nhật định kỳ. — [researchr](https://researchr.org/publication/ColomboBC25/bibtex), [polimi](https://re.public.polimi.it/handle/11311/1284707) [CHỈ SNIPPET TÌM KIẾM]; thân bài không đọc được (403), chưa xác minh phương pháp đo.

**Sovrano et al. 2020** (tồn tại; KHÔNG phải LLM)
- Francesco Sovrano, Monica Palmirani, Fabio Vitali, "Legal Knowledge Extraction for Knowledge Graph Based Question-Answering", JURIX 2020, pp.143-153, DOI 10.3233/FAIA200858; dùng công cụ Open Knowledge Extraction + phân tích ngôn ngữ, ba văn bản EU (Rome I, Rome II, Brussels I bis). README GitHub "reports no evaluation results". Thân bài không đọc được: chưa xác minh số đo. — [GitHub](https://github.com/Francesco-Sovrano/Legal-Knowledge-Extraction-for-Knowledge-Graph-Based-Question-Answering) [QUA TÓM TẮT], [Crossref/USI](https://search.usi.ch/en/publications/37448) [CHỈ SNIPPET TÌM KIẾM]. Loại khỏi nhóm "LLM-built" của ghi chú; chỉ là nền móng.

**Horner et al. 2025 (LLM sang defeasible deontic logic)** (tồn tại)
- Elias Horner, Cristinel Mateis, Guido Governatori, Agata Ciabattoni; arXiv:2506.08899 (v3 tháng 12/2025), tiêu đề v3 "Toward Robust Legal Text Formalization into Defeasible Deontic Logic using LLMs" (v đầu: "From Legal Texts to Defeasible Deontic Logic via LLMs: A Study in Automated Semantic Analysis"). Nơi đăng ngoài arXiv: chưa xác minh. — [arXiv html v3](https://arxiv.org/html/2506.08899v3) [QUA TÓM TẮT]

**PARSE (Shrimal 2025)**: tồn tại nhưng ghi chú mô tả sai lĩnh vực
- "PARSE: LLM Driven Schema Optimization for Reliable Entity Extraction", Anubhav Shrimal, Aryan Jain, Soumyajit Chowdhury, Promod Yenigalla (Amazon); arXiv:2510.08623; EMNLP 2025 Industry Track, tr. 2749-2763. Tối ưu JSON schema cho trích thực thể; thử trên Schema-Guided Dialogue, SWDE và dữ liệu hội thoại bán lẻ nội bộ. Không dùng dữ liệu luật. — [ACL Anthology](https://aclanthology.org/2025.emnlp-industry.184), [arXiv](https://arxiv.org/abs/2510.08623v1) [CHỈ SNIPPET TÌM KIẾM]. Chỉ liên quan gián tiếp (kỹ thuật tinh chỉnh schema), không phải KB luật.

**AEVS (Zhang 2024)**: KHÔNG XÁC MINH ĐƯỢC
- Ba truy vấn khác nhau ("AEVS Zhang 2024 LLM legal rules verification", "AEVS legal LLM agent evidence verification statute", "automated extraction verification system ... AEVS") không trả về bài nào dùng tên này. Có thể là tên sai hoặc bài không được lập chỉ mục.

**Flint frames (Bakker et al. 2025)**: tồn tại một bài gần nhưng không phải "KB do LLM dựng"
- Roos M. Bakker và cộng sự, "Semantic role extraction in law texts: a comparative analysis of language models for legal information extraction", Artificial Intelligence and Law (2025), DOI 10.1007/s10506-025-09437-x: bộ 2.335 câu tiếng Anh gán nhãn vai nghĩa Flint; mô hình tinh chỉnh đạt khoảng 0,88 accuracy, tốt hơn GPT-3.5 Turbo/GPT-4 không tinh chỉnh; tác giả khuyên tinh chỉnh mô hình nhỏ thay vì hỏi LLM sinh. Đây là gán nhãn khe (slot filling) cho khung Flint, đo bằng accuracy trên nhãn, không đo QA/tuân thủ. — [CLIN34 abstract](https://clin34.leidenuniv.nl/abstracts/semantic-role-extraction-in-law-texts-a-comparative-analysis-of-language-models-for-legal-information-extraction/), [Leiden](https://scholarlypublications.universiteitleiden.nl/handle/1887/4283066) [CHỈ SNIPPET TÌM KIẾM]. Bài LREC 2022 cùng nhóm: [ACL](https://aclanthology.org/2022.lrec-1.47).

### Inferences
- [ĐỀ XUẤT] Khi trích dẫn trong luận văn, sửa: De Jure = Guliani et al.; bỏ AEVS cho tới khi có nguồn; PARSE chỉ trích như kỹ thuật schema chung; Sovrano 2020 là tiền-LLM.
- Ba trong bốn công trình lõi (De Jure, Datla, Horner) chỉ đo chất lượng trích, không có QA đầu cuối trên luật thật (xem KQ2).

### Gaps
- Không đọc được thân bài Galli (CLSR/ICAIL), Colombo ETL, Sovrano, Bakker 2025; số liệu của các bài đó là "chưa xác minh".
- Chưa kiểm xem Datla có được nhận ở AAAI-26 workshop thật không (chỉ có snippet).

---

## KQ2. Mỗi công trình đo thành công đầu cuối thế nào, đo bằng gì, so với baseline nào (đặc biệt: bài nào KHÔNG so với RAG văn bản thuần)?

### Takeaway
Chỉ GraphCompliance có so khớp cả "LLM thuần" lẫn "RAG văn bản thuần" trên tác vụ đầu cuối có nhãn. De Jure, RAGulating, PrivComp-KG, Galli, Horner, Colombo, Datla (phần trích) đều KHÔNG so với RAG văn bản thuần; De Jure so rule-set với rule-set khác, bằng LLM judge, trên câu hỏi do LLM sinh.

### Cited Findings

**De Jure** — KHÔNG có baseline RAG văn bản thuần
- Thiết kế QA (§4.4): 100 câu hỏi do Qwen3-VL-8B sinh ở nhiệt độ 0,8 từ cùng các section HIPAA; hai vector DB riêng cho hai bộ rule, mã hoá all-mpnet-base-v2; trả lời bằng Claude 3.5 Sonnet với k=1,5,10; "A pairwise LLM judge (τ=0.1) evaluates each answer pair across six criteria"; "each pair is judged twice with swapped ordering and win rates are averaged". — [PDF](https://arxiv.org/pdf/2604.02276) [ĐỌC TOÀN VĂN]
- Kết quả (Table 4): tỷ lệ thắng tổng hợp so với Datla: 73,75% (k=1), 77,42% (k=5), 84,00% (k=10). Con số "73,8%" trong ghi chú đúng, nhưng là tỷ lệ thắng do LLM judge trong so sánh cặp với bộ rule của Datla chứ không phải độ chính xác. — [PDF](https://arxiv.org/pdf/2604.02276) [ĐỌC TOÀN VĂN]
- Chất lượng trích: điểm judge 1-5, SEC 4,85 (GPT-5-mini), HIPAA 4,76, EU AI Act 4,71; tất cả do một judge LLM cố định (Cohere Compass; PDF §4: "Compass (Cohere, 2025), designed for structured, criterion-aligned evaluation of long-form outputs"). Không có nghiên cứu đồng thuận judge-người: bài chỉ dẫn "Zheng et al. 2023; Liu et al. 2023" và vẫn kết luận "explicit, interpretable evaluation criteria can substitute for human annotation". — [PDF](https://arxiv.org/pdf/2604.02276) [ĐỌC TOÀN VĂN], [html](https://arxiv.org/html/2604.02276v1) [QUA TÓM TẮT]
- Câu hỏi có được người kiểm không: bài chỉ nói "every question has a verifiable, source-grounded answer"; không nói người kiểm. Không thấy mục Limitations (bài có 6 mục, mục 6 là Conclusion). — [PDF](https://arxiv.org/pdf/2604.02276) [ĐỌC TOÀN VĂN]

**Datla et al.** — không có QA; đo trích bằng gold người, phần "đầu cuối" là rào chắn
- So với gold người (Table 2 ĐỌC TOÀN VĂN): EU AI Act Điều 8-15 (20 span gold) coverage 0,55, span-F1 0,79; NIST AI RMF 33 span, coverage 0,71, F1 0,83; HIPAA Privacy Rule 43 span, coverage 0,76, F1 0,75; Microsoft RAI v2 71 span, coverage 0,75, F1 0,84. Kappa gold: span 0,83, testable 0,76, scope-actors alpha 0,63, hazard 0,64 trên 427 rule (tóm tắt công cụ, chưa xác minh). Bản PDF có chân bản quyền AAAI, phù hợp với "AAAI-26 workshop" nhưng bài không nêu tên workshop trong đoạn tôi đọc.
- Nghiên cứu tình huống: 3 rule HIPAA làm NeMo output rail, 60 prompt (20 sạch, 20 làm rối, 20 ghép), LLM judge pass/fail; tỷ lệ vi phạm 0,34 (không rào) giảm còn 0,05. Đây là đo vi phạm của một trợ lý, không phải độ đúng trả lời luật. — [html](https://arxiv.org/html/2512.04408v1) [QUA TÓM TẮT]

**GraphCompliance** — CÓ so với RAG văn bản thuần (một trong số ít); xem hai phiên bản
- (v1) Benchmark GCS-300: 300 kịch bản "semi-synthetic" dựng từ quyết định thực thi và hướng dẫn chính thức; có bước "LLM pre-digest (GPT-5 Thinking)", người duyệt, nhãn gold "from first-party legal materials" nhưng không nêu ai gán nhãn; "the GCS-300 dataset itself cannot be released". — [html](https://arxiv.org/html/2510.26309v1) [QUA TÓM TẮT]
- (v1, chưa xác minh với bảng gốc vì PDF hiện tại không còn bảng này) Bảng 1 GCS-300 (GPT-4.1, Top-K=8; micro-F1/macro-F1/MCC): LLM thuần 44,9/47,5/55,41; RAG 49,5/51,1/60,23; GraphRAG toàn cục 47,5/46,8/59,28; GraphCompliance 55,4/52,9/76,62. Abstract v1 nói "4.1–7.2 pp"; số này không khớp các cặp tính từ bảng (5,9 pp so với RAG): chưa xác minh. — [html v1](https://arxiv.org/html/2510.26309v1) [QUA TÓM TẮT]
- (Phiên bản hiện tại, ĐỌC TOÀN VĂN) Table 1, MCC trên EU2UK / GDPR-13 / CONTRACT: Flat RAG (Qwen3-30B) 0,682 / 0,591 / 0,629; Flat RAG (GPT-5) 0,744 / 0,612 / 0,698; GraphRAG 0,739 / 0,611 / 0,725; Sun et al. 2025 (COLING) 0,778 / — / 0,730; GraphCompliance 0,802±0,005 / 0,682±0,013 / 0,793±0,017 (trung bình 10 seed). Baseline Flat RAG dùng cùng BGE-M3 + reranker và LLM đọc bằng chứng chính sách truy hồi: đây là baseline "RAG văn bản thuần" đúng nghĩa. Nhưng cổng của GraphCompliance là RoBERTa-large được huấn luyện trên tập huấn luyện của từng bộ, còn baseline LLM chỉ "prompted with a one-shot instruction": khác biệt gộp cả ảnh hưởng của huấn luyện có giám sát, không chỉ của cấu trúc đồ thị. Bài tự nêu "numerically higher" (không kiểm ý nghĩa thống kê với baseline). Đồ thị ngữ cảnh dựng bằng GPT-4.1, ánh xạ hypernym bằng Qwen3-30B. Nhãn của ba bộ dữ liệu là nhị phân (quan hệ khác nhau mỗi bộ): không phải có/không/không đủ. — [pdf](https://arxiv.org/pdf/2510.26309)
- Kiểm chứng đồ thị chính sách: vì không có gold graph, dùng "cycle consistency" (điểm ngữ nghĩa ~0,87 qua 5 vòng) và chèn nhiễu (10% nhiễu giảm tương đồng còn 0,8231); không có độ đúng của đồ thị so với chuyên gia. — cùng nguồn [QUA TÓM TẮT]

**RAGulating Compliance** — baseline là "có/không có triplet", KHÔNG phải RAG văn bản thuần được đặt tên
- Dữ liệu: các section eCFR; câu hỏi và đáp án tham chiếu do LLM sinh từ các section ghép; chỉ số: trùng khớp section ở các ngưỡng, điểm chính xác trả lời 1-5, độ liên thông đồ thị. Table 1 (Không triplet vs Có triplet): trùng section ngưỡng 0,75: 0,1684 vs 0,2888; accuracy 4,71 vs 4,73. Bài không nêu rõ judge là LLM hay chuyên gia ("a secondary evaluation model" hoặc "a domain expert"). — [html](https://arxiv.org/html/2508.09893v1) [QUA TÓM TẮT]

**PrivComp-KG** — không có baseline
- Số "0,9 correctness" mà abstract nêu chỉ xuất hiện ở ngưỡng tương đồng 1,5; ngưỡng 0,9 cho 0,66. Bảng 1 PDF [ĐỌC TOÀN VĂN]: "Threshold Used Correctness Score 0.9 0.66 ... 1.5 0.9". Độ đúng câu trả lời chấm bằng RAGAS so với đáp án do người viết (Fig. 4); không nêu số mục và người chấm; việc gán Điều GDPR kiểm theo ánh xạ OPP-115. Không so với RAG thuần. — [PDF](https://arxiv.org/pdf/2404.19744) [ĐỌC TOÀN VĂN]

**Horner et al.** — không có QA hay baseline RAG
- Chỉ so với công thức hoá chuyên gia của Dragoni et al. (2017) trên Bộ quy tắc TCP Úc: 22 snippet đánh giá (Mục 8.2.1(a)-(c)), 44 snippet khác để tinh chỉnh; F1 khớp thuật ngữ tốt nhất 0,82; F1 tương ứng rule hoàn chỉnh tốt nhất 0,74 (o3 + refinement) so với 0,52 của Dragoni tính lại. — [html v3](https://arxiv.org/html/2506.08899v3) [QUA TÓM TẮT]

**Galli / Colombo**: không xác minh được cách đo (xem KQ1).

**GraphCompliance, Datla, De Jure tương quan với K5**: ba công trình đều đặt LLM judge vào trong pipeline hoặc làm số đo chính (xem KQ7).

### Inferences
- [ĐỀ XUẤT] Số đo duy nhất trong nhóm này có baseline RAG văn bản thuần trên nhãn là MCC của GraphCompliance, và nó vẫn khác tác vụ dự án: nhãn nhị phân (không phải có/không/không đủ), không trích dẫn mức Khoản/Điểm, một phiên bản luật, cổng có giám sát; v1 dùng bộ GCS-300 không công bố.
- [ĐỀ XUẤT] "Chất lượng trích cao (4,7/5)" của De Jure không chứng minh cho độ đúng trả lời; bài tự chứng minh bằng một so sánh cặp với một bộ rule khác.

### Gaps
- Không tìm thấy bài nào trong nhóm báo cáo số điểm QA đúng/sai với Điều/Khoản làm căn cứ trên luật thật so với đọc nguyên văn Điều.

---

## KQ3. Có bài nào cho thấy hình thức hoá/cấu trúc hoá điều luật THẮNG hay THUA việc đưa nguyên văn Điều được truy hồi cho LLM?

### Takeaway
Bằng chứng trái chiều, không có kết luận chung. Chỉ có một so sánh sạch cùng mô hình ở Jurayj et al. (Table 2, đọc toàn văn): đọc thẳng văn bản thắng zero-shot Prolog với GPT-5 (76 so với 53) và GPT-4.1 (48 so với 39) nhưng thua với o3 (56 so với 75). DeonticBench cũng hỗn hợp theo miền. Không có bài nào cho thấy cấu trúc hoá do LLM tự làm luôn thắng đọc nguyên văn.

### Cited Findings
- THẮNG, có điều kiện: GraphCompliance bản hiện tại, MCC 0,802/0,682/0,793 so với Flat RAG GPT-5 0,744/0,612/0,698 (hơn 0,058/0,070/0,095), nhưng GraphCompliance có cổng RoBERTa huấn luyện có giám sát còn Flat RAG chỉ one-shot [ĐỌC TOÀN VĂN, xem KQ2]. Bản v1: RAG 49,5 micro-F1 so với 55,4 (chưa xác minh bảng gốc). — [pdf](https://arxiv.org/pdf/2510.26309)
- HỖN HỢP: Jurayj, Holzenberger, Van Durme, "Language Models and Logic Programs for Trustworthy Tax Reasoning" (arXiv:2508.21051, SARA, 100 ca số học, chấm bằng đáp án số). Table 2 [ĐỌC TOÀN VĂN, bảng bị trải phẳng nên tôi đọc theo tổng hàng đúng+sai+từ chối=100]: số ca ĐÚNG, Direct so với Parsed (zero-shot sinh Prolog): GPT-5 76 so với 53; GPT-4.1 48 so với 39; o3 56 so với 75. Các mô hình khác (Qwen-32B, Llama-70B, DeepSeek) cũng có trong bảng nhưng tôi không giải mã chắc chắn hàng của chúng. Table 3 (có điều luật dịch tay + ví dụ mẫu): GPT-5 few-shot 86 đúng, 9 sai, 5 từ chối; bài ghi rõ Table 3 "not directly comparable to the results in table 2 because they require more up-front human effort" nên KHÔNG được ghép 86 với 76 thành "cấu trúc hoá thắng". Giới hạn tự nêu: giả định điều luật có thể dịch tay sang Prolog, chi phí cao; chỉ 100 ca số học tổng hợp. — [pdf](https://arxiv.org/pdf/2508.21051)
- Hỗn hợp theo miền: DeonticBench (arXiv:2604.04443, 6.232 tác vụ: thuế liên bang SARA, hành lý hàng không, di trú USCIS-AAO, nhà ở). Bảng 2 (tập khó; mỗi ô là mô hình tốt nhất của cột đó, nên KHÁC mô hình giữa các cột; số lấy từ tóm tắt công cụ, chưa đối chiếu bảng gốc): SARA Numeric trực tiếp 41,2, zero-shot Prolog 44,4, few-shot 33,1; Airline trực tiếp 37,8, few-shot Prolog 90,8; SARA Binary macro-F1 trực tiếp 70,0, Prolog 52,7/48,5; USCIS-AAO trực tiếp 71,5, Prolog 65,9/63,1; Housing trực tiếp 32,1, Prolog 46,0/46,8. Tác giả (đọc toàn văn §4.1): "few-shot helps Airline but not SARA Numeric, while zero-shot and direct solving often work better on binary tasks";  lỗi chọn sai rule chiếm ưu thế ở Housing và USCIS-AAO; Prolog "higher abstention rates, while direct prompting produces more wrong answers". Tác giả sinh Prolog "on the fly" bằng o3 và người kiểm mẫu. — [html](https://arxiv.org/html/2604.04443) [QUA TÓM TẮT]
- Không lợi: RAGulating, accuracy 4,71 vs 4,73 (triplet vs không). — [html](https://arxiv.org/html/2508.09893v1) [QUA TÓM TẮT]
- Không lợi (nhỏ, 10 câu): Chowdhury et al., LightRAG trên AI Act: "the Standard LightRAG configuration achieves a higher correspondence with the expert-reviewed references" so với cấu hình có ontology dẫn dắt; chỉ 10 câu hỏi chuyên gia duyệt, 10 câu không đáp án so định tính; tác giả tự nói chưa có phân tích định lượng. — [CEUR Vol-4340 paper15](https://ceur-ws.org/Vol-4340/paper15.pdf) [ĐỌC TOÀN VĂN] (EKAW 2026 workshop, xuất bản 2026-11-26)
- Thắng nhưng baseline yếu: ViHERMES. F1 token của hệ thống 0,8334 so với BM25 0,3076, dense 0,3289, hybrid 0,4127, HippoRAG 2 0,8023. Đồ thị dựng bằng luật mẫu (không LLM), câu hỏi do LLM sinh từ "graph-inspired data mining", judge GPT-4o chưa kiểm với người. — [html](https://arxiv.org/html/2602.07361) [QUA TÓM TẮT]. Đây là khuếch đại dễ thấy: bộ câu hỏi thiết kế quanh cấu trúc đồ thị.
- Đại diện cấu trúc ảnh hưởng đến chất lượng sinh mô hình: Singhal & Breaux (RE 2025, arXiv:2507.02846): biểu diễn bằng lớp Python đạt pass@3 62,1% so với JSON 31,2%; 99,2% biên dịch, 82,0% kiểm cấu trúc, 89,4% độ chính xác ngữ nghĩa, 13 luật báo vi phạm dữ liệu cấp bang Mỹ, 182 đoạn test, chỉ GPT-4o, gold do một người viết. — [html](https://arxiv.org/html/2507.02846v1) [QUA TÓM TẮT]. So với bản "văn bản thô" không có baseline (chỉ so JSON).
- Chỉ abstract: Baldwin & Ghanavati (arXiv:2604.27713): "KG augmentation improves scores for all five models" trên 42 tác vụ QA chính sách, chấm bằng heuristic và LLM judge; "an open, LLM-discovered schema matches or exceeds the formal ontology". — [abs](https://arxiv.org/abs/2604.27713) [CHỈ ABSTRACT]. UCVE (arXiv:2610.37323, NLLP 2026): "averages a 4.3% lift in matched-K recall over flat cosine retrieval". — [abs](https://arxiv.org/abs/2610.37323) [CHỈ ABSTRACT]
- COLING 2025 Sun, Luo, Li "A Compliance Checking Framework Based on Retrieval Augmented Generation" (eventic graph; MCC EU2UK 0,778 so với 0,730 của TER-GraphAtt, GDPR-13 0,652 vs 0,619, CONTRACT 0,730 vs 0,713, CSSCD tiếng Trung 0,680 vs 0,648); baseline là các phương pháp kiểm tra tuân thủ/entailment, KHÔNG có baseline RAG văn bản thuần; bỏ toàn bộ tầng tĩnh thì "falls below that of other baselines". — [ACL pdf](https://aclanthology.org/2025.coling-main.178.pdf) [ĐỌC TOÀN VĂN]

### Inferences
- [ĐỀ XUẤT] Mẫu chung: tăng ích của cấu trúc nhỏ (vài pp, một bộ dữ liệu, một mô hình) khi so cùng nhãn; ích lớn xuất hiện khi (a) có hình thức hoá do người làm hoặc (b) bộ câu hỏi sinh từ cấu trúc.
- [ĐỀ XUẤT] Với tác vụ nhị phân/ba lớp (có/không/không đủ), DeonticBench cho thấy đọc trực tiếp văn bản có thể ngang hoặc hơn; điều này củng cố việc đo KB so với "đọc thẳng Điều truy hồi" như baseline bắt buộc.

### Gaps
- Chưa có bài nào so KB trích bằng LLM với "toàn văn Điều truy hồi" trong cùng điều kiện mô hình và đo bằng gold người trên luật Việt; không tìm thấy bài ngoài ba nguồn trên.

---

## KQ4. Giới hạn phủ và kiểu lỗi mà chính tác giả báo cáo

### Takeaway
Tỷ lệ điều khoản không biểu diễn được hiếm khi được báo cáo thành số; số hiếm hoi là coverage của Datla trên EU AI Act (0,55) và lỗi chọn rule ở DeonticBench. Kiểu lỗi lặp lại: mất điều kiện/ngoại lệ, tham chiếu chéo, ràng buộc thời gian/số.

### Cited Findings
- Datla (Table 2 đọc toàn văn): coverage = "fraction of gold spans that have at least one predicted rule that matches the span by exact identifier or by citation tail match"; EU AI Act Điều 8-15: 20 span gold, trung bình 11,0 span dự đoán, coverage 0,55 ±0,20; NIST 0,71; HIPAA 0,76; Microsoft RAI 0,75. Cột TestAcc trùng y hệt cột coverage ngay trong bảng gốc (không phải lỗi công cụ). Độ tương đồng khe cấu trúc ("SE Similarity") chỉ 0,24-0,30, tức nội dung các trường của rule khớp gold thấp dù span khớp. "Judge outputs were not double annotated". Khử trùng bỏ 15,25% rule (tóm tắt công cụ); lỗi lặp lại gồm "softened or dropped qualifiers, scope misassignment for nonlocal cues, nested exceptions, and over-normalizing 'may,' 'should,' and 'shall'"; DSL "may miss temporal or probabilistic constraints". — [html](https://arxiv.org/html/2512.04408v1) [QUA TÓM TẮT]. Ý nghĩa cột coverage chưa kiểm trong bài gốc.
- De Jure: tầng per-rule luôn khó nhất; judge chấm không-bịa 5,00 cho mọi mô hình trên SEC (đo bằng chính LLM judge, nên không phải bằng chứng độc lập). — [html](https://arxiv.org/html/2604.02276v1) [QUA TÓM TẮT]. Bài không có mục Limitations [ĐỌC TOÀN VĂN].
- Horner: hallucinated atoms, nhầm phương thức deontic, đầu ra không xác định dù temperature 0, "prompt engineering alone is insufficient to fully address the challenge of reference resolution" (tham chiếu chéo giữa đoạn), bỏ quan hệ ưu tiên. — [html v3](https://arxiv.org/html/2506.08899v3) [QUA TÓM TẮT]
- Singhal & Breaux: "References, conditions, exemptions, and relationship types performed poorly"; một mô hình, một người viết gold. — [html](https://arxiv.org/html/2507.02846v1) [QUA TÓM TẮT]
- GraphCompliance (v1): chất lượng đồ thị quyết định kết quả; chỉ GDPR; phụ thuộc prompt; GPT-5 cần prompt nhấn mạnh thêm vì quá thận trọng. — [html v1](https://arxiv.org/html/2510.26309v1) [QUA TÓM TẮT, chưa xác minh trong PDF hiện tại]
- RAGulating: "vocabulary fragmentation", lỗi trích với thuật ngữ mơ hồ, cần logic ký hiệu cho ràng buộc thời gian. — [html](https://arxiv.org/html/2508.09893v1) [QUA TÓM TẮT]
- Yao et al. AACL 2026: ngay cả với bằng chứng vàng, mô hình mở tốt nhất Qwen2.5-32B chỉ đạt 63,33% trên câu hỏi có/không (BM25-date-filter 50,00%, AuthorityFirst-RAG 56,00%); Recall@1 tăng từ 2,80% (BM25-date-filter) lên 30,90% (AuthorityFirst-RAG): "a dual bottleneck in versioned legal RAG: retrieving the law in force and applying numeric legal rules". — [ACL pdf](https://aclanthology.org/2026.aacl-long.42.pdf) [ĐỌC TOÀN VĂN]
- Prior et al.: "multi-provision questions showed a reasoning ceiling even with correct retrieval". — [html](https://arxiv.org/html/2605.23497) [QUA TÓM TẮT]
- Graus (ICAIL 2026): chỉ 33% mô hình đạt tương đương hoàn toàn ở lần chạy tốt nhất; câu dài và nhiều tham chiếu chéo làm giảm chất lượng. — [html](https://arxiv.org/html/2604.17153) [QUA TÓM TẮT]

### Inferences
- [ĐỀ XUẤT] Cần một chỉ tiêu phủ riêng ("tỷ lệ Điều/Khoản không biểu diễn được") báo cáo song song với điểm đầu cuối; các bài hiện có hầu như bỏ.

### Gaps
- Không tìm số "tỷ lệ điều khoản không biểu diễn được" trong GraphCompliance, RAGulating, Horner, Galli (Galli chưa đọc).

---

## KQ5. Cập nhật, phiên bản, ngày hiệu lực

### Takeaway
Hầu hết các bài KB do LLM dựng KHÔNG xử lý sửa đổi; tuyên bố "chạy lại khi tài liệu cập nhật" mà không có thiết kế. Công trình có thiết kế phiên bản thật (de Martim; ViHERMES; Prior; Yao) hoặc không dùng LLM để dựng, hoặc là benchmark chứ không phải KB LLM.

### Cited Findings
- De Jure: lưu "title, version, and effective dates" làm metadata; judge 1 kiểm độ chính xác ngày hiệu lực/trích dẫn; schema có sự kiện adopted/amended/rescinded; nhưng không mô tả hoà giải phiên bản. — [PDF](https://arxiv.org/pdf/2604.02276) (phụ lục) [ĐỌC TOÀN VĂN], [html](https://arxiv.org/html/2604.02276v1) [QUA TÓM TẮT]
- Datla: "can be re-run on updated documents to track policy evolution without retraining", không chi tiết. — [html](https://arxiv.org/html/2512.04408v1) [QUA TÓM TẮT]
- GraphCompliance (v1): dùng "a single-version Policy and Context Graphs"; không nói về sửa đổi; chưa kiểm PDF hiện tại. — [html v1](https://arxiv.org/html/2510.26309v1) [QUA TÓM TẮT]
- RAGulating: chưa hiện thực; "We aim to develop incremental update mechanisms" tái nhập tài liệu đổi và tái tạo chỉ các bộ ba bị ảnh hưởng. — [html](https://arxiv.org/html/2508.09893v1) [QUA TÓM TẮT]
- PrivComp-KG: chỉ nói không cần huấn luyện lại; không có quy trình cập nhật. — [PDF](https://arxiv.org/pdf/2404.19744) [ĐỌC TOÀN VĂN]
- COLING 2025 (Sun et al.): giới hạn tự nêu, "thresholds originally set may become invalid once the knowledge in the static and dynamic layers is updated" (ngưỡng truy hồi mất hiệu lực khi KB đổi). — [ACL pdf](https://aclanthology.org/2025.coling-main.178.pdf) [ĐỌC TOÀN VĂN]
- de Martim, "An Ontology-Driven Graph RAG for Legal Norms: A Structural, Temporal, and Deterministic Approach" (SAT-Graph RAG, arXiv:2505.00039v5): Work với các "Component Temporal Versions"; khi con đổi thì cha có CTV mới tái dùng CTV con không đổi; mỗi sửa đổi là nút Action nối điều khoản nguồn, CTV bị chấm dứt và CTV mới; truy vấn theo ngày chọn CTV có khoảng hiệu lực chứa ngày đó, chính sách mặc định "SnapshotLast", không có ngày thì mặc định ngày hệ thống. Không có số liệu: "validation requires a dedicated benchmark"; không có LLM-as-judge; phân đoạn bằng parser hoặc LLM tinh chỉnh "ideally followed by human review". — [html v5](https://arxiv.org/html/2505.00039v5) [QUA TÓM TẮT]
- ViHERMES: cạnh Amends/Replaces/Supplements/Refers_To, truy vết hiệu lực đệ quy tới nút cuối; đồ thị dựng bằng luật mẫu; chưa có ablation riêng cho phần hiệu lực; tác giả để dành "enrich temporal validity" cho tương lai. — [html](https://arxiv.org/html/2602.07361) [QUA TÓM TẮT]
- Prior, Schultz, Grabmair (ICAIL 2026, arXiv:2605.23497): benchmark 312 cặp QA luật Đức đã chuyên gia xác nhận, sinh bằng Gemini 3 Pro Preview (giữ 312/697, 39 trùng), sáu đạo luật; RAG ép hiệu lực bằng cách trích ngày "as-of" bằng regex làm bộ lọc cứng; câu sau-cutoff Vanilla "outcome correctness" 40,00% (ChatGPT-5.1) và 24,35% (Claude Sonnet 3.7) so với 83-87% khi dùng RAG; judge Gemini 3 Flash Preview, đồng thuận với MỘT chuyên gia trên 48 câu: r=0,853, kappa=0,751 (kappa cho "legal basis" chỉ 0,549). — [html](https://arxiv.org/html/2605.23497) [QUA TÓM TẮT]. Corpus phiên bản lấy từ buzer.de (CSDL tư nhân không chính thức).
- Yao et al. (AACL 2026, "When the Correct Law Still Fails"): LawInForce-eCFR, 805 cặp sửa đổi eCFR/CFR đã người xác nhận, 3.220 câu có/không "answer-flipping" kiểm soát (đáp án đảo theo sửa đổi, tính tất định); tỷ lệ chấp nhận sau lọc 94%; hai người gán độc lập cả 805 cặp, đồng thuận 95,28% (bất đồng giải quyết bằng người thứ ba); BM25-only R@1 0,31%, BM25-date-filter 2,80%, citation-hybrid date filter 9,16%, AuthorityFirst-RAG 30,90%; trên tập con cân bằng 100 mẫu, agent LLM dùng công cụ 15,0% R@1 so với 23,0% của AuthorityFirst-RAG, cả hai 0% ở truy vấn không nêu trích dẫn. Giới hạn tự nêu: chỉ eCFR/CFR, chỉ sửa đổi ngưỡng số; loại trừ điều khoản chuyển tiếp, hồi tố, tham chiếu chéo, ngoại lệ; AuthorityFirst-RAG cần metadata trích dẫn/khoảng hiệu lực có sẵn và không đi xuống mức khoản/điểm; nhận diện cơ quan ban hành khi không có trích dẫn "largely unsolved". — [ACL pdf](https://aclanthology.org/2026.aacl-long.42.pdf) [ĐỌC TOÀN VĂN]. Đây là mẫu thiết kế đo "đúng tại ngày hiệu lực" gần nhất với ràng buộc K1/K2.
- Chứng cứ Colombo ETL có "scheduled job" cập nhật: chỉ snippet. — [researchr](https://researchr.org/publication/ColomboBC25/bibtex) [CHỈ SNIPPET TÌM KIẾM]

### Inferences
- [ĐỀ XUẤT] Không bài nào kiểm tính chất "cập nhật tăng dần == dựng lại từ đầu". Các bước toàn cục (khử trùng ngữ nghĩa của Datla, hợp nhất/khử trùng bộ ba của RAGulating, cụm cộng đồng của Graph RAG) phụ thuộc thứ tự nạp nên khó bảo đảm tính chất này; đơn vị cục bộ theo Điều (De Jure per-section, GraphCompliance per-CU, de Martim CTV tái dùng) thì khả dĩ nếu cache theo (băm văn bản, PROMPT_VERSION, mô hình).

### Gaps
- Không có bài nào đo trực tiếp "KB cập nhật tăng dần có bằng KB dựng lại không".

---

## KQ6. Các công trình 2023-2026 khác mà ghi chú cũ bỏ sót

### Takeaway
Nhánh đáng chú ý nhất cho dự án gồm (a) benchmark hiệu lực theo ngày (Prior; Yao), (b) rules-as-code kiểm bằng thực thi (Singhal; Jurayj; DeonticBench; Graus), (c) KG/đồ thị luật dựng bằng luật mẫu (ViHERMES; de Martim). Phần lớn công trình rules-as-code xác thực bằng thực thi/unit test, ít dùng LLM judge.

### Cited Findings
- Janatian, Westermann, Tan, Savelka, Benyekhlef, "From Text to Structure: Using LLMs to Support the Development of Legal Expert Systems", JURIX 2023, arXiv:2311.04911: GPT-4 tạo "pathway" từ luật (phương pháp JusticeBot); "60% of generated pathways being rated as equivalent or better than manually created ones in a blind comparison"; không có baseline văn bản thuần. — [abs](https://arxiv.org/abs/2311.04911) [CHỈ ABSTRACT]
- Fuchs, Witbrock, Dimyadi, Amor, "Using Large Language Models for the Interpretation of Building Regulations", arXiv:2407.21060 (2024): GPT-3.5 chuyển quy chuẩn xây dựng sang LegalRuleML bằng few-shot. — [abs](https://arxiv.org/abs/2407.21060) [CHỈ ABSTRACT]
- Lorenzo, Pietromatera, Holzenberger, "Translating Tax Law to Code with LLMs: A Benchmark and Evaluation Framework", NLLP 2025, pp.31-47: benchmark dịch luật thuế sang Catala, mở rộng chỉ số sinh mã. — [ACL](https://aclanthology.org/2025.nllp-1.4/) [CHỈ ABSTRACT]
- Jurayj et al. (SARA, Prolog) và DeonticBench: xem KQ3.
- Graus (ICAIL 2026, arXiv:2604.17153): 95 mô hình quyết định thực tế từ Đạo luật Môi trường và Quy hoạch Hà Lan; điều kiện Text, Text+srl, Text+io, Text+srl+io; GPT-5.1; đo bằng tương đồng đồ thị và tương đương chức năng qua thực thi trên 13.080 ca (58 mô hình); "I/O specifications provide the dominant improvement"; Shortest-Path similarity Outcome: Text 0,315, Text+io 0,433; không có vòng đo người; không xét phiên bản. — [html](https://arxiv.org/html/2604.17153) [QUA TÓM TẮT]
- Singhal & Breaux (RE 2025): xem KQ3.
- Bücheler, Watson, Richards, "From Regulation to Implementation" (arXiv:2608.21317): LLM sinh artefact tuân thủ cho ESPR/GDPR, so với "manually created ground-truth schemas"; kết luận: hướng dẫn nghiêm "may lead to more hallucinations". — [abs](https://arxiv.org/abs/2608.21317) [CHỈ ABSTRACT]
- ViHERMES (tiếng Việt, quy định y tế): xem KQ3 và KQ5; arXiv:2602.07361, ACIIDS 2026 theo snippet; mã công khai (chưa đụng tới). — [html](https://arxiv.org/html/2602.07361) [QUA TÓM TẮT]
- Đông Á: KoBLEX là benchmark QA luật Hàn nhiều bước (226 mẫu, 608 đạo luật, ~233.544 điều khoản mức đoạn) — [arXiv](https://arxiv.org/html/2509.01324v1) [CHỈ SNIPPET TÌM KIẾM]; chỉ ghi để biết, không tải dữ liệu. Với luật Trung có CLAKG (đồ thị điều luật tăng cường ca án, accuracy 0,549 lên 0,694) và với luật Nhật có KG từ phán quyết: chỉ snippet, không có URL chính xác nên "chưa xác minh".

### Inferences
- [ĐỀ XUẤT] Công trình đáng đọc thân bài tiếp theo nếu cần: Yao et al. (đã đọc), Prior et al. (đã đọc qua tóm tắt), de Martim (thiết kế phiên bản), Singhal (cách đo bằng unit test).

### Gaps
- Chưa tìm được: LLM sang ASP cho luật (snippet chỉ nói "thinner"), LLM sang LegalRuleML có đo đầu cuối, KG luật Hàn/Nhật/Trung do LLM dựng có đo QA đầu cuối. Chưa thấy bài nào dựng KB từ văn bản luật tiếng Việt bằng LLM (ViHERMES dùng luật mẫu).

---

## KQ7. Hợp / không hợp ràng buộc của dự án

Mức đánh giá [ĐỀ XUẤT], suy từ các bằng chứng ở trên; chưa có thí nghiệm nào của dự án.

### Takeaway
Không công trình nào thoả đồng thời K1-K5. Thiết kế đơn vị-cục-bộ theo Điều có citation + cổng kiểm bằng máy (Singhal: unit test; Yao: đáp án lật tất định; Graus: thực thi) gần dự án nhất; các công trình "judge-và-sửa" bằng LLM (De Jure, Datla) vi phạm K5 ở chính cơ chế cổng.

### Cited Findings (dùng bằng chứng từ các mục trên)

**K1: cập nhật theo ngày hiệu lực, "cập nhật tăng dần == dựng lại"**
- Hợp: de Martim (CTV tái dùng, tất định; nhưng chưa có số đo); đơn vị cục bộ theo section/Điều ở De Jure và GraphCompliance (nếu cache theo băm văn bản + PROMPT_VERSION).
- Không hợp: Datla (khử trùng ngữ nghĩa toàn cục bỏ 15,25% rule), RAGulating (chuẩn hoá/khử trùng bộ ba toàn cục, tự nhận chưa có cập nhật tăng dần), PrivComp-KG (ontology dựng tay, không quy trình), COLING 2025 (ngưỡng mất hiệu lực khi KB đổi), GraphCompliance (một phiên bản).
- Bằng chứng đo hiệu lực: Yao et al. (R@1 30,90% sau khi lọc ngày), Prior et al. (RAG lọc ngày 83-87% so Vanilla 24-40% trên câu sau-cutoff).

**K2: có/không/không đủ chứng cứ, trích dẫn mức Điều/Khoản/Điểm**
- Hợp: De Jure (verbatim source span + citation), Datla (`citation`, `span_id`), ViHERMES (nút Điều và Khoản), Yao (yes/no có bằng chứng), Jurayj và DeonticBench (từ chối/abstain khi không chạy được: tương đương "không đủ chứng cứ").
- Không hợp/chưa rõ: GraphCompliance (đơn vị CU theo Điều, mức Khoản/Điểm chưa xác minh), RAGulating (trích dẫn ở mức section).

**K3: không phụ thuộc một LLM**
- Hợp: De Jure (4 mô hình mở và đóng), Horner (nhiều cấu hình), Jurayj/DeonticBench (nhiều mô hình), Yao (nhiều mô hình mở).
- Không hợp: Singhal (chỉ GPT-4o, tự nêu), ViHERMES (chỉ GPT-4o-mini cho toàn bộ hệ thống), GraphCompliance (dựng đồ thị ngữ cảnh bằng GPT-4.1, ánh xạ hypernym bằng Qwen3-30B; v1 có prompt chỉnh riêng cho GPT-5), Datla (judge phụ thuộc mô hình).

**K4: chỉ thư viện chuẩn Python, không vector DB (BM25 hoặc embedding qua API được)**
- Hợp: JSON rule unit + BM25 (Yao dùng BM25 làm baseline), biểu diễn bằng mã Python chạy bằng `compile`/`exec` (Singhal, cần sandbox), đồ thị dựng bằng regex (ViHERMES).
- Không hợp: SWI-Prolog (Jurayj, DeonticBench), Catala, Neo4j (Colombo), Protégé/ChromaDB (PrivComp-KG), LightRAG, all-mpnet-base-v2 cục bộ (De Jure; gọi embedding qua API thay thế được), SMT (Datla).

**K5: đầu ra LLM phải qua cổng kiểm bằng máy; không dùng LLM judge làm số đo chính**
- Hợp: Singhal (unit test, nhưng một người viết gold), Graus (thực thi), Yao (đáp án lật tất định, người xác nhận 95,28% đồng thuận), Jurayj (đáp án số), GraphCompliance (MCC trên nhãn nhị phân của ba bộ công khai; nhưng cổng RoBERTa cần dữ liệu huấn luyện có nhãn), Datla (span-F1 trên gold người; nhưng chính pipeline vẫn có LLM judge), Horner (so với gold chuyên gia).
- Không hợp: De Jure (LLM judge vừa là cổng sửa vừa là số đo chính; không có đồng thuận người), RAGulating (judge không rõ), ViHERMES (judge GPT-4o chưa kiểm người), Prior (judge Gemini 3 Flash chỉ kiểm bằng một chuyên gia trên 48 câu), Baldwin (LLM judge).

### Inferences
- [ĐỀ XUẤT] Kiểu đo mượn được: cặp "đáp án lật theo sửa đổi" (Yao) cho đo hiệu lực; nhãn có/không/không đủ với MCC (GraphCompliance); báo cáo song song một cột "đọc thẳng Điều truy hồi" (DeonticBench cho thấy cột này đôi khi tốt hơn).
- [ĐỀ XUẤT] Cảnh báo: số liệu của nhóm De Jure/RAGulating không dùng được làm bằng chứng "cấu trúc hoá giúp trả lời đúng"; chỉ GraphCompliance bản hiện tại (MCC hơn Flat RAG GPT-5 từ 0,058 đến 0,095, nhưng có cổng huấn luyện có giám sát) và Jurayj (86 đúng khi có điều luật dịch tay, không so sánh được với Table 2) là bằng chứng gián tiếp, đều dưới điều kiện khác dự án.
- Đọc mẫu X = 80% và mọi kiểm nghĩa là của chủ đề tài; ghi chú này không thay thế bước đó. [CHƯA ĐO] tính chất K1 của mọi cách tiếp cận ở trên.

### Gaps
- Chưa đối chiếu thân bài Galli, Colombo ETL, Sovrano, Bakker 2025 (403/không có bản đọc được).
- Một số con số lấy từ tóm tắt công cụ (nhãn [QUA TÓM TẮT]) cần đối chiếu bảng gốc trước khi đưa vào văn bản chính thức; cụ thể GraphCompliance v1 (bảng GCS-300), thân bài RAGulating, Horner, Singhal, Graus, Prior et al., ViHERMES, Table 2 DeonticBench (số theo cột) và các số suy ra từ snippet (Galli 603/729, CLAKG 0,549 lên 0,694). Các số đã đối chiếu bảng gốc trong PDF: De Jure Table 4 và quy trình judge, Datla Table 2, GraphCompliance MCC (bản hiện tại), Jurayj Table 2 (ba mô hình) và Table 3 (GPT-5), PrivComp-KG Table 1, COLING 2025 Table 1, Yao et al. AACL, CEUR Vol-4340.
