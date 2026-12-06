# Temporal / versioned legislation và cập nhật tăng dần KB bằng LLM

Ghi chú: ngày soạn 2026-12-06. Nhãn: [ĐÃ ĐỌC] = đã mở trang/bài qua WebFetch (công cụ trả bản tóm tắt; cụm trong ngoặc kép "..." là nguyên văn do công cụ trích, ngắn dưới 125 ký tự); [CHỈ SNIPPET] = chỉ thấy kết quả tìm kiếm, chưa mở bài; [SUY LUẬN] = của người ghi chú, không phải của nguồn. Mọi số liệu không có URL kèm trích dẫn đều đưa vào mục Gaps ("chưa xác minh"). QUY ƯỚC CHẶT: số liệu gắn nhãn [CHỈ SNIPPET] hoặc "(diễn giải)" hoặc nằm trong bài mà công cụ chỉ trả tóm tắt không kèm trích nguyên văn đều là "chưa xác minh nguyên văn"; người viết báo cáo không nên đưa vào văn bản cuối nếu chưa mở bản gốc. Mọi "nguyên văn" ở đây đi qua một mô hình tóm tắt của WebFetch và chưa đối chiếu với PDF gốc. Ba PDF (Silber 2301.06469, luận văn TUM, PDF FiscalQA) không giải mã được. Không tìm, không tải bộ câu hỏi/đáp pháp luật nào; các bài benchmark dưới đây chỉ được dùng ở mức phương pháp và kết quả đã công bố.

---

## 1. Mô hình point-in-time cho văn bản pháp luật (Akoma Ntoso, legislation.gov.uk, LEGI, ELI, LRMoo, các nước)

### Takeaway
Mọi hệ thống đều tách "văn bản trừu tượng" khỏi "trạng thái văn bản tại một thời điểm" và neo bằng ngày trong định danh. Ba kiểu chung: (a) Akoma Ntoso/FRBR: Work – Expression (mỗi phiên bản nội dung là một Expression) – Manifestation; (b) legislation.gov.uk/ELI: URI có thành phần ngày + bản ghi "effect" riêng; (c) Légifrance LEGI: một CID chung, mỗi sửa đổi sinh một LEGIARTI mới với ngày hiệu lực đầu/cuối. Điểm yếu thực tế được các bài chỉ ra: hiệu lực (valid time) khác thời điểm công bố (transaction time), và lịch sử cấp điều/khoản thường ngầm.

