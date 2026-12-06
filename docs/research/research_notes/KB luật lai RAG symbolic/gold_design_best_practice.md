# Thiết kế và kiểm toán gold set hỏi đáp pháp luật đúng/sai có căn cứ (literature-backed best practice)

Phạm vi nhãn: [ĐÃ ĐỌC NGUỒN] = trang/bài đã mở và đọc (qua WebFetch); [CHỈ SNIPPET] = chỉ thấy tóm tắt trong kết quả tìm kiếm, chưa mở bài gốc, phải kiểm lại trước khi trích vào luận văn; [TÍNH TAY] = số do ghi chú này tính (script `python -I`, Wilson/Clopper-Pearson/McNemar exact), không phải số của nguồn; [KHUYẾN NGHỊ] = ý kiến của người ghi chú, không phải số đo. Không thu thập câu hỏi/đáp pháp luật Việt Nam nào; chỉ đọc bài mô tả dataset.

Số liệu gold của luận văn (dev 110, test 111, 42/110 dev rỗng căn cứ, scope 61/43/6, nhãn dev sai 60/đúng 47/không đủ căn cứ 3) lấy từ lời giao việc, chưa đối chiếu với đĩa.

## 1. Cách các benchmark pháp lý đúng/sai định nghĩa nhãn, đơn vị căn cứ, chia tập, độ đồng thuận

### Takeaway
Các benchmark gần nhất (COLIEE Task 4, ALQAC) dùng nhãn nhị phân, câu hỏi từ đề thi/chuyên gia, căn cứ ở mức Điều/khoản, chấm accuracy cho nhãn và F2 cho truy hồi, và hầu như không công bố độ đồng thuận giữa người gán nhãn; không benchmark nào trong số đọc được có nhãn "không đủ căn cứ" hay tập câu hỏi ngoài kho luật như một phần của thiết kế. Gold của luận văn (3 nhãn, có item ngoài kho, chấm nhãn VÀ căn cứ) khác hẳn các benchmark này, nên không thể mượn con số hay chuẩn của chúng nguyên trạng.

