# LLM trích quy tắc hình thức từ văn bản luật có kiểm chứng ký hiệu: kỹ thuật, độ tin cậy, hình thức hoá chọn lọc, và công trình tiếng Việt / ngôn ngữ ít tài nguyên

Ngày tra: 2026-12-06. Ghi chú này đi tiếp `llm_legal_kb_new_approach/rules_as_code_llm.md` (gọi tắt "ghi chú cũ"); các bài đã có ở ghi chú cũ (Catala ICFP 2021, DeonticBench, Logic-LM, LINC, 2507.02846, 2511.11954, bảo hiểm 2502.17638, Machina Pauliana, 2605.16052, P2T) chỉ nhắc một dòng kèm phần mới.

## Quy ước nhãn và mức xác minh

- [ĐỌC TOÀN VĂN, qua công cụ đọc] = đã mở bản HTML/README đầy đủ, nhưng nội dung đi qua công cụ WebFetch (một mô hình nhỏ tóm lại theo câu hỏi của tôi); DeonticBench, Horner và luatdo bị cắt ở khoảng 100.000 ký tự đầu (phần cuối chưa đọc). Không có bài nào tôi đọc bằng mắt từng trang PDF.
- [QUA TÓM TẮT] = chỉ mở trang abstract (arXiv/ACL/Crossref/DOAJ). Tác giả, năm, nơi đăng đã đối chiếu trên trang mở được; số liệu chỉ lấy từ abstract.
- [CHƯA MỞ NGUỒN] = chỉ thấy trong đoạn tóm tắt của công cụ tìm kiếm; nguồn không mở được hoặc không mở. Không dùng làm căn cứ; có kèm lý do.
- Nhãn thiết kế do tôi suy ra: [ĐỀ XUẤT] (ý kiến, chưa ai đo) và [CHƯA ĐO] (tuyên bố chưa có số đo trong tài liệu).
- Ràng buộc đã giữ: không mở bộ hỏi/đáp pháp luật, trang tư vấn, đề thi; với bài tiếng Việt chỉ ghi metadata và phương pháp. Không đọc gì về nhóm văn bản dùng để đo.

Cảnh báo chung: nhiều bài 2026 là preprint chưa qua bình duyệt; vài bài là của công ty bán sản phẩm (ghi rõ bên dưới).

---

## 1. Văn bản luật/quy định sang Prolog/ASP/Catala/DSL bằng LLM: độ chính xác, tỉ lệ chạy được, độ đúng hạ nguồn

### Takeaway
Cả hai hướng "LLM đọc luật rồi tự suy luận" lẫn "LLM dịch ra chương trình logic" đều chưa đạt tin cậy khi không có phép kiểm độc lập: ở DeonticBench (2026) tập khó tốt nhất chỉ 44,4% (SARA Numeric) và lỗi trội là chọn sai quy tắc/sai sự kiện, không phải lỗi cú pháp. Con số cao (100%, 89%, 94%) đều đi cùng một chuẩn kiểm bên ngoài do người viết hoặc test do người viết, hoặc là yêu cầu của hãng, không phải đo độc lập.

### Cited Findings

