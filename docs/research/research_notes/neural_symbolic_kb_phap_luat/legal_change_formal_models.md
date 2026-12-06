# Mô hình hình thức của thay đổi pháp luật theo thời gian và bảo trì tăng dần KB quy phạm

Ghi chú soạn 2026-12-06, bổ sung cho `docs/research/research_notes/llm_legal_kb_new_approach/temporal_versioned_kb.md` (file đó đã phủ: AKN Work/Expression/Manifestation, legislation.gov.uk effects, LEGI, ELI, sinh bản hợp nhất bằng LLM của Etcheverry/Prior/Silber, SAT-Graph RAG 2505.00039, Graphiti/LightRAG, Liga và Palmirani về derogation; không lặp lại ở đây).

**Cách đọc nhãn**

- [ĐỌC TOÀN VĂN]: tôi tải PDF/HTML gốc về máy, đổi sang văn bản (macOS PDFKit) và đọc đúng phần được trích. Phạm vi đọc ghi ngay sau nhãn. Không có nghĩa là đã kiểm chứng kết quả của bài, chỉ là đã thấy chữ gốc.
- [QUA TÓM TẮT]: chỉ thấy qua tóm tắt của WebFetch hoặc đoạn kết quả WebSearch. Người viết báo cáo không nên đưa vào văn bản cuối như khẳng định nếu chưa mở bản gốc. Nhãn này cũng áp cho mọi con số.
- Siêu dữ liệu trích dẫn (tác giả, nơi đăng, năm, DOI) đã được đối chiếu qua Crossref API (api.crossref.org) cho mọi mục có DOI; chỗ không có thì ghi rõ. Crossref chỉ xác nhận siêu dữ liệu, không xác nhận nội dung. Bài JURIX 2005 không có trên Crossref nên tác giả lấy từ chính PDF.
- Mệnh đề [SUY LUẬN] chỉ nằm ở mục Inferences.
- Không mở, không thu thập bộ câu hỏi/đáp pháp luật nào. Có một bài benchmark hỏi đáp pháp luật Hàn Quốc hiện ra trong kết quả tìm kiếm; tôi chỉ xem trang tóm tắt để biết nó không liên quan rồi bỏ, không dùng.
- Phạm vi: không tra văn bản pháp luật Việt Nam gốc trong đợt này (chỉ ba nguồn thứ cấp về hợp nhất ở Phần 1); mọi ánh xạ sang Bộ luật Lao động là [SUY LUẬN].

---

## 1. Toán tử hình thức cho sửa đổi, thay thế, bãi bỏ, huỷ bỏ (annulment), hồi tố

### Takeaway
Có hai họ mô hình: (a) mô hình dữ liệu/đánh dấu (AKN `textualMod`, LegalRuleML `TemporalCharacteristic`) mô tả thao tác và trạng thái nhưng không có ngữ nghĩa suy diễn về hồi tố; (b) mô hình logic (Governatori, Palmirani, Rotolo, Sartor và cộng sự) coi sửa đổi là hàm trên quy tắc có chỉ số thời gian và xử lý hồi tố bằng "viewpoint" hai trục thời gian, nhưng chưa có định lý về tính hội tụ hay "tăng dần bằng dựng lại" trong phần tôi đọc được.

### Cited Findings