### Cited Findings
- COLIEE Task 4 (statute law entailment): hệ thống trả "yes"/"no" cho việc câu hỏi có được các điều luật cho trước kéo theo hay không; dữ liệu từ đề thi luật sư Nhật; train 996 câu (các năm trước), test 101 câu từ kỳ thi 2023 (R04), một câu loại khỏi chấm chính thức vì lỗi dịch tiếng Anh; chấm bằng accuracy. [ĐÃ ĐỌC NGUỒN] — [COLIEE 2023 overview, PMC11026282](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/). Ghi chú: trang này lẫn "2022/2023" giữa Task 3 và Task 4 ở chỗ mô tả test set; người đọc nên đối chiếu bản PDF Springer ([doi 10.1007/s12626-023-00153-z](https://link.springer.com/article/10.1007/s12626-023-00153-z)) trước khi trích số.
- COLIEE Task 4 dùng cùng bộ dữ liệu với Task 3 (truy hồi điều luật liên quan); kho 768 điều Bộ luật Dân sự Nhật; test Task 3 có 72 câu một điều và 28 câu hai điều; Task 3 chấm bằng macro-F2 (F2 = 5PR/(4P+R), nhấn mạnh recall vì truy hồi là bước đưa vào entailment). [ĐÃ ĐỌC NGUỒN] — [COLIEE 2023 overview](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/)
- Baseline tầm thường của COLIEE: "luôn trả No" đạt 52/101 (0,5149) ở R04, 43/81 (0,5309) ở R02, 59/111 (0,5315) ở R01; tức nhãn gần cân bằng và ban tổ chức tự công bố mức baseline đa số. [ĐÃ ĐỌC NGUỒN] — [COLIEE 2023 overview](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/)
- COLIEE 2024: 109 query test từ đề thi 2023, Task 4 dùng cùng dữ liệu với Task 3, có cả bản tiếng Nhật và bản dịch tay tiếng Anh; chỉ thấy slide tóm tắt, không có bài overview đầy đủ; nội dung slide không trích được dạng văn bản (PDF nén). [CHỈ SNIPPET] — [COLIEE2024 Task 4 summary (slide)](https://jurisinformaticscenter.github.io/jurisin2024/COLIEE2024_task4summary.pdf)
- Không thấy báo cáo kappa hay độ đồng thuận giữa người gán nhãn cho COLIEE Task 4 trong overview đã đọc; nhãn yes/no kế thừa từ đáp án đề thi (gold do người ra đề, không do ban tổ chức gán lại). Đây là điều quan sát được từ việc không có trong bài; không phải khẳng định là họ không đo. [ĐÃ ĐỌC NGUỒN] — [COLIEE 2023 overview](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/)
- ALQAC 2023 (tiếng Việt, luật thành văn): Task 1 truy hồi chấm macro-F2 (một điều "liên quan" nếu có thể trả lời câu hỏi bằng điều đó); Task 2 QA có ba loại câu: Đúng/Sai, trắc nghiệm A–D, tự luận do chuyên gia chấm; chấm Task 2 bằng accuracy; mỗi câu có danh sách `relevant_articles` gồm (law_id, article_id) tức đơn vị căn cứ là Điều; trang không nêu số câu train/test. [ĐÃ ĐỌC NGUỒN] — [ALQAC 2023](https://sites.google.com/view/ALQAC2023)
- ALQAC 2024 là lần thứ 4, hai task giống 2023, câu hỏi dựa trên luật thành văn Việt Nam, dữ liệu có thư mục 2023–2025 trên Hugging Face nhưng cần đăng nhập/đồng ý điều khoản; chưa xác nhận danh sách ba loại câu của 2024. [CHỈ SNIPPET] — [ALQAC 2024](https://sites.google.com/view/alqac-2024), [HF nguyenlab/ALQAC](https://huggingface.co/datasets/nguyenlab/ALQAC)
- Bảng so sánh trong bài VLQA ghi ALQAC 2023 có 100 câu hỏi, 2.131 điều, dạng nhị phân/trắc nghiệm, nguồn "jurists"; cột bảng bị lệch khi trích văn bản, cần kiểm lại trên PDF. [ĐÃ ĐỌC NGUỒN, bảng chưa chắc] — [VLQA, arXiv 2507.19995](https://arxiv.org/html/2507.19995v1)
- VLQA (2025): 3.129 bộ (câu hỏi, điều luật, đáp án dài) từ diễn đàn web; kho 59.636 điều; mỗi cặp được hai người gán độc lập (5 sinh viên luật năm cuối) rồi một chuyên gia duyệt; sau duyệt chỉ 74,18% mẫu giữ nguyên (2.321/3.129), 14,83% sửa điều luật giữ đáp án, 3,80% sửa đáp án giữ điều, 7,19% sửa cả hai; câu hỏi trích 1–9 điều, trung bình 1,33, 94% trích tối đa hai điều; chia 7:1:2; không thấy kappa trong phần đã đọc (còn 11.500 ký tự cuối chưa đọc). [ĐÃ ĐỌC NGUỒN, một phần] — [VLQA](https://arxiv.org/html/2507.19995v1). Đáng chú ý cho luận văn: nguồn web forum giống nguồn của gold này, và bài tự báo cáo rằng gần 26% mẫu phải sửa sau duyệt chuyên gia.
- ViLegalTF (Hugging Face): tập Đúng/Sai tiếng Việt, 13.032 train + 388 validation, README nói dữ liệu do LLM sinh tổng hợp, không do người gán; VLegal-Bench (cuối 2025): 10.450 mẫu, nhiều bước gán nhãn và chéo kiểm bởi chuyên gia, không thấy số đồng thuận trong snippet. [CHỈ SNIPPET] — [ViLegalTF](https://huggingface.co/datasets/ntphuc149/ViLegalTF/blob/main/README.md), [VLegal-Bench, arXiv 2512.14554](https://arxiv.org/html/2512.14554v4)
- LegalBench (NeurIPS 2023): 162 tác vụ, sáu loại lập luận, do chuyên gia pháp lý đóng góp, đánh giá 20 LLM; hầu hết tác vụ là phân loại/đúng-sai ngắn. Chi tiết chia tập và đồng thuận không đọc được. [CHỈ SNIPPET] — [NeurIPS 2023 abstract](https://proceedings.neurips.cc/paper_files/paper/2023/hash/89e44582fd28ddfea1ea4dcb0ebbf4b0-Abstract.html)
- LegalBench-RAG (arXiv 2408.10343): dựng từ bốn bộ dữ liệu có chú thích chuyên gia (PrivacyQA, CUAD, MAUD, ContractNLI) bằng cách truy ngược từng query về đoạn văn bản gốc và khoảng ký tự; tác giả nói đã kiểm tay từng điểm dữ liệu; đo Precision@k/Recall@k mức ký tự cho k=1..64; 714 tài liệu, ~79,7M ký tự; bài tự mâu thuẫn số query (6.858 so với 6.889; ContractNLI 946 so với 977); mỗi query chỉ trả lời bằng một tài liệu nên không đo suy luận đa tài liệu. Bài tự nêu giới hạn: chỉ hợp đồng và chính sách riêng tư. [ĐÃ ĐỌC NGUỒN] — [LegalBench-RAG](https://arxiv.org/html/2408.10343v1). Bài học: đơn vị căn cứ ở mức đoạn/ký tự cho phép chấm một phần; benchmark này không có câu "không đáp được".
- LexGLUE (Chalkidis et al., ACL 2022): không đọc được trong phiên này; không có dữ liệu để khẳng định. Xem Gaps.

### Inferences
- Phần lớn benchmark pháp lý dùng nhãn yes/no kế thừa từ đáp án chính thức (đề thi) thay vì gán lại bằng nhiều người; gold của luận văn (đề từ bài hỏi đáp thực hành, mệnh đề do sinh viên/LLM viết lại, nhãn do ai gán thì chưa rõ) thiếu bảo đảm này và vì thế cần tự kiểm đồng thuận (xem mục 7).
- Nhãn "không đủ căn cứ" ở mức 3/110 và 43/110 item ngoài kho là thiết kế riêng của luận văn; không có benchmark đối chiếu để nói "bao nhiêu là bình thường".
- VLQA là bằng chứng gần nhất rằng nguồn web forum cần vòng chuyên gia duyệt và vẫn có ~26% mẫu bị sửa.

### Gaps
- Số liệu kappa/đồng thuận cho COLIEE Task 4, ALQAC, LegalBench chưa tìm thấy; có thể nằm trong bài gốc chưa mở (đặc biệt ALQAC overview các năm và bài LegalBench đầy đủ).
- Zalo AI Legal Text Retrieval và các bài overview ALQAC 2021/2022 chưa tìm được/đọc.
- LexGLUE chưa được đọc; slide COLIEE 2024 chưa trích được chữ.

## 2. Bẫy đã biết khi thiết kế nhãn và gold (mất cân bằng, nhãn "không đủ", ngoài phạm vi, độ chi tiết căn cứ, đa căn cứ)

### Takeaway
Văn liệu cho thấy ba điều đo được: (a) benchmark nhị phân thường gần cân bằng và công bố baseline đa số; (b) nhãn "không đủ thông tin" khó gán nhất quán và phải do người viết đối nghịch; (c) mô hình học tín hiệu bề mặt của câu mệnh đề (hypothesis-only) nên phải chạy baseline chỉ-mệnh-đề.

### Cited Findings
- Baseline đa số có công bố trong COLIEE (0,51–0,53, xem mục 1). Gold dev của luận văn có baseline đa số "sai" = 60/110 = 54,5% [TÍNH TAY từ số liệu giao]; nếu hệ thống chỉ dùng nhãn thì mức này là sàn cần vượt có ý nghĩa, và 47 "đúng" + 3 "không đủ" làm cho điểm theo từng lớp "không đủ" gần như không đo được (3 mẫu).
- SQuAD 2.0 thêm hơn 50.000 câu không trả lời được do crowdworker viết đối nghịch để trông giống câu trả lời được; mô hình mạnh nhất lúc đó 66,3% F1 so với người 89,5% (và 86% F1 trên SQuAD 1.1), tức câu không-trả-lời-được làm giảm điểm đáng kể và không thể thêm bằng cách lấy ngẫu nhiên câu ngoài chủ đề. [CHỈ SNIPPET, có số] — [Rajpurkar et al., ACL 2018](https://aclanthology.org/papers/P/P18/P18-2124); [arXiv 1806.03822](https://arxiv.org/abs/1806.03822)
- FEVER có nhãn Supported / Refuted / NotEnoughInfo; Fleiss kappa 0,6841 trên 4% claim (n=7.506, 5 người gán mỗi claim); kiểm lại 227 mẫu thì 91,2% đúng; tác giả so với κ≈0,7 của SNLI (Bowman 2015) nơi người gán được đưa sẵn bằng chứng. Không tìm được kappa riêng cho lớp NotEnoughInfo. [CHỈ SNIPPET, số ghi trong abstract] — [FEVER, NAACL 2018](https://aclanthology.org/N18-1074/)
- Annotation artifacts: trong SNLI/MultiNLI, chỉ từ giả thuyết (không có tiền đề) đoán đúng nhãn ~67% (SNLI) và ~53% (MNLI); phủ định và tính mơ hồ tương quan với nhãn. Đây là phép kiểm "baseline chỉ-mệnh-đề". [CHỈ SNIPPET, có số] — [Gururangan et al., NAACL 2018](https://aclanthology.org/N18-2017/)
- Khảo sát abstention (TACL 2025): nhìn abstention từ ba góc (câu hỏi, mô hình, giá trị người dùng); nhận xét nghiên cứu bị bó vào vài tác vụ QA. [CHỈ SNIPPET] — [Wen et al., TACL 2025](https://aclanthology.org/2025.tacl-1.26)
- Bài về công cụ pháp lý RAG thương mại (JELS 2025): bộ >200 câu hỏi pháp lý dựng tay và tiền đăng ký (preregistered); các công cụ RAG vẫn "hallucinate" từ hơn 17% đến mức cao hơn, thấp hơn GPT-4 thuần nhưng vẫn đáng kể; con số theo công cụ cần kiểm lại trong PDF. [CHỈ SNIPPET] — [Magesh et al., JELS 2025](https://law.stanford.edu/publications/hallucination-free-assessing-the-reliability-of-leading-ai-legal-research-tools); [arXiv 2405.20362](https://arxiv.org/abs/2405.20362)
- Độ chi tiết căn cứ: COLIEE/ALQAC chấm ở mức Điều (nguyên điều); VLQA nói 94% câu hỏi trích tối đa hai điều (trung bình 1,33), và 14,83% mẫu phải sửa tập điều luật sau duyệt (xem mục 1), tức chọn đúng tập điều là chỗ bất đồng thật. [ĐÃ ĐỌC NGUỒN] — [VLQA](https://arxiv.org/html/2507.19995v1). Không tìm thấy nghiên cứu nào so sánh trực tiếp độ nhạy của điểm với mức chi tiết Điều/Khoản/Điểm trong pháp lý.
- LegalBench-RAG: mỗi query chỉ một tài liệu, ít multi-hop, tác giả tự nêu là hạn chế. [ĐÃ ĐỌC NGUỒN] — [LegalBench-RAG](https://arxiv.org/html/2408.10343v1)

### Inferences
- Với 3 mẫu "không đủ căn cứ" trong dev, mọi con số theo lớp này không có ý nghĩa thống kê (Clopper-Pearson 95% cho 3/3 đúng là [0,29; 1,0], cho 0/3 là [0; 0,71]) [TÍNH TAY]; phải báo thẳng "không đo được", hoặc gộp item ngoài kho thành một lớp riêng chứ không trộn với nhãn.
- 43/110 item ngoài kho + 42/110 rỗng căn cứ nghĩa là gần 40% dev không thể được tính điểm "nhãn VÀ căn cứ" theo cách như phần còn lại: nên tách báo cáo (đây là [KHUYẾN NGHỊ], xem mục 6).
- Câu có nhiều điều/khoản: nên lưu căn cứ dạng tập và chấm tập (precision/recall/F-beta như ALQAC/COLIEE), không chấm khớp-hoàn-toàn.
- Baseline chỉ-mệnh-đề (chỉ đưa mệnh đề, không đưa tình huống, không truy hồi) nên là một dòng bắt buộc trong bảng kết quả.

### Gaps
- Không tìm được tài liệu định lượng về "nhãn không đủ căn cứ trong pháp lý" ngoài FEVER/SQuAD 2.0; không có đối chiếu pháp lý trực tiếp.
- Không tìm được nghiên cứu về độ nhạy theo mức chi tiết Điều/Khoản/Điểm.

## 3. Nhiễm bẩn dữ liệu từ nguồn hỏi đáp web và cách phát hiện

### Takeaway
Hai khảo sát 2024–2025 phân loại phương pháp theo mức truy cập mô hình; với mô hình đóng chỉ dùng được các phép kiểm hành vi (hoàn thành câu với hướng dẫn có dẫn, khoảng cách điểm closed-book/open-book, kiểm paraphrase). Canary string chỉ phát hiện nhiễm vô tình, và gold đã lấy từ web thì canary thêm sau không giúp được cho phần đã bị cào.

### Cited Findings
- Ravaut et al. (TMLR 2025, arXiv 2404.00699) khảo sát phát hiện nhiễm theo hai nhóm: "open-data" (biết dữ liệu tiền huấn luyện) và "closed-data" (không biết; gồm phân tích chênh hiệu năng và các phương pháp dựa trên ghi nhớ). [CHỈ SNIPPET] — [Ravaut et al.](https://arxiv.org/html/2404.00699v5)
- Cheng, Chang, Wu (arXiv 2502.14425) chia theo white-box / gray-box / black-box và theo mức instance/dataset. [CHỈ SNIPPET] — [Cheng et al.](https://arxiv.org/html/2502.14425v2)
- Golchin & Surdeanu (ICLR 2024 spotlight): "guided instruction" gồm tên dataset, loại phân vùng và đoạn đầu của một mẫu, yêu cầu LLM hoàn thành; so điểm trùng (ROUGE-L, BLEURT) với "general instruction" không có tên; phân vùng bị coi là nhiễm nếu chênh lệch có ý nghĩa thống kê; kết luận GPT-4 nhiễm AG News, WNLI, XSum. Giả định không truy cập dữ liệu tiền huấn luyện. [CHỈ SNIPPET] — [Golchin & Surdeanu](https://arxiv.org/abs/2308.08493v3)
- Canary string: dấu hiệu duy nhất nhúng vào dataset; chỉ hiệu quả khi bên huấn luyện tôn trọng; không bắt được nhiễm cố ý. [CHỈ SNIPPET, nguồn thứ cấp trong kết quả tìm kiếm của khảo sát, chưa mở] — [Cheng et al.](https://arxiv.org/html/2502.14425v2)
- Bài tạm thời Đức (arXiv 2605.23497, ICAIL 2026) ghi: mô hình không dùng truy hồi áp dụng quy định cũ sau sửa đổi: với câu "post-cutoff" Claude Sonnet 3.7 thuần đạt 24,35% perfect outcome so với 86,96% khi RAG-kNN có lọc theo ngày — tức khoảng cách closed-book/open-book rất lớn khi ngày vượt mốc tri thức mô hình. [ĐÃ ĐỌC NGUỒN] — [arXiv 2605.23497](https://arxiv.org/html/2605.23497)

### Inferences
- Vì mọi item gold của luận văn có ngày hiệu lực 2024–2026 và mệnh đề được viết lại, rủi ro nhiễm chủ yếu nằm ở bài hỏi đáp gốc nằm trong dữ liệu huấn luyện LLM đã dùng; mệnh đề viết lại không loại trừ nhiễm (nội dung pháp lý và đáp án vẫn giống).
- Các phép kiểm khả thi (không cần truy cập dữ liệu huấn luyện) [KHUYẾN NGHỊ]: (1) closed-book: LLM không truy hồi, không kho luật, trả nhãn và căn cứ; so với open-book; mức closed-book cao bất thường trên item hiệu lực mới là dấu hiệu nhớ hoặc dấu hiệu nhãn đoán được; (2) paraphrase/perturbation: đổi tên, số tiền, ngày trong tình huống và xem nhãn/căn cứ có đổi đúng theo luật; (3) completion guided: đưa nửa đầu tình huống (không nêu nguồn) xem LLM có hoàn thành gần nguyên văn; (4) tách item theo ngày hiệu lực so với mốc tri thức của từng LLM; (5) không đưa nguồn web vào repo công khai và đặt canary vào file gold phát hành (chỉ chống nhiễm về sau).
- Cảnh báo: closed-book đúng cao không tự chứng minh nhiễm (câu có thể dễ hoặc nhãn đa số); cần so với baseline chỉ-mệnh-đề.

### Gaps
- Chưa tìm được nghiên cứu đo nhiễm bẩn cụ thể cho hỏi đáp pháp lý tiếng Việt.
- Chưa mở bài Sainz et al. 2023 ("NLP Evaluation in Trouble") và các bài gốc trong khảo sát; chỉ có snippet.

## 4. Chấm câu trả lời có căn cứ: trích dẫn/attribution, điểm từng phần, độ bao phủ và item không trả lời

### Takeaway
ALCE và AIS tách "đúng" khỏi "có căn cứ"; selective prediction tách "độ chính xác trên phần trả lời" khỏi "độ bao phủ". Điểm "nhãn VÀ căn cứ, không trả lời tính sai" gộp ba thứ khác nhau (nhãn, căn cứ, bao phủ) vào một con số; nên báo cáo cả bộ phận.

### Cited Findings
- ALCE (Gao et al., EMNLP 2023): đo ba chiều: fluency, correctness, citation quality; citation recall và citation precision dùng mô hình NLI tự động; phụ lục báo cáo độ khớp với người: 85,1% (recall), 77,6% (precision); phát hiện trích dẫn không liên quan: recall 75,6%, precision 66,1%; mô hình NLI không nhận biết được "hỗ trợ một phần" nên nhiều dương tính giả; trên ELI5 mô hình tốt nhất vẫn có 49% đầu ra thiếu hỗ trợ trích dẫn đầy đủ. [CHỈ SNIPPET] — [ALCE, EMNLP 2023](https://aclanthology.org/2023.emnlp-main.398); [arXiv 2305.14627](https://arxiv.org/abs/2305.14627)
- AIS (Rashkin et al., Computational Linguistics 2023; arXiv 2112.12870): người chấm hai bước: (1) câu trả lời có diễn giải được không, (2) có quy cho được nguồn không; chấm nhị phân (1,0 nếu toàn bộ nội dung quy được cho nguồn, 0 nếu không); mở rộng cấp câu lấy trung bình; ước lượng tự động AutoAIS bằng NLI có độ chính xác cao nhưng recall thấp so với người. [CHỈ SNIPPET] — [Rashkin et al.](https://aclanthology.org/2023.cl-4.2.pdf); [arXiv 2112.12870](https://arxiv.org/abs/2112.12870)
- Selective QA (Kamath, Jia, Liang, ACL 2020): đo đồng thời độ bao phủ và độ chính xác; bộ hiệu chỉnh đã huấn luyện trả lời 56,1% câu test ở độ chính xác 80%, so với 48,2% khi dùng xác suất softmax (MaxProb); động cơ: mô hình quá tự tin ngoài miền. [CHỈ SNIPPET] — [Kamath et al.](https://aclanthology.org/2020.acl-main.503)
- COLIEE/ALQAC chấm truy hồi bằng F2 trung bình macro theo câu hỏi, tức điểm từng phần theo tập căn cứ, và tách khỏi accuracy của nhãn (xem mục 1). [ĐÃ ĐỌC NGUỒN] — [COLIEE 2023 overview](https://pmc.ncbi.nlm.nih.gov/articles/PMC11026282/); [ALQAC 2023](https://sites.google.com/view/ALQAC2023)
- Bài tạm thời Đức chấm bốn tiêu chí 0–1 riêng (đúng kết quả, đúng lập luận, đúng căn cứ, áp dụng đúng phiên bản) bằng LLM-judge, kiểm với một chuyên gia trên 48 câu/192 đáp án: kappa tổng 0,751; kết quả 0,860; căn cứ pháp lý chỉ 0,549 (thấp nhất). [ĐÃ ĐỌC NGUỒN] — [arXiv 2605.23497](https://arxiv.org/html/2605.23497). Lưu ý: luật luận văn cấm dùng LLM kiểm LLM; chỉ dùng làm bằng chứng rằng "đúng căn cứ" là chiều khó đồng thuận nhất.
- Công cụ pháp lý RAG: "hallucination" gồm cả trả lời sai lẫn trích dẫn sai/không hỗ trợ (xem mục 2). [CHỈ SNIPPET] — [Magesh et al.](https://arxiv.org/abs/2405.20362)

### Inferences
- [KHUYẾN NGHỊ] Báo cáo một bảng nhiều cột thay vì một con số: (i) accuracy nhãn trên toàn bộ item (không trả lời = sai), (ii) coverage (tỷ lệ có trả lời), (iii) accuracy nhãn trên phần đã trả lời, (iv) trên item có gold căn cứ không rỗng: precision/recall/F2 theo tập Điều (và theo Khoản/Điểm riêng), (v) điểm kết hợp "nhãn VÀ căn cứ" như hiện tại, (vi) tách item ngoài kho (chỉ chấm việc từ chối/đánh dấu đúng) khỏi item trong kho.
- Nếu hệ thống có điểm tin cậy: vẽ đường risk-coverage; nếu không, vẫn báo cặp (coverage, accuracy-on-answered) để người đọc thấy hệ thống "ăn điểm" bằng cách trả lời ít hay trả lời đúng.
- Item rỗng căn cứ (42/110) không có "căn cứ đúng" để so; công thức "nhãn VÀ căn cứ" phải định nghĩa rõ cho trường hợp này (ví dụ: đúng nếu hệ thống cũng không trả căn cứ), và nên báo cáo hai kiểu điểm xem điểm có nhạy với định nghĩa không.
- Trần lý thuyết trong dev: nếu 43 item ngoài kho không thể có căn cứ đúng thì chỉ 67 item (110−43) có thể đạt "nhãn VÀ căn cứ" trong kho; 43/110 và 42/110 gần nhau nhưng chưa chắc trùng — cần đếm giao của hai tập trên đĩa [TÍNH TAY từ số giao; chưa kiểm trên đĩa].

### Gaps
- Chưa đọc trực tiếp bài ALCE/AIS (chỉ snippet); chưa tìm được định nghĩa chuẩn "partial credit cho căn cứ ở mức Điều/Khoản/Điểm" trong văn liệu pháp lý; chưa có nguồn cho độ nhạy của F2 so với F1 khi dùng làm điểm căn cứ.
- Chưa tìm được nguồn xử lý "không trả lời" bằng điểm âm (penalty) trong pháp lý ngoài khung selective prediction.

## 5. Thiết kế gold để đánh giá thích nghi theo ngày hiệu lực

### Takeaway
Có ít nhất ba benchmark 2025–2026 về pháp lý theo thời gian (đều rất mới, chưa kiểm hết): chúng dựng cặp trước/sau sửa đổi và gắn mỗi query với một ngày hiệu lực, và đều thấy mô hình mặc định dùng bản mới nhất; lọc truy hồi theo ngày hiệu lực là cải thiện lớn nhất.

### Cited Findings
- Bài Đức (arXiv 2605.23497, "Asking For An Old Friend", ICAIL 2026): 312 cặp được chuyên gia duyệt (từ 697 cặp sinh); 115 câu "post-cutoff amendment" (bản sau mốc ghép với bản liền trước), 113 câu "pre-amendment" (bản hiện hành cho đáp án sai, ngày sự việc nằm trong thời hạn bản cũ), 84 câu nhiều điều khoản; "các cặp không phải cùng một câu hỏi khác ngày" (tức không có cặp tối thiểu kiểu cùng sự việc, khác ngày); 39/312 cặp cùng điều khoản và sự kiện sửa đổi nhưng khác lời, giữ làm kiểm tra nhất quán; ba người duyệt (hai sinh viên luật năm cuối + một luật sư); lý do loại: chỉ sửa biên tập, nhiều câu hỏi con, kết quả giống ở cả hai phiên bản, sai pháp lý; không báo cáo đồng thuận giữa người duyệt; ngày "as-of" trích bằng regex và dùng làm ràng buộc cứng khi lọc truy hồi; bỏ lọc làm tụt mạnh (không có số). [ĐÃ ĐỌC NGUỒN] — [arXiv 2605.23497](https://arxiv.org/html/2605.23497). Hạn chế tự nêu: câu do một LLM sinh, chỉ luật Đức, nguồn phiên bản là trang không chính thức.
- LawInForce-eCFR (AACL 2026): mỗi query có "operative date"; đoạn chỉ hợp lệ nếu ngày nằm trong khoảng hiệu lực. [CHỈ SNIPPET] — [ACL Anthology 2026.aacl-long.42](https://aclanthology.org/2026.aacl-long.42.pdf)
- LexKairos: chín tác vụ con về vòng đời văn bản (tra ngày hiệu lực, xác định phiên bản đang hiệu lực tại thời điểm, kiểm tra một phiên bản có đang hiệu lực không). [CHỈ SNIPPET] — [arXiv 2608.09106](https://arxiv.org/pdf/2608.09106)
- NitiBench+ (luật Thái): 1.670 item, mỗi trích dẫn gold được quy về phiên bản có hiệu lực tại ngày ra quyết định; xếp hạng 33 mô hình. [CHỈ SNIPPET] — [arXiv 2611.03576](https://arxiv.org/pdf/2611.03576)
- "Temporal Misgrounding in Legal RAG" (luật thuế Pháp): đặt tên lỗi khi thay phiên bản đúng bằng điều đang hiệu lực hiện tại; benchmark có cả phiên bản sẽ có hiệu lực tương lai. [CHỈ SNIPPET] — [arXiv 2608.09393](https://arxiv.org/pdf/2608.09393)

### Inferences
- [KHUYẾN NGHỊ] Gold để đo thích nghi theo ngày nên có: (a) cặp tối thiểu: cùng sự việc, hai ngày "as-of" nằm hai bên một mốc sửa đổi, nhãn/căn cứ phải đổi theo; (b) item "bẫy": ngày sự việc nằm trước mốc nhưng hỏi ở thời điểm sau (hoặc ngược lại); (c) item "không đổi": điều khoản có sửa đổi nhưng kết luận không đổi, để phát hiện hệ thống đổi đáp án vô cớ; (d) cặp được chia cùng vào một tập (dev hoặc test) để không rò rỉ giữa tập; (e) báo cáo điểm theo tầng: trước mốc, sau mốc, qua mốc.
- Vì cả 110 item dev có ngày 2024–2026, cần đếm trên đĩa có bao nhiêu item thật sự nằm trên ranh giới sửa đổi trong kho (nếu ít, "thích nghi theo ngày" gần như không được đo bởi gold này); đây là phép đếm, không phải phỏng đoán, và việc đếm này luận văn phải tự làm.

### Gaps
- Các bài 2026 trong mục này (trừ 2605.23497) mới chỉ thấy snippet; ngày hiệu lực và số liệu có thể chưa được xác thực lại; nên mở bài gốc trước khi trích vào luận văn.
- Không tìm thấy benchmark tiếng Việt nào về hiệu lực theo ngày.

## 6. Thống kê tối thiểu với n≈110

### Takeaway
Với n=110, khoảng tin cậy 95% của một accuracy rộng khoảng ±9 điểm phần trăm, và phép so sánh hai hệ thống cần kiểm định cặp (McNemar chính xác hoặc bootstrap cặp), báo cáo số cặp bất đồng. Chênh lệch dưới ~10 điểm gần như không thể kết luận trên một tập 110.

### Cited Findings
- Card et al. (EMNLP 2020): phân tích gộp cho thấy nhiều thí nghiệm NLP thiếu công suất thống kê; tập kiểm nhỏ làm kết quả có ý nghĩa dễ phóng đại hiệu ứng thật (Type M); khuyến nghị tập lớn hơn, phân tích công suất đơn giản trước thí nghiệm, tránh phân tích công suất hậu nghiệm. [CHỈ SNIPPET] — [Card et al.](https://aclanthology.org/2020.emnlp-main.745)
- Miller (arXiv 2411.00640, "Adding Error Bars to Evals"): coi câu hỏi eval như mẫu từ một siêu quần thể; báo cáo sai số chuẩn bên cạnh điểm; so hai mô hình trên cùng tập câu thì dùng kiểm định theo chênh lệch cặp (loại bỏ phương sai độ khó câu hỏi; hiệu quả hơn khi hai mô hình tương quan); có công thức phân tích công suất. Bài dùng xấp xỉ CLT. [CHỈ SNIPPET] — [Miller](https://arxiv.org/abs/2411.00640)
- Bowyer, Aitchison, Ivanova (ICML 2025): với tập nhỏ (dưới vài trăm), khoảng tin cậy dựa trên CLT thường quá hẹp; bootstrap cũng kém; nên dùng khoảng tần suất phù hợp hoặc khoảng tin cậy Bayes; CLT cũng không đúng cho F-score, cho câu hỏi gom cụm (nhiều câu chung một đoạn) và cho so sánh cặp. [CHỈ SNIPPET] — [Bowyer et al.](https://proceedings.mlr.press/v267/bowyer25a.html); [arXiv 2503.01747](https://arxiv.org/abs/2503.01747)
- Số liệu tự tính [TÍNH TAY, script `python -I` trong scratchpad; Wilson và Clopper-Pearson 95%, n=110]: 60/110 (54,5%) → Wilson [45,2; 63,5]; 47/110 (42,7%) → [33,9; 52,1]; 55/110 (50%) → [40,8; 59,2]; 77/110 (70%) → [60,9; 77,8]; 88/110 (80%) → [71,6; 86,4]. Với n=221 và 70%: [63,8; 75,8]; n=111 và 70%: [61,2; 78,0].
- McNemar chính xác (hai phía) [TÍNH TAY]: b=10 vs c=3 → p=0,092; b=12 vs c=4 → 0,077; b=15 vs c=5 → 0,041; b=10 vs c=2 → 0,039; b=8 vs c=2 → 0,109; b=7 vs c=1 → 0,070; b=20 vs c=10 → 0,099. (b, c là số item hệ thống A đúng B sai và ngược lại.)

### Inferences
- Báo cáo tối thiểu [KHUYẾN NGHỊ]: (1) mọi accuracy kèm Wilson hoặc Clopper-Pearson 95%; (2) so hai hệ thống: bảng 2×2 cặp, b, c, McNemar chính xác (không dùng kiểm định hai mẫu độc lập); thêm bootstrap cặp theo item cho chênh lệch accuracy; (3) với chỉ số tập (F2 căn cứ) dùng bootstrap theo item, không dùng CLT; (4) khoảng tin cậy chỉ phản ánh mẫu item và không phản ánh phương sai chạy LLM: chạy lặp (ví dụ vài lần, đặt seed/nhiệt độ ghi rõ) và báo cáo độ lệch giữa các lần; với `--llm replay` (cache) phương sai chạy bị đóng băng và phải ghi rõ; (5) dev/test: không điều chỉnh gì sau khi đã nhìn test, báo cáo test một lần; (6) vì 110+111=221 item đều là mẫu nhỏ, tổng hợp hai nửa chỉ hợp lệ nếu quy trình chọn không đã tối ưu trên dev.
- Mức chênh có thể khẳng định: với ~10 điểm bất đồng nghiêng một phía (ví dụ b=10, c=2) mới đạt p<0,05; chênh 5 điểm (b≈8, c≈2–3) trên 110 item thường không đủ.
- Cơ chế nhiễm quá khớp dev: người phát triển đã đọc dev nên dev không còn là đo độc lập; test chỉ được chạy cuối và báo cáo đúng một lần (luật dự án đã có phần này).

### Gaps
- Công thức công suất cho McNemar ở n=110 chưa được lấy từ một nguồn; chỉ có số tự tính ở trên. Chưa mở bài Miller/Bowyer đầy đủ để lấy công thức chính xác.
- Độ lớn phương sai chạy LLM (run-to-run) cho nhiệt độ 0 chưa có nguồn đã đọc ("Measuring all the noises of LLM Evals", arXiv 2512.21326 xuất hiện trong kết quả tìm kiếm, chưa mở).

## 7. Danh sách kiểm cụ thể cho sinh viên (kiểm toán gold của chính mình) [KHUYẾN NGHỊ]

Mọi mục dưới đây là khuyến nghị dựa trên các nguồn ở trên; chưa mục nào được thực hiện.

1. Baseline tầm thường: tính điểm của (a) luôn "sai" (54,5% dev theo số giao), (b) luôn "đúng", (c) baseline chỉ-mệnh-đề (không tình huống, không truy hồi), (d) hệ thống bỏ trống toàn bộ (cho biết điểm nền của "không trả lời = sai"). [Gururangan 2018; COLIEE all-"No" baseline]
2. Ma trận loại item: bảng chéo nhãn (đúng/sai/không đủ) × scope (61/43/6) × căn cứ rỗng (42) × ngày; liệt kê ô có <5 item và gắn "không đo được". Giải thích rõ vì sao 43 item ngoài kho mà nhãn "không đủ căn cứ" chỉ 3 (item ngoài kho mang nhãn gì? đây là chỗ cần quy ước, không phải đoán).
3. Hợp đồng chấm "nhãn VÀ căn cứ": viết định nghĩa cho item rỗng căn cứ và item ngoài kho (vd. đúng nếu hệ thống từ chối/để rỗng), kiểm tra xem hệ thống "để rỗng căn cứ" có được điểm cao tầm thường trên 42 item rỗng không; báo cả điểm có và không tính các item này.
4. Tách báo cáo: nhãn (toàn bộ, không trả lời = sai), bao phủ, nhãn trên phần đã trả lời, F2/precision/recall căn cứ ở mức Điều và mức Khoản/Điểm riêng, và điểm kết hợp.
5. Độ chi tiết căn cứ: với mỗi item có căn cứ, ghi gold ở Điều/Khoản/Điểm; chạy lại chấm ở ba mức (Điều; Điều+Khoản; đầy đủ) xem điểm có đổi nhiều không (nếu đổi nhiều thì kết luận phụ thuộc quy ước chấm). Item nhiều điều: chấm tập, không chấm khớp-hoàn-toàn.
6. Độ đồng thuận nhãn và căn cứ: nhờ ít nhất một người thứ hai (người có chuyên môn, không phải LLM theo luật dự án) gán độc lập một mẫu (ví dụ 30–40 item phân tầng theo scope), tính Cohen's kappa cho nhãn và Jaccard hoặc F cho tập căn cứ; báo kappa và số item bất đồng; tham chiếu FEVER κ=0,68 (5 người) làm mốc so sánh, nhớ rằng kappa trên mẫu 30 item có khoảng tin cậy rất rộng. Đây là việc chủ đề tài làm, không giao cho agent (CLAUDE.md dự án).
7. Nhiễm bẩn: (a) closed-book (LLM không kho luật) so với open-book trên nhãn và trên căn cứ; (b) hoàn thành guided của nửa đầu tình huống; (c) perturbation (đổi tên/số/ngày); (d) so điểm theo mốc tri thức của mô hình dùng; (e) kiểm trùng văn bản item với nguồn web đã dùng, nhưng không thu thập thêm câu hỏi/đáp pháp luật.
8. Thời gian: đếm trên đĩa số item thực sự nằm qua một mốc sửa đổi trong kho; nếu ít, viết thẳng giới hạn. Dựng cặp tối thiểu (cùng sự việc, hai ngày), item "không đổi", item bẫy; giữ cặp trong cùng một tập.
9. Rò rỉ dev/test: ghi lại những gì người phát triển đã đọc, đã sửa quy tắc/prompt sau khi đọc dev; không đụng test; kiểm trùng gần giống giữa dev và test (cùng bài gốc, cùng điều luật, mệnh đề tương tự) và nếu có thì gộp vào cùng một tập hoặc báo cáo.
10. Thống kê: Wilson/Clopper-Pearson mọi accuracy; McNemar chính xác + bootstrap cặp theo item khi so hai hệ thống; bootstrap theo item cho F2; chạy lặp để đo phương sai chạy LLM (ghi rõ replay đóng băng nó); không kết luận khi chênh dưới ~10 điểm trừ khi số cặp bất đồng đủ lớn (xem bảng p ở mục 6).
11. Ghi phạm vi: mọi nhãn [ĐÃ CHẠY] phải ghi rõ số item và tập (dev hay test), theo luật quét cả kho trong bộ nhớ dự án.

## Tổng hợp nguồn đã mở đầy đủ và nguồn chỉ có snippet

- Đã mở đọc qua WebFetch: COLIEE 2023 overview (PMC11026282), LegalBench-RAG (arXiv 2408.10343), VLQA (arXiv 2507.19995, 100.000/111.500 ký tự đầu), ALQAC 2023 (trang web), bài tạm thời Đức (arXiv 2605.23497).
- Chỉ snippet từ WebSearch (cần mở lại trước khi trích): ALQAC 2024, COLIEE 2024 slide, LegalBench, ALCE, AIS, SQuAD 2.0, Gururangan, FEVER, khảo sát abstention, Kamath, Miller, Bowyer, Card, Ravaut, Cheng, Golchin, Magesh, LawInForce-eCFR, LexKairos, NitiBench+, Temporal Misgrounding, ViLegalTF, VLegal-Bench.
- Không đọc được/không tìm: LexGLUE, VLSP/Zalo legal, ALQAC overview 2021/2022, kappa của COLIEE/ALQAC/LegalBench.
- Một số arXiv ID 2026 (2605.*, 2608.*, 2611.*) do công cụ tìm kiếm trả về với ngày hiện tại 2026-12; chỉ 2605.23497 đã mở.