**Đã có ở ghi chú cũ, chỉ thêm phần mới**
- Jurayj, Holzenberger, Van Durme, "Language Models and Logic Programs for Trustworthy Tax Reasoning" (trước là "Enabling Equitable Access to Trustworthy Financial Reasoning"): nhận AAAI 2026; LLM dịch sự kiện ca thành Prolog, SWI-Prolog tính thuế; ca nào chương trình không chạy được thì tính là không trả lời; "translating plain-text rules into formal logic programs up front, plus retrieving well-matched exemplars for formal case representations, substantially improves performance and lowers estimated costs" (đây là dạng dịch luật TRƯỚC, không theo từng câu hỏi). [QUA TÓM TẮT: trang abs; số liệu bên trong chưa đọc] — [arXiv 2508.21051](https://arxiv.org/abs/2508.21051). Bộ SARA do Holzenberger, Blair-Stanek, Van Durme (2020) — [arXiv 2005.05257](https://arxiv.org/abs/2005.05257) [QUA TÓM TẮT]: Prolog viết tay "performs much better" so với mô hình đọc hiểu.
- DeonticBench (Dou, Brena, Deo, Jurayj, Zhang, Holzenberger, Van Durme; arXiv 6/4/2026): 6.232 tác vụ; mô hình thử: GPT-4.1, GPT-5.1, GPT-5.2, o3, Claude Sonnet 4.5, Gemini 2.5 Flash, Kimi K2, Qwen3 và các mô hình code. Phần mới so với ghi chú cũ [ĐỌC TOÀN VĂN, qua công cụ đọc; cắt ở ~100k ký tự] — [arXiv 2604.04443](https://arxiv.org/html/2604.04443):
  - Bảng phân loại lỗi trên ca khó mà GPT-5.1/GPT-5.2/o3 đều hỏng mọi lần sinh: SARA Numeric few-shot: Wrong Rule 31%, Entity/Fact 42%, Numerical 22%, Implementation 6%; SARA Numeric zero-shot: 35% / 52% / 13%; Housing few-shot: Wrong Rule 96,8%, Implementation 3,2%; USCIS-AAO few-shot: Wrong Rule 42,6%, Entity/Fact 11,5%, Implementation 42,3%; Airline zero-shot: Numerical 75%.
  - Số theo mô hình: SARA Numeric: o3 33,5 (trực tiếp) / 44,4 (Prolog zero-shot) / 15,2 (few-shot); GPT-5.1 15,9 / 44,0 / 33,1; Claude Sonnet 4.5 41,2 / 21,9 / 21,6. Airline: o3 37,8 / 18,5 / 90,8; Sonnet 4.5 6,2 / 5,7 / 85,8. Few-shot giúp Airline nhưng không giúp SARA Numeric ("few-shot helps Airline but not SARA Numeric"); tăng mức suy luận "does not consistently improve performance".
  - Quy trình dựng bộ: tối đa hai lần thử, lần hai được cấp mã cũ và thông báo lỗi của SWI-Prolog; lấy K=3 hoặc 4 lần sinh mỗi ca; ca bỏ trống (abstain) tính là sai. Các tập "hard" được dựng bằng cách chạy mô hình tiên phong rồi người duyệt, nên KHÔNG đại diện cho độ khó trung bình.
  - Điểm then chốt cho dự án: nhãn vàng được dùng để chấp nhận chương trình tham chiếu, nên chuỗi Prolog "không phải bộ kiểm không cần nhãn lúc suy luận". Một chương trình chạy được và ra đúng đáp án thì đúng, nhưng chạy được không chứng minh chọn đúng quy tắc.
- P2T "Executable Governance for AI: Translating Policies into Rules Using LLMs" (Datla, Vurity, Dash, Ahmad, Adnan, Rafi; arXiv 4/12/2025). Phần mới [ĐỌC TOÀN VĂN, qua công cụ đọc] — [arXiv 2512.04408](https://arxiv.org/html/2512.04408v1):
  - Bảng 2 (độ phủ so với span vàng, trung bình ± CI bootstrap): EU AI Act coverage 0,55 ± 0,20 (20 span vàng); NIST AI RMF 0,71 (33); HIPAA 0,76 (43); Microsoft RAI v2 0,75 (71).
  - Bảng 3: thêm "Judge + Repair" cho GPT-4o-mini làm coverage GIẢM từ 0,8875 xuống 0,8028 (span F1 tăng 0,8342 lên 0,8824); GPT-5-mini tăng 0,9296 lên 0,9437. Dedup làm coverage giảm thêm (GPT-5-mini 0,8873). Tác giả "không ablate" riêng các kiểm tra tất định (schema, vocabulary normalization, evidence gate, SMT overlap).
  - Chi phí: 42.465.118 token vào, khoảng 20 USD cho bốn tài liệu; người chú thích mất 5-8 phút cho mỗi quy tắc nguyên tử. Phần đo hạ nguồn dùng giám khảo LLM (60 prompt) nên không đáng tin theo luật của dự án.

**Bài mới (chưa có ở ghi chú cũ)**
- Zin, Wehnert, Kong, Nguyen, Fungwacharakorn, Xue, Araszkiewicz, Goebel, Satoh, Nguyen Le Minh, "Can Legislation Be Made Machine-Readable in PROLEG? An Investigation of GDPR Article 6" (arXiv 4/1/2026). Một lời nhắc cố định (ChatGPT-5 tuỳ biến, chuỗi 5 bước) cho ra quy tắc if-then và PROLOG rồi đổi sang PROLEG; thẩm định hoàn toàn do chuyên gia; "No machine validation is described"; không có số đo độ chính xác. Lỗi: phân bổ không nhất quán giữa quy tắc chính và quy tắc phụ; thêm điều kiện không có trong nguồn ("without an EU legal mandate"); thu hẹp "vital interest" thành "vital interest essential for the life or physical integrity"; chạy lại cùng đầu vào đôi khi đổi số và thứ tự Điều/Recital truy xuất. [ĐỌC TOÀN VĂN, qua công cụ đọc] — [arXiv 2601.01477](https://arxiv.org/html/2601.01477v1)
- Horner, Mateis, Governatori, Ciabattoni, "Toward Robust Legal Text Formalization into Defeasible Deontic Logic using LLMs" (arXiv 2506.08899 v3, 31/12/2025). Bộ luật thử: Australian Telecommunications Consumer Protections Code, mục 8.2.1(a)-(c) (52 quy tắc vàng, 69 nguyên tử). Quy trình: tách đoạn bằng DeepSeek-R1, chuyển DDL (3-shot; tinh chỉnh GPT-4o/4.1; hai pha có bước tinh chỉnh bằng Claude Sonnet 4). Kết quả tốt nhất: F1 nhận diện thuật ngữ 0,82; F1 quy tắc tương ứng 0,82; F1 tương ứng đầy đủ 0,74 (o3 + refinement; P 74,51%, R 73,08%); nhãn deontic đúng 100% nguyên tử. KHÔNG báo tỉ lệ chạy được/thực thi. Đánh giá thủ công bằng thang 6 câu có "short-circuit" (hỏng một câu thì các câu sau tính hỏng). Lỗi: nguyên tử bịa; quyền (permission) bị hình thức hoá thành nghĩa vụ; tên nguyên tử không nhất quán (ví dụ `compliedWithClauseC`) và dài 100-150 ký tự; không nối được tham chiếu giữa các đoạn; đầu ra không tất định dù temperature 0. Người đánh giá không được nêu. [ĐỌC TOÀN VĂN, qua công cụ đọc; cắt ở ~100k ký tự] — [arXiv 2506.08899](https://arxiv.org/html/2506.08899v3)
- Bài ICAIL 2025 về Highway Code + Logical English: một bài sau trích dẫn nói LLM dịch đúng 3/4 quy tắc thử (đây là số thứ cấp). Không xác minh được danh sách tác giả (đoạn tóm tắt tìm kiếm lặp tên "Sartor" hai lần; DOI 10.1145/3769126.3769254 chuyển hướng sang ACM, Crossref trả 429). Tiêu đề: "You Take the High Road, and I'll Take the Low Road: Large Language Models, Logical English and the Highway Code". [CHƯA MỞ NGUỒN] — [ACM DOI](https://doi.org/10.1145/3769126.3769254)
- Han, Takashima, Wei, Li, Genesereth, "Law And Order: Tax Law Autoformalization" (arXiv 2/10/2026): LLM sinh chương trình ký hiệu từ biểu mẫu và hướng dẫn thuế; kiểm ở mức ô (cell-level); sửa lỗi cục bộ lặp lại, dựa trên tờ khai OpenTaxSolver do người viết; đánh giá trên 51 tờ khai giữ riêng (TaxCalcBench) không dùng khi sinh/sửa: 100% mức ô và mức biểu mẫu so với 66% của "LLM tiên tiến nhất" (không nêu tên mô hình). Lưu ý: đối tượng là biểu mẫu thuế có đáp số tính được, kiểm bằng chuẩn bên ngoài do người viết; không phải luật nhiều ngoại lệ. [QUA TÓM TẮT] — [arXiv 2610.02792](https://arxiv.org/abs/2610.02792)
- Vernie & Grabmair, "By Their Fruits You Will Know Them: Comparing Formalizations of Law by the Decisions They Encode" (arXiv 24/5/2026, v2 17/9/2026): chín LLM tiên phong hình thức hoá mười điều khoản EU; "Behavioral divergence between formalizations is essentially uncorrelated with their structural agreement"; dùng SAT solver tìm ca mà hai bản hình thức hoá cho kết quả khác nhau rồi dựng thành tình huống cho chuyên gia xem. [QUA TÓM TẮT] — [arXiv 2605.25186](https://arxiv.org/abs/2605.25186)
- Simpson, Kozak, Doake, "Confidently Wrong: Exception Chain Collapse in Frontier LLM Rule Evaluation" (arXiv 25/7/2026): LLM tiên phong thất bại khi tự đánh giá quy tắc lồng "A required UNLESS B applies, UNLESS C overrides B"; 225 kịch bản, 4 lĩnh vực quy định; trên 9 tác vụ LegalBench (949 ca) bộ máy SMT hơn cả ba mô hình tiên phong (McNemar p ≤ 0,003), biên tới +41 điểm với tác vụ nhiều mệnh đề. CẢNH BÁO nguồn: bài giới thiệu sản phẩm của chính tác giả ("Aethis Eligibility Module"), kết quả "GPT-5.4 tăng từ 96,6% lên 100% giữa tháng 3 và 4/2026 với cùng lời nhắc" cho thấy trôi theo thời gian. [QUA TÓM TẮT] — [arXiv 2607.23386](https://arxiv.org/abs/2607.23386)
- Wang, Wong-Toropainen, Amrollahi, Garg, Bansal, Bai, Gilpin, "Know Your Limits: On the Faithfulness and Failure Modes of LLM Autoformalization" (ICML 2026): trên suy diễn hợp đồng, "LLM-based Formal Reasoning" cao nhất; tự động hình thức hoá + SMT "more conservative"; "Explicit prompting does not fix autoformalization's failure to recover required assumptions"; lập luận rằng vấn đề cốt lõi là không có ranh giới giữa suy diễn hợp lệ và giả định không có căn cứ. Trang không có số. [QUA TÓM TẮT] — [ICML 2026 virtual](https://icml.cc/virtual/2026/80630)
- Amazon Bedrock Guardrails "Automated Reasoning checks": từ tài liệu nguồn, LLM trích quy tắc logic và lược đồ biến; "A fidelity report is automatically generated that measures how accurately the extracted policy represents your source documents, with coverage and accuracy scores and detailed grounding that links each rule and variable back to the specific statements in your source content"; chạy lúc suy luận "use multiple foundation models to translate natural language into logic"; có kiểm thử bằng kịch bản sinh tự động và QnA; giới hạn: "English (US) only", tài liệu tối đa 50.000 ký tự và 5 MB ("You can split larger documents"), "Highly complex documents with nested conditions or contradictory statements may not extract cleanly", "accuracy of validation depends on how well natural language ... can be translated to your policy's formal logic variables", và kết quả VALID "guarantees validity only for the parts of the input captured through policy variables". Mốc "up to 99% verification accuracy" chỉ thấy trong TIÊU ĐỀ bài blog; không có phương pháp đo; là tuyên bố của hãng. Không tìm thấy bài báo khoa học đi kèm. [ĐỌC TOÀN VĂN, qua công cụ đọc, cho trang tài liệu; bài blog chỉ thấy tiêu đề] — [AWS docs](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html), [AWS blog (tiêu đề)](https://aws.amazon.com/blogs/aws/minimize-ai-hallucinations-and-deliver-up-to-99-verification-accuracy-with-automated-reasoning-checks-now-available)
- Chen, Cai, Hou, Dong, "Towards Trustworthy Legal AI through LLM Agents and Formal Reasoning" (L4L; arXiv 26/11/2025, v2 5/3/2026): LLM chuyển điều luật thành ràng buộc logic và thử trên ca; bộ giải SMT kiểm lập luận; đối tượng là luật hình sự Trung Quốc (theo đoạn tìm kiếm). Trang abstract không có con số nào và không nêu Z3, nên tôi không báo số "vượt o4-mini/DeepSeek-R1/Claude-4" mà đoạn tìm kiếm nêu. [QUA TÓM TẮT] — [arXiv 2511.21033](https://arxiv.org/abs/2511.21033)
- Kordjamshidi, Aslan, Seshadri, Barrett, Santus, "Reasoners or Translators? Contamination-aware Evaluation and Neuro-Symbolic Robustness in Tax Law" (arXiv 15/5/2026; tựa này sửa lại tựa viết tắt ở ghi chú cũ). Abstract: nhiễm dữ liệu có thể thổi phồng điểm; hệ lai (dịch luật thành biểu diễn hình thức cho bộ giải) tổng quát hoá tốt hơn trên bộ kiểm biến thể ca/quy tắc chưa thấy. Không có số trong abstract. [QUA TÓM TẮT] — [arXiv 2605.16052](https://arxiv.org/abs/2605.16052)
- Lorenzo, Pietromatera, Holzenberger, "Translating Tax Law to Code with LLMs: A Benchmark and Evaluation Framework" (NLLP 2025, tr. 31-47; trước ghi nhầm tựa ngắn). Bổ sung xác minh tác giả/nơi đăng; abstract chỉ nói thí nghiệm few-shot và fine-tune "suggest that automating legal code generation is feasible", không có số. [QUA TÓM TẮT] — [ACL Anthology 2025.nllp-1.4](https://aclanthology.org/2025.nllp-1.4/)
- Singhal & Breaux, "Legal Requirements Translation from Law" (IEEE RE 2025; arXiv 3/7/2025): 13 luật thông báo rò rỉ dữ liệu bang Mỹ; "about 89.4%" test case đạt, precision 82,2, recall 88,7; test do chính nhóm viết (xem ghi chú cũ). [QUA TÓM TẮT] — [arXiv 2507.02846](https://arxiv.org/abs/2507.02846)

### Inferences
- [ĐỀ XUẤT] Sai số của việc dịch luật nằm ở "chọn quy tắc/điều kiện/ngoại lệ" và "thực thể/sự kiện", chứ không nằm ở chạy được hay không; DeonticBench cho thấy tỉ lệ này lên tới 77-97% lỗi ở một số tập. Cổng "biên dịch thành công" của hai thiết kế cũ vì thế gần như không bắt được loại lỗi chính.
- [ĐỀ XUẤT] Các kết quả 100% (Law&Order) và 89% (2507.02846) đều dựa trên chuẩn kiểm ngoài do người viết hoặc test do người viết; chuẩn tương đương cho Bộ luật Lao động sẽ là một tập ca kiểm do người viết độc lập với lời nhắc (không phải LLM sinh).
- [CHƯA ĐO] Chưa có bài nào đo tỉ lệ chạy được lẫn độ đúng ngữ nghĩa trên luật tiếng Việt hay luật lao động.

### Gaps
- Chưa đọc phần thân của Jurayj (AAAI 2026), Lorenzo (Catala), Kordjamshidi, nên không có số cụ thể của ba bài này.
- Chưa xác minh được tác giả bài Highway Code (ICAIL 2025).
- Zelkova (AWS), FLINT (Hà Lan), LegalRuleML-từ-LLM: xem "Chưa ai làm".

---

## 2. Kiểm chứng quy tắc trích ra: cổng máy so với thành phần giám khảo LLM, và lợi ích đo được

### Takeaway
Chỉ một số kỹ thuật là cổng máy thật sự (bộ giải/biên dịch, khớp span theo byte, kiểm tương đương bằng SMT/ATP, kiểm vacuity/số học, lược đồ đóng); lợi ích đã đo thường nhỏ hoặc không có số phát hiện lỗi. Với so sánh nhiều bản hình thức hoá, phải so HÀNH VI trên ca do SAT tìm, không so hình dạng quy tắc (Vernie & Grabmair).

### Cited Findings

**Bảng theo loại cổng (mới): ai quyết định chấp nhận?**

| Kỹ thuật | Nguồn | Ai quyết định | Lợi ích đã báo | Nhãn |
|---|---|---|---|---|
| Phản hồi lỗi bộ giải (self-refinement) | Logic-LM, Pan, Albalak, Wang, Wang, EMNLP 2023 Findings | Máy (SWI-Prolog/bộ giải trả lỗi cú pháp/thực thi) | Abstract nêu +39,2% so với prompt chuẩn và +18,4% so với CoT trung bình 5 bộ; trang không tách riêng số cho refinement | [QUA TÓM TẮT] [arXiv 2305.12295](https://arxiv.org/abs/2305.12295) |
| Phản hồi lỗi SWI-Prolog khi dựng bộ | DeonticBench | Máy cho lỗi chạy; NHÃN VÀNG cho đúng/sai | Dùng để tạo chương trình tham chiếu, không phải kiểm lúc suy luận | [ĐỌC TOÀN VĂN, qua công cụ đọc] |
| Tương đương ký hiệu giữa k ứng viên (ATP) + nhất quán ngữ nghĩa bằng embedding | Li, Wu, Li, Wei, Zhang, Yang, Ma, NeurIPS 2024 (toán, MATH và miniF2F) | Máy (nhưng phần "consistency" dùng embedding) | "up to 0.22-1.35x relative improvements" khi chọn ứng viên; không phải luật | [QUA TÓM TẮT] [arXiv 2410.20936](https://arxiv.org/abs/2410.20936) |
| Round-trip: dịch ngược sang ngôn ngữ tự nhiên rồi hình thức hoá lại và kiểm tương đương bằng SMT | Amrollahi, Lopez, Barrett (4/2026; Claude Opus 4.6 và GPT-5.2; hai miền Texas Transportation Code và Parks and Wildlife Code) | Kiểm tương đương: máy. Bước chẩn đoán tìm giai đoạn lỗi: "an LLM judge examines all four pipeline artifacts" theo đoạn tìm kiếm, trang abs không xác nhận | Duy nhất số đã thấy: quy tắc trượt kiểm tương đương có NLI drift "1.4x-2.5x" cao hơn quy tắc qua; không có precision/recall phát hiện lỗi; "diagnosis-guided scoped repair performed best", hiệu quả phụ thuộc độ tin cậy của chẩn đoán | [QUA TÓM TẮT] [arXiv 2604.25031](https://arxiv.org/abs/2604.25031) |
| Round-trip bằng ngưỡng độ giống sau dịch ngược | VeriTrans, Liu, Kodakandla, Srivastva, Farooque (4/2026; không phải luật) | Máy (ngưỡng điểm độ giống; điểm do mô hình tính nên bản thân phép đo có sai số) | SatBench 2.100 đặc tả: đúng SAT/UNSAT 94,46%; median độ giống 87,73%; ở ngưỡng 75 giữ khoảng 68% số mục với ~94% đúng trên tập giữ lại | [QUA TÓM TẮT] [arXiv 2604.10341](https://arxiv.org/abs/2604.10341) |
| Kiểm số học và vacuity cơ giới cộng "LLM-based semantic review" | Mei & Douglas, "Beyond LLM Judge: Mechanical Verification for Agentic Autoformalization" (10/2026, Lean, hàm toán) | Hỗn hợp: kiểm cơ giới + rà ngữ nghĩa bằng LLM | "the lowest accepted-error rate among the evaluated methods" trên ba bộ có nhãn; không có số trong abstract | [QUA TÓM TẮT] [arXiv 2610.20573](https://arxiv.org/abs/2610.20573) |
| Khớp span nguồn theo byte, ontology đóng, từ chối lớp/vị từ lạ | luatdo (Go, MIT; tác giả hiển thị "tamnd") cho văn bản luật Việt | Máy cho span và ontology; một bước entailment và "LLM judge" có đo với nhãn người (Cohen's kappa); cổng chưng cất "ships disabled" vì không đạt ngưỡng lỗi thấp | Không có số độ đúng trong phần đọc được | [ĐỌC TOÀN VĂN, qua công cụ đọc; cắt ở ~100k ký tự] [GitHub](https://github.com/tamnd/luatdo) |
| Kiểm tương đương ở mức hành vi bằng SAT (tìm ca hai bản hình thức hoá cho kết quả khác) | Vernie & Grabmair | Máy tìm ca; chuyên gia xem | Phát hiện rằng bất đồng hành vi không tương quan với bất đồng cấu trúc | [QUA TÓM TẮT] |
| Nhiều mô hình dịch, bất đồng thì trả TRANSLATION_AMBIGUOUS; ngưỡng tin cậy | AWS Automated Reasoning | Máy (đồng thuận giữa các mô hình dịch) | Chỉ tài liệu hãng, không số đo | [ĐỌC TOÀN VĂN, qua công cụ đọc] |
| Judge + Repair bằng LLM | P2T; De Jure (Guliani, Gill, Landsman, Eshraghi, Kumar, Gondara, 2/4/2026; tài chính, y tế, quản trị AI) | LLM làm giám khảo, trái luật dự án | P2T: tăng span F1 cả hai mô hình nhưng GPT-4o-mini mất coverage (0,8875 xuống 0,8028). De Jure: 19 chiều, chất lượng "peak within three judge-guided iterations", hạ nguồn "preferred ... in 73.8% / 84.0%" (so sánh ưa thích, không phải độ đúng) | [ĐỌC TOÀN VĂN] P2T; [QUA TÓM TẮT] De Jure [arXiv 2604.02276](https://arxiv.org/abs/2604.02276) |

**Kiểm bằng test và sinh ca**
- P2T sinh ca lành tính/đối kháng bằng LLM và chấm bằng LLM: không thoả luật dự án. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Zin et al.: ca kiểm do nhóm người dựng và chạy trong PROLEG; không máy kiểm. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- AWS: "Use generated scenarios to validate rule correctness and QnA tests to validate the natural language to logic translation accuracy" (kịch bản do dịch vụ sinh; hạ nguồn người duyệt). [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Law&Order: tờ khai OpenTaxSolver do người viết là oracle độc lập (xem mục 1). [QUA TÓM TẮT]

**Kiểm nhất quán và nhiều lần lấy mẫu**
- Vernie & Grabmair xem ở trên: không so chữ quy tắc; so quyết định trên ca do SAT tìm. [QUA TÓM TẮT]
- LINC (Olausson, Gu, Lipkin, Zhang, Solar-Lezama, Tenenbaum, Levy; EMNLP 2023 main, giải Outstanding Paper): LLM dịch sang FOL, bộ chứng minh suy diễn; GPT-4 + LINC hơn CoT 26% trên ProofWriter, "comparable" trên FOLIO; hai cách "fail in different ways" (bổ sung). [QUA TÓM TẮT] — [arXiv 2310.15164](https://arxiv.org/abs/2310.15164)
- Zin et al.: chạy lại cùng lời nhắc thay đổi số lượng/thứ tự Điều truy xuất; Horner: đầu ra không tất định ở temperature 0. Hệ quả: lấy mẫu nhiều lần không bảo đảm hội tụ. [ĐỌC TOÀN VĂN, qua công cụ đọc]

**Kiểm soát từ vựng vị từ (chống trôi)**
- Li, Li, Liu, Cheng, Zeng, Liu, Liu, "Are LLMs Stable Formal Logic Translators in Logical Reasoning Across Linguistically Diversified Texts?" (WWW 2026): cùng khái niệm diễn đạt khác thì ký hiệu khác, gây lỗi bộ giải; đề xuất MenTaL (bảng ánh xạ khái niệm sang ký hiệu dựng trong lúc dịch) và bộ SoLT; abstract nói giảm đáng kể độ chính xác khi đổi diễn đạt và MenTaL cho "clear and stable" cải thiện, không có số. [QUA TÓM TẮT] — [arXiv 2506.04575](https://arxiv.org/abs/2506.04575)
- luatdo: "The class registry is closed and frozen on first use, so a model cannot add classes or predicates"; điều ngoài sổ thành "review candidate" chứ không vào đồ thị; 12 quan hệ gốc, cấm `RELATED_TO`. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- P2T có "vocabulary normalization" tất định nhưng không ablate. Horner liệt kê trôi tên nguyên tử như một loại lỗi. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Các nguồn về NL2UNIFOL và "predicate availability tăng 15-20%" chỉ thấy trong đoạn tìm kiếm; không dùng. [CHƯA MỞ NGUỒN]
- Chưa có bài đo riêng "sổ khái niệm kiểm soát so với không" trên luật; kết quả MenTaL là trên suy luận logic chung.

### Inferences
- [ĐỀ XUẤT] Bộ cổng máy khả dụng, theo thứ tự rẻ đến đắt: (1) lược đồ + từ vựng đóng + khoá vị từ; (2) khớp span nguồn theo byte; (3) biên dịch/chạy trong bộ giải; (4) kiểm vacuity và số học (quy tắc luôn đúng/luôn sai, ngưỡng đảo dấu) cho thân quy tắc; (5) test ca do người viết độc lập với lời nhắc; (6) so hành vi giữa hai bản hình thức hoá trên ca do SAT/s(CASP) tìm. Chỉ (5) và (6) chạm vào lỗi "chọn sai quy tắc/bỏ ngoại lệ" mà DeonticBench cho là chính.
- [ĐỀ XUẤT] Round-trip bằng độ giống văn bản (VeriTrans) không phải cổng máy thuần vì điểm do mô hình tính; round-trip có phần kiểm tương đương bằng solver (Amrollahi) gần luật hơn, nhưng lợi ích phát hiện lỗi chưa có số, và chẩn đoán có thể dùng LLM.
- [CHƯA ĐO] Cả hai kỹ thuật trên chưa được đo trên văn bản tiếng Việt hay luật lao động.

### Gaps
- Chưa xác nhận bước chẩn đoán của Amrollahi có dùng LLM hay không (abs không nói); chưa có số phát hiện lỗi.
- Chưa đọc thân của Mei & Douglas nên chưa rõ "mechanical check" cụ thể.
- Chưa có kết quả đo "multi-sample agreement" riêng trên luật (ngoài Vernie & Grabmair, ở mức abstract).

---

## 3. Định vị lỗi để tránh dây chuyền: đơn vị nhỏ, cổng theo đơn vị, cách ly đơn vị lỗi, truy vết nguồn; bằng chứng từ xây dựng KG

### Takeaway
Đã có các mảnh rời (cổng theo quy tắc nguyên tử, truy vết span, sửa lỗi cục bộ, chẩn đoán theo giai đoạn) nhưng chưa tìm thấy bài đo hiệu quả của việc CÁCH LY đơn vị lỗi trong chuỗi NL-sang-quy-tắc, và bằng chứng "lỗi lan truyền" từ KG chỉ gián tiếp.

### Cited Findings
- P2T: LLM phát quy tắc nguyên tử theo lược đồ JSON chặt; kiểm cấu trúc, chuẩn hoá phạm vi, cổng bằng chứng (đòi trường bằng chứng, có thể giới hạn miền tin cậy), kiểm SMT chồng lấn phạm vi (cùng yêu cầu và cấm một vị từ); "Each rule records provenance (doc, citation, span_id)"; khớp span theo định danh hoặc đuôi trích dẫn. Chưa ablate từng cổng. [ĐỌC TOÀN VĂN, qua công cụ đọc] — [arXiv 2512.04408](https://arxiv.org/html/2512.04408v1)
- Horner et al.: tách đoạn thành "law snippets" nguyên tử trước khi dịch; đánh giá "short-circuit" từng câu cho từng quy tắc (cách cách ly lỗi trong phép chấm); lỗi không nối tham chiếu giữa các đoạn là loại lỗi riêng. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Law&Order: kiểm ở mức ô rồi "iterative, localized error repair" (sửa từng ô sai thay vì sinh lại cả chương trình), đạt 100% trên 51 tờ khai giữ riêng; oracle ngoài. [QUA TÓM TẮT]
- Amrollahi et al.: khi kiểm tương đương trượt, "stage-level diagnosis" định vị giai đoạn lỗi rồi "scoped repair operator" chỉ sửa giai đoạn đó; kết luận hiệu quả sửa phụ thuộc độ tin cậy của chẩn đoán. [QUA TÓM TẮT]
- luatdo: mọi phát biểu phải mang span bằng chứng và qua kiểm theo byte ("A statement without evidence does not exist"); nội dung ngoài ontology thành "review candidate" thay vì vào đồ thị tin cậy; "eval gates" chặn xuất bản nếu trượt, trừ khi ép. Đây là hình thức cách ly (quarantine) gần nhất tôi thấy, nhưng cho đồ thị tri thức chứ không phải quy tắc thực thi, và README không đưa số. [ĐỌC TOÀN VĂN, qua công cụ đọc] — [GitHub](https://github.com/tamnd/luatdo)
- KG: Zhang & Soh, "Extract, Define, Canonicalize" (EMNLP 2024): ba pha (trích mở, định nghĩa lược đồ, chuẩn hoá hậu kỳ); abstract không có số về lợi ích chuẩn hoá. [QUA TÓM TẮT] — [arXiv 2404.03868](https://arxiv.org/abs/2404.03868)
- Khảo sát "LLM-empowered knowledge graph construction: A survey" (Bian, arXiv 23/10/2025): trang abs chỉ nêu ba giai đoạn (kỹ thuật ontology, trích tri thức, hợp nhất); câu "pipeline fragmentation ... cumulative error propagation" mà đoạn tìm kiếm trích KHÔNG có trên trang tôi mở, nên không dùng làm trích dẫn. [QUA TÓM TẮT] — [arXiv 2510.20345](https://arxiv.org/abs/2510.20345)
- Hai bài KG khác (sửa vi phạm ontology hậu kỳ để giảm lời gọi LLM; ảnh hưởng của sai số cạnh lên phân tích đồ thị) chỉ thấy qua đoạn tìm kiếm, chưa mở. [CHƯA MỞ NGUỒN]
- Về dây chuyền tính cộng dồn: không tìm được bài đo "tỉ lệ đúng từng bước nhân lại thành tỉ lệ đúng cả chuỗi" cho trích luật (xem Gaps).

### Inferences
- [ĐỀ XUẤT] Đơn vị hình thức hoá nên là khoản/điểm nguyên tử, mỗi đơn vị có: span nguồn, hash khớp byte, danh sách vị từ lấy từ sổ đóng, một hoặc nhiều ca kiểm, trạng thái {chấp nhận, cách ly}. Đơn vị cách ly KHÔNG được vào bộ suy luận, và câu hỏi chạm đơn vị cách ly trả "không đủ căn cứ" thay vì rơi xuống "khác/không có quy tắc".
- [CHƯA ĐO] Chưa có bằng chứng định lượng rằng cách ly làm giảm lan truyền lỗi trong chuỗi trích luật; đây là thiết kế suy ra từ các mảnh rời (P2T provenance, Law&Order sửa cục bộ, luatdo từ chối).

### Gaps
- Không có số "đúng từng bước nhân thành đúng chuỗi" cho NL-sang-quy-tắc.
- Chưa mở được hai bài KG về lan truyền lỗi.

---

## 4. Hình thức hoá chọn lọc hay trì hoãn: chỉ làm điều khoản mà câu hỏi cần, bộ nhớ đệm, định tuyến theo loại điều khoản, tỉ lệ điều khoản hình thức hoá được

### Takeaway
Không tìm thấy bài hình thức hoá theo yêu cầu (query-time/on-demand) có đo; các hệ đã đo thường hình thức hoá trước. Bằng chứng gián tiếp: ở DeonticBench mô hình dịch luật và sự kiện mỗi lần ngay lúc hỏi và kết quả dao động mạnh giữa zero-shot và few-shot; và chưa tìm thấy số đo tỉ lệ điều khoản có thể thành quy tắc.

### Cited Findings
- Hình thức hoá TRƯỚC: Jurayj et al. "translating plain-text rules into formal logic programs up front" cải thiện hiệu năng và chi phí ước tính (AAAI 2026). [QUA TÓM TẮT]
- Hình thức hoá MỖI LẦN HỎI (gần với lazy nhưng không cache): DeonticBench cho mô hình dịch cả luật lẫn sự kiện thành Prolog cho từng ca; điểm dao động (o3 SARA Numeric: 44,4 zero-shot, 15,2 few-shot) và đa số lỗi ở tập khó là chọn sai quy tắc. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Định tuyến theo tín hiệu tất định: P2T "Clause mining (optional): Deterministic filters use deontic markers, exception cues, and similar signals to find candidate clauses", và "Testability tagging" (cờ cho biết quy tắc có oracle đạt/trượt khách quan không); ngoài ra "Paragraph-level spans worked best". Không có số riêng cho bước lọc. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Giới hạn kích thước: tài liệu AWS tối đa 50.000 ký tự, khuyên chia nhỏ rồi hợp nhất vào chính sách, mỗi chính sách một miền; khuyên "caching validation results for identical or similar queries". [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Chọn lọc "áp dụng được" thay vì "giống nghĩa": Sun, Xu, Li, "Beyond Similarity: Task-Aligned Retrieval for Language Models" (TAG; arXiv 27/5/2026): chuyển tài liệu nguồn thành quy tắc điều kiện-hành động có truy vết, chọn quy tắc áp dụng bằng "pairwise LLM judgments" (thuộc loại giám khảo LLM), giảm ngữ cảnh truy xuất tới 93%, gain tới 12,2% ở thiết lập lệch cao; thử trên viết lại NPOV, HumanEval/PEP 8, NBA (RuleArena), không phải luật. [QUA TÓM TẮT] — [arXiv 2605.27951](https://arxiv.org/abs/2605.27951)
- Phần luật nào mã hoá được: Catala phủ trọn 27 Điều trợ cấp gia đình Pháp nhưng chỉ khoảng 15% §121 Mỹ (ghi chú cũ). Báo cáo Beeck Center: chuyển chính sách sang mã tốt hơn "when prompts are detailed and the policy logic is simple" (ghi chú cũ). Thuật ngữ mở: Machina Pauliana của Boven, Behnke, Graus (JURIX 2026; arXiv 19/10/2026) biểu diễn thuật ngữ mở thành đầu vào boolean để thành phần thần kinh cấp, lõi Catala xử lý phần tất định; chia ra 100 bản án gán nhãn, 10 ca gán tay "handles most criteria reasonably ... struggles with the knowledge requirement". [QUA TÓM TẮT] — [arXiv 2610.26241](https://arxiv.org/abs/2610.26241)
- Hai kết quả ủng hộ việc để quy tắc có điều kiện/ngoại lệ và hiệu lực theo ngày cho phần tất định:
  - Ngoại lệ lồng nhau: LLM tiên phong tự đánh giá "UNLESS ... UNLESS" thất bại; engine SMT hơn (bài của hãng; xem mục 1). [QUA TÓM TẮT]
  - Hiệu lực theo thời gian: Huang, Zhou, Liu, Peng, Kong, Funakoshi, Xiao, Okumura, Cao, Zheng, "When Do LLMs Apply the Wrong Law? Diagnosing LLM Failures in Temporal Legal Reasoning" (arXiv 8/7/2026; v2 15/10/2026): TALD-Bench từ 51.956 bản án dân sự Trung Quốc quanh thời điểm Bộ luật Dân sự có hiệu lực; chín LLM; trên 70% với ca luật mới nhưng dưới 25% ca luật cũ; "Stronger general reasoning does not consistently improve TALD accuracy"; gợi ý về luật thời gian giúp tăng đáng kể. [QUA TÓM TẮT] — [arXiv 2608.14610](https://arxiv.org/abs/2608.14610)
- Một preprint nói năm mẫu cấu trúc đủ cho "phần lớn" điều khoản sau khi mã hoá nhiều quy định; chỉ thấy qua tóm tắt tìm kiếm, không có tỉ lệ. [CHƯA MỞ NGUỒN] (preprints.org 202504.2295)

### Inferences
- [ĐỀ XUẤT] Định tuyến nên đặt TRƯỚC LLM và dựa trên tín hiệu tất định (dấu hiệu điều kiện, ngưỡng số, ngày, "trừ trường hợp", tham chiếu Điều), như bước lọc của P2T; chỉ lớp "điều kiện/ngưỡng/ngoại lệ/hiệu lực" mới đưa vào hình thức hoá.
- [ĐỀ XUẤT] Hình thức hoá theo yêu cầu kèm cache theo khoá (hash span + phiên bản prompt + phiên bản sổ vị từ) là khả thi về kỹ thuật, nhưng DeonticBench cho thấy kết quả theo lần sinh không ổn định, nên chỉ nên cache đơn vị đã qua cổng máy, và không chạy lại lúc hỏi.
- [CHƯA ĐO] Không có tỉ lệ điều khoản hình thức hoá được của Bộ luật Lao động hay bộ luật tương đương; con số này phải do dự án tự đếm trên 220 Điều và văn bản hướng dẫn rồi ghi phạm vi quét.

### Gaps
- Không tìm thấy bài đo hình thức hoá trì hoãn/theo yêu cầu có đối chứng.
- Không tìm thấy thống kê tỉ lệ điều khoản có thể thành quy tắc cho bộ luật lao động/thuế.

---

## 5. Ngôn ngữ ít tài nguyên và tiếng Việt: công trình đã có, số liệu, đặc thù nghị định/thông tư, các ngôn ngữ tương tự

### Takeaway
Tiếng Việt có nhiều công việc về cấu trúc, tham chiếu, ontology và đồ thị, nhưng chưa tìm thấy công việc nào chuyển điều luật tiếng Việt thành quy tắc thực thi bằng LLM. Công trình gần nhất về logic là Nakamura et al. 2010 (xử lý liệt kê trước khi dịch sang dạng logic) và nhận diện "requisite/effectuation" (RRE). Công trình hiện đại gần nhất (luatdo, 2026) tập trung vào đồ thị có truy vết, không thực thi.

### Cited Findings

**Cấu trúc/tham chiếu/NER**
- Nakamura, Kimura, Pham, Nguyen, Shimazu, "Treatment of Legal Sentences Including Itemization Written in Japanese, English and Vietnamese: Towards Translation into Logical Forms", Journal of Natural Language Processing 17(3), 3_81-3_100, 2010: hệ dịch câu luật sang công thức logic sinh vị từ thừa khi gặp liệt kê và biểu thức tham chiếu; công trình mở rộng bộ xử lý (đã có cho luật Nhật) sang luật Việt Nam và US Code, so sánh cách viết liệt kê và lập các mẫu chung; "high accuracy" khi tạo câu độc lập từ điều có liệt kê (không có số trên trang). [QUA TÓM TẮT] — [J-STAGE](https://www.jstage.jst.go.jp/article/jnlp/17/3/17_3_3_81/_article)
- Nguyen, Nguyen, Tojo, Satoh, Shimazu, "Recurrent neural network-based models for recognizing requisite and effectuation parts in legal texts", Artificial Intelligence and Law 26(2), 2018 (metadata xác minh qua Crossref). Đoạn tìm kiếm nêu thêm một bài dùng CRF cho văn bản luật Việt (Nguyen Truong Son, Ho Bao Quoc, Nguyen Thi Phuong Duyen, Nguyen Le Minh) đạt precision 78,12% và recall 68,72% trên tập Luật Doanh nghiệp, và luận án của Truong-Son Nguyen (JAIST 2018) dùng Bi-LSTM-CRF; các số này chưa kiểm vì không mở được nguồn. [metadata QUA TÓM TẮT; số CRF: CHƯA MỞ NGUỒN] — [Crossref](https://api.crossref.org/works/10.1007%2FS10506-018-9225-1)
- Trích tham chiếu: bài "Joint Reference and Relation Extraction from Legal Documents with Enhanced Decoder Input" đăng Cybernetics and Information Technologies 23(2), 72-86, 2023, nêu tập 61.446 tham chiếu và F1 99,4% (theo đoạn tìm kiếm; PDF tải được nhưng nén không đọc được, Crossref trả 429 nên chưa xác minh tác giả và số liệu); bài "Reference Extraction from Vietnamese Legal Documents" (SoICT 2019) đạt 95,35% F1 trên hơn 11 nghìn câu theo đoạn tìm kiếm (dblp chặn truy cập). [CHƯA MỞ NGUỒN cả hai] — [CIT 2023 PDF](https://cit.iict.bas.bg/CIT-2023/v-23-2/10341-Volume23_Issue_2-05_paper.pdf)
- La, Tran, Du, Dang, Phung, Tran, "PAP_NER: A large-scale Vietnamese administrative named entity recognition corpus and hybrid deep learning architecture", PLOS ONE 21(7), 2026: 162.801 câu, 205.807 thực thể, 5 loại (Agency, Legal Document, Object, Datetime, Quantity), κ = 0,85; PhoBERT-CRF đạt 97,95% Micro F1; CRF tăng +0,96% ở loại Legal Document. [QUA TÓM TẮT] — [EconPapers](https://econpapers.repec.org/RePEc:plo:pone00:0353166)

**Ontology / đồ thị tri thức**
- Nguyen, Nguyen-Thi, Nguyen-Dinh, "ViLO: A Core Ontology of Vietnamese Legal Documents", Vietnam Journal of Computer Science 9(3), 297-312, 2022: ontology lõi cho thể chế chính trị và loại/cấu trúc văn bản pháp luật; NeOn, đánh giá FOCA; không mô hình hoá nội dung điều luật thành quy tắc. [QUA TÓM TẮT, qua Crossref] — [Crossref](https://api.crossref.org/works/10.1142/S2196888822500178)
- Nguyen, Pham, Ngo, Huynh, Nguyen, Machado, "Intelligent search system for resume and labor law", PeerJ Computer Science 10, e1786, 2024: ontology kỹ năng việc làm và ontology văn bản luật lao động hợp thành một cơ sở tri thức, dùng để tìm kiếm; ví dụ truy vấn về trợ cấp thất nghiệp và y tế. Chỉ ghi metadata và phương pháp; không mở phần có cặp hỏi/đáp. [QUA TÓM TẮT] — [PeerJ](https://peerj.com/articles/cs-1786)
- Vuong, Hoang, Nguyen, Nguyen, Nguyen, "Constructing a Knowledge Graph for Vietnamese Legal Cases with Heterogeneous Graphs" (arXiv 16/9/2023; trình bày tại ISAILD@KSE 2023): thu thập hồ sơ vụ án và luật liên quan, trích thực thể (toà, vụ án, lĩnh vực, luật) và quan hệ, dựng đồ thị dị thể; luật là thực thể bậc nhất nối với vụ án; không có quy tắc. [QUA TÓM TẮT] — [arXiv 2309.09069](https://arxiv.org/abs/2309.09069)
- Bui & Quan Tran Minh, "Vietnamese Legal Ontology: Every legal answer, traced to the article that grounds it" (arXiv 8/11/2026, cs.CL; preprint chưa bình duyệt): áp dụng năm giai đoạn Auto Ontology của NVIDIA (Discover, Ground, Validate, Expose, Learn) trên bốn bộ dữ liệu mở (không nêu tên trên trang tóm tắt), cho đồ thị khoảng 11,5 triệu nút và 16,0 triệu cạnh, mỗi nút/cạnh ghi nguồn và phương pháp, báo không có khoá trùng, cạnh treo, vi phạm lược đồ. Trong 67.868 điều khoản được trích dẫn, 61.487 (khoảng 91%) phân giải về một phiên bản luật có ngày; 51.694 phân giải đến Điều/khoản/điểm đã phân tích; 19.012 xác nhận khớp nguyên văn. Điểm quan trọng: "trích dẫn tiếng Việt là văn bản tự do, thường bỏ tên bộ luật hoặc phiên bản"; hình thức hoá chỉ ở mức cấu trúc (đồ thị có kiểu), không có lớp quy tắc hay suy luận. Chỉ ghi metadata và phương pháp. [QUA TÓM TẮT] — [arXiv 2611.11426](https://arxiv.org/abs/2611.11426)
- luatdo (xem mục 2 và 3): trích văn bản luật Việt, phân tích Điều/khoản/điểm bằng quy tắc không dùng mô hình, định danh ổn định, liên kết sửa đổi; tầng ngữ nghĩa (quy phạm, thuật ngữ định nghĩa, quan hệ, sự kiện, phiên bản thời gian) bằng LLM dưới ontology đóng; xuất Neo4j, Parquet, RDF hoặc LegalRuleML. Số trong README: 306 luật gốc (UTS_VLC), khoảng 171.000 văn bản (th1nhng0), còn khoảng 128.000 sau phân tích; 26 câu hỏi năng lực; bộ vàng 200 điều khoản định nghĩa tự gán nhãn. Một người hiển thị "tamnd", không phải bài bình duyệt; phần README sau ~100k ký tự chưa đọc. [ĐỌC TOÀN VĂN, qua công cụ đọc] — [GitHub](https://github.com/tamnd/luatdo)
- Nguyen & Nguyen, "Structure and Lineage Evidence for Vietnamese Statutory Article Retrieval on DRiLL" (arXiv 6/11/2026; nhận SOICT 2026): kết hợp bằng chứng nhận dạng điều khoản và hình thức cục bộ, "same-law support", và bằng chứng trích dẫn/"lineage"; trang không định nghĩa "lineage", đoán là liên kết điều khoản với bản sửa đổi/hợp nhất. Chỉ ghi metadata và phương pháp. [QUA TÓM TẮT] — [arXiv 2611.09200](https://arxiv.org/abs/2611.09200)

**Hiện tượng đặc thù văn bản Việt (đã có nguồn)**
- Liệt kê và tham chiếu làm sinh vị từ thừa khi dịch sang logic (Nakamura 2010). [QUA TÓM TẮT]
- Trích dẫn tự do, thiếu tên văn bản/phiên bản; khoảng 9% điều khoản trích dẫn không phân giải được về phiên bản có ngày (Bui & Tran 2026). [QUA TÓM TẮT]
- Sửa đổi/hợp nhất và "lineage" là nguồn bằng chứng truy hồi (DRiLL). [QUA TÓM TẮT]
- Đặc thù nghị định/thông tư (uỷ quyền từ luật gốc, quy định chi tiết, thay thế): KHÔNG tìm thấy nguồn nghiên cứu nào nói riêng; luatdo nêu liên kết sửa đổi và phiên bản thời gian nhưng chưa có phần đọc được về uỷ quyền.

**Ngôn ngữ tương tự**
- Nhật: PROLEG (Satoh) và JAIST: Zin et al. 2026 đưa LLM vào PROLEG cho GDPR (EU, không phải luật Nhật); Nakamura 2010 và RRE là nền cho cả Nhật lẫn Việt. [QUA TÓM TẮT / ĐỌC TOÀN VĂN như trên]
- Trung Quốc: L4L (luật hình sự; abstract không số), TALD-Bench (51.956 bản án dân sự, hiệu lực theo thời điểm Bộ luật Dân sự). [QUA TÓM TẮT]
- Hàn Quốc, Indonesia: không tìm thấy công trình hình thức hoá điều luật (xem "Chưa ai làm").

### Inferences
- [ĐỀ XUẤT] Mô hình "tầng cấu trúc bằng quy tắc thuần, tầng ngữ nghĩa bằng LLM dưới ontology đóng, mọi phát biểu có span khớp byte" của luatdo trùng với hướng chọn lọc của dự án và là mô hình tham chiếu gần nhất bằng tiếng Việt, nhưng chưa có số độ đúng công bố và là sản phẩm cá nhân.
- [ĐỀ XUẤT] Với hiệu lực theo ngày, cần phân giải tham chiếu về "phiên bản có ngày" (Bui & Tran) trước khi hình thức hoá; con số 91% là cận trên của việc tự động hoá bước này trong bốn bộ mở, không phải trên Bộ luật Lao động.
- [CHƯA ĐO] Chưa có bài đo LLM dịch điều khoản tiếng Việt thành logic.

### Gaps
- CIT 2023 và SoICT 2019: chưa xác minh tác giả, nhóm tập dữ liệu "5.031 văn bản".
- Bài CRF tiếng Việt (78,12/68,72) và luận án JAIST: chưa mở nguồn.
- Chưa đọc phần thân của ViLO, PeerJ 2024, Bui & Tran, DRiLL.

---

## 6. Các LLM mạnh 2025-2026 đã đủ để hình thức hoá toàn bộ chưa?

### Takeaway
Chưa. Các mô hình mới nhất hơn hẳn đời cũ ở nhiều chỗ (o1 so với GPT-4o ở hợp đồng bảo hiểm, ghi chú cũ), nhưng các phép đo nghiêm ngặt nhất cho thấy lỗi chọn quy tắc/ngoại lệ còn lớn, kết quả không ổn định giữa mô hình và giữa các lần chạy, và con số cao chỉ xuất hiện khi có oracle bên ngoài.

### Cited Findings
- DeonticBench (4/2026; GPT-5.1/5.2, o3, Sonnet 4.5...): tốt nhất ở tập khó 44,4% SARA Numeric; Prolog không luôn hơn trả lời trực tiếp (Airline: o3 trực tiếp 37,8 so với Prolog zero-shot 18,5; USCIS-AAO: GPT-5.1 trực tiếp 71,5 so zero-shot 65,9); few-shot nhảy từ 18,5 lên 90,8 cho Airline nhưng tụt từ 44,4 xuống 15,2 cho SARA Numeric. [ĐỌC TOÀN VĂN, qua công cụ đọc] (hard set dựng từ các ca mô hình tiên phong làm sai, nên số thấp hơn mức trung bình)
- Horner et al.: F1 tương ứng đầy đủ tốt nhất 0,74 với o3 + refinement trên một đoạn luật 52 quy tắc. [ĐỌC TOÀN VĂN, qua công cụ đọc]
- Vernie & Grabmair: chín LLM tiên phong cho các bản hình thức hoá bất đồng về hành vi, và bất đồng ấy không dự báo được từ khác biệt cấu trúc. [QUA TÓM TẮT]
- Simpson et al.: GPT-5.4 tự đánh giá quy tắc đổi từ 96,6% lên 100% giữa 3 và 4/2026 với cùng lời nhắc; ba cấu hình tiên phong còn lại hỏng cùng một ca "coverage gap"; bài là của hãng bán engine. [QUA TÓM TẮT]
- Kordjamshidi et al.: nhiễm dữ liệu có thể thổi phồng điểm trên luật thuế. [QUA TÓM TẮT]
- Huang et al.: chín LLM thiên về luật mới, dưới 25% ở ca luật cũ. [QUA TÓM TẮT]
- Wang et al. (ICML 2026): lời nhắc tường minh không khắc phục việc hình thức hoá không khôi phục được giả định cần thiết. [QUA TÓM TẮT]
- Law&Order (10/2026): 100% trên 51 tờ khai khi có oracle người viết và sửa cục bộ so với 66% của LLM đơn thuần. [QUA TÓM TẮT]

### Inferences
- [ĐỀ XUẤT] Độ chính xác đủ cao chỉ đạt ở nơi có chuẩn kiểm độc lập (tờ khai chuẩn, test do người viết); với điều khoản tự do không có oracle thì chưa có bằng chứng rằng hình thức hoá toàn bộ là thực tế. Điều này ủng hộ lớp chọn lọc (chỉ điều kiện/ngưỡng/ngoại lệ/hiệu lực) có test người viết kèm theo.
- [CHƯA ĐO] Không có số cho mô hình 2025-2026 trên luật Việt Nam hay luật lao động.

### Gaps
- Chưa có thông tin về Claude Opus/Sonnet đời mới trên các tập này ngoài Sonnet 4.5 trong DeonticBench và hai mô hình trong Amrollahi (không có số).

---

## Chưa ai làm

Mỗi mục là "[CHƯA TÌM THẤY]": nghĩa là các truy vấn dưới đây không cho kết quả phù hợp, KHÔNG phải bằng chứng rằng chưa có ai làm.

1. Cách ly (quarantine) đơn vị quy tắc lỗi và định vị lỗi trong chuỗi NL-sang-quy-tắc, có đo hiệu quả chống lan truyền: [CHƯA TÌM THẤY]. Truy vấn: "LLM extraction of rules from regulations Prolog error propagation verification test generation 2025 arXiv"; "LLM-generated rules quarantine invalid rules per-rule validation provenance source span legal norm extraction pipeline"; "LLM knowledge graph construction pipeline error propagation cascading errors extraction canonicalization evaluation". Gần nhất: Law&Order (sửa cục bộ), Amrollahi et al. (chẩn đoán theo giai đoạn), P2T (truy vết span), luatdo (từ chối + review candidate), đều chưa đo hiệu quả cách ly. Hai bài KG về lan truyền lỗi chưa mở được.
2. Hình thức hoá nghị định/thông tư có quan hệ uỷ quyền với luật gốc (điều nào của luật giao, nghị định quy định chi tiết, ngưỡng ở văn bản nào): [CHƯA TÌM THẤY]. Truy vấn: "delegated legislation implementing regulations rules as code formalisation cross-references parent act LLM" (chỉ cho thấy RaC có phạm vi gồm văn bản dưới luật và khó khăn tham chiếu chéo, không phải bài hình thức hoá uỷ quyền); "Vietnamese legal document structure parsing named entity recognition relation extraction legal text dataset".
3. Hình thức hoá điều luật tiếng Việt thành logic/quy tắc thực thi (Prolog/ASP/Catala/DSL) bằng LLM: [CHƯA TÌM THẤY]. Truy vấn: "Vietnamese statute legal rules logic formalization Prolog OR logic programming Vietnamese law"; "Vietnamese legal knowledge graph ontology construction labor law". Chỉ thấy Nakamura et al. 2010 (tiền xử lý liệt kê hướng tới dạng logic, không dùng LLM), RRE, và các ontology/đồ thị (ViLO, PeerJ 2024, Vuong 2023, Bui & Tran 2026, luatdo) không có lớp suy luận.
4. Tỉ lệ điều khoản của một bộ luật lao động/thuế có thể thành quy tắc, đo bằng đếm: [CHƯA TÌM THẤY]. Truy vấn: "proportion of statute provisions expressible as executable rules rules as code coverage deontic classification provisions distribution".
5. Hình thức hoá theo yêu cầu (query-time/on-demand) có bộ nhớ đệm, so với hình thức hoá trước: [CHƯA TÌM THẤY]. Truy vấn: "on-demand query-time formalization retrieve statute then translate to Prolog LLM legal question answering".
6. Hình thức hoá điều luật Hàn Quốc hoặc Indonesia bằng LLM: [CHƯA TÌM THẤY]. Truy vấn: "Chinese OR Korean statute formalization LLM logic program rules extraction legal provisions first-order logic" (không có kết quả Hàn Quốc; Indonesia chưa tra riêng, nên cần tra thêm trước khi kết luận).
7. Đo riêng lợi ích của sổ khái niệm/vị từ kiểm soát trên luật: [CHƯA TÌM THẤY]. Truy vấn: "predicate drift controlled vocabulary LLM logic translation legal rules consistent predicates canonical lexicon" (MenTaL là suy luận logic chung, luatdo không có số).
8. Zelkova (AWS), FLINT (Hà Lan), LegalRuleML sinh từ LLM: [CHƯA TÌM THẤY] bài phù hợp trong các lượt tra này (chưa chạy truy vấn riêng cho ba mục này; luatdo có xuất LegalRuleML nhưng README đọc được không nêu số). Không dựa vào chúng cho đến khi tra riêng.
9. Phép đo bất đồng giữa nhiều lần sinh quy tắc cho luật (multi-sample agreement) với kết luận về lợi ích phát hiện lỗi: [CHƯA TÌM THẤY] ngoài Vernie & Grabmair (chỉ mức abstract).

## Nguồn tôi KHÔNG dùng làm căn cứ (để người viết báo cáo tránh)
- Các số trong đoạn tìm kiếm mà trang gốc không xác nhận: "faithfulness 0,85" gán cho 2605.27951 (abstract nói về Task-Aligned Retrieval, không có bước đó); câu "pipeline fragmentation" gán cho khảo sát 2510.20345; số Z3/"vượt o4-mini" của L4L; số "88,8% Catala hợp cú pháp" ở ghi chú cũ vẫn chưa xác minh.
- Chưa mở: NL2UNIFOL, Loconte et al. về sửa ontology hậu kỳ, Cai & O'Connor về sai số cạnh KG, Formal-LLM (Li, Hua, Wang, Zhu, Zhang; arXiv 2402.00798, đoạn tìm kiếm nêu ">50%"; không liên quan trực tiếp tới luật nên không đưa vào kết luận).
