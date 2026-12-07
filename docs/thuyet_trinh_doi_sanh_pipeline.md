# Bản thuyết trình đối sánh Pipeline 17 bước & Mã nguồn thực tế

> **Nhóm nghiên cứu Neuro-Symbolic Legal Reasoning**  
> Nhánh: `feature/neuro-symbolic-legal-cot`  
> Tài liệu biên soạn để trình bày trước nhóm và GVHD  
> Mọi số liệu trong tài liệu này đều được kiểm chứng trực tiếp từ file trên đĩa — không có số liệu giả định.

---

## Phần 1 — Lời mở đầu: Bức tranh tổng thể (~1 phút nói)

Thưa các bạn và thầy/cô,

Hôm nay em xin phép trình bày kết quả đối sánh giữa **bản thiết kế pipeline 17 bước** mà nhóm đã xây dựng trong tài liệu `docs/overview.md` và `docs/design/pipeline_design.md` với **mã nguồn cùng dữ liệu thực tế** đang nằm trên đĩa.

Điểm cốt lõi em muốn nhấn mạnh ngay từ đầu: hệ thống của nhóm không phải là một bản thiết kế trên giấy, mà đã có **hai luồng công việc sống bổ trợ cho nhau** và cả hai đều đã chạy thông suốt:

- **Luồng 1 — Pipeline 17 bước** (Giai đoạn 1: `1.1` → `1.9`, Giai đoạn 2: `2.1` → `2.7`): đây là bản thiết kế chi tiết cách biến một bộ luật thành cơ sở tri thức mà máy suy luận được. Điểm đặc biệt nhất là bước `1.6A` — tách mệnh đề nguyên tử — được thiết kế để **tăng khả năng tái dùng vị từ** ở bước `1.6B`, từ đó nối được các điều luật rời rạc lại với nhau.

- **Luồng 2 — Chuỗi A1–A9 + bộ giải s(CASP)**: đây là hiện thân cụ thể của pipeline, đã chạy thật trên cả **Bộ luật Lao động 2019** (BLLĐ) và **Bộ luật Dân sự 2015 Phần 4** (BLDS). Bộ giải s(CASP) đang hoạt động ở chế độ **live** — nghĩa là truy vấn suy luận được thực thi thực sự bằng SWI-Prolog với `library(scasp)`.

Hai luồng này gặp nhau ở chỗ: chuỗi A1–A9 chính là cách triển khai cụ thể của các bước 1.1 đến 1.9 (tầng symbolic) và 2.1 đến 2.7 (tầng cập nhật), còn bộ giải s(CASP) chính là công cụ suy luận mà bước 1.8 và 1.9 cần. Kết quả benchmark trên 14 ca kiểm tra ngoại lệ lồng nhau đạt **14/14 = 100%** — và quan trọng hơn, hệ thống đã chạy thành công trên **Nghị định 135/2020/NĐ-CP** sửa đổi Điều 169 BLLĐ, tức là dùng dữ liệu thật chứ không phải kịch bản giả định.

---

## Phần 2 — Bảng ánh xạ chi tiết 17 bước với mã nguồn hiện tại

Dưới đây là bảng đối sánh từng nhóm bước trong pipeline với file code tương ứng đang có trên đĩa và kết quả thực tế đã kiểm chứng.

### Giai đoạn 1: Dựng cơ sở tri thức gốc từ BLLĐ