### Cited Findings
- AKN định nghĩa Work là "the abstract concept of the legal resource (e.g., act 3 of 2005)"; Expression là "any version of the WORK whose content is specified and different from others for any reason"; Manifestation là "any electronic or physical format of the EXPRESSION" [ĐÃ ĐỌC] — [OASIS AKN Part 1](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/akn-core-v1.0-part1-vocabulary.html)
- AKN: sự kiện được gắn ngày: events "happen in precise moments in time" và "are attributed to a specific date"; vòng đời xoay quanh phần tử `<lifecycle>` trong `<meta>`; `<temporalData>` dùng để liệt kê "the dates of all the events affecting a document" [ĐÃ ĐỌC] — [OASIS AKN Part 1](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/akn-core-v1.0-part1-vocabulary.html)
- AKN, tài liệu `multipleVersions`: mỗi đoạn có `@start` và `@end` tham chiếu tới ID của sự kiện đánh dấu bắt đầu/kết thúc hiệu lực; mỗi đoạn được "marked as belonging to one or many of these versions" [ĐÃ ĐỌC, đọc phần đầu của trang, phần chi tiết temporalData/eventRef chưa đọc] — [OASIS AKN Part 1](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/akn-core-v1.0-part1-vocabulary.html)
- Lược đồ AKN: `temporalGroup` (con của `temporalData`) phải chứa một hay nhiều `timeInterval`; trang đặc tả XSD không có mô tả văn xuôi [ĐÃ ĐỌC] — [AKN temporalGroup](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/os/part2-specs/os-part2-specs_xsd_Element_temporalGroup.html)
- Thư trên danh sách OASIS (2014, ý kiến, không chuẩn tắc) cho rằng ngày của manifestation nên hiểu là truy vấn vào XML để dựng bản "operative at the specific point-in-time" [CHỈ SNIPPET, diễn giải của công cụ tìm kiếm] — [OASIS list](https://www.oasis-open.org/archives/legaldocml/201412/msg00001.html)
- Palmirani 2011, chương "Legislative Change Management with Akoma Ntoso" (Springer): AKN cung cấp cơ chế quản lý thay đổi của hệ pháp luật theo thời gian, phân loại các thành phần thay đổi [CHỈ SNIPPET, chỉ thấy abstract] — [cris.unibo.it](https://cris.unibo.it/handle/11585/113664)
- Palmirani (CIRSFID) 2024: tham chiếu chuẩn tắc tiến hóa theo thời gian ("art. 3 is not the same forever") nên cần xử lý point-in-time [CHỈ SNIPPET] — [slide Palmirani 2024](https://site.unibo.it/hypermodelex/en/agenda/calc-working-group-legislation-and-artificial-intelligence-commonwealth-network/00-palmirani-2024-11-29.pdf/@@download/file/00.Palmirani-2024-11-29.pdf)
- Vagnoni & Palmirani 2025 (IEEE, DOI 10.1109/ICEDEG65568.2025.11081693): phát hiện điều khoản chuyển tiếp/cuối cùng trong luật EU và sinh markup AKN "facilitating point-in-time or prospective analysis" [CHỈ SNIPPET; chưa đọc phương pháp/độ chính xác] — [cris.unibo.it](https://cris.unibo.it/handle/11585/1024381)
- legislation.gov.uk: version "embody the text of an item or a given division as it stood at a particular point in time"; URI có ngày, ví dụ `/uksi/2013/376/regulation/12/2015-03-27` định danh "regulation 12 of the Universal Credit Regulations 2013, as it stood on 27/3/2015"; URI không ngày `/id/ukpga/1985/67` là mục trừu tượng; effect có định danh riêng `/id/effect/key-...` [ĐÃ ĐỌC] — [legislation.github.io overview](https://legislation.github.io/data-documentation/model/overview.html)
- legislation.gov.uk, effect: là bản ghi của biên tập viên về một thay đổi một điều khoản gây ra cho điều khoản khác; nó trỏ tới điều khoản sửa đổi nhưng "doesn't contain the amending text or machine-readable instructions" (diễn giải của công cụ); có trạng thái "applied"/"requires applied"; XML phân biệt `<UnappliedEffect>` và `<Effect>`; một effect có thể có nhiều ngày có hiệu lực (từng phần, từng phạm vi lãnh thổ); có "commencement authority" là điều khoản quy định khi nào sửa đổi có hiệu lực [ĐÃ ĐỌC, diễn giải] — [legislation.github.io effects](https://legislation.github.io/data-documentation/model/effects.html)
- legislation.gov.uk: tìm point-in-time chỉ áp dụng cho văn bản được "revise"; ngày cơ sở 01/02/1991 (Bắc Ireland 01/01/2006) (chưa xác minh nguyên văn) [CHỈ SNIPPET] — [point in time search](https://www.legislation.gov.uk/search/point-in-time)
- Légifrance LEGI: CID là sợi chung xuyên các phiên bản; mỗi LEGIARTI là một phiên bản cụ thể; mỗi sửa đổi sinh LEGIARTI mới cùng CID; trạng thái VIGUEUR/ABROGE/MODIFIE (+ VIGUEUR_DIFF, ABROGE_DIFF...); bản đã sửa/bãi bỏ vẫn nằm trong kho; một bài diễn đàn cho thấy thuộc tính `debut`, `fin`, `etat` với ngày kết thúc mở là 2999-01-01 (suy từ ví dụ, không phải định nghĩa chính thức) [CHỈ SNIPPET, nguồn thứ cấp] — [pylegifrance](https://pylegifrance.github.io/pylegifrance/en/concepts/cid-and-versioning/); [data.gouv LEGI](https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides)
- EUR-Lex: consolidation = gộp văn bản gốc với mọi sửa đổi/đính chính thành một văn bản thể hiện quy định hiện hành tại một thời điểm; văn bản hợp nhất "no legal effect", chỉ để tư liệu; Công báo điện tử có giá trị pháp lý từ 1/7/2013 (chưa xác minh nguyên văn); ngày ở đầu văn bản hợp nhất là ngày sửa đổi mới nhất có hiệu lực [CHỈ SNIPPET] — [EUR-Lex consolidation notice](https://eur-lex.europa.eu/content/legis/avis_consolidation.html)
- Phần Lan (Semantic Finlex): RDF dựa trên ELI, `sfl:StatuteVersion` là văn bản tại một thời điểm, `sfl:SectionOfALawVersion` cho từng điều. Na Uy (Lovdata): mẫu ELI URI có phân đoạn version và point-in-time. Estonia (Riigi Teataja): bản hợp nhất phản ánh mọi thay đổi và "the publisher ... shall add the details of the term of validity to the consolidated text" [CHỈ SNIPPET, nguồn thứ cấp] — [ELI register Finland](https://eur-lex.europa.eu/eli-register/finland.html); [ELI register Norway](https://eur-lex.europa.eu/eli-register/norway.html); [N-Lex Estonia](https://n-lex.europa.eu/n-lex/info/info-ee/index)
- Ý (Normattiva): có cả "testo originario" và "versione multivigente" từ 1946; hướng dẫn AgID có mục "testo consolidato monovigente" và "multivigente"; Palmirani/IPZS chuyển CSDL Normattiva sang AKN [CHỈ SNIPPET, chỉ thấy mục lục] — [Normattiva FAQ](https://www.normattiva.it/staticPage/faq); [AgID guidelines](https://www.agid.gov.it/sites/agid/files/2024-06/Linee_guida_marcatura_documenti_normativi.pdf)
- Hà Lan (wetten.overheid.nl): phiên bản địa chỉ hoá bằng ngày trong URL, ví dụ `wetten.overheid.nl/BWBR0037885/2024-01-01/0`; ý nghĩa tham số `g`/`z` của juriconnect chỉ là hiểu biết chung, chưa xác minh [CHỈ SNIPPET] — [Handleiding SRU BWB](https://data.overheid.nl/sites/default/files/dataset/ab78ba3f-bc07-49cc-95f2-0e23b8653181/resources/Handleiding%2BSRU%2BBWB.pdf)
- LRMoo (arXiv 2506.07853): mô hình quy phạm là "a diachronic chain of versioned F1 Works"; Temporal Version (TV) là một Work, Language Version (LV) là Expression; sửa đổi là sự kiện hạng nhất (F27 Work Creation + E64 End of Existence cho sửa đổi chữ; chỉ F27 cho bổ sung; chỉ E64 cho bãi bỏ); khoảng hiệu lực của TV không lưu thành thuộc tính mà suy ra từ sự kiện bắt đầu/kết thúc, để mở khi chưa có sự kiện kết thúc; phân biệt transaction time với valid time (hiệu lực pháp lý vs. ngày áp dụng: hiệu lực hoãn, hồi tố) [ĐÃ ĐỌC, diễn giải] — [arXiv 2506.07853](https://arxiv.org/html/2506.07853)
- Cùng bài: thành phần không bị sửa giữ nguyên các CTV cũ; bài lập luận (quan điểm riêng, chưa kiểm độc lập) rằng AKN mã hoá thay đổi như chú thích nhúng, trạng thái point-in-time thường là tài liệu hợp nhất riêng, lịch sử cấp thành phần ngầm; ELI "has no first-class event entity" (diễn giải) [ĐÃ ĐỌC] — [arXiv 2506.07853](https://arxiv.org/html/2506.07853)

### Inferences
- [SUY LUẬN] Mô hình phù hợp nhất với "KB cập nhật theo ngày hiệu lực": lưu ở cấp Điều/Khoản/Điểm một chuỗi phiên bản, mỗi phiên bản có (valid_from, valid_to hoặc mở), nối với sự kiện sửa đổi (văn bản nguồn + điều khoản sửa). Khoảng hiệu lực suy ra từ sự kiện, không nhập tay (kiểu LRMoo/LEGI), nên dựng lại từ nhật ký sự kiện cho kết quả như nhau.
- [SUY LUẬN] Cần tách ngày công bố/ban hành, ngày có hiệu lực, và ngày áp dụng (hồi tố, hoãn); cả legislation.gov.uk (nhiều ngày in-force/effect) lẫn LRMoo (valid vs transaction time) đều làm vậy.
- [SUY LUẬN] Bản hợp nhất chính thức (EUR-Lex) tự nhận không có giá trị pháp lý; bản KB của đề tài cũng nên được coi là công cụ tra cứu, không phải nguồn chuẩn tắc.

### Gaps
- Chưa đọc toàn văn chương Palmirani 2011 (chỉ thấy abstract); chưa đọc phần AKN Naming Convention về cách mã hoá thời điểm trong URI; chưa đọc phần `temporalData`/`eventRef` chi tiết của AKN (trang bị cắt).
- legislation.gov.uk: trang effects không giải thích cách dựng point-in-time từ effect (theo công cụ); chưa tìm tài liệu về độ trễ biên tập.
- Chưa mở trang chính thức nào của Lovdata, Riigi Teataja, Finlex, Normattiva về cấu trúc dữ liệu; chỉ có snippet. Chưa tìm được tài liệu Bỉ (Belgian) nào.
- Chưa xác minh ý nghĩa `g`/`z` của juriconnect.
- Chưa tìm thấy tài liệu về mô hình point-in-time cho văn bản pháp luật Việt Nam (ngoài phạm vi tìm).
- LKIF (Legal Knowledge Interchange Format) và ELI ở mức đặc tả chính thức: không được tìm/đọc trong lượt này (ELI chỉ qua các snippet Phần Lan/Na Uy và bài LRMoo). Bỉ (Belgian) không được đề cập trong bất kỳ nguồn nào đã mở.

---

## 2. Áp dụng tự động văn bản sửa đổi để sinh bản hợp nhất (NLP/LLM, diff/patch)

### Takeaway
Hướng "sửa đổi như patch" khả thi cho các ca đơn giản nhưng chưa đủ tin cậy để tự động hoàn toàn: các bài gần đây báo kết quả khớp tuyệt đối thấp (50,3% bước đơn, 20,5% chuỗi nhiều bước trên luật Đức; chỉ ~61–63% đúng trên số ca xử lý được với dự luật tài chính Pháp). Cách làm tất định (Legistix: regex kiểu compiler + ngôn ngữ mô tả thay đổi) và khuyến nghị "áp dụng đúng chữ, không diễn giải" gần với yêu cầu K5 hơn là sinh bằng LLM.

### Cited Findings
- Prior et al., NLLP 2025 "Risks and Limits of Automatic Consolidation of Statutes": khung hợp nhất bằng LLM trên "908 amendment–law pairs" từ "140 Federal Law Gazette documents"; độ giống văn bản 93–99% nhưng khớp tuyệt đối "50.3% of exact matches (single-step)" và 20,51% cho chuỗi nhiều bước; "non-trivial errors persist"; kết luận cần người kiểm trước khi dùng. Trang không nêu tên mô hình (tên tác giả lấy từ kết quả tìm kiếm) [ĐÃ ĐỌC] — [ACL Anthology 2025.nllp-1.29](https://aclanthology.org/2025.nllp-1.29)
- Bài NLLP 2024 "Algorithm for Automatic Legislative Text Consolidation" (arXiv 2501.16794; mọi con số trong mục này: chưa xác minh nguyên văn, công cụ chỉ trả tóm tắt không kèm trích dẫn): bộ ba (điều hiện hành, đoạn sửa đổi, điều đã sửa) từ Légifrance, 3.124 bộ ba, tập làm sạch 1.784; CamemBERT trích đoạn (baseline) và OpenLLaMA 3B/7B/13B LoRA 4-bit; lỗi từ (word error, thấp tốt hơn) trên tập khó (điều khoản dự luật tài chính 2023): span extraction 36,2; OpenLLaMA 3B 65,5; 13B 20,7; GPT-3.5-turbo 44,8; GPT-4 9,41 [ĐÃ ĐỌC] — [arXiv 2501.16794](https://arxiv.org/html/2501.16794v1)
- Cùng bài (chưa xác minh nguyên văn), áp dụng nguyên dự luật tài chính 2024: phát hiện điều luật đúng 82,0%; mô hình của họ hợp nhất được 49,8% ca và 63,2% trong số đó đúng; GPT-4 hợp nhất được 91,3% ca và 61,4% trong số đó đúng; 1.399 sửa đổi trên 606 điều [ĐÃ ĐỌC] — [arXiv 2501.16794](https://arxiv.org/html/2501.16794v1)
- Cùng bài, lỗi: trích đoạn cho ra "linguistically nonsensical outcomes"; mô hình 7B bịa diễn giải; 3B trả về nguyên điều chưa sửa; độ chính xác 13B giảm khi prompt dài (đỉnh dưới ~1.000 token); bảng biểu chặn một số ca GPT-4; nửa số ca không xử lý được do giới hạn ngữ cảnh [ĐÃ ĐỌC] — [arXiv 2501.16794](https://arxiv.org/html/2501.16794v1)
- Silber, "Towards an Automatic Consolidation of French Law" (arXiv 2301.06469): công cụ Legistix kết hợp các lượt regex "arranged like the stages of a compiler" (diễn giải) với một ngôn ngữ kiểu hàm chuyên mô tả thay đổi văn bản pháp luật; sinh chương trình từ văn bản ngôn ngữ tự nhiên để tạo bản hợp nhất ở mỗi ngày sửa đổi; kết quả "preliminary" [ĐÃ ĐỌC abstract, chưa đọc nội dung; PDF không giải mã được] — [arXiv abs 2301.06469](https://arxiv.org/abs/2301.06469)
- Luận văn TUM (Huynh 2023): theo công cụ tìm kiếm, nêu rằng phần lớn dự án trước chỉ dừng ở trích thông tin, không áp dụng lệnh sửa vào văn bản đích [CHỈ SNIPPET; PDF không đọc được] — [Huynh thesis](https://www.cs.cit.tum.de/fileadmin/w00cfj/sebis/thesis/230415_Huynh_Thesis.pdf)
- Ý: ConsolidationViewer (luận văn Bologna) thực hiện hợp nhất trực tiếp trên văn bản AKN [CHỈ SNIPPET] — [Ferrigno thesis](https://amslaurea.unibo.it/34175/1/Ferrigno%20-%20ConsolidationViewer.pdf)
- Công tác biên tập chính thức của legislation.gov.uk: effect do biên tập viên ghi và áp dụng, có trạng thái đã/chưa áp dụng; có amendment cũ "applied manually" nên định danh không khớp effect nào [ĐÃ ĐỌC, diễn giải] — [legislation.github.io effects](https://legislation.github.io/data-documentation/model/effects.html)
- AKN có cấu trúc sửa đổi `activeModifications`/`passiveModifications` với `textualMod` tham chiếu điều khoản và nguồn sửa đổi (theo một bài arXiv khác, không phải của Palmirani) [CHỈ SNIPPET] — [arXiv 2506.07853](https://arxiv.org/html/2506.07853)

### Inferences
- [SUY LUẬN] Số liệu từ Pháp/Đức không chuyển thẳng sang tiếng Việt; chỉ cho thấy thứ tự độ khó: sửa một điều đơn lẻ < chuỗi nhiều bước < cả dự luật (lỗi xác định điều đích, bảng, độ dài).
- [SUY LUẬN] Chỗ thất bại lặp lại: (1) xác định điều/khoản đích; (2) lệnh dạng "thay cụm từ", "bổ sung vào sau"; (3) sửa chồng sửa (chuỗi); (4) bảng và phụ lục; (5) hallucination/văn bản quá dài. Hướng an toàn: LLM chỉ trích lệnh có cấu trúc (đích, thao tác, chuỗi cũ, chuỗi mới), phần áp dụng là mã tất định, và kiểm bằng máy (chuỗi cũ phải khớp chính xác trong văn bản đích; nếu không khớp thì dừng và đánh dấu, không đoán).
- [SUY LUẬN] Nếu có bản hợp nhất chính thức làm đối chiếu (như bản hợp nhất của cơ quan có thẩm quyền), có thể đo exact-match của pipeline bằng máy, không cần LLM chấm.

### Gaps
- Không tìm thấy công trình NLP/LLM nào về mệnh lệnh sửa đổi tiếng Việt ("sửa đổi, bổ sung", "thay thế cụm từ", "bãi bỏ").
- Chưa đọc được toàn văn Silber (2301.06469) và luận văn TUM (PDF nén, công cụ không giải mã); không có số chính xác từ hai nguồn này.
- Chưa tìm thấy dự án hợp nhất của Bỉ, hay tài liệu kỹ thuật về cách Hà Lan hợp nhất tự động (wetten.nl); chưa xác minh tỉ lệ tự động hoá của EUR-Lex/legislation.gov.uk.
- Tên mô hình trong Prior et al. 2025 không có trên trang đã mở.

---

## 3. Hỏi đáp theo thời điểm và RAG nhận biết thời gian / lọc theo hiệu lực

### Takeaway
Bằng chứng thực nghiệm gần đây nhất quán: LLM thuần và RAG trên kho chỉ có bản hiện hành hay dùng nhầm phiên bản (thường dùng bản cũ theo dữ liệu huấn luyện hoặc bản mới nhất), còn RAG có lọc/giải quyết phiên bản theo ngày sự kiện cải thiện mạnh. Phần lớn là preprint, một số số liệu giữa hai bản của cùng một bài không khớp.

### Cited Findings
- Bài ICAIL 2026 (TUM) "Asking For An Old Friend..." (arXiv 2605.23497): 312 cặp hỏi–đáp có kiểm chuyên gia về luật liên bang Đức, chia 115 Post-Cutoff Amendment, 113 Pre-Amendment, 84 Multi-Provision Pre-Amendment; ở chế độ Vanilla sau mốc cắt, Claude Sonnet 3.7 chỉ đạt 24,35% outcome correctness, ChatGPT-5.1 40,00%; "In most cases, the models confidently applied superseded provisions" [ĐÃ ĐỌC] — [arXiv 2605.23497](https://arxiv.org/html/2605.23497)
- Cùng bài, giảm thiểu: RAG-kNN trích ngày "as-of" bằng regex, lọc các phiên bản đoạn theo ngày, rồi kNN k=6 trên embedding; RAG-ToC cho mô hình chọn đoạn từ mục lục với cùng lọc ngày; sau mốc cắt, RAG-kNN đưa Claude Sonnet 3.7 từ 24,35% lên 86,96%; Pre-Amendment đơn điều khoản: Vanilla 0,37–0,54, RAG-ToC 0,48–0,83, RAG-kNN 0,54–0,81; tìm web có "marked recency bias on historically anchored tasks" và kết quả không ổn định (0,25–0,67) [ĐÃ ĐỌC] — [arXiv 2605.23497](https://arxiv.org/html/2605.23497)
- "Temporal Misgrounding in Legal RAG" (arXiv 2608.09393, FiscalQA Pro): kho 32.436 phiên bản điều luật thuế Pháp trên 93 năm (1938–2031); static RAG truy hồi phiên bản đúng ngày 0% (cả hai nguồn đồng ý) [CHỈ SNIPPET về số kho] — [papers/ICML listing](https://icml.cc/virtual/2026/80578); [arXiv 2608.09393](https://arxiv.org/pdf/2608.09393)
- Cùng bài, bản arXiv HTML: điều kiện oracle (cho sẵn ID điều, lớp phiên bản trả bản đúng ngày) 99,1% mean strict (CI [98,4; 99,9]); điều kiện đầu cuối đa phiên bản không oracle 98,3% (CI [95,9; 99,6]), phiên bản đúng nằm trong top-5 ở 99% câu; chấm "strict" bằng khớp regex số điều + khớp số trong dung sai, "no LLM judge"; mã retriever và index đa phiên bản là độc quyền, chỉ công bố câu trả lời [ĐÃ ĐỌC] — [arXiv 2608.09393 (HTML)](https://arxiv.org/html/2608.09393)
- MÂU THUẪN giữa hai nguồn (chưa xác minh, kết quả tìm kiếm tóm tắt cả hai nguồn): (a) danh sách ICML (https://icml.cc/virtual/2026/80578) được tóm tắt là 35 câu, 4 mô hình, ~7% không truy hồi, ~11% static RAG, và "87% with oracle version selection ... 83% with an end-to-end retriever" (kết quả tìm kiếm); (b) bản arXiv báo 209 câu, 33 điều CGI, tham số 3,0%, static RAG 2,7% (11 mô hình) trong tóm tắt tìm kiếm, và khi mở HTML arXiv thì oracle 99,1%, đầu cuối 98,3% (xem dòng trên). Hai bộ số oracle/đầu cuối (87/83 và 99,1/98,3) không khớp; cần đọc trực tiếp bản gốc trước khi trích bất kỳ số nào [CHỈ SNIPPET] — [ICML](https://icml.cc/virtual/2026/80578); [arXiv 2608.09393](https://arxiv.org/pdf/2608.09393)
- Lưu ý về cách chấm bài thuế Pháp: tác giả nói nugget số điều thường đã nằm trong câu hỏi, nên điểm strict chủ yếu do nugget giá trị quyết định (khớp giá trị số trong dung sai); độ phủ chỉ-giá-trị lệch điểm strict khoảng một điểm. Vậy chấm bằng máy này kiểm được "đúng giá trị theo ngày" chứ không kiểm lập luận hay trích dẫn đúng Khoản/Điểm [ĐÃ ĐỌC, diễn giải] — [arXiv 2608.09393 (HTML)](https://arxiv.org/html/2608.09393)
- LegalSearch-R1 (arXiv 2605.25920): tác nhân tìm kiếm pháp lý huấn luyện RL; bước lọc thời gian giữ lại điều khoản có cửa sổ hiệu lực (t_from, t_to) giao với bối cảnh thời gian của truy vấn; sau đó trộn ba kênh (từ khoá, dense FAISS, BM25) bằng RRF với K=60; quan sát mô hình đạt đỉnh với điều khoản gần mốc huấn luyện và "search agents rarely add temporal constraints" (diễn giải); báo cáo cải thiện tính nhất quán thời gian 57,7%–80,3% so với baseline (tự báo trong abstract; chưa xác minh nguyên văn, chưa kiểm độc lập) [ĐÃ ĐỌC, phần cuối 8.756 ký tự chưa đọc] — [arXiv 2605.25920](https://arxiv.org/html/2605.25920)
- Bài AACL 2026 lập luận truy hồi cần đúng thẩm quyền, "valid on the operative date" và có ngôn ngữ quy tắc cần; bản cũ và hiện hành thường cùng nằm trong index [CHỈ SNIPPET] — [ACL Anthology 2026.aacl-long.42](https://aclanthology.org/2026.aacl-long.42.pdf)
- SAT-Graph RAG / "Ontology-Driven Graph RAG for Legal Norms" (arXiv 2505.00039): trạng thái thời gian là "efficient aggregations that reuse the versioned expressions (CTVs) of unchanged components"; mục tiêu "deterministically reconstruct the full, correct text of any legal provision as it existed on a specific date"; chính sách phá hoà SnapshotLast khi nhiều phiên bản cùng kỳ; đánh giá chỉ định tính (không có số), tác giả thừa nhận "Erroneous validity intervals or incorrect Action metadata will lead to systematically flawed retrievals" [ĐÃ ĐỌC] — [arXiv 2505.00039 v4](https://arxiv.org/html/2505.00039v4)

### Inferences
- [SUY LUẬN] Hai bài độc lập (TUM, French tax) đều cho thấy cơ chế "ngày sự kiện lấy từ câu hỏi → lọc/giải quyết phiên bản → rồi mới truy hồi" là đòn bẩy chính; lỗi còn lại chủ yếu là recall tầng một, không phải chọn phiên bản (0,8 điểm trong bài thuế Pháp).
- [SUY LUẬN] Bước trích ngày sự kiện từ câu hỏi (regex trong RAG-kNN; LLM query analyzer trong LegalSearch-R1) là điểm yếu riêng: nếu ngày không nêu rõ hoặc nhiều mốc (ngày vi phạm, ngày xử lý) thì phải dừng và hỏi/trả "không đủ căn cứ", không đoán.
- [SUY LUẬN] Chấm bằng regex/số (bài thuế Pháp) là kiểu chấm máy phù hợp K5 nhưng hẹp (xem lưu ý nugget ở trên: chủ yếu kiểm giá trị số, không kiểm trích Điều/Khoản/Điểm); không bài nào ở đây dùng LLM-judge làm chỉ số chính theo những gì đã đọc (bài TUM chưa kiểm cách chấm "legal reasoning correctness").

### Gaps
- Chưa xác minh cách chấm "legal reasoning correctness" của bài TUM (có thể dùng LLM-judge); chưa đọc phần cuối bài LegalSearch-R1.
- Bài 2608.09393: số liệu hai phiên bản mâu thuẫn, chưa đọc bản gốc ICML; phần chi tiết mã/index không công khai.
- Chưa tìm được công bố nào về luật lao động hay luật Việt Nam về trôi phiên bản.
- Chưa tìm thấy benchmark có nhãn "không đủ căn cứ" theo thời gian.

---

## 4. KG/RAG thời gian và cập nhật tăng dần: Graphiti/Zep, LightRAG, HippoRAG 2, GraphRAG; incremental == rebuild?

### Takeaway
Các hệ thống đều hỗ trợ "thêm tài liệu mới không dựng lại toàn bộ", nhưng không hệ thống nào hứa (trong tài liệu đã đọc) rằng kết quả cập nhật tăng dần bằng đúng kết quả dựng lại từ đầu; Zep còn thừa nhận cộng đồng "diverge" và cần refresh định kỳ. Nguồn bất định chính: LLM trích thực thể/quan hệ, LLM khử trùng/vô hiệu hoá cạnh, phân cụm (Leiden). Kiểu giữ được tính tất định là cache theo băm đầu vào (nội dung + mô hình + phiên bản prompt) và dựng từ nhật ký sự kiện bằng mã tất định.

### Cited Findings
- Zep/Graphiti (arXiv 2501.13956): "Zep implements a bi-temporal model, where timeline T represents the chronological ordering of events, and timeline T′ represents the transactional order of Zep's data ingestion"; mỗi cạnh có `t'created`, `t'expired` (trên T′) và `t_valid`, `t_invalid` (trên T) [ĐÃ ĐỌC] — [arXiv 2501.13956](https://arxiv.org/html/2501.13956v1)
- Zep: vô hiệu hoá cạnh bằng LLM: "The system employs an LLM to compare new edges against semantically related existing edges to identify potential contradictions"; cạnh cũ nhận `t_invalid` = `t_valid` của cạnh làm vô hiệu; "Graphiti consistently prioritizes new information when determining edge invalidation" [ĐÃ ĐỌC] — [arXiv 2501.13956](https://arxiv.org/html/2501.13956v1)
- Zep: cập nhật tăng dần theo episode không dựng lại; nút mới vào "the community held by the plurality of its neighbors"; cộng đồng "gradually diverge from those that would be generated by a complete label propagation run", nên "periodic community refreshes remain necessary"; khử trùng thực thể bằng embedding (1024 chiều) + full-text + LLM; ghi đồ thị bằng Cypher dựng sẵn thay vì LLM sinh truy vấn; bài không bàn đến tính tất định [ĐÃ ĐỌC] — [arXiv 2501.13956](https://arxiv.org/html/2501.13956v1)
- Zep: số liệu chi phí (chưa xác minh nguyên văn): ~1,6k token ngữ cảnh trung bình so với ~115k toàn ngữ cảnh; độ trễ ~2,6–3,2 s so với 29–31 s (đó là chi phí truy vấn, không phải chi phí nạp dữ liệu); không có giá tiền [ĐÃ ĐỌC] — [arXiv 2501.13956](https://arxiv.org/html/2501.13956v1)
- LightRAG (arXiv 2410.05779): abstract nêu "an incremental update algorithm that ensures the timely integration of new data" nhưng không có chi tiết hay số liệu trong abstract [ĐÃ ĐỌC] — [arXiv 2410.05779](https://arxiv.org/abs/2410.05779)
- LightRAG README: "LightRAG addresses the challenges of incrementally updating and selectively deleting content from graph-based knowledge bases"; khi xoá tài liệu hệ thống dùng lại cache LLM tạo lúc index ("the system can use the LLM cache created during indexing") để tái tạo phần đồ thị bị ảnh hưởng; đổi mô hình embedding "requires re-embedding text chunks, entities, and relationships" [ĐÃ ĐỌC] — [LightRAG GitHub](https://github.com/HKUDS/LightRAG)
- Một bài blog Medium nói chi phí xử lý tăng dần của LightRAG ~1/100 dựng lại; nguồn thứ cấp, chưa xác minh nguyên văn [CHỈ SNIPPET] — [Medium](https://medium.com/graph-praxis/the-graphrag-cost-cliff-how-33-000-became-33-in-eighteen-months-be1b0fbe37e4)
- Microsoft GraphRAG, trang CLI `update`: ghi chỉ mục mới vào thư mục `update_output`; `--cache` mặc định, `--no-cache` tắt cache LLM; trang này không nêu giới hạn hay khi nào nên index lại [ĐÃ ĐỌC] — [GraphRAG CLI](https://microsoft.github.io/graphrag/cli/). Bản mirror bên thứ ba (đã không còn truy cập, HTTP 410) được snippet tóm tắt là: cần cùng phiên bản và cấu hình nhất quán, nên chạy full index khi đổi prompt/cài đặt đáng kể [CHỈ SNIPPET] — [mintlify mirror](https://www.mintlify.com/microsoft/graphrag/cli/update)
- Một bài arXiv nói đội GraphRAG mô tả lệnh "append" dự kiến đặt thực thể mới vào cộng đồng sẵn có mà không tính lại toàn bộ Leiden (không xác nhận đã phát hành) [CHỈ SNIPPET] — [arXiv 2606.06003](https://arxiv.org/pdf/2606.06003)
- EraRAG: dùng locality-sensitive hashing để cập nhật chỉ chạm các chunk gần, chi phí tỉ lệ với số mục mới [CHỈ SNIPPET] — [arXiv 2506.20963](https://arxiv.org/pdf/2506.20963)
- HippoRAG 2 (arXiv 2502.14802): abstract nêu mục tiêu "non-parametric continual learning for LLMs" và "7% improvement in associative memory tasks"; repo chỉ nhắc kiểm thử tích hợp có "incremental updates" và xoá; không tìm thấy tài liệu API hay bảo đảm cho cập nhật tăng dần [ĐÃ ĐỌC abstract; CHỈ SNIPPET repo] — [arXiv 2502.14802](https://arxiv.org/abs/2502.14802); [HippoRAG GitHub](https://github.com/osu-nlp-group/hipporag)
- Tính không tất định của LLM: tổng quan snippet cho biết nhiều nghiên cứu thấy temperature 0 không bảo đảm đầu ra giống nhau; nguyên nhân gồm batching, kernel không bất biến theo batch, số thực không kết hợp; "hosted API endpoints currently offer no deterministic guarantees" (theo bài trích) [CHỈ SNIPPET] — [arXiv 2408.04667](https://arxiv.org/html/2408.04667v5); [arXiv 2601.19934](https://arxiv.org/html/2601.19934)
- Trích thực thể không tất định: trong thử nghiệm không chính thức, hai lần trích cùng đoạn ở temperature 0,2 cho 94 và 91 thực thể (chưa xác minh nguyên văn); mọi bước sau trích thì tái lập được khi đầu ra trích đã cố định [CHỈ SNIPPET] — [arXiv 2609.11493](https://arxiv.org/pdf/2609.11493)
- Mẫu giảm thiểu: cache đầu ra trích theo chunk, khoá bằng content hash, mô hình và phiên bản prompt, rồi chạy các biến thể Leiden trên đồ thị đã đóng băng [CHỈ SNIPPET] — [preprints.org 202611.1401](https://www.preprints.org/manuscript/202611.1401)
- Leiden: một preprint lập luận tối ưu modularity trên KG thưa có "exponentially many near-optimal partitions" và đề xuất k-core tất định thay thế; các thư viện đưa seed để tái lập [CHỈ SNIPPET] — [arXiv 2603.05207](https://arxiv.org/html/2603.05207)

### Inferences
- [SUY LUẬN] Không nguồn nào đã đọc bảo đảm "incremental == rebuild". Điều kiện đủ để đạt đẳng thức: (1) trạng thái đầu ra là hàm thuần của tập (văn bản nguồn, sự kiện đã trích) theo một thứ tự chuẩn hoá; (2) mọi bước LLM đều cache theo băm (đầu vào, mô hình, PROMPT_VERSION) và đầu ra LLM được ghi thành dữ liệu cố định trước khi dựng; (3) không có bước phụ thuộc thứ tự nạp (khử trùng thực thể, phân cụm cộng đồng, "mới ghi đè cũ"); (4) khi đổi prompt/mô hình thì vô hiệu cache có kiểm soát (như GraphRAG khuyến cáo full index khi đổi prompt, và LightRAG khuyến cáo rebuild khi đổi embedding).
- [SUY LUẬN] Pháp luật có cấu trúc cứng (Điều/Khoản/Điểm, hiệu lực), nên không cần cộng đồng/khử trùng bằng LLM; dựng index từ nhật ký sự kiện tất định tránh trực tiếp các nguồn phân kỳ của Zep/GraphRAG.
- [SUY LUẬN] Graphiti "consistently prioritizes new information" (trích ở trên), tức mặc định cái mới ghi đè cái cũ; điều này có thể sai với luật hồi tố/hoãn hiệu lực. Nguồn đã đọc không nói t_valid được suy ra thế nào, nên chưa khẳng định nó lấy từ ngôn ngữ tự nhiên của episode.
- [SUY LUẬN] Mẫu bi-temporal của Zep đáng mượn ở mức khái niệm (valid time vs record time), nhưng không nên mượn cơ chế vô hiệu hoá bằng LLM.

### Gaps
- Chưa đọc mã/tài liệu LightRAG về thứ tự merge thực thể; chưa có xác nhận LightRAG hay HippoRAG 2 cho kết quả giống hệt dựng lại.
- Chưa có tài liệu chính thức Microsoft về chi phí/giới hạn `graphrag update`; trang mirror đã chết (410).
- Chưa tìm thấy khảo sát "temporal knowledge graph LLM" cụ thể để trích (chỉ thấy survey agent memory arXiv 2602.05665 ở mức snippet); không có số chi phí nạp tăng dần có kiểm chứng.
- Các bài về không tất định và Leiden mới đọc ở mức snippet.

---

## 5. Tham chiếu chéo, uỷ quyền (luật giao nghị định hướng dẫn) và phân tích tác động

### Takeaway
Tài liệu về lan truyền thay đổi qua mạng trích dẫn pháp luật tồn tại ở mức mạng/lý thuyết; hầu như không có công trình đã đọc về "giải chuỗi tham chiếu qua văn bản hướng dẫn" bằng máy có đo. SAT-Graph RAG nêu "hierarchical impact analysis" nhưng chỉ đánh giá định tính.

### Cited Findings
- Nghiên cứu mạng nguồn luật EU (arXiv 1501.05237): kết nối của mạng dựa vào một nhóm nhỏ văn bản rất quan trọng, sửa hoặc bãi bỏ chúng có thể gây "avalanche of unintended consequences" (diễn giải của công cụ tìm kiếm) [CHỈ SNIPPET] — [arXiv 1501.05237](https://arxiv.org/pdf/1501.05237)
- Bài MDPI 2026: văn bản pháp luật liên kết bằng trích dẫn, sửa đổi, bãi bỏ và diễn giải tư pháp; đồ thị trích dẫn thuần có thể bỏ sót khác biệt kiểu cạnh; phần lớn nghiên cứu hiện có xây và phân tích cả mạng một lần thay vì giới hạn vào một thay đổi [CHỈ SNIPPET] — [MDPI Information 17(2):161](https://www.mdpi.com/2078-2489/17/2/161)
- Bằng sáng chế MITRE US10776891B2 mô hình tài liệu pháp lý là nút, trích dẫn là cạnh, dùng để cảnh báo sớm thay đổi chính sách [CHỈ SNIPPET] — [Google Patents](https://patents.google.com/patent/US10776891)
- SAT-Graph RAG: so sánh định tính ba mẫu truy vấn gồm point-in-time, "hierarchical impact analysis" và dựng lại provenance; ghi nhận rằng xử lý đa ngôn ngữ và tham chiếu chéo "need explicit policies before the system is production-ready"; sự kiện pháp lý là nút Action kết thúc phiên bản cũ và tạo phiên bản mới; thành phần không bị sửa được tái sử dụng [ĐÃ ĐỌC] — [arXiv 2505.00039 v4](https://arxiv.org/html/2505.00039v4)
- Một nghiên cứu KG luật Đức có cạnh tham chiếu chéo gắn thẻ từ trích dẫn trong luật và báo cáo phủ 90,3% trích dẫn chuẩn trong phán quyết ở các tập chia thử (chưa xác minh nguyên văn) [CHỈ SNIPPET; chưa rõ nguồn gốc bài] — [CEUR Vol-4340 paper15](https://ceur-ws.org/Vol-4340/paper15.pdf)
- Palmirani/Liga: phát hiện bãi bỏ/ngoại lệ (derogation) bằng AI lai và mô hình hoá bằng AKN XML [CHỈ SNIPPET] — [Liga & Palmirani 2022](https://cris.unibo.it/bitstream/11585/930533/1/liga-palmirani-derogation2022.pdf)
- Mô hình hoá hệ thống pháp luật thành property graph để phát hiện mẫu (arXiv 2406.14935) có trong kết quả tìm Italian consolidation; chưa mở [CHỈ SNIPPET] — [arXiv 2406.14935](https://arxiv.org/html/2406.14935v1)

### Inferences
- [SUY LUẬN] Mô hình thực tế để lan truyền thay đổi: đồ thị có kiểu cạnh (trích dẫn, uỷ quyền "theo quy định của Chính phủ", sửa đổi, bãi bỏ, hướng dẫn thi hành); khi một phiên bản Điều được tạo/kết thúc, duyệt ngược cạnh trích dẫn để đánh dấu phiên bản cần soát; kết quả đánh dấu là "cần xem lại", không tự động sửa.
- [SUY LUẬN] Chuỗi "luật → nghị định → thông tư" cần ghi cả hai khoảng hiệu lực: một câu trả lời đúng ngày X phải chọn phiên bản luật và phiên bản văn bản hướng dẫn đều còn hiệu lực ngày X; hiệu lực của văn bản hướng dẫn có thể kết thúc khác ngày với luật mẹ.

### Gaps
- Không tìm thấy công trình đã đo về giải tham chiếu/uỷ quyền qua văn bản dưới luật và lan truyền sửa đổi; các bài trên chỉ ở mức mạng hoặc định tính.
- Chưa đọc kỹ bất kỳ bài nào ở mục này ngoài SAT-Graph RAG.
- Không tìm thấy tài liệu xử lý "hết hiệu lực một phần" (bãi bỏ một khoản của nghị định) trong chuỗi tham chiếu.

---

## 6. Hợp / không hợp ràng buộc

Ràng buộc: K1 KB cập nhật theo ngày hiệu lực, incremental == rebuild; K2 trả lời có/không/không đủ căn cứ kèm trích Điều/Khoản/Điểm; K3 không gắn một LLM; K4 chỉ thư viện chuẩn Python (BM25 hoặc embedding qua API được, không DB vector); K5 đầu ra LLM qua cổng kiểm bằng máy, không dùng LLM-judge-of-LLM làm chỉ số chính.

### Takeaway
Hợp nhất: mô hình sự kiện–phiên bản (LEGI/legislation.gov.uk/LRMoo) cùng bước "ngày sự kiện → lọc phiên bản → BM25/embedding" (bài TUM, bài thuế Pháp), với phần áp dụng sửa đổi là mã tất định và LLM chỉ trích lệnh có cache theo băm. Không hợp: Graphiti/Zep và GraphRAG làm lõi; sinh văn bản hợp nhất bằng LLM tự do.

### Cited Findings
(đánh giá tổng hợp từ các mục trên; kèm nhãn [SUY LUẬN] vì là phán đoán đối chiếu ràng buộc, không phải phát biểu của nguồn)
- Mô hình dữ liệu kiểu LEGI/legislation.gov.uk/LRMoo (sự kiện → khoảng hiệu lực, phiên bản bất biến định danh bằng ngày): K1 hợp, K2 hợp (định danh đến Điều và dễ thêm Khoản/Điểm), K3 hợp, K4 hợp (JSON/dict + sắp xếp ngày), K5 hợp [SUY LUẬN] — nguồn mục 1.
- Lọc phiên bản theo ngày sự kiện trước truy hồi (RAG-kNN/ToC, LegalSearch-R1, FiscalQA): K1 hợp, K2 hợp, K3 hợp nếu bước trích ngày là regex/đối chiếu hoặc LLM có cổng kiểm; K4 hợp (BM25 tự cài, embedding qua API; bài thuế Pháp dùng BM25 + dense + RRF; không cần DB vector nếu tự cài tìm kiếm) ; K5 hợp một phần (bài thuế Pháp chấm tất định không dùng LLM-judge, nhưng điểm chủ yếu do khớp giá trị số, không kiểm lập luận/trích dẫn Khoản/Điểm; K2 cần cổng riêng kiểm trích dẫn) [SUY LUẬN] — nguồn mục 3.
- Trích lệnh sửa đổi bằng LLM rồi áp dụng bằng mã tất định, kèm kiểm khớp chuỗi cũ: K1 hợp nếu cache theo băm + PROMPT_VERSION; K3 hợp (đầu ra là cấu trúc, đổi mô hình thì kiểm lại); K5 hợp nếu lệnh không khớp thì dừng; rủi ro: tỉ lệ khớp tuyệt đối của hướng LLM trực tiếp thấp (50,3%/20,51%; 61–63% đúng trên số ca xử lý được) nên không dùng sinh văn bản hợp nhất tự do [SUY LUẬN] — nguồn mục 2.
- Legistix kiểu regex/compiler (tất định): hợp K1, K3, K4, K5; hạn chế là công sức viết quy tắc cho tiếng Việt và chỉ có kết quả sơ bộ [SUY LUẬN] — nguồn mục 2.
- Graphiti/Zep làm lõi: không hợp K1 (cạnh vô hiệu hoá bằng LLM, "periodic community refreshes remain necessary", mới luôn thắng cũ), không hợp K4 (cần đồ thị CSDL/Cypher), K5 yếu (quyết định vô hiệu hoá do LLM không có cổng kiểm tất định). Chỉ mượn ý tưởng bi-temporal [SUY LUẬN] — nguồn mục 4.
- LightRAG / HippoRAG 2 / GraphRAG làm lõi: không hợp K1 (không có bảo đảm incremental == rebuild trong tài liệu đã đọc; trích thực thể bằng LLM không tất định ngay cả ở nhiệt độ thấp), K4 (vector DB/thư viện ngoài), K2 (trả lời theo cộng đồng/thực thể khó gắn Điều/Khoản/Điểm chính xác). Có thể dùng cache LLM theo băm như LightRAG khi xoá tài liệu là ý đáng học [SUY LUẬN] — nguồn mục 4.
- SAT-Graph RAG: tư tưởng (tái sử dụng thành phần không đổi, sự kiện Action, SnapshotLast phá hoà) hợp K1/K2; thực thi bằng đồ thị ngoài thì không hợp K4; không có đo định lượng nên chưa dùng làm bằng chứng hiệu quả [SUY LUẬN] — nguồn mục 3.

### Inferences
- [SUY LUẬN] Thiết kế gọn nhất thoả cả năm ràng buộc: (1) nhật ký sự kiện (văn bản nguồn, đích, thao tác, ngày hiệu lực) là nguồn chân lý; (2) trạng thái từng Điều/Khoản/Điểm tại ngày X là hàm tất định của nhật ký; (3) LLM chỉ ở hai chỗ (trích lệnh sửa đổi; trích ngày sự kiện từ câu hỏi) với cache khoá theo băm và cổng kiểm máy; (4) truy hồi BM25 (tuỳ chọn embedding API) chỉ trên các phiên bản hiệu lực ngày X; (5) trả lời "không đủ căn cứ" khi chưa có phiên bản/ngày hoặc chuỗi tham chiếu chưa giải được.
- [SUY LUẬN] Kiểm incremental == rebuild có thể làm bằng máy: băm toàn bộ trạng thái (mọi phiên bản + khoảng hiệu lực) sau cập nhật tăng dần và sau dựng lại từ đầu, hai băm phải bằng nhau.

### Gaps
- Chưa có bằng chứng nào đã đo về hiệu quả các phương án trên cho luật lao động tiếng Việt; mọi phán đoán ở trên là suy luận từ tài liệu nước ngoài.
- Chưa đọc mã nguồn các hệ thống để xác minh thứ tự merge hay tính tất định.