Họ (b), logic.
- Bài "Norm Modifications in Defeasible Logic" (Governatori, Palmirani, Riveret, Rotolo, Sartor) chia thay đổi thành bốn nhóm: "(1) textual changes, (2) change of the norm scope, (3) temporal changes, (4) normative system changes"; tập trung vào ba loại: "substitution", "derogation" và "annulment (which cancels ex tunc a provision and prevents it to produce any normative effect)" [ĐỌC TOÀN VĂN: toàn bộ PDF 10 trang từ phần tóm tắt đến §6; tên file jurix.nl/pdf/j05-03.pdf, trang bìa mang mẫu "Book Title, IOS Press, 2003" nên năm/nơi đăng lấy theo URL và kết quả tìm kiếm là JURIX 2005, chưa đối chiếu nguồn thứ hai] — [PDF](https://jurix.nl/pdf/j05-03.pdf)
- Cùng bài: quy tắc có nhãn và nhãn là hàm theo thời gian ("every rule label r is a function r : T → Rules"); bộ sửa đổi là hàm "m : T × Rules → T × Rules"; các bộ sửa đổi cụ thể là Annulment, PSubstitution (thay một phần), TSubstitution (thay toàn bộ), Derogate (derogation sinh thêm một quy tắc ngoại lệ r′ và một defeater r″). Annulment gán cho r "the empty rule" tại thời điểm hiệu lực của sửa đổi [ĐỌC TOÀN VĂN, §2] — [PDF](https://jurix.nl/pdf/j05-03.pdf)
- Hai trục thời gian trong một ký hiệu: "r1 : t1@t2 represents a rule r1 in force at time t2 and effective from time t1"; kết luận được ký hiệu theo viewpoint: "+∂O@t1 q : t0 means ... Oblq holds at time t0 when we use the rules in force in the normative system at time t1" [ĐỌC TOÀN VĂN, §2 và §4] — [PDF](https://jurix.nl/pdf/j05-03.pdf)
- Xung đột giữa các sửa đổi (Bảng 1): ví dụ Annulment(r) xung đột với mọi PSubstitution/TSubstitution/Derogate trên r hoặc trên r′, r″; bài nhấn mạnh "in all cases a conflict obtains only if the conflicting modifications apply to the same time instant" [ĐỌC TOÀN VĂN, §3] — [PDF](https://jurix.nl/pdf/j05-03.pdf)
- Hồi tố: sửa đổi hồi tố "lead to the forking (branching) of the versioning chain of modifications in order to keep trace both of the past modifications and of the new versioning chains" [ĐỌC TOÀN VĂN, §1] — [PDF](https://jurix.nl/pdf/j05-03.pdf). Ví dụ trong §5: một meta-rule huỷ quy tắc r có hiệu lực hồi tố về mốc 3 được phát biểu tại viewpoint 5; kết quả là từ viewpoint 5 không suy ra được hệ quả của r nữa, còn từ viewpoint nhỏ hơn thì vẫn suy ra [ĐỌC TOÀN VĂN, §5].
- Giới hạn của bài đó (tự nêu): chỉ đưa một phần điều kiện chứng minh ("It is not possible to give the complete set of proof condition in this paper"); coi quy tắc là đơn vị nguyên tử của điều khoản; không có định lý, mệnh đề hay chứng minh nào trong văn bản (tôi tìm các từ theorem/proposition/lemma/confluen/commut, không có); phần Summary chỉ nói đã "showed that the formalism ... is able to deal with complex scenarios such as retroactivity and time-forking" [ĐỌC TOÀN VĂN] — [PDF](https://jurix.nl/pdf/j05-03.pdf)
- Phiên bản sau: Governatori, Rotolo, Riveret, Palmirani, Sartor, "Variants of temporal defeasible logics for modelling norm modifications", ICAIL 2007, tr. 155-159. Theo kết quả tìm kiếm, các biến thể phân biệt trường hợp sửa đổi đổi quy tắc nhưng kết luận cũ vẫn tồn tại với trường hợp kết luận cũng bị chặn [QUA TÓM TẮT] — [Crossref](https://doi.org/10.1145/1276318.1276347)
- Governatori và Rotolo, "Changing legal systems: legal abrogations and annulments in Defeasible Logic", Logic Journal of the IGPL 18(1), 157-194 (2010; bản online 24/12/2009): theo tóm tắt tìm kiếm, bài kết luận rằng belief revision và base revision gặp khó với bãi bỏ/huỷ bỏ nên đề xuất mở rộng thời gian cho Defeasible Logic [QUA TÓM TẮT] — [DOI](https://doi.org/10.1093/jigpal/jzp075). Phần I, "Revision of Defeasible Theories", DEON 2008, tr. 3-18 [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref chỉ xác nhận siêu dữ liệu] — [DOI](https://doi.org/10.1007/978-3-540-70525-3_2)
- Rotolo, "Retroactive Legal Changes and Revision Theory in Defeasible Logic", DEON 2010, LNCS 6181, tr. 116-131. Theo tóm tắt tìm kiếm: mô hình hai dòng thời gian (một nội tại của một phiên bản hệ thống pháp luật, một theo dõi tiến hoá của hệ thống) và với một số giới hạn, ý tưởng base revision áp vào Defeasible Logic nắm được một phần của huỷ bỏ và bãi bỏ [QUA TÓM TẮT; Springer chặn, không mở được toàn văn] — [DOI](https://doi.org/10.1007/978-3-642-14183-6_10)
- Tamargo, Martinez, Rotolo, Governatori, "An axiomatic characterization of temporalised belief revision in the law", Artificial Intelligence and Law 27(4), 347-367 (2019). Theo tóm tắt tìm kiếm: toán tử belief revision có khoảng thời gian, có định nghĩa kiến thiết và đặc trưng hoá tiên đề bằng định lý biểu diễn (representation theorems); bản trước ở JURIX 2017 [QUA TÓM TẮT; toàn văn bị Cloudflare chặn] — [DOI](https://doi.org/10.1007/s10506-019-09241-4)
- Nền tảng belief revision: Alchourrón, Gärdenfors, Makinson, "On the logic of theory change: Partial meet contraction and revision functions", Journal of Symbolic Logic 50, 510-530 (1985) [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref chỉ xác nhận siêu dữ liệu] — [DOI](https://doi.org/10.2307/2274239). Alchourrón và Makinson, "Hierarchies of Regulations and their Logic", trong Hilpinen (ed.), New Studies in Deontic Logic, 1981, tr. 125-148 [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận siêu dữ liệu] — [DOI](https://doi.org/10.1007/978-94-009-8484-4_5). Một nguồn thứ cấp trong kết quả tìm kiếm nói AGM liên hệ contraction với bãi bỏ quy phạm (derogation) và revision với sửa đổi (amendment) [QUA TÓM TẮT, nguồn thứ cấp].

Họ (a), đánh dấu/dữ liệu.
- AKN Part 1: `<textualMod>` có `@type` gồm repeal, substitution, insertion, join, split, renumbering; `<source>` là nơi sửa đổi được nêu, `<destination>` là IRI nơi áp dụng với `@pos` ∈ {after, before, end, start, inside, unspecified}; có `@exclusion` "a boolean data that indicates that exists exception avoiding an automatic consolidation"; `activeModifications` là siêu dữ liệu sửa đổi do văn bản hiện tại gây ra cho văn bản khác, `passiveModifications` là sửa đổi mà văn bản hiện tại nhận [ĐỌC TOÀN VĂN: tải bản HTML OASIS Standard 29/8/2018 về máy và tra cứu; câu mô tả nguyên văn: "The following table provides some examples of textual modifications: repeal, substitution, insertion, split, join, renumbering"; riêng các giá trị `@pos` và câu giải thích `@exclusion` lấy từ tóm tắt WebFetch nên là [QUA TÓM TẮT]] — [OASIS AKN Part 1](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/akn-core-v1.0-part1-vocabulary.html)
- AKN: tài liệu `multipleVersions` đánh dấu từng đoạn bằng `@start`, `@end`, `@startEfficacy`, `@endEfficacy`; `@start` không có `@end` là đoạn thêm bởi sửa đổi còn hiệu lực; `@end` không có `@start` là đoạn gốc đã bị bãi bỏ [QUA TÓM TẮT cho hai câu quy ước này; tên thuộc tính `@start`, `@end` "(for validity)", `@startEfficacy`, `@endEfficacy` "(for efficacy)" và `@status` thấy nguyên văn trong tài liệu: ĐỌC TOÀN VĂN] — cùng URL. Ví dụ `temporalData` trong tài liệu dùng `timeInterval refersTo="#inforce"` và `refersTo="#efficacy"` [ĐỌC TOÀN VĂN].
- LegalRuleML 1.0 (OASIS Standard, 30/8/2021): `TemporalCharacteristic` là "a pair of Time with a qualification, which consists of a Legal Status and a Status Development, such that the qualification holds at the Time"; §4.3.5 nói chuẩn mô hình ba trục pháp lý: hiệu lực ("come into force (entry)"), "efficacy", "applicability", và chỉ mô hình các khoảng của hiệu lực quy tắc, không mô hình thời gian của sự kiện nằm trong nội dung điều khoản [ĐỌC TOÀN VĂN: glossary, §2.3, §4.3.5 và các ví dụ 26-27 của bản PDF 92 trang] — [PDF](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.pdf)
- LegalRuleML không có phép toán sửa đổi: "Override" chỉ là "an indication that a Legal Rule takes precedence over another Legal Rule", "an instance in a defeasible priority relation"; thuộc tính là `@over` và `@under`; tôi không thấy Override gắn với thời gian hay nguồn của thứ tự ưu tiên [ĐỌC TOÀN VĂN: định nghĩa glossary và đoạn thảo luận quan hệ ưu tiên tr. 21/92; kiểm bằng grep trên toàn văn] — cùng PDF.
- Cùng PDF: ví dụ US Code 17 §504 mô hình ba phiên bản có hiệu lực (1976, 1988, 1999) như ba tập quy tắc theo thời điểm hiệu lực, tức biểu diễn kết quả hợp nhất chứ không biểu diễn phép sửa đổi [ĐỌC TOÀN VĂN, §6.3 phần đầu].
- Bối cảnh Việt Nam (chỉ để định vị): cổng Bộ Tư pháp cho biết Pháp lệnh số 01/2026/UBTVQH16 của Uỷ ban Thường vụ Quốc hội khoá XVI, sửa đổi, bổ sung một số điều của Pháp lệnh Hợp nhất văn bản quy phạm pháp luật, thông qua 10/6/2026, có hiệu lực 1/7/2026; trang nói văn bản hợp nhất "được cơ quan, tổ chức, cá nhân sử dụng làm căn cứ chính thức trong viện dẫn và áp dụng pháp luật" [QUA TÓM TẮT: đã mở trang bằng WebFetch nhưng công cụ chỉ trả bản tóm tắt; câu trích do công cụ trả] — [Bộ Tư pháp](https://moj.gov.vn/portal/tin-tuc/chi-tiet/phap-lenh-so-012026ubtvqh16-oi-moi-manh-me-cong-tac-hop-nhat-van-ban-tgnz11c116.html)

### Inferences
- [SUY LUẬN] Từ vựng thao tác tối thiểu cho yêu cầu (3) có thể lấy hợp của hai họ: {insertion, substitution (một phần/toàn bộ), repeal (toàn phần/một phần), annulment (ex tunc), derogation (thêm ngoại lệ), renumbering, join/split} với đích là đường dẫn đến Điều/Khoản/Điểm và với hai ngày riêng (có hiệu lực, bắt đầu áp dụng). "Bãi bỏ một khoản của nghị định" tương ứng repeal với `destination` ở mức Khoản; "sửa đổi cụm từ" tương ứng PSubstitution.
- [SUY LUẬN] Hồi tố trong họ logic là "xem từ viewpoint nào": cùng một Điều có thể có hai kết quả tuỳ mốc quan sát. Trong KB bằng Python, đó là khoá `(ngày hiệu lực t, ngày biết/nạp s)` (xem Phần 4), và "hồi tố" là một sửa đổi có hiệu lực t < s.
- [SUY LUẬN] Các bài logic cho thấy loại thao tác cần được chuẩn hoá trước khi cài đặt, không cung cấp thuật toán cài đặt; AKN cung cấp từ vựng và các thuộc tính, không cung cấp ngữ nghĩa khi hai sửa đổi đụng nhau (chỉ có cờ `@exclusion` để tránh hợp nhất tự động).

### Gaps
- Không mở được toàn văn Rotolo 2010, Governatori và Rotolo 2010 (IGPL), Tamargo và cộng sự 2019 (Springer/Cloudflare/EUI chặn); mọi nhận xét về các bài này là mức tóm tắt tìm kiếm. Chưa biết bài nào có định lý về hội tụ.
- Trong toàn văn AKN Part 1 (OS 2018) tôi không thấy từ "retroactiv", "ultra", "postpone" hay "delegat" (grep trên bản HTML đã tải). Một kết quả tìm kiếm về bài Bologna nói AKN có siêu dữ liệu với giá trị "retroactivity", "extra-efficacy", "postponement of efficacy" [QUA TÓM TẮT]; điều này không có trong Part 1, có thể nằm ở Part 2 (lược đồ) hoặc bản khác của quy cách; chưa kiểm.

### Danh mục trích dẫn (siêu dữ liệu đã đối chiếu Crossref, ngoại lệ ghi rõ)
- G. Governatori, M. Palmirani, R. Riveret, A. Rotolo, G. Sartor, "Norm Modifications in Defeasible Logic", JURIX 2005 (tác giả lấy từ PDF; Crossref không tìm ra mục này; nơi đăng và năm chưa xác minh bằng nguồn thứ hai).
- G. Governatori, A. Rotolo, R. Riveret, M. Palmirani, G. Sartor, ICAIL 2007, DOI 10.1145/1276318.1276347.
- G. Governatori, A. Rotolo, "Changing legal systems: legal abrogations and annulments in Defeasible Logic", Logic J. IGPL 18, 157-194, DOI 10.1093/jigpal/jzp075.
- A. Rotolo, DEON 2010, LNCS 6181, tr. 116-131, DOI 10.1007/978-3-642-14183-6_10 (tác giả duy nhất theo Crossref).
- L. H. Tamargo, D. C. Martinez, A. Rotolo, G. Governatori, AI&Law 27, 347-367, DOI 10.1007/s10506-019-09241-4.
- C. E. Alchourrón, P. Gärdenfors, D. Makinson, J. Symbolic Logic 50, 510-530, DOI 10.2307/2274239.
- C. E. Alchourrón, D. Makinson, "Hierarchies of Regulations and their Logic", 1981, DOI 10.1007/978-94-009-8484-4_5.
- OASIS LegalRuleML Core Specification v1.0, OASIS Standard 30/8/2021, "Edited by Monica Palmirani, Guido Governatori, Tara Athan, Harold Boley, Adrian Paschke, and Adam Wyner" [ĐỌC TOÀN VĂN, trang bìa của PDF].

---

## 2. Từ văn bản sửa đổi sang thao tác (insert/replace/delete tại đường dẫn): phân tích và độ chính xác

### Takeaway
Chỉ có một con số tôi thấy: bộ phân tích dựa ngữ pháp hình thức của Hạ viện Mỹ (trên 94% cụm sửa đổi, đang dùng thật, [QUA TÓM TẮT] trang nhà xuất bản). TULSI có đánh giá thực nghiệm nhưng tôi chưa thấy số liệu; bộ phát hiện lai ICAIL 2013 và bộ hợp nhất tiếng Nhật 2008 tôi chưa mở nội dung. Bằng chứng LLM đã nằm trong file trước (không lặp lại). Tôi không tìm thấy công trình nào cho tiếng Việt.

### Cited Findings
- Mador-Haim và Hershowitz, "Executing United States Bills into Law: A Working Application in the United States House", JURIX 2023 (FAIA 379, tr. 237-246): hệ thống thực thi dự luật như sửa đổi vào luật hiện hành, dựa trên ngữ pháp hình thức gồm CIMPL (trích dẫn luật hiện hành) và AMPL (ngôn ngữ chỉ thị sửa); trang nhà xuất bản nêu "greater than 94% accuracy in parsing amendatory phrases"; hệ thống được dùng thật ở Hạ viện để sinh báo cáo Comparative Print; trang tóm tắt không nêu danh sách thao tác, cũng không nêu mẫu đo hay thước đo chính xác [QUA TÓM TẮT: WebFetch trang IOS Press; PDF không tải được] — [IOS Press](https://ebooks.iospress.nl/doi/10.3233/FAIA230969)
- Lesmo, Mazzei, Palmirani, Radicioni, "TULSI: an NLP system for extracting legal modificatory provisions", AI&Law 21(2), 139-172 (2013): hệ thống phân tích cú pháp sâu rút ra điều khoản sửa đổi và chú thích chúng; có đánh giá thực nghiệm nhưng tôi chưa thấy số liệu [QUA TÓM TẮT; Springer và iris.unito bị chặn] — [DOI](https://doi.org/10.1007/s10506-012-9127-6)
- Gianfelice, Lesmo, Palmirani, Perlo, Radicioni, "Modificatory provisions detection: a hybrid NLP approach", ICAIL 2013, tr. 43-52: kết hợp phân tích cú pháp và biểu thức chính quy để phát hiện loại sửa đổi [QUA TÓM TẮT, từ kết quả tìm kiếm] — [DOI](https://doi.org/10.1145/2514601.2514607). Mazzei, Radicioni, Brighi, "NLP-based extraction of modificatory provisions semantics", ICAIL 2009, tr. 50-57 [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận siêu dữ liệu] — [DOI](https://doi.org/10.1145/1568234.1568241). Palmirani và Brighi, "Model Regularity of Legal Language in Active Modifications", LNCS (2010), tr. 54-73 [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận siêu dữ liệu] — [DOI](https://doi.org/10.1007/978-3-642-16524-5_5)
- Ogawa, Inagaki, Toyama, "Automatic Consolidation of Japanese Statutes Based on Formalization of Amendment Sentences", trong New Frontiers in Artificial Intelligence (JSAI 2007 revised papers), LNCS 4914, tr. 363-376 (2008): tiêu đề nói hợp nhất tự động dựa trên hình thức hoá câu sửa đổi; tôi chưa mở nội dung nên không có số liệu [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận tác giả/tiêu đề; nội dung chưa mở] — [DOI](https://doi.org/10.1007/978-3-540-78197-4_34)
- Vagnoni và Palmirani, "Detecting Transitional Provisions in EU Legislation with Hybrid AI for Better Regulation", ICEDEG 2025, tr. 190-197: phát hiện và đánh dấu điều khoản chuyển tiếp và điều khoản cuối trong luật EU, so sánh bốn cách (có pipeline regex và pipeline spaCy), các khái niệm thời gian gồm hồi tố (retroactivity), hoãn (postponement), ngày tương đối, hiệu lực, áp dụng và sunset; không có số liệu trong tóm tắt tôi thấy [QUA TÓM TẮT; PDF bị chặn] — [DOI](https://doi.org/10.1109/ICEDEG65568.2025.11081693)
- Số liệu LLM đã có trong file trước (Etcheverry và cộng sự; Prior và cộng sự NLLP 2025; Silber 2301.06469) không nhắc lại ở đây.

### Inferences
- [SUY LUẬN] Hướng được dùng thật ở quy mô lớn nhất (Hạ viện Mỹ) là ngữ pháp hình thức tất định cho cụm chỉ thị sửa đổi cộng một ngữ pháp riêng để trích dẫn đích. Hai ngữ pháp tách nhau (CIMPL vs AMPL) khớp với thiết kế "LLM trích lệnh có cổng kiểm, mã tất định áp dụng" đã nêu ở file trước. Quy ước tiếng Việt ("Sửa đổi, bổ sung khoản 2 Điều 5 như sau", "Bãi bỏ điểm a khoản 3 Điều 10") đều đều hơn tiếng Anh nên ngữ pháp hẹp có triển vọng; chưa có số đo.
- [SUY LUẬN] Điều khoản chuyển tiếp là loại sửa đổi riêng cần mô hình (Phần 4); bài Vagnoni và Palmirani cho thấy đã có công trình coi phát hiện chúng là bài toán riêng.

### Gaps
- Không có số đo chính xác cho TULSI và bộ Nhật (không mở được toàn văn).
- Không có công trình phân tích câu lệnh sửa đổi cho tiếng Việt: [CHƯA TÌM THẤY]; truy vấn đã chạy ở Phần "Chưa ai làm".

---

## 3. Tính chất: "tăng dần == dựng lại", hội tụ/giao hoán, thứ tự, hồi tố, luỹ đẳng; TMS, Datalog tăng dần

### Takeaway
Tiêu chí "cập nhật tăng dần cho ra đúng kết quả dựng lại từ đầu" là tiêu chí chuẩn trong bảo trì vật chất hoá Datalog (có định lý), và ở bài DKE 2005 về XML quy phạm thì tiêu chí được thay bằng bất biến lược đồ cộng độ phức tạp tuyến tính. Tôi không tìm thấy công trình nào áp tiêu chí đẳng thức cho KB quy phạm, cũng không có định lý hội tụ/giao hoán cho các sửa đổi.

### Cited Findings
- Hu, Motik, Horrocks, "Optimised Maintenance of Datalog Materialisations", AAAI 2018 (arXiv 1711.03987 v2): vật chất hoá phải cập nhật khi dữ kiện đầu vào đổi; "Recomputing the materialisation from scratch whenever the explicit facts change can be expensive"; thêm dữ kiện xử lý được bằng seminaïve, còn xoá khó hơn vì phải kiểm tra dữ kiện bị xoá có còn suy dẫn khác không; DRed xoá quá tay rồi suy lại. Định lý 1: "Algorithm 2 correctly updates I = mat(Π, E) to I′ = mat(Π, E′) for E′ = (E \ E−) ∪ E+", tức bằng đúng vật chất hoá của đầu vào mới [ĐỌC TOÀN VĂN: tóm tắt, §1, phát biểu Định lý 1; chứng minh ở Phụ lục A tôi không đọc từng bước] — [arXiv](https://arxiv.org/pdf/1711.03987); siêu dữ liệu AAAI: [DOI](https://doi.org/10.1609/aaai.v32i1.11554)
- Phiên bản tạp chí: Motik, Nenov, Piro, Horrocks, "Maintenance of datalog materialisations revisited", Artificial Intelligence 269, 76-136 (2019) [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận siêu dữ liệu; nội dung chưa đọc] — [DOI](https://doi.org/10.1016/j.artint.2018.12.004). Hu và cộng sự gán DRed cho "Gupta, Mumick, and Subrahmanian 1993" và Staudt và Jarke 1996 [ĐỌC TOÀN VĂN, §1 bài Hu và cộng sự]; bài gốc là Gupta, Mumick, Subrahmanian, "Maintaining views incrementally", SIGMOD Record 22, 157-166 (1993) [siêu dữ liệu Crossref; chưa mở bài] — [DOI](https://doi.org/10.1145/170036.170066)
- Truth maintenance: Doyle, "A truth maintenance system", Artificial Intelligence 12, 231-272 (1979) [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận siêu dữ liệu; nội dung chưa đọc] — [DOI](https://doi.org/10.1016/0004-3702(79)90008-0)
- Grandi, Mandreoli, Tiberio, "Temporal modelling and management of normative documents in XML format", Data & Knowledge Engineering 54, 327-354 (2005): mô hình đa phiên bản; thao tác `changeText` thêm phiên bản mới và đồng thời `restrictTimestamps` cho các phiên bản anh em ("the temporal pertinence of sibling versions must be disjoint" theo mô tả tại §3) và `extendTimestamps` cho phiên bản cha; bài khẳng định "The changeText algorithm is correct as it produces an XML document complying with the XML schema and the inheritance semantics of our model" và Mệnh đề 3.3: độ phức tạp xấu nhất tuyến tính theo số nút; thao tác này làm được cả "a suspension or an abrogation" khi đặt đầu mút kết thúc là UC (until changed). Bài đã cài thử nghiệm và đo thời gian truy vấn trên ba tập tài liệu (có truy vấn theo bốn chiều thời gian) [ĐỌC TOÀN VĂN: tóm tắt, §1-2, §3 thuật toán changeText và Mệnh đề 3.1-3.3, §5 phần thực nghiệm; không đọc mọi chi tiết schema] — [DOI](https://doi.org/10.1016/j.datak.2004.11.002)
- Thực tiễn lập pháp về sửa đổi đụng nhau: Bang California coi là xung đột khi hai dự luật cùng sửa một điều trong cùng năm và dùng "double-jointing" để tránh "chaptering out"; luật New Zealand gộp bằng bản hợp nhất có ngày "Version as at" và các sửa đổi trong cùng một đạo luật có thể có ngày hiệu lực khác nhau [QUA TÓM TẮT, kết quả tìm kiếm của truy vấn về "commutativity order of amendments"] — [California Globe](https://californiaglobe.com/articles/what-is-a-conflict-in-california-legislation), [NZ legislation](https://legislation.govt.nz/learn-more/guide-to-new-zealand-legislation/about-amendment-legislation/)
- Mô hình logic: Bảng 1 của JURIX 2005 chỉ liệt kê xung đột giữa các sửa đổi cùng một thời điểm (xem Phần 1) [ĐỌC TOÀN VĂN].

### Inferences
- [SUY LUẬN] Hình dạng tiêu chí đúng cho KB này: gọi `S(log, t, s)` là hàm tất định từ nhật ký sự kiện đến ảnh chụp tại ngày hiệu lực t và ngày biết s. Thuộc tính cần kiểm: P1 `increment(S, ev) == rebuild(log + ev)` trên mọi t (so băm toàn bộ trạng thái, giống Định lý 1 của Hu và cộng sự); P2 (không phá phần đã có) mọi `t` nhỏ hơn ngày hiệu lực nhỏ nhất của văn bản mới thì ảnh chụp không đổi; P3 luỹ đẳng: nạp lại cùng văn bản là không thay đổi gì; P4 hoán vị thứ tự nạp cho cùng ảnh chụp khi mọi sửa đổi trên cùng một đích có ngày hiệu lực phân biệt và việc áp dụng theo thứ tự ngày hiệu lực; P5 với `s` nhỏ hơn thời điểm nạp, câu trả lời không đổi.
- [SUY LUẬN] Vì Bảng 1 chỉ có xung đột "cùng thời điểm", suy ra điều kiện cần cho P4: nếu hai sửa đổi cùng đích và cùng ngày hiệu lực thì cần quy tắc phá hoà tường minh (ví dụ theo thứ bậc văn bản rồi ngày ban hành) hoặc phải dừng và báo; đây là suy luận từ cấu trúc bảng, không phải khẳng định của bài. Chưa có định lý hội tụ nào để dựa vào.
- [SUY LUẬN] Định lý DRed có đối tượng là cập nhật tập dữ kiện với chương trình Π cố định. Sửa đổi pháp luật đổi chính tập quy tắc. Cách khớp là coi quy tắc/điều khoản là dữ kiện có khoảng hiệu lực (như `Version` của SAT-Graph ở file trước và `r : T → Rules` của bài logic), khi đó nạp văn bản mới là thêm dữ kiện. Bài Hu và cộng sự làm việc với "datalog with stratified negation" và Định lý 1 phát biểu cho chương trình có phân tầng λ [ĐỌC TOÀN VĂN: §2 và phát biểu Định lý 1], nên phủ định phân tầng được phủ; phủ định mặc định kiểu defeasible (ngoại lệ có độ ưu tiên) thì chưa nằm trong phạm vi định lý, phải quy về chương trình phân tầng mới dùng được.
- [SUY LUẬN] Với KB cỡ Bộ luật Lao động (220 Điều) cộng vài chục văn bản hướng dẫn, dựng lại toàn bộ rẻ hơn nhiều so với bảo trì tinh vi; vì vậy giá trị của Định lý 1 là tiêu chí kiểm (oracle) chứ không phải kỹ thuật cần cài.

### Gaps
- Không tìm thấy định lý hội tụ/giao hoán cho phép sửa đổi, hay công trình nói về "luỹ đẳng" cho nạp văn bản pháp luật.
- Chưa tìm thấy công trình áp incremental Datalog/TMS cho quy phạm có sửa đổi; không xác minh được "Differential dataflow" (McSherry và cộng sự): Crossref trả về "Naiad" (SOSP 2013) và bài CACM 2016 "Incremental, iterative data processing with timely dataflow", không phải bài tôi định tìm, nên không trích dẫn mục này.
- Không đọc Phụ lục A (chứng minh) của Hu và cộng sự.

---

## 4. Hiệu lực tại thời điểm t và phiên bản nào được áp dụng: lưỡng thời gian (valid time vs transaction time)

### Takeaway
Công trình trung tâm là Grandi, Mandreoli, Tiberio (DKE 2005) với bốn chiều thời gian: công bố, hiệu lực (validity), hiệu quả/áp dụng (efficacy), giao dịch (transaction). De Martim (arXiv 2510.06002, v3 4/2026) thêm API lưỡng thời gian dạng hiện đại. LegalRuleML có ba trục (entry, efficacy, applicability) nhưng không có thời gian giao dịch.

### Cited Findings
- Grandi và cộng sự định nghĩa bốn chiều: "Publication time ... a global and unchangeable property"; "Validity time. It is the time (some part of) the norm is in force"; "Efficacy time. It is the time (some part of) the norm can be applied to a concrete case ... it can be the case that an abrogated norm continues to be applicable to a limited number of cases"; "Transaction time. It is the time (some part of) the norm is stored in a computer system" [ĐỌC TOÀN VĂN, §1-2] — [DOI](https://doi.org/10.1016/j.datak.2004.11.002)
- Cùng bài, ví dụ cho khác biệt hiệu lực và hiệu quả: điều sửa đổi đã có hiệu lực từ 2002 nhưng tự ghi "The present Article becomes effective from 2003", nên phiên bản mới "though valid, it has no efficacy yet" và phiên bản cũ vẫn được áp dụng trong 2002; ví dụ chuyển đổi sang đồng Euro. Ví dụ cho thời gian giao dịch: viên chức dùng bản hợp nhất cũ trong hệ thống nên quyết định sai, và thời gian giao dịch cho phép chứng minh hệ thống đã lưu phiên bản đúng muộn (nạp hồi tố) [ĐỌC TOÀN VĂN, §1] — cùng bài.
- Bài cũng nói validity và efficacy "both have the semantics of valid time but represent different and independent valid time notions", còn chỉ khẳng định "retroactive modifications cannot be excluded a priori" [ĐỌC TOÀN VĂN, §1].
- Ngôn ngữ truy vấn của bài có chỉ định điều kiện theo từng chiều (PUBLICATION, VALIDITY, EFFICACY, TRANSACTION), mặc định lấy phiên bản hiện hành theo giao dịch; kết quả có thể là "thick timeslice" (nhiều phiên bản khớp) [ĐỌC TOÀN VĂN, §4] — cùng bài.
- De Martim, "Deterministic Legal Agents: A Canonical Primitive API for Auditable Reasoning over Temporal Knowledge Graphs", arXiv 2510.06002 v3, 28/4/2026 (Hudson de Martim, Federal Senate of Brazil): mô hình `Action` là toán tử đổi trạng thái với các trường `eventTime`, `validityInterval`, `applicabilityInterval` (tuỳ chọn, "to model vacatio legis"), `sourceVersionIds`, `terminatesVersionIds`, `producesVersionIds`; quy ước "a Creation has only producesVersionIds; a pure Revocation has only terminatesVersionIds; a standard Amendment has both"; chia sẻ cấu trúc ("new versions are instantiated only for the affected path; sibling components that were not modified retain their original pointers"); lưỡng thời gian "valid time ... transaction time" với tham số `at` và `observerTime` ở primitive `getValidVersions(itemId, at?, observerTime?)`; nhấn mạnh bài là "not an empirical benchmark, but a formal architectural specification" [ĐỌC TOÀN VĂN: tóm tắt, mô tả mô hình dữ liệu Action/Relation, phần Bi-Temporal Foundations; không đọc các ví dụ Brazil chi tiết] — [arXiv](https://arxiv.org/pdf/2510.06002)
- Kết quả tìm kiếm cho thấy bài arXiv 2506.07853 (LRMoo, Brazil, phủ ở file trước) và một bài khác 2026 cùng lập luận rằng cần valid time trực giao với transaction time [QUA TÓM TẮT] — không dùng làm bằng chứng riêng.
- Grandi định nghĩa valid time và transaction time theo văn liệu CSDL thời gian, và trích tài liệu tham khảo [22] là Jensen, Dyreson và cộng sự, "The consensus glossary of temporal database concepts—February 1998 version", LNCS 1399, tr. 367-405 (1998) [ĐỌC TOÀN VĂN: danh mục tham khảo của Grandi; tôi không mở bài glossary]

### Inferences
- [SUY LUẬN] Ánh xạ sang Bộ luật Lao động: ngày "có hiệu lực thi hành" của văn bản tương ứng validity; điều khoản chuyển tiếp ("tiếp tục thực hiện theo quy định cũ đến hết ...") tương ứng hai ví dụ của Grandi: (i) quy định mới đã có hiệu lực nhưng chưa có hiệu quả đối với một nhóm đối tượng, (ii) quy định cũ hết hiệu lực nhưng còn hiệu quả với một số tình huống. Khoá tối thiểu của một ảnh chụp: `(Điều/Khoản/Điểm, ngày hiệu lực, ngày áp dụng, ngày nạp)`.
- [SUY LUẬN] Câu hỏi "tại ngày X" cần xác định rõ X là ngày của sự việc hay ngày áp dụng; Grandi và LegalRuleML cho thấy đây là hai trục khác nhau. Trong KB hiện có chỉ một ngày hiệu lực thì mọi câu hỏi mà văn bản có điều khoản chuyển tiếp sẽ gộp hai ý này.
- [SUY LUẬN] Ngày nạp (transaction) chỉ cần cho tái lập kết quả cũ và cho kiểm P5 (Phần 3); nếu mục tiêu của đề tài chỉ là trả lời đúng theo ngày thì có thể ghi ngày nạp như siêu dữ liệu và chưa dùng để lọc.

### Gaps
- Không tìm thấy bài về KB pháp lý lưỡng thời gian có đo hiệu năng hay đúng/sai ngoài Grandi (2005, thử nghiệm trên máy 600 MHz) và các đặc tả kiến trúc của de Martim (không có thực nghiệm).
- Chưa kiểm cách AKN biểu diễn "efficacy" ở mức thuộc tính ngoài `@startEfficacy`, `@endEfficacy` (Phần 1).

---

## 5. Uỷ quyền ("Chính phủ quy định chi tiết") như đối tượng hình thức, và kiểm văn bản dưới luật nằm trong phạm vi uỷ quyền

### Takeaway
Không tìm thấy mô hình hình thức cho "luật uỷ quyền chi tiết cho nghị định, nghị định uỷ quyền cho thông tư" kèm kiểm văn bản dưới luật có nằm trong phạm vi uỷ quyền hay không. Gần nhất là: cạnh quan hệ có kiểu và có khoảng hiệu lực của de Martim, uỷ quyền quyền hạn (delegation of power) trong hệ đa tác tử của Boella và van der Torre, và các đặc tả metadata (ELI) ở mức tóm tắt.

### Cited Findings
- De Martim: thực thể `Relation` biểu diễn "citations, regulatory dependencies, implementation links, interpretive relations, or other typed cross-references" với `predicate` (ví dụ `eli:cites`) và `validityInterval` tuỳ chọn "during which this specific connection is legally valid"; đầu cuối có thể là Item hoặc Version. Không có ngữ nghĩa kiểm phạm vi [ĐỌC TOÀN VĂN: mô tả thực thể Relation] — [arXiv](https://arxiv.org/pdf/2510.06002)
- LegalRuleML 1.0 có `Authority` ("a person or organization with the power to create, endorse, or enforce Legal Norms") và `Jurisdiction` ("a geographic area or subject-matter over which an Authority applies its legal power"); tôi tìm các từ delegat, mandate, empower, enabling trong toàn văn PDF 92 trang và không có kết quả nào [ĐỌC TOÀN VĂN: grep trên toàn văn, đọc glossary và Hình 7] — [PDF](https://docs.oasis-open.org/legalruleml/legalruleml-core-spec/v1.0/legalruleml-core-spec-v1.0.pdf)
- AKN Part 1 (OS 2018): grep toàn văn không thấy "delegat"; từ "implement" chỉ xuất hiện ở phần bản quyền/sáng chế; có khối `<citations>` mô tả "legal basis, preparatory acts as well as the legislative procedures" như phần đánh dấu văn bản chứ không phải quan hệ có ngữ nghĩa [ĐỌC TOÀN VĂN, grep]; các kiểu tham chiếu `ref`, `mref`, `rref` theo tóm tắt công cụ [QUA TÓM TẮT] — [OASIS AKN Part 1](https://docs.oasis-open.org/legaldocml/akn-core/v1.0/akn-core-v1.0-part1-vocabulary.html)
- Boella và van der Torre, "Delegation of Power in Normative Multiagent Systems", DEON 2006, LNCS (Deontic Logic and Artificial Normative Systems), tr. 36-52: uỷ quyền quyền hạn là quan hệ counts-as cộng mục tiêu của hệ thống quy phạm; đối tượng là tác tử trong hệ đa tác tử, không phải hệ thống nguồn luật; kết quả tìm kiếm cho biết thêm bài journal 2008 "Substantive and procedural norms in normative multiagent systems" [QUA TÓM TẮT] — [DOI](https://doi.org/10.1007/11786849_6)
- ELI: kết quả tìm kiếm nói bản ánh xạ schema.org (ELI 1.4) gắn `eli:based_on` là thuộc tính con của `schema:isBasedOn`, `eli:basis_for` là nghịch đảo, và `eli:amends`, `eli:repeals` là thuộc tính con của `schema:legislationChanges`; tôi không mở được tệp OWL hay trang đặc tả để xác minh định nghĩa, cũng không xác nhận được thuộc tính `implements` [QUA TÓM TẮT, chỉ đoạn trích tìm kiếm của tệp ánh xạ schema.org; tôi đã mở trang op.europa.eu/en/web/eu-vocabularies/eli và trang đó không liệt kê các thuộc tính này, còn tải tệp .ttl bằng curl chỉ trả về HTML và ontology OWL của ELI trả lỗi, nên chưa xác minh] — [eli-sdo.ttl](https://gamma.op.europa.eu/documents/3938058/11669184/eli-sdo.ttl)
- Một working paper của EUI (số hiệu LAW 2006/11, cadmus.eui.eu), theo kết quả tìm kiếm của Sartor, bàn về đặc trưng hình thức và mục đích của quyền hạn tuyên bố (declarative powers) và nguồn luật; không mở được bài (EUI trả 403) nên tiêu đề, tác giả, năm chưa xác minh, không dùng làm trích dẫn [QUA TÓM TẮT].
- Bối cảnh pháp lý chung (Anh): toà có thể huỷ văn bản phụ thuộc vì ultra vires nội dung hoặc thủ tục [QUA TÓM TẮT, nguồn Wikipedia/Commonwealth trong kết quả tìm kiếm, không dùng làm căn cứ cho Việt Nam].

### Inferences
- [SUY LUẬN] Có thể biểu diễn uỷ quyền như cạnh có kiểu `delegates(Điều/Khoản của văn bản mẹ → văn bản/khoản của văn bản con)` với khoảng hiệu lực riêng (theo mẫu `Relation.validityInterval` của de Martim), cộng thuộc tính phạm vi (chủ đề được uỷ quyền, cơ quan được uỷ quyền, hình thức văn bản). Cạnh này khác `reference` thường vì nó là điều kiện hợp lệ của văn bản con, nên khi cạnh ngừng hiệu lực (do bãi bỏ điều uỷ quyền) cần đánh dấu văn bản con để xem xét.
- [SUY LUẬN] Kiểm "không vượt phạm vi" bằng máy chỉ làm được ở mức cấu trúc (mỗi điều khoản của nghị định có căn cứ uỷ quyền trỏ tới Điều/Khoản luật; cơ quan ban hành đúng người được giao; chủ đề khớp từ khoá) còn "vượt nội dung" là phán đoán pháp lý ngoài tầm máy. Theo ràng buộc dự án, kết quả nên là cờ "cần xem lại" chứ không phải phán quyết.

### Gaps
- Xem mục (b) ở "Chưa ai làm".

---

## 6. Xung đột giữa văn bản hướng dẫn và luật mẹ, và phát hiện văn bản hướng dẫn vượt luật

### Takeaway
Có logic tổng quát để biểu diễn thứ bậc (superiority relation, lex superior/posterior/specialis) và vài công trình phát hiện xung đột giữa các quy phạm (hợp đồng, logic mặc định), nhưng tôi không thấy công trình nào làm đúng bài toán "nghị định/thông tư mâu thuẫn hoặc vượt luật mẹ".

### Cited Findings
- LegalRuleML (phần thảo luận quan hệ ưu tiên, tr. 21/92 của PDF): nêu rằng đặc thù (lex specialis) không phải lúc nào cũng phù hợp, Prakken và Sartor lập luận rằng lex superior và lex posterior cũng được dùng, và lấy ví dụ một điều cụ thể của quy định hội đồng địa phương không thể át một quy phạm hiến pháp ít cụ thể hơn; chuẩn có phần tử `Override` để biểu diễn quan hệ ưu tiên đã cho trước (xem Phần 1: không có thời gian, không nói cách suy ra thứ tự từ cấp văn bản) [ĐỌC TOÀN VĂN: đoạn đó và định nghĩa Override trong glossary]
- Olson, Salas-Damian, Forbus, "A Defeasible Deontic Calculus for Resolving Norm Conflicts", arXiv 2407.04869 (v1, 2024): "We contribute a defeasible deontic calculus with inheritance and prove that it resolves norm conflicts"; trang tóm tắt không nói đến thứ bậc nguồn luật [QUA TÓM TẮT: WebFetch trang arXiv]
- Aires, Granada, Monteiro, Barros, Meneguzzi, "Classifying Norm Conflicts using Learned Semantic Representations", arXiv 1906.02121 (2019): phân loại xung đột quy phạm trong hợp đồng thành bốn kiểu bằng biểu diễn học được; tóm tắt không có số liệu; đối tượng là hợp đồng [QUA TÓM TẮT]. Aires, Pinheiro, Strube de Lima, Meneguzzi, "Norm conflict identification in contracts", AI&Law 25, 397-428 (2017) [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận siêu dữ liệu; nội dung chưa đọc] — [DOI](https://doi.org/10.1007/s10506-017-9205-x)
- Sartor, "Normative conflicts in legal reasoning", AI&Law 1, 209-235 (1992) [QUA TÓM TẮT, chỉ siêu dữ liệu: Crossref xác nhận; Springer chặn, nội dung chưa đọc; tiêu đề cho thấy chủ đề nhưng tôi không xác minh nội dung] — [DOI](https://doi.org/10.1007/BF00114921)
- Bảng 1 của JURIX 2005 chỉ nói về xung đột giữa các sửa đổi, không nói về xung đột giữa quy phạm khác cấp (xem Phần 1) [ĐỌC TOÀN VĂN]. Liga và Palmirani (2022) về phát hiện derogation đã nằm trong file trước.

### Inferences
- [SUY LUẬN] Cần tách ba tình huống: (i) mâu thuẫn nội dung giữa văn bản hướng dẫn và luật mẹ ở cùng một sự kiện; (ii) văn bản hướng dẫn vượt phạm vi uỷ quyền (Phần 5); (iii) văn bản hướng dẫn trở nên mâu thuẫn do luật mẹ vừa được sửa (tức hiệu lực của căn cứ thay đổi). (iii) làm được tất định bằng cạnh uỷ quyền và nhật ký sự kiện; (i) và (ii) đòi hỏi đọc nghĩa.
- [SUY LUẬN] Cho thứ bậc: kết quả của quan hệ ưu tiên có thể suy ra từ cấp văn bản (Luật > Nghị định > Thông tư) và ngày ban hành; LegalRuleML cho thấy chuẩn chưa quy định cách suy ra này, nên là phần tự thiết kế. Các quy tắc xử lý xung đột của pháp luật Việt Nam chưa được tra trong đợt này.

### Gaps
- Chưa tra Luật Ban hành văn bản quy phạm pháp luật (phần hiệu lực trở về trước, xử lý xung đột, uỷ quyền) trong đợt này; đề nghị người dùng đối chiếu bản hiện hành trước khi mã hoá quy tắc ưu tiên.
- Xem mục (c) ở "Chưa ai làm".

---

## 7. Ánh xạ sang yêu cầu của giáo viên (3), (4), (5), (7)

### Takeaway
Tài liệu đã đọc đủ để chốt từ vựng thao tác (yêu cầu 3), tiêu chí "không phá phần đã có" bằng các thuộc tính kiểm máy P1 đến P5 (yêu cầu 4), và mô hình cạnh có kiểu để mở rộng loại văn bản (yêu cầu 5); không có công trình đo sẵn để so sánh cho yêu cầu 7.

### Cited Findings
- Không có thêm mục trích dẫn; ánh xạ dựa vào các Phần 1-6 phía trên.

### Inferences
- [SUY LUẬN] (3) Quản lý liên kết cập nhật: từ vựng thao tác = AKN `textualMod` (repeal, substitution, insertion, join, split, renumbering) cộng annulment (ex tunc) và derogation từ họ logic; mỗi sự kiện mang đích (đường dẫn), nguồn, ngày hiệu lực, ngày áp dụng, ngày nạp.
- [SUY LUẬN] (4) KB thích nghi khi nạp văn bản hướng dẫn mà không phá phần cũ: dùng P1 đến P5 (Phần 3) làm bộ kiểm; đây là điều kiện cho phép nói "không phá". Ghi "nạp hướng dẫn" là thêm sự kiện và cạnh, không sửa các phiên bản cũ (chia sẻ cấu trúc như mô hình Action của de Martim).
- [SUY LUẬN] (5) Mở rộng sang loại văn bản khác: nếu mọi loại văn bản (nghị định, thông tư, nghị quyết) đều chỉ phát sinh cùng một tập sự kiện (sửa đổi, bãi bỏ, uỷ quyền, hướng dẫn) thì thêm loại mới là thêm bộ trích lệnh, không đổi bộ lưu trữ.
- [SUY LUẬN] (7) Thí nghiệm "văn bản nào sửa cái gì, như thế nào": đối chiếu bằng đếm sự kiện theo loại thao tác và kiểm P1 đến P5 trên văn bản thật; vì không có số đo chuẩn trong tài liệu, ngưỡng "đạt" do chủ đề tài đặt, không dựa vào bài nào.

### Gaps
- Không có số đo công bố để so sánh cho tiếng Việt (xem "Chưa ai làm").

---

## Chưa ai làm

Mỗi mục đánh dấu [CHƯA TÌM THẤY] nghĩa là tôi không tìm thấy trong các truy vấn đã chạy, không khẳng định rằng chưa ai làm.

- (a) Cập nhật tăng dần chứng minh được bằng dựng lại cho KB quy phạm: [CHƯA TÌM THẤY]. Truy vấn đã chạy: "incremental view maintenance Datalog DRed deletion rederivation truth maintenance equivalent to recomputation from scratch"; "commutativity order of amendments legislation versioning confluence 'amendments' apply order conflicts consolidation formal"; "legislative amendment instructions parsing LLM structured edit operations consolidation accuracy"; "bitemporal legal knowledge base valid time transaction time legislation versions retroactive amendment". Có tiêu chí tương đương cho Datalog (Định lý 1 của Hu và cộng sự, Phần 3) và bất biến lược đồ cho XML quy phạm (Grandi, Phần 3), nhưng tôi không thấy nơi nào áp cho nhật ký sửa đổi pháp luật. Không thấy định lý hội tụ/giao hoán; thông tin về sửa đổi đụng nhau chỉ ở mức thực tiễn lập pháp. File trước của dự án (mục 4, về KG/RAG) cũng không tìm thấy bảo đảm này.
- (b) Liên kết uỷ quyền như đối tượng hình thức xuyên luật, nghị định, thông tư: [CHƯA TÌM THẤY]. Truy vấn đã chạy: "formal model legal delegation 'delegated legislation' ultra vires checking subordinate regulation consistency with enabling statute knowledge representation"; "Boella van der Torre delegation of power normative multiagent systems legal institutions regulative constitutive norms"; "ELI European Legislation Identifier ontology eli:based_on eli:basis_for eli:amends eli:repeals eli:changes eli:implements"; cộng với grep các từ delegat, mandate, empower, enabling trên toàn văn LegalRuleML 1.0 (không có kết quả). Gần nhất: cạnh `Relation` có kiểu và khoảng hiệu lực (de Martim 2510.06002), uỷ quyền quyền hạn trong hệ đa tác tử (Boella, van der Torre), `eli:based_on` ở mức đoạn trích. Không cái nào có phạm vi uỷ quyền hay điều kiện hợp lệ của văn bản con.
- (c) Phát hiện hình thức xung đột giữa văn bản hướng dẫn và luật mẹ: [CHƯA TÌM THẤY]. Truy vấn đã chạy: "automatic detection conflicts between legal norms hierarchy lex superior lex posterior defeasible logic regulation vs statute inconsistency"; "formal model legal delegation ... ultra vires ..." (cùng truy vấn ở (b)); xem thêm LegalRuleML §2 về lex superior/posterior. Có công trình xung đột quy phạm trong hợp đồng (Aires và cộng sự 2017, 2019), phép tính deontic mặc định (Olson và cộng sự 2024) và biểu diễn thứ tự ưu tiên (LegalRuleML `Override`, Prakken và Sartor), không cái nào xử lý văn bản dưới luật so với luật mẹ có kèm thời gian.
- (d) Phân tích câu lệnh sửa đổi cho tiếng Việt: [CHƯA TÌM THẤY]. Truy vấn đã chạy: "phân tích văn bản sửa đổi bổ sung tự động hợp nhất văn bản pháp luật tiếng Việt trích xuất thao tác sửa đổi" (kết quả chỉ về Pháp lệnh Hợp nhất VBQPPL và thực tiễn hợp nhất, không có phương pháp máy). Tôi không thử truy vấn tiếng Anh riêng cho "Vietnamese legal amendment extraction".
- (e) Phần Hàn Quốc và Trung Quốc: [CHƯA TÌM THẤY] bài phân tích câu lệnh sửa đổi. Truy vấn: "Korean OR Chinese statute amendment clause automatic parsing 'amendment' law revision text structured operations dataset"; kết quả chỉ là bộ dữ liệu hỏi đáp và kho lưu trữ luật, đã bỏ không dùng. Một bài nhắc tới "Korean Legislative Amendment Dataset (KoLEG)" trong đoạn trích tìm kiếm là đầu mối chưa mở.
- (f) Chưa mở được toàn văn các bài cốt lõi của họ logic sau 2007 (Rotolo 2010, Governatori và Rotolo 2010, Tamargo và cộng sự 2019); đề nghị người dùng tải qua thư viện nếu cần kết luận chắc về hội tụ, hồi tố, và tính chất AGM của toán tử.