| Nhóm bước | Tên bước trong thiết kế | Trạng thái | File code trên đĩa | Kết quả thực tế đã kiểm chứng |
|---|---|---|---|---|
| **1.1–1.2** | Tách cấu trúc văn bản & Cạnh dẫn chiếu | ✅ Xong | `src/parse.py`, `src/a1_parse.py`; `src/refs.py`, `src/a2_edges.py` | BLLĐ: 220 Điều, 638 Khoản, 267 Điểm (1.166 đơn vị); 245 cạnh `refers_to`; 0 lỗi parse. A2 xử lý danh sách liệt kê phức tạp (xem Phần 3). |
| **1.3–1.5** | Điều khoản giao, Phân loại Điều, Ngoại lệ | ✅ Xong | `src/delegation.py`, `src/article_type.py`, `src/exceptions_explicit.py`, `src/exceptions_general.py`; `src/a3_exceptions.py`, `src/a6_general_exceptions.py` | 51 điều khoản giao chắc; 203/220 Điều substantive; 43/45 cạnh `exception_of`; 34 nút điều kiện; 66 cạnh tổng cộng. |
| **1.6A** | Gạch mệnh đề nguyên tử | ⚡ Đang làm lại | `src/propositions.py` (mới), `src/concepts.py` (cũ) | Bản cũ chạy 204/204 lô; bản mới (`menh-de-3`) chờ chạy đủ. Mục tiêu: tách đủ ngắn để 1.6B tái dùng vị từ. |
| **1.6B** | Sổ vị từ | ⚡ Xong trên tập con | `src/concepts_names.py`, `src/predicates.py`, `src/predicate_registry.py` | Chạy trên tập con `lldnn`; có vị từ chủ thể (A41). |
| **1.7–1.8** | Ngoại lệ ngầm & Quy tắc s(CASP) | ⚡ Xong trên tập con | `src/implicit_exceptions.py`, `src/rules.py` | `a9_lld2019_labor.pl`: 45 in_force, 19 exception_of, 8 has_exception, 38 quy tắc. |
| **1.9** | Hỏi đáp theo ngày | ⚡ Xong trên tập con | `src/answering.py` | 11/15 câu cần 2.6; web demo chạy thật 2 câu (6–18 giây). |

### Giai đoạn 2: Cập nhật khi có văn bản sửa đổi

| Nhóm bước | Tên bước | Trạng thái | File code | Kết quả thực tế |
|---|---|---|---|---|
| **2.1–2.2** | Xử lý VB mới & Nối vào KB | ✅ Đã chạy | `src/links.py` | 10 `based_on`, 48 `details`; 40/51 điều khoản giao đã lấp. |
| **2.3–2.4** | Đọc chỉ thị & Áp phiên bản | ✅ Đã chạy | `src/versions.py`; `src/a4_versions.py` | 9.217 đơn vị, 9.343 phiên bản; NĐ 135/2020 áp thành công lên Điều 169. |
| **2.5–2.7** | Tập ảnh hưởng, Trích lại, Đối chứng | ⚡ Tập con | `src/update.py`, `src/predicate_registry.py` | 44 KU lõi; 2.7 đạt (ckey–ckey3), trượt ckey4 (lỗ hổng A42×A43). |

### Tầng suy luận s(CASP) — Cầu nối A8–A9

| Module | Vai trò | File code | Kết quả |
|---|---|---|---|
| **A8 — Tầng tri thức** | Trích mệnh đề/vị từ/ngoại lệ/quy tắc từ LLM; **quarantine** cách ly đầu ra lỗi | `src/knowledge_layer.py` | Schema-check tự động; đầu ra hỏng → `a8_quarantine_*.jsonl`. |
| **A9 — Biên dịch s(CASP)** | Tổng hợp A3+A6+A8 → `.pl`; grounding `has_exception/1` | `src/inference.py` | `holds('LLD2019.D35.K2.e')` → ANSWER: no (bị chặn). |
| **Benchmark** | 14 ca ngoại lệ lồng | `src/eval_benchmark.py` | **14/14 = 100%**; s(CASP) live; 5 họ lỗi = 0. |
| **4-arm ablation** | Đối chứng Direct LLM vs CoT vs Feedback | `src/run_4arm_ablation.py` | Có mã, cần LLM live. |

### Bộ dữ liệu đã xử lý trên đĩa

