# Rules as Code và chuyển văn bản luật thành quy tắc thực thi có hỗ trợ LLM: bằng chứng về độ phủ và độ chính xác

Ngày tra: 2026-12-06. Phạm vi: chỉ trang tóm tắt (abstract) và các trang HTML đọc được. Nhiều PDF không trích được văn bản (WebFetch trả về luồng nén), nên phần thân của một số bài chưa đọc; mọi chỗ đó ghi "chưa xác minh". Trích dẫn nguyên văn bằng tiếng Anh nằm trong ngoặc kép. Không tra bộ dữ liệu hỏi/đáp pháp luật, đề thi, trang tư vấn.

Quy ước nhãn: [ĐÃ ĐỌC] = đọc đúng trang/abstract/HTML được trích; [TÓM TẮT TÌM KIẾM] = chỉ thấy qua đoạn tóm tắt của công cụ tìm kiếm, cần kiểm lại trước khi dựa vào.

---

## 1. Các dự án mã hoá luật (Catala, OpenFisca, Blawx, LE/LPS, s(CASP), RaC của chính phủ): phủ bao nhiêu, tốn bao nhiêu công, kiểm bằng gì, phần nào cưỡng lại việc mã hoá

### Takeaway
Các dự án mã hoá thành công đều có phạm vi hẹp và "thuật toán trá hình" (tính thuế, trợ cấp, hạn chót): Catala phủ trọn 6 phạm vi của trợ cấp gia đình Pháp (27 điều) nhưng mới ~15% một điều khoản thuế Mỹ (§121, ~350 dòng). Chưa tìm thấy số giờ công cụ thể ở bất kỳ dự án nào; phần "mở" (open texture, thẩm quyền toà án) luôn được đẩy ra làm đầu vào do người dùng/toà quyết.