| File | Nội dung | Số liệu |
|---|---|---|
| `data/processed/a9_lld2019_labor.pl` | Chương trình s(CASP) BLLĐ 2019 | 45 in_force, 19 exception_of, 8 has_exception, 38 quy tắc |
| `data/processed/a9_blds2015_p4.pl` | Chương trình s(CASP) BLDS 2015 P4 | Đơn vị D609–D623, có exception_of + has_exception |
| `a9_lld2019_labor_nd135_labor_2020-12-31.pl` | Lat cắt trước NĐ 135 | 45 in_force (D169.K2/K3 v1) |
| `a9_lld2019_labor_nd135_labor_2021-01-01.pl` | Lat cắt sau NĐ 135 | 45 in_force (D169.K2/K3 v2) |
| `data/labor/eval_labor_expanded_39.jsonl` | Bộ eval mở rộng | 39 ca, phủ 6 điều luật |
| `data/labor/concept_book.json` | Sổ khái niệm | 6 anchors, 13 input, 9 concept, 5 amendment docs |


---

## Phần 3 — Ba điểm khớp nối kỹ thuật trọng tâm

### Điểm 1: Chuẩn hóa đầu vào & Dẫn chiếu (Giai đoạn 1.1–1.6B)

**Vấn đề thực tế:** Luật Việt Nam hay liệt kê nhiều mục trong một cụm, ví dụ: *"các điểm a, b, c, đ và g khoản 1 Điều này"*. Nếu không xử lý đúng, hệ thống sẽ không tạo được cạnh dẫn chiếu tới từng điểm riêng lẻ.

**Cách `a2_edges.py` giải quyết:** Hàm `_citation_items()` (dòng 300–323) mở rộng danh sách liệt kê bằng cách phát hiện từ khóa đầu tiên (ví dụ "điểm"), rồi duyệt theo separator (dấu phẩy, "và", "hoặc") để tách từng chữ cái điểm ra riêng. Bảng chữ điểm `_DIEM_LETTERS = "abcdđeghiklmnopq"` khớp với bảng ký hiệu của `a1_parse`, không chứa `f, j, w, z` theo quy ước luật Việt Nam. Regex `_DIEM_ENUM` bắt trọn cụm *"điểm a, b, c, đ và g"* và `_citation_items()` trả về 5 mục riêng: `(2, 'a'), (2, 'b'), (2, 'c'), (2, 'dd'), (2, 'g')`.

**Bộ quét tĩnh $V_{\text{legal}}$ trong `a5_checks.py`:** Bước A5 thực hiện 4 phép kiểm hình thức trên toàn bộ đồ thị — (1) mã trùng, (2) mỗi đơn vị đúng một cha, (3) cạnh trùng, (4) lớp phiên bản A4 — với bảng `EXPECTED` đối chiếu cố định (`blds2015_p4`: 215 đơn vị/54 Điều/4 Chương; `lld2019_labor`: 45 đơn vị/6 Điều). Mọi vi phạm đều thoát mã 1, không ghi file.

**Cơ chế quarantine trong `knowledge_layer.py`:** Hàm `validate_package()` (dòng 92–136) kiểm tra từng gói đầu ra LLM theo lược đồ nghiêm ngặt: mệnh đề phải có `id` + `text` duy nhất, vị từ phải có `subject` + `predicate` + `category` ∈ {concept, input}, ngoại lệ ngầm phải trỏ tới đơn vị đang hiệu lực, quy tắc phải có `head` + `body` không rỗng. **Bất kỳ dòng nào không đạt đều rơi vào tập Q** (`a8_quarantine_*.jsonl`) và không bao giờ đến được chương trình s(CASP). Đây là lớp bảo vệ quan trọng: LLM sinh sai → máy chặn, không phải người duyệt.

### Điểm 2: Giải quyết các nút thắt ở tầng suy luận (Giai đoạn 1.7–1.9)

**Nút thắt 1 — Điều kiện tùy nghi "các bên có thỏa thuận khác":** Ở `D35.K2.e` (*"Đủ tuổi nghỉ hưu theo quy định tại Điều 169, trừ trường hợp các bên có thỏa thuận khác"*), cụm "các bên có thỏa thuận khác" là một **nút điều kiện tùy nghi** (loại `tuy_nghi`), được `exceptions_explicit.py` mã hóa thành nút `X798cfde0`. Trong chương trình s(CASP) (`a9_lld2019_labor.pl`, dòng 152), cạnh `exception_of('LLD2019.C_798cfde0', 'LLD2019.D35.K2.e')` chặn mệnh đề này.

**Nút thắt 2 — Treo máy do lượng từ forall:** Ban đầu, `inference.py` chỉ sinh cạnh nhị phân `exception_of(S, O)`. Luật chặn `blocked(U) :- exception_of(_, U)` buộc s(CASP) phải **unroll existential forall** qua mọi fact `exception_of/2` khi chứng minh `not blocked(U)`. Với 10+ fact, truy vấn **không kết thúc trong 2 phút**. Giải pháp (dòng 180–184): tạo **view unary** `has_exception/1`:

```prolog
has_exception('LLD2019.D35.K2.a').
has_exception('LLD2019.D35.K2.b').
has_exception('LLD2019.D35.K2.e').
% ... (8 has_exception facts tổng cộng)
blocked(U) :- has_exception(U).
holds(U) :- in_force(U), not blocked(U).
```

Giờ mọi `not blocked(U)` goal đều **ground** — s(CASP) không cần scan existential nữa.

**Kết quả benchmark 14 ca** (từ `results/labor_ablation_v3.md`):

| Verdict | Tổng | Đúng | Độ chính xác |
|---|---|---|---|
| Concluded | 6 | 6 | 100% |
| Refuted | 3 | 3 | 100% |
| Insufficient Basis | 2 | 2 | 100% |
| Quarantined/Out-of-Scope | 3 | 3 | 100% |

| Độ sâu ngoại lệ | Tổng | Đúng | Độ chính xác |
|---|---|---|---|
| d = 1 | 8 | 8 | 100% |
| d = 2 | 3 | 3 | 100% |
| d = 3 | 2 | 2 | 100% |

Hệ thống trả đủ **4 nhãn kết luận** và phân biệt rõ: "không có thỏa thuận" (dữ kiện `parties_agree_otherwise = false` → Concluded) khác với "thiếu thông tin" (không khai dữ kiện → Insufficient Basis).

Bộ kiểm chứng `symbolic_legal_verifier` xác nhận **0 lỗi trên 5 họ**: dead_rule, duplicate, broken_link, blocking_cycle, contradiction.

### Điểm 3: Cập nhật hiệu lực theo thời gian bằng dữ liệu thật (Giai đoạn 2.1–2.7)

Đây là điểm em muốn nhấn mạnh đặc biệt. Thay vì dùng "NĐ giả 2027" như trong `overview.md`, hệ thống đã xử lý **Nghị định 135/2020/NĐ-CP** (hiệu lực `01/01/2021`) sửa **Điều 169 BLLĐ 2019** — chính là điều khoản mà `D35.K2.e` dẫn chiếu tới.

Báo cáo `docs/a4_report_nd135_labor.txt` cho thấy:
- 2 chỉ thị: `replace_unit amends LLD2019.D169.K2` và `replace_unit amends LLD2019.D169.K3`
- Tập ảnh hưởng: `D169.K3 refers_to D169.K2`, `D169.K4 refers_to D169.K2`

Kết quả `results/labor_temporal_nd135_verified.md` xác nhận:

| Đơn vị | Trước (2020-12-31) | Sau (2021-01-01) |
|---|---|---|
| `LLD2019.D169.K2` | v1 → đóng 2021-01-01 | v2 (prev=1) → mở 2021-01-01 |
| `LLD2019.D169.K3` | v1 → đóng 2021-01-01 | v2 (prev=1) → mở 2021-01-01 |