### Cited Findings
**Catala (Merigoux, Chataing, Protzenko, ICFP 2021)**
- Mục tiêu và nền tảng: "a new programming language that we specifically designed to allow a straightforward" (dịch luật có cấu trúc quy tắc chung + ngoại lệ thành chương trình); dùng prioritized default logic; đã chứng minh tính đúng đắn của các bước biên dịch lõi bằng F* (~3.500 dòng chứng minh). [ĐÃ ĐỌC] — [arXiv 2103.03198 abs](https://arxiv.org/abs/2103.03198v2); bản đầy đủ qua [ar5iv](https://ar5iv.labs.arxiv.org/html/2103.03198)
- Số liệu phạm vi: về trợ cấp gia đình Pháp, "six scopes, with 63 context variables and 83 definitions and rules, citing 27 articles of the Social Security Code" (trích theo diễn đạt của công cụ đọc, không phải nguyên văn tuyệt đối; chương trình ~1.500 dòng). [ĐÃ ĐỌC, qua tóm tắt công cụ] — [ar5iv, phần 5-6](https://ar5iv.labs.arxiv.org/html/2103.03198)
- US tax §121: chỉ ~15% điều khoản (đoạn (a) đến (b)(4)) được hình thức hoá, khoảng 350 dòng; phần còn lại được mô tả là "long tail of special cases" và để lại làm việc tương lai. [ĐÃ ĐỌC, qua tóm tắt công cụ] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2103.03198)
- Cách kiểm: so kết quả với bộ mô phỏng chính thức của nhà nước; ca "trẻ do dịch vụ xã hội giám hộ" không so được vì mô phỏng chính thức không phủ. So với mã Python OpenFisca (365 dòng) tìm ra lỗi: OpenFisca bỏ sót ngoại lệ trần thu nhập ở lãnh thổ hải ngoại, đã được sửa sau khi báo. Đây là kiểm chéo giữa hai bản cài đặt, không phải bộ test do luật sư viết. [ĐÃ ĐỌC, qua tóm tắt công cụ] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2103.03198)
- Nghiên cứu người dùng: 18 sinh viên luật không biết lập trình; chỉ 2 trong 7 sinh viên trả lời "Yes" ở câu hỏi chứng nhận cuối phát hiện lỗi cài sẵn (⩽ đổi thành ⩾); chính tác giả nói nó "lacks the rigor of a scientific study". [ĐÃ ĐỌC, qua tóm tắt công cụ] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2103.03198)
- Thiết kế ngoại lệ: ngoại lệ có thể có ngoại lệ (cây định nghĩa), "only one single definition should be applicable at a time"; nếu nhiều định nghĩa cùng áp dụng mà không có thứ tự ưu tiên thì thực thi lỗi. Ngôn ngữ cố ý không Turing-complete (luật không có đệ quy tổng quát). [ĐÃ ĐỌC, qua tóm tắt công cụ] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2103.03198)
- Dùng thực tế: Catala được liệt kê "awesome" bởi chương trình mã nguồn mở của cơ quan số Pháp (12/2023) và DGFiP dùng; [TÓM TẮT TÌM KIẾM] — [Northwestern Law](https://news.law.northwestern.edu/news/sarah-lawsky-worked-on-a-tax-law-code-that-the-french-government-deemed-officially-awesome/), [EU OSS catalogue](https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions/catala). Lưu ý: việc DGFiP chuyển sang production là với Mlang (không phải Catala): "The DGFiP is now officially transitioning to Mlang for their production system" (qua tóm tắt tìm kiếm) — [Microsoft Research / HAL, A Modern Compiler for the French Tax Code](https://www.microsoft.com/en-us/research/?p=725464). Cũng theo tóm tắt tìm kiếm, mã thuế thu nhập của DGFiP vào cỡ ~100k dòng M (số từ slide, không phải kết quả kiểm chứng). [TÓM TẮT TÌM KIẾM]

**OpenFisca / Mes Aides (Pháp)**
- Simulator gốc phủ "28 benefits programs"; nay mesdroitssociaux.gouv.fr phủ "almost 60 different benefits"; 1jeune1solution.gouv.fr hơn 500. Đội "on average two full-time staff". Bài không mô tả phương pháp kiểm thử chính thức. Có tranh chấp liên cơ quan về việc ai được tính trợ cấp. [ĐÃ ĐỌC] — [Digital Government Hub, Mes Aides](https://digitalgovernmenthub.org/publications/mes-aides/)
- Số chi phí bảo trì: chưa xác minh (chỉ thấy một wiki không có nguồn).

**RaC của chính phủ NZ/NSW**
- NZ: sprint khám phá 3 tuần thử trên Rates Rebates Act (1973) và Holidays Act (2003); một phát hiện được báo là luật có thẩm quyền tuỳ nghi (discretionary) cũng mã hoá được, không phức tạp hơn nhiều so với luật mô tả. [TÓM TẮT TÌM KIẾM; chưa đọc báo cáo gốc, trang digital.govt.nz trả về rỗng] — [digital.govt.nz Better Rules discovery report](https://www.digital.govt.nz/showcase/better-rules-for-government-discovery-report/), [OECD OPSI](https://oecd-opsi.org/innovations/better-rules-better-outcomes/)
- NSW: sprint 4 tuần, thử OpenFisca trên các khoản hoàn tiền Cost of Living; sau đó chuyển sang bộ "toolkit" cho cơ quan tự mã hoá. [TÓM TẮT TÌM KIẾM] — [digital.nsw RaC test-learn-repeat](https://www.digital.nsw.gov.au/article/rules-as-code-test-learn-repeat)
- Chưa đọc được báo cáo OECD *Cracking the Code* (HTTP 403). Không có số giờ công/độ phủ theo phần trăm luật từ chương trình NZ/NSW trong tay.

**Blawx / s(CASP) / Logical English**
- Blawx: giao diện web khối (Blockly) cho s(CASP) để mã hoá luật và hợp đồng; ví dụ công khai chủ yếu là Rock Paper Scissors Act và Rule 34 (Singapore Legal Profession Conduct Rules, bản SWISH). Không tìm thấy số đo độ phủ/độ chính xác. [TÓM TẮT TÌM KIẾM] — [ProLaLa 2023 Blawx](https://popl23.sigplan.org/details/prolala-2023-papers/12/Blawx-User-friendly-Goal-Directed-Answer-Set-Programming-for-Rules-as-Code)
- Logical English (Kowalski, Sartor...): ngôn ngữ tự nhiên có kiểm soát dịch ra Prolog/ASP, dùng cho đoạn luật EU/Ý (CrossJustice), có bản chạy trên s(CASP). Đây là mô tả của chính các tác giả; không tìm thấy số đo độ phủ. [TÓM TẮT TÌM KIẾM] — [Kowalski, Logical English CNL2021](https://www.doc.ic.ac.uk/~rak/papers/Logical%20English%20at%20CNL2021.pdf), [CEUR Vol-3193 paper5GDE](https://ceur-ws.org/Vol-3193/paper5GDE.pdf)

**Phần cưỡng lại việc mã hoá**
- Tiền lệ British Nationality Act (Sergot et al. 1986): "It was not intended as a production system, nor as a complete representation of the 1981 Act"; Đạo luật được chọn vì "relatively self-contained, and free, for the most part, of many complicating factors"; "the act was free of the complicating influence of case law"; hệ thống "requires input from the end-user regarding 'vague concepts'"; "The meaning of concepts can only be authoritatively decided by the courts or relevant tribunals". Họ cũng nói "we have not addressed the broad and much more difficult problem of simulating legal reasoning". [ĐÃ ĐỌC, qua trang tóm tắt có trích] — [Cohubicol typology, BNA](https://publications.cohubicol.com/typology/british-nationality-act-sergot-et-al-1986/)
- Phê phán lý thuyết (open texture là "tính năng"): [TÓM TẮT TÌM KIẾM] — [Specification languages for computational laws versus basic legal principles](https://arxiv.org/html/2503.09129v1) (chưa đọc thân bài).
- Khác: Catala đòi một định nghĩa áp dụng tại một thời điểm; luật có xung đột ưu tiên không rõ thì phải do người mã hoá quyết (xem ở trên).

### Inferences
- Kết quả "phủ đầy đủ" trong tài liệu luôn là một phép tính hữu hạn (thuế, trợ cấp); chưa thấy ví dụ mã hoá cả một bộ luật tổng quát. Với một bộ luật lao động có nhiều tiêu chuẩn mở ("hợp lý", "chính đáng"), cần chấp nhận phủ từng phần và đánh dấu rõ phần ngoài phạm vi.
- Kiểm chéo giữa hai bản mã hoá độc lập (Catala với OpenFisca) tìm ra lỗi thật; đó là kỹ thuật kiểm tất định hợp với K5.

### Gaps
- Số giờ công/người-tháng để mã hoá một điều luật: không tìm thấy nguồn.
- Báo cáo NZ/NSW gốc và *Cracking the Code*: chưa đọc được; số liệu về "phần trăm luật mã hoá được" của chương trình RaC: không có.
- Bộ test do luật sư viết cho Catala/OpenFisca: chỉ có đối chiếu với mô phỏng chính thức; chưa thấy mô tả bộ test quy mô.
- Blawx, LE, s(CASP): không có số đo độc lập về độ chính xác.

---

## 2. Mã hoá có hỗ trợ LLM 2023-2026 (Catala/Prolog/Python): độ đúng so với bản người viết, vòng sửa theo test, kiểu lỗi

### Takeaway
LLM sinh được mã biên dịch được và đôi khi đúng, nhưng độ đúng ngữ nghĩa thấp và không ổn định; lỗi chính là chọn sai quy tắc, bỏ ngoại lệ/điều kiện, và tham chiếu chéo, không phải lỗi cú pháp. Mọi bài đo đều nhỏ; có nguy cơ vòng tròn khi dùng test do LLM sinh hoặc LLM làm giám khảo.

### Cited Findings
- Catala từ văn bản luật (NLLP 2025, Lorenzo, Pietromatera, Holzenberger): xây benchmark sinh mã Catala từ luật, kèm tập huấn luyện để fine-tune và khung đánh giá mở rộng các độ đo sinh mã; kết quả few-shot và fine-tune "suggest the feasibility of automating legal code generation". Con số cụ thể chưa xác minh (PDF không đọc được). Tóm tắt tìm kiếm nói 88,8% mã Catala hợp cú pháp với GPT-4.1 few-shot trên luật thuế Pháp, nhưng nguồn là bài khác, chưa kiểm. [ĐÃ ĐỌC abstract] — [ACL Anthology 2025.nllp-1.4](https://aclanthology.org/2025.nllp-1.4/)
- Estep và Vikram (ProLaLa 2024): "documentation and various prompting strategies can improve the compilation rate" nhưng "we observe many difficulties with reasoning about the tax code, whose meaning is highly contextual". [ĐÃ ĐỌC] — [SPLASH ProLaLa 2024](https://2024.splashcon.org/details/prolala-2024-papers/4/Large-Language-Models-for-Executable-Tax-Code-Generation)
- DeonticBench (Dou, ... Holzenberger, Van Durme; 2026): "a benchmark of 6,232 tasks across U.S. federal taxes, airline baggage policies..."; kích thước tập khó: SARA Numeric 100 (35 khó), SARA Binary 276 (30), Airline 300 (80), Housing 5.314 (78), USCIS-AAO 242 (28). "best hard-subset performance reaches only 44.4% on SARA Numeric and 46.6 macro-F1 on Housing"; "current RL methods still fail to solve these tasks reliably". Với o3: SARA Numeric 33,5 (trực tiếp) / 44,4 (Prolog zero-shot) / 15,2 (Prolog few-shot); Airline 37,8 / 18,5 / 90,8; Housing 20,8 / 39,6 / 43,0. Lỗi: chọn sai quy tắc chiếm 96,8% lỗi Housing few-shot và 77,3% lỗi USCIS-AAO zero-shot; lỗi cài đặt cấp thấp chỉ 6-7%. Mô hình Prolog bỏ trả lời (mã không chạy) nhiều hơn, còn trực tiếp thì ít bỏ hơn. Few-shot có thể làm tệ hơn zero-shot (15,2 so 44,4). Tác giả công bố chương trình Prolog tham chiếu từng ca (tức có gold do người). [ĐÃ ĐỌC abstract + HTML phần đầu] — [arXiv 2604.04443](https://arxiv.org/abs/2604.04443), [HTML](https://arxiv.org/html/2604.04443)
- Tax law, Reasoners or Translators? (2026): "performance can be inflated by contamination"; so LLM đơn khối với hệ lai "that translate statutory text into formal representations and delegate inference to symbolic solvers"; kết luận hệ lai "more reliable and robust... improved generalization to unobserved situations". Số liệu chưa xác minh. [ĐÃ ĐỌC abstract] — [arXiv 2605.16052](https://arxiv.org/abs/2605.16052)
- IRC §121 sang Prolog (2025): GPT-4o dịch §121 ra Prolog rồi tinh chỉnh trong SWISH; phát hiện mâu thuẫn luật chỉ ở 1/3 chiến lược (33%); "natural-language prompting achieved 100 percent rule coverage, while Prolog-augmented prompting achieved 66 percent"; bản Prolog "deterministic and reproducible". Cỡ mẫu rất nhỏ (3 chiến lược); GPT-5 dùng để tinh chỉnh (tức LLM phản biện LLM). [ĐÃ ĐỌC abstract] — [arXiv 2511.11954](https://arxiv.org/abs/2511.11954)
- Hợp đồng bảo hiểm sang Prolog (2024-25): "while GPT-4o fails to encode a simple health insurance contract into logical code, the recently released OpenAI o1-preview model succeeds". Bản HTML: 9 yêu cầu bồi thường; LLM trực tiếp 0,78 (o1-preview 0,88); Prolog không hướng dẫn thường tệ hơn trực tiếp ("All these models performed worse than their vanilla versions", Llama-3.1-405B 0,41); Prolog có hướng dẫn (khung sự kiện nền định sẵn) cho GPT-4o và o1 "100% accuracy". Trên Cardinal Care: o1 0,95 (ART) và 0,87 (CI), GPT-4o 0,56 và 0,37. Lỗi: bỏ điều kiện 6 tháng, coi ngoại trừ là hội thay vì tuyển ("treated exclusions as conjunctive conditions"), tham chiếu quy tắc không tồn tại, thiếu ngoặc. Tác giả: "only a narrow set of policies, questions, and answers". [ĐÃ ĐỌC] — [arXiv 2410.09904](https://arxiv.org/abs/2410.09904), [arXiv 2502.17638 HTML](https://arxiv.org/html/2502.17638v1)
- Luật thông báo rò rỉ dữ liệu của 13 bang Mỹ sang Python (arXiv 2507.02846): kiểm bằng unit test (21 ca mỗi điều khoản, ở chỗ khác ghi 22, mâu thuẫn trong nguồn); "pass approximately 89.4% of test cases" (độ chính xác/độ phủ 82,2/88,7); pass@3 ~56,7% (dev) và 62,1% (test); baseline JSON 31,2%; lỗi: thiếu đối tượng tham chiếu, bỏ mệnh đề phụ chứa điều kiện/ngoại lệ, "references and conditional clauses showed comparatively higher error rates". Lưu ý bộ test và gold do chính nhóm viết. [ĐÃ ĐỌC HTML] — [arXiv 2507.02846](https://arxiv.org/html/2507.02846v1)
- Beeck Center (Georgetown, 3/2025), 4 thí nghiệm về trợ cấp (SNAP/Medicaid): "LLMs achieve better policy-to-code conversion when prompts are detailed and the policy logic is simple"; "Humans must be in the loop to review outputs from LLMs"; "Current web-based chatbots have mixed results, often risking incorrect information presented in a confident tone". Trang tóm tắt không có số; chưa đọc báo cáo đầy đủ. [ĐÃ ĐỌC] — [Beeck Center](https://beeckcenter.georgetown.edu/the-digital-benefits-network-and-massive-data-institute-experiment-with-ai-to-translate-public-benefits-policies-into-software-code/)
- Policy-to-Tests (arXiv 2512.04408): LLM biến chính sách AI thành DSL quy tắc; "closely match strong human baselines on span-level and rule-level metrics"; tác động hạ nguồn được đánh giá bằng giám khảo LLM (vi phạm K5 nếu dùng làm số chính). [ĐÃ ĐỌC abstract] — [arXiv 2512.04408](https://arxiv.org/abs/2512.04408)
- Vòng sửa dựa test: Logic-LM có "self-refinement module, which utilizes the symbolic solver's error messages to revise symbolic formalizations" (xem mục 3). Với luật, chưa tìm thấy bài đo riêng "vòng sửa theo test do luật sư viết" cho Catala/OpenFisca; tóm tắt tìm kiếm nhắc một bài multi-agent sinh phần mềm thuế có nêu "test oracle problem" (PDF không đọc được: chưa xác minh) — [NSF PAR 10649852](https://par.nsf.gov/servlets/purl/10649852).
- Rủi ro vòng tròn: các bài trên tự viết gold hoặc test (2507.02846, hợp đồng bảo hiểm 9 ca), dùng LLM đời mới để tinh chỉnh (2511.11954), hoặc giám khảo LLM (2512.04408); và nhiễm dữ liệu huấn luyện làm số bị thổi phồng (2605.16052).

### Inferences
- Dạng lỗi chiếm đa số là lỗi ngữ nghĩa (chọn sai quy tắc, bỏ điều kiện/ngoại lệ), mà trình biên dịch/solver không bắt được; chỉ test độc lập hoặc kiểm chéo giữa hai bản mã hoá mới bắt. Cổng "mã chạy được" là cần nhưng chưa đủ.
- Few-shot không ổn định (DeonticBench), nên đo bằng nhiều lần chạy và nhiều mô hình, không dựa một cấu hình.

### Gaps
- Số Catala của NLLP 2025 (bao nhiêu % đúng ngữ nghĩa so với người viết): chưa xác minh.
- Không tìm thấy bài đo LLM sinh DMN hay OpenFisca với độ đúng so mã người; không có bài về building codes/GDPR đọc được đầy đủ.
- Chưa có kết quả lặp theo test do luật sư viết.

---

## 3. Thiết kế lai: LLM dịch câu hỏi/văn bản, bộ máy ký hiệu phân xử, so với LLM trả lời trực tiếp

### Takeaway
Trên bài suy luận logic chung, LLM-làm-bộ-phân-tích-cú-pháp cộng bộ giải cho lợi lớn so với CoT; trên luật chuyên biệt kết quả hỗn hợp và phụ thuộc chất lượng mã hoá, và chưa có thí nghiệm đối chứng sạch trên luật.

### Cited Findings
- Logic-LM: "On average, Logic-LM achieves a significant performance boost of 39.2% over using LLM alone with standard prompting and 18.4% over LLM with chain-of-thought prompting" (5 bộ: ProofWriter, PrOntoQA, FOLIO, LogicalDeduction, AR-LSAT). [ĐÃ ĐỌC] — [arXiv 2305.12295](https://arxiv.org/abs/2305.12295)
- LINC: LLM làm bộ phân tích ngữ nghĩa sang logic bậc nhất rồi giao cho bộ chứng minh định lý; "StarCoder+ ... outperforms GPT-3.5 and GPT-4 with Chain-of-Thought prompting by an absolute 38% and 10%" trên ProofWriter; GPT-4+LINC cao hơn CoT 26% trên ProofWriter nhưng "comparatively" trên FOLIO; hai cách có "distinct and complementary failure modes". [ĐÃ ĐỌC] — [arXiv 2310.15164](https://arxiv.org/abs/2310.15164)
- SatLM: LLM sinh đặc tả khai báo, bộ chứng minh tự động suy ra đáp án; "guarantee the correctness of the answer with respect to the parsed specification"; hơn PAL 23% trên một tập con GSM khó. [ĐÃ ĐỌC] — [arXiv 2305.09656](https://arxiv.org/abs/2305.09656)
- Trên luật: DeonticBench cho thấy Prolog hơn trực tiếp ở SARA Numeric (zero-shot 44,4 so 33,5) và Housing, nhưng thua ở Airline zero-shot (18,5 so 37,8) và USCIS-AAO (GPT-5.1 trực tiếp 71,5 so zero-shot 65,9); [ĐÃ ĐỌC] — [arXiv 2604.04443 HTML](https://arxiv.org/html/2604.04443). Bài bảo hiểm: Prolog có hướng dẫn đạt 100% trên 9 ca với GPT-4o/o1, nhưng thua trực tiếp khi không hướng dẫn — [arXiv 2502.17638](https://arxiv.org/html/2502.17638v1).
- Machina Pauliana (Điều 42 Luật phá sản Hà Lan, 2026): lõi ký hiệu viết bằng Catala theo "literate style" bởi pair programming, "open-textured terms represented as boolean inputs"; mô-đun thần kinh cấu trúc hoá sự kiện thành đầu vào boolean/ngày và phân giải thuật ngữ mở qua lập luận theo án lệ. Cắt/gán nhãn bản án đạt độ chính xác/độ phủ cao trên 100 bản án gold; trên 10 ca gán tay "handles most criteria reasonably but struggles with the knowledge requirement"; độ sâu truy xuất "no clear quantitative effect". Đây đúng mẫu "chỉ phần tất định do máy phân xử". [ĐÃ ĐỌC abstract] — [arXiv 2610.26241](https://arxiv.org/abs/2610.26241)
- "Closing the Loop" (2026): kiến trúc LLM-tự-hình-thức-hoá vào phép tính pháp lý mở rộng Catala, lõi kiểm chứng; "For the computational components of law, the architecture provides provable correctness", với phần mở chỉ cho "structural guarantees" (đủ các giai đoạn lập luận, bước suy diễn hợp lệ). Minh hoạ trên tính hạn chót thủ tục (luật Đức), phân tích Commerce Clause. Đề xuất kiến trúc, chưa phải số đo độ đúng. [ĐÃ ĐỌC abstract] — [arXiv 2606.23913](https://arxiv.org/abs/2606.23913)

### Inferences
- Thiết kế "LLM trích đầu vào (boolean/ngày/số) từ câu hỏi + máy tất định áp quy tắc" có tiền lệ trực tiếp (Machina Pauliana) và phù hợp phần hình thức hoá được (ngày, ngưỡng số, hạn, danh sách đóng, tra ngoại lệ).
- Điểm yếu thực tế nằm ở bước dịch (chọn sai quy tắc), nên cổng kiểm máy phải nhằm vào bước dịch, không chỉ vào bộ giải.

### Gaps
- Không có so sánh có đối chứng "hybrid so với LLM trực tiếp" trên một bộ luật nhiều điều với đầu ra ba lớp; chưa tìm thấy.
- Số liệu thân bài của 2605.16052 chưa đọc.

---

## 4. Điều khoản mở/mơ hồ và biểu diễn "luật im lặng" (negation as failure so với "chưa biết" tường minh)

### Takeaway
Tài liệu cho thấy ba cách xử lý: coi NAF là đúng khi luật liệt kê đầy đủ trường hợp (BNA); dùng phủ định cổ điển/abduction để phân biệt "sai" với "chưa biết" (s(CASP)); hoặc đưa thuật ngữ mở ra thành đầu vào do người/mô-đun khác cung cấp (BNA, Machina Pauliana).

### Cited Findings
- BNA: hệ thống "assumes unknown facts are false": "If we cannot show that an individual is excepted, then it is natural to assume" người đó không thuộc ngoại lệ; chấp nhận được khi "the legislation explicitly specifies all the cases for which a given predicate is intended to hold". [ĐÃ ĐỌC, qua trang có trích] — [Cohubicol BNA](https://publications.cohubicol.com/typology/british-nationality-act-sergot-et-al-1986/)
- s(CASP): phủ định mặc định `not p` thành công khi p sai hoặc chưa biết; phủ định cổ điển `-p` cần bằng chứng tường minh là sai; có cơ chế abduction khi không có luật xác định; ràng buộc literal và phủ định tường minh không cùng đúng. Tóm tắt này đến từ công cụ tìm kiếm, nói về nghiên cứu mô hình/modal (không riêng pháp lý). [TÓM TẮT TÌM KIẾM] — [arXiv 2507.05519](https://arxiv.org/abs/2507.05519), [CEUR-WS Vol-3193 paper2GDE](https://ceur-ws.org/Vol-3193/paper2GDE.pdf)
- Catala: nếu hai định nghĩa cùng áp dụng không có thứ tự ưu tiên thì lỗi thực thi (xem mục 1), tức luật "mâu thuẫn/không xác định" bị bắt lại thay vì chọn bừa. [ĐÃ ĐỌC, qua tóm tắt công cụ] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2103.03198)
- Thuật ngữ mở: Machina Pauliana biểu diễn thuật ngữ mở là "boolean inputs where neural components couple to the symbolic solver"; BNA đòi người dùng nhập cho "vague concepts". [ĐÃ ĐỌC] — [arXiv 2610.26241](https://arxiv.org/abs/2610.26241), [Cohubicol BNA](https://publications.cohubicol.com/typology/british-nationality-act-sergot-et-al-1986/)
- Phê phán: giữ open texture khi mã hoá, và phán quyết do toà; [TÓM TẮT TÌM KIẾM] — [arXiv 2503.09129](https://arxiv.org/html/2503.09129v1).

### Inferences
- Đầu ra ba lớp có/không/không đủ căn cứ tương ứng với ba giá trị: chứng minh được dương, chứng minh được âm tường minh (phủ định cổ điển hoặc ngoại lệ đã khớp), và không chứng minh được cả hai (thiếu dữ kiện hoặc thuật ngữ mở chưa phân giải). NAF thuần sẽ gộp "không đủ căn cứ" vào "không", đúng điều BNA chỉ chấp nhận khi luật liệt kê kín.
- Không tìm thấy bài đo thực nghiệm về độ đúng của đầu ra ba lớp trên luật; đây là suy luận thiết kế.

### Gaps
- Tài liệu pháp lý cụ thể về đo "luật im lặng" bằng giá trị unknown (3-valued/abstain): không tìm thấy trong phạm vi tra.
- Chưa đọc thân bài s(CASP) 2507.05519 và 2503.09129.

---

## 5. Bài học từ nỗ lực hình thức hoá cả bộ luật rồi thu hẹp/bỏ

### Takeaway
Không tìm thấy báo cáo "bỏ dở" công khai cho một bộ luật toàn diện; bằng chứng gián tiếp: các dự án lớn tự giới hạn phạm vi (BNA không làm hết, §121 mới 15%, Mes Aides chỉ tập trung trợ cấp có công thức).

### Cited Findings
- BNA (1986) là thử nghiệm chứng minh khả thi, không phải hệ sản xuất, trên một Đạo luật "self-contained"; các tác giả lưu ý việc lập luận pháp lý đầy đủ chưa được giải quyết (trích ở mục 1). [ĐÃ ĐỌC, qua trang có trích] — [Cohubicol BNA](https://publications.cohubicol.com/typology/british-nationality-act-sergot-et-al-1986/)
- Hồi cứu của nhóm BNA (tóm tắt tìm kiếm): khó khăn chủ yếu xuất phát từ quy mô, và thành công của chương trình có thể do đặc thù của Đạo luật. [TÓM TẮT TÌM KIẾM; chưa đọc PDF gốc, scan] — [Bench-Capon, IJMMS](https://cgi.csc.liv.ac.uk/~tbc/publications/IJMMS.pdf)
- §121 chỉ ~15% (mục 1). Mes Aides gặp trở ngại thể chế hơn kỹ thuật (mục 1). [ĐÃ ĐỌC]
- DGFiP chuyển sang Mlang cho production (mục 1), cho thấy lựa chọn công cụ thay đổi khi lên quy mô. [TÓM TẮT TÌM KIẾM]

### Inferences
- Bài học cho phạm vi: mã hoá tập con có công thức/hạn/ngưỡng/danh sách đóng; phần còn lại giữ làm văn bản có trích dẫn và trả "không đủ căn cứ".

### Gaps
- Không tìm thấy hậu kiểm công khai về một dự án RaC toàn bộ luật bị bỏ; không xác minh được nhận định này ngoài BNA.

---

## Hợp / không hợp ràng buộc

Ràng buộc: (K1) KB cập nhật theo ngày hiệu lực, cập nhật tăng dần == dựng lại; (K2) có/không/không đủ căn cứ kèm trích Điều/Khoản/Điểm; (K3) không gắn một LLM; (K4) chỉ stdlib Python (BM25/API embeddings được, không vector DB; SWI-Prolog là công cụ ngoài được); (K5) đầu ra LLM qua cổng kiểm máy, không dùng LLM-giám-khảo-LLM làm số chính.

| Cách tiếp cận | K1 | K2 | K3 | K4 | K5 | Ghi chú |
|---|---|---|---|---|---|---|
| Catala (viết tay hoặc có LLM sinh) | Hợp phần: Catala có cấu trúc ngoại lệ nhưng trình biên dịch OCaml là công cụ ngoài, không stdlib Python; mã hoá theo phiên bản luật là việc thủ công (chưa xác minh) | Hợp nếu gắn đoạn mã với điều luật (literate) | Hợp | Không hợp nếu bắt buộc chạy Catala trong pipeline (công cụ ngoài ngoài danh sách được phép); hợp nếu chỉ lấy ý tưởng "ngoại lệ có ưu tiên" tự cài bằng Python | Hợp: kiểm bằng biên dịch/test | Ý tưởng cây ngoại lệ + báo lỗi khi hai quy tắc xung đột không xếp thứ tự đáng bắt chước |
| OpenFisca | Hợp (tham số theo ngày hiệu lực là thiết kế lõi: nhận định từ mô tả công cụ, chưa kiểm lại trong tài liệu) | Chỉ cho đầu ra số, không cho "không đủ căn cứ" | Hợp | Không hợp (thư viện ngoài nặng) | Hợp | Hợp với phần số học (mức, ngưỡng, thời hạn), không hợp phần định tính |
| Prolog/s(CASP) qua SWI-Prolog hay s(CASP) | Hợp nếu sinh lại fact/quy tắc theo ngày từ KB (suy luận thiết kế) | Hợp: chứng minh dương, phủ định tường minh, và "không chứng minh được" tách biệt (dùng phủ định cổ điển, không NAF thuần) | Hợp | SWI-Prolog hợp (cho phép); s(CASP) cần cài thêm, chưa xác minh | Hợp: bộ giải tất định | Phải kiểm cổng mã hoá; lỗi chính là chọn sai quy tắc, không bắt được bằng bộ giải |
| Blawx, Logical English | Chưa xác minh | Chưa xác minh | Hợp | Không (giao diện/ngôn ngữ ngoài) | Hợp | Không có số đo độ đúng độc lập |
| DMN decision tables | Chưa xác minh (không tìm được bằng chứng LLM+DMN) | Hợp nếu có cột "chưa đủ dữ kiện" | Hợp | Bảng tự cài bằng Python được | Hợp | Chưa tìm thấy nghiên cứu đo |
| LLM trả lời trực tiếp (không lớp tất định) | Hợp (không cần dựng lại) | Khó chứng minh trích dẫn; DeonticBench cho thấy trực tiếp đôi khi tốt hơn Prolog (USCIS-AAO, Airline zero-shot) | Hợp | Hợp | Chỉ hợp nếu có cổng kiểm máy cho trích dẫn | Là đường cơ sở cần so |
| Hybrid: LLM trích đầu vào/ dịch, lớp tất định chỉ xử phần hình thức hoá được (ngày, ngưỡng, hạn, danh sách đóng, tra ngoại lệ) | Hợp: lớp tất định tách khỏi LLM; hiệu lực theo ngày xử bằng dữ liệu | Hợp: ba lớp ánh xạ tự nhiên (đủ điều kiện, loại trừ tường minh, thiếu dữ kiện/thuật ngữ mở) | Hợp: tách LLM khỏi bộ phân xử | Hợp: Python thuần cho quy tắc số/ngày/tra bảng; SWI-Prolog tuỳ chọn | Hợp: ràng buộc bằng test và đối chiếu hai bản độc lập; tránh LLM-giám-khảo | Có tiền lệ (Machina Pauliana, Logic-LM/LINC/SatLM); chưa có số đo đối chứng trên luật nhiều điều |

Cảnh báo chung: các số trên (ví dụ DeonticBench, bảo hiểm 9 ca, rò rỉ dữ liệu) có quy mô nhỏ hoặc gold do chính tác giả viết; không dùng làm cơ sở số liệu cho kết quả của dự án. Hướng dẫn dùng nguyên văn: các bài ở mục 2-3 là lời khuyên, không phải số đo cho bộ luật cần xử lý.