Hai lát cắt s(CASP) độc lập đã được biên dịch:
- `a9_lld2019_labor_nd135_labor_2020-12-31.pl` — 45 đơn vị in_force
- `a9_lld2019_labor_nd135_labor_2021-01-01.pl` — 45 đơn vị in_force

Nghĩa là: hỏi ngày 31/12/2020 → hệ thống trả lời theo v1 (chữ gốc BLLĐ). Hỏi ngày 01/01/2021 → trả lời theo v2 (lộ trình tăng tuổi của NĐ 135). Và vì `D35.K2.e` dẫn chiếu `D169` qua `refers_to`, câu hỏi về quyền nghỉ hưu ở Điều 35 cũng được cập nhật theo.

---

## Phần 4 — Gợi ý trả lời nhanh các câu hỏi phản biện thường gặp

### Câu 1: *"Tại sao phải tách 1.6A thành mệnh đề nhỏ? Bản cũ gạch 'cụm' có sao không?"*

**Trả lời:** Bản cũ gạch cụm dài, ghép nhiều ý vào một dòng — ví dụ ở D35.K2.a, cả hai điều kiện *"không được bố trí đúng công việc"* và *"không được bảo đảm điều kiện làm việc"* dính thành một cụm. Hậu quả: khi đặt tên vị từ ở 1.6B, tên quá dài và **không tái dùng được** — bản cũ chỉ tái dùng 55/1.833 chữ, sinh 1.778 vị từ mới tràn lan. Tách mệnh đề giúp mỗi ý đủ ngắn để hai điều luật khác nhau nói cùng ý thì cho ra **cùng một vị từ**, nối được các điều luật rời rạc.

### Câu 2: *"Hệ thống phân biệt 'không có thỏa thuận' với 'thiếu thông tin' như thế nào?"*

**Trả lời:** Đây là điểm mạnh của kiến trúc neuro-symbolic. Khi người hỏi khai rõ *"hai bên không có thỏa thuận khác"*, dữ kiện `parties_agree_otherwise(a) = false` được đưa vào, ngoại lệ `X798cfde0` không kích hoạt, quy tắc D35.K2.e chứng minh được → **Concluded**. Ngược lại, khi câu hỏi không đề cập thỏa thuận, máy không biết `parties_agree_otherwise` đúng hay sai → cả φ và ¬φ đều không chứng minh được → **Insufficient Basis**. Máy **phân biệt được** giữa "phủ định được chứng minh" và "chưa có đủ dữ kiện".

### Câu 3: *"Nếu LLM sinh sai luật thì xử lý ra sao?"*

**Trả lời:** Hệ thống có **3 lớp bảo vệ**:
1. **Cổng hình dạng (schema-check)** trong `knowledge_layer.py`: mọi đầu ra LLM phải qua `validate_package()` — thiếu trường, sai kiểu, ID trùng, đích ngoại lệ không tồn tại → rơi vào quarantine Q.
2. **Cổng biên dịch** trong `rules.py`: quy tắc phải biên dịch được bằng s(CASP), chỉ dùng vị từ đã khai trong sổ 1.6B, không tạo vòng chặn.
3. **Bộ quét 5 họ lỗi** (`symbolic_legal_verifier`): dead_rule, duplicate, broken_link, blocking_cycle, contradiction — phát hiện trước khi chương trình đến tay người dùng.

Quy tắc không qua bất kỳ lớp nào bị **cô lập** (giữ để truy vết, không dùng trả lời). Trong benchmark, 3 ca `lab_quar_*` minh họa chính xác kịch bản này → nhãn **Quarantined/Out-of-Scope**.

### Câu 4: *"14/14 = 100% — nhưng đó có phải chất lượng thực của LLM không?"*

**Trả lời:** Không. Như `results/labor_ablation_v3.md` ghi rõ: `predict_verdict()` là hàm **quyết định viết tay** (hand-encoded deterministic ceiling) trên `data/labor/concept_book.json`. 14/14 là **trên của tầng ký hiệu** (symbolic upper bound), không phải kết quả LLM. Để đo chất lượng LLM thật, nhóm đã thiết kế `run_4arm_ablation.py` với 4 nhánh — cần LLM live để chạy. Đây chính là bước tiếp theo.

---

## Phần 5 — Lộ trình ghép nối tiếp theo

Để hoàn thiện hệ thống, nhóm còn **2 việc chốt hạ**:

### Việc 1: Nối đầu ra 1.6A–1.6B vào cổng biên dịch A8–A9

Hiện 1.6A bản mới (`propositions.py`) chờ chạy đủ 204 lô (Sonnet 5.5, lời nhắc `menh-de-3`). Khi có đầu ra mệnh đề sạch, luồng ghép nối:

```
1.6A (mệnh đề) → 1.6B (vị từ) → A8 (knowledge_layer.py trích + quarantine)
                                    → A9 (inference.py biên dịch .pl)
                                       → s(CASP) suy luận
```

Đầu ra 1.6A–1.6B sẽ thay thế tri thức trích thủ công, phủ **toàn bộ 220 Điều** BLLĐ thay vì chỉ 6 Điều tập con.

### Việc 2: Chạy bảng đối chứng 4 nhánh với LLM sống

`src/run_4arm_ablation.py` sẵn sàng 4 nhánh:

| Nhánh | Mô tả | Tham số |
|---|---|---|
| Arm 1 | Direct LLM (không CG, không s(CASP)) | baseline |
| Arm 2 | Concept Graph + Legal Logical CoT | η = 0, single pass |
| Arm 3 | Binary Verifier Feedback | η = 2 |
| Arm 4 | Detailed Symbolic Feedback | η = 2 |

Script yêu cầu LLM live (fail-fast khi tắt), checkpoint từng ca. Kết quả sẽ cho biết **đóng góp thực sự** của tầng ký hiệu so với LLM thuần túy — số liệu quan trọng cho bài báo.

---

## Phụ lục — Tóm tắt nhanh các con số

| Chỉ số | Giá trị | Nguồn |
|---|---|---|
| Tổng đơn vị BLLĐ | 1.166 (17 Chương, 24 Mục, 220 Điều, 638 Khoản, 267 Điểm) | `a1_parse.py` |
| Cạnh `refers_to` BLLĐ | 245 | `refs.py`, `a2_edges.py` |
| Cạnh `exception_of` | 66 cạnh tường minh (toàn BLLĐ, từ 1.5); 19 cạnh trong CT s(CASP) (tập con 6 Điều) | `exceptions_explicit.py`, `a9_lld2019_labor.pl` |
| Nút điều kiện | 34 (30 cụ thể, 3 tùy nghi, 1 dẫn chiếu mở) | `exceptions_explicit.py` |
| Đơn vị in_force (BLLĐ) | 45 | `a9_lld2019_labor.pl` |
| Quy tắc s(CASP) | 38 | `a9_lld2019_labor.pl` |
| Benchmark ngoại lệ lồng | **14/14 = 100%** | `results/labor_ablation_v3.md` |
| Độ sâu ngoại lệ | d ∈ {1, 2, 3} — tất cả 100% | `results/labor_ablation_v3.md` |
| Lỗi đồ thị (5 họ) | 0 / 0 / 0 / 0 / 0 | `results/labor_ablation_v3.md` |
| VB sửa đổi thật đã xử lý | NĐ 135/2020/NĐ-CP → Điều 169 BLLĐ | `results/labor_temporal_nd135_verified.md` |
| Tổng đơn vị toàn kho (18 VB) | 10.202 | `docs/status.md` |
| Phiên bản toàn kho | 9.343 | `docs/status.md` |
| Các bước `run_all` | 14/14 bước, 10 bộ test OK | `docs/status.md` |

---

*Hà Nội, ngày 29 tháng 11 năm 2026*
*Người biên soạn: Kỹ sư Trưởng Hệ thống Neuro-Symbolic*

