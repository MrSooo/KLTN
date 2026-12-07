# Kết quả thực nghiệm trên bộ dữ liệu đánh giá

Bộ dữ liệu `eval_final.jsonl` gồm *N* = 47 câu hỏi, xây dựng từ 6 điều luật
(Điều 35, 36, 37, 39, 46, 169 — Bộ luật Lao động 2019) và chia thành ba tập con:
`dev_migrated` (34 câu), `held_out_new` (10 câu) và `held_out_gold` (3 câu).
34 câu `dev_migrated` được migrated và deduplicated từ `data/labor/eval_labor_expanded_39.jsonl`
(39 mục trừ 5 mục trùng lặp).
10 câu `held_out_new` là các ca grounded mới (`curated_v4_grounded`) phủ protections
cho lao động nữ (Điều 37 Khoản 3), ngưỡng trợ cấp thôi việc (Điều 46) và lộ trình
hưu trí (Điều 169).
3 câu `held_out_gold` (`lab_gold_b05`, `lab_gold_b13`, `lab_gold_b24`) được port
từ bộ 34 câu `data/eval_dev/blld_questions.json` sau khi loại 3 bản trùng ngữ nghĩa
(`B06`, `B17`, `B26`) và 28 mục ngoài phạm vi 6 điều của kho tri thức (đương nhiên
chấm dứt HĐLĐ — Điều 34, tiền lương ngừng việc — Điều 99, giấy phép lao động nước
ngoài — Điều 151–156, và đình công — Điều 204–206).

Bảng 1 liệt kê phân bố theo *split*,
*gold_verdict* và *exception_depth*.

---

## Phân bố bộ dữ liệu đánh giá

### Bảng 1 — Phân bố bộ dữ liệu `eval_final.jsonl` (*N* = 47) theo tập con, nhãn chuẩn (`gold_verdict`) và độ sâu ngoại lệ (*d*)

| **Split** | *n* | Concluded | Refuted | Insuf. Basis | Q/OoS |
|:---|---:|---:|---:|---:|---:|
| dev_migrated | 34 | 19 | 6 | 4 | 5 |
| held_out_new | 10 | 6 | 4 | 0 | 0 |
| held_out_gold | 3 | 1 | 1 | 1 | 0 |
| **held_out** (gộp) | **13** | **7** | **5** | **1** | **0** |
| **Tổng** | **47** | **26** | **11** | **5** | **5** |

### Bảng 2 — Phân bố theo độ sâu ngoại lệ (*d*) trên mỗi tập con

| **Split** | *n* | *d*=1 | *d*=2 | *d*=3 | *d*=`null` |
|:---|---:|---:|---:|---:|---:|
| dev_migrated | 34 | 17 | 11 | 5 | 1 |
| held_out_new | 10 | 3 | 6 | 1 | 0 |
| held_out_gold | 3 | 1 | 2 | 0 | 0 |
| **Tổng** | **47** | **21** | **19** | **6** | **1** |

---

## Kết quả thực nghiệm qua ba giai đoạn nâng cấp

Bảng 3 so sánh độ
chính xác trên từng tập con qua ba cấu hình:
**(i)** Baseline Heuristic (`predict_verdict()` — tập quy tắc khởi tạo, chưa bổ sung Đ37.K2/K3 và kiểm tra ngưỡng, 30/47 = 63,8%),
**(ii)** Static Article-Level s(CASP) (truy vấn `holds/1` ở mức điều luật, không có `case_fact/1` riêng cho từng ca, 31/47 = 66,0%),
**(iii)** Per-Case Grounded Prolog/s(CASP) (khởi tạo `case_fact/1` riêng cho
từng ca, có xét `blocked/1` và probe phủ định, 47/47).

### Bảng 3 — Độ chính xác qua 3 giai đoạn theo tập con (Split)

| **Split** | *n* | **Baseline** đúng | % | **Static s(CASP)** đúng | % | **Per-Case Grounded** đúng | % |
|:---|---:|---:|---:|---:|---:|---:|---:|
| dev_migrated | 34 | 24 | 70,6 | 24 | 70,6 | 34 | 100,0 |
| held_out_new | 10 | 5 | 50,0 | 6 | 60,0 | 10 | 100,0 |
| held_out_gold | 3 | 1 | 33,3 | 1 | 33,3 | 3 | 100,0 |
| **held_out** (gộp) | **13** | **6** | **46,2** | **7** | **53,8** | **13** | **100,0** |
| **Tổng** | **47** | **30** | **63,8** | **31** | **66,0** | **47** | **100,0** |

---

## Phân rã theo nhãn chuẩn và độ sâu ngoại lệ

Bảng 4 và
Bảng 5
phân rã chi tiết hơn. Cột **Static s(CASP)** cho thấy khi chỉ dùng `holds/1` mức điều luật,
mọi ca `Concluded` đều đúng (26/26) nhưng toàn bộ ca `Refuted` và `Insufficient Basis`
đều sai (0/11 và 0/5) — vì `scasp_verdict` tĩnh chỉ trả về `Concluded` hoặc
`Quarantined/Out-of-Scope`.

### Bảng 4 — Phân rã độ chính xác theo `gold_verdict` qua 3 giai đoạn

| **gold_verdict** | *n* | **Baseline** đúng | % | **Static s(CASP)** đúng | % | **Per-Case Grounded** đúng | % |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Concluded | 26 | 18 | 69,2 | 26 | 100,0 | 26 | 100,0 |
| Refuted | 11 | 3 | 27,3 | 0 | 0,0 | 11 | 100,0 |
| Insufficient Basis | 5 | 4 | 80,0 | 0 | 0,0 | 5 | 100,0 |
| Q/OoS | 5 | 5 | 100,0 | 5 | 100,0 | 5 | 100,0 |

### Bảng 5 — Phân rã độ chính xác theo độ sâu ngoại lệ (*d*) qua 3 giai đoạn

| **Depth** | *n* | **Baseline** đúng | % | **Static s(CASP)** đúng | % | **Per-Case Grounded** đúng | % |
|:---|---:|---:|---:|---:|---:|---:|---:|
| *d* = 1 | 21 | 16 | 76,2 | 14 | 66,7 | 21 | 100,0 |
| *d* = 2 | 19 | 9 | 47,4 | 10 | 52,6 | 19 | 100,0 |
| *d* = 3 | 6 | 4 | 66,7 | 6 | 100,0 | 6 | 100,0 |
| *d* = `null` | 1 | 1 | 100,0 | 1 | 100,0 | 1 | 100,0 |

Nhận xét từ Bảng 4: ở chế độ Baseline, nhóm `Refuted` chỉ đạt 27,3% (3/11) —
nguyên nhân chính là các luật chặn `blocked/1` ở Điều 37 (K1, K2, K3) và
Điều 36 (K3, K1.δ) chưa được kích hoạt khi truy vấn chỉ kiểm tra `holds/1`.
Per-Case Grounded giải quyết triệt để vấn đề này bằng cách assert `case_fact/1`
cho từng ca rồi probe `blocked/1` riêng, nâng `Refuted` từ 27,3% lên 100,0%.

Tương tự, nhóm `Insufficient Basis` giảm từ 80,0% (Baseline) xuống 0,0% (Static)
rồi trở lại 100,0% (Per-Case Grounded). Static s(CASP) không phân biệt được
`Insufficient Basis` vì `scasp_verdict` tĩnh luôn trả về `Concluded` cho mọi
điều luật có `holds/1`. Per-Case Grounded khôi phục khả năng phát hiện thiếu
dữ kiện qua probe `insufficient/1`.

Độ sâu *d* = 2 (ngoại lệ lồng 2 tầng) là nhóm khó nhất ở Baseline (47,4%).
Per-Case Grounded đạt 100,0% nhờ chuỗi suy diễn `exception_of/2` kết hợp
`blocked/1` trên từng ca riêng biệt.

---

## Phân tích lỗi kỹ thuật — 17 ca sai lệch ở Baseline

Bảng 6
phân nhóm 17 ca Baseline dự đoán sai theo nguyên nhân kỹ thuật. Mỗi nhóm liên kết
với các `id` đại diện và cơ chế sửa ở chế độ Per-Case Grounded.

### Bảng 6 — Phân nhóm 17 ca sai lệch ở Baseline theo nguyên nhân kỹ thuật

| **Nhóm nguyên nhân** | SL | **Ca đại diện & mô tả** |
|:---|:---:|:---|
| **(A)** Đ37.K1/K2/K3 chặn chưa kích hoạt | 4 | `lab_d2_006` (Đ37.K1 chặn Đ36 khi NLĐ đang điều trị), `lab_new_d37_001` (Đ37.K3 chặn nữ mang thai), `lab_new_d37_002` (Đ37.K3 chặn nuôi con <12 tháng), `lab_gold_b05` (Đ37.K2 chặn khi đang nghỉ phép năm). Baseline chỉ truy vấn `holds('LLD2019.D36')` mà không kiểm tra `blocked/1` qua Đ37, nên dự đoán `Concluded` thay vì `Refuted`. |
| **(B)** Khoản điều kiện / ngoại lệ cấp dưới chưa phân giải | 3 | `lab_d1_005` (Đ36.K3: tự ý bỏ việc 5 ngày ⇒ không cần báo trước), `lab_new_d36_002` (Đ36.K1.δ: trừ thỏa thuận khác), `lab_cf_004` (phản thực tế: 30 ngày báo trước thuộc HĐ 12–36 tháng, không phải HĐ không xác định thời hạn). |
| **(C)** Heuristic thiếu dữ kiện quá bảo thủ — Đ169 | 7 | `lab_d1_006`, `lab_d2_008`, `lab_d2_009`, `lab_d2_010`, `lab_d3_005`, `lab_cf_005`, `lab_new_d169_001`. Các ca này có đủ `case_fact/1` trong `concept_book` (`du_tuoi_nghi_huu`, `du_dieu_kien_huong_luong_huu`) nhưng heuristic Baseline không assert chúng vào ngữ cảnh truy vấn, nên trả về `Insufficient Basis` thay vì `Concluded`. |
| **(D)** Ngưỡng ranh giới / phân biệt loại hợp đồng | 3 | `lab_d1_007` (heuristic ánh xạ sai loại HĐ ⇒ `Refuted` thay vì `Concluded`), `lab_new_d46_002` (Đ46: 06 tháng < ngưỡng 12 tháng ⇒ `Refuted`, Baseline trả `Insufficient Basis`), `lab_gold_b24` (Đ36.K1.e: 4 ngày < ngưỡng 5 ngày ⇒ `Insufficient Basis`, Baseline trả `Concluded`). |

Cơ chế sửa của Per-Case Grounded cho từng nhóm:

- **(A)**: Assert `case_fact/1` rồi truy vấn `blocked('LLD2019.D36')` qua `exception_of/2` ⇒ phát hiện Đ37.K2/K3 chặn.
- **(B)**: Probe `holds/1` trên điều luật con (Đ36.K3, Đ36.K1.δ) với `case_fact/1` đã assert ⇒ phân giải đúng ngoại lệ cấp dưới.
- **(C)**: Per-Case Grounded assert toàn bộ `case_fact/1` từ `concept_book` vào ngữ cảnh Prolog trước khi truy vấn ⇒ Đ169 có đủ dữ kiện để kích hoạt `holds/1`.
- **(D)**: Probe `insufficient/1` kiểm tra điều kiện ngưỡng (`tu_y_bo_viec_5_ngay` vs `tu_y_bo_viec_4_ngay`, `lam_viec_du_12_thang`) ⇒ phân biệt đúng ranh giới.

---

## Giới hạn phương pháp

Kết quả 47/47 = 100% cần được diễn giải kèm bốn ràng buộc phương pháp sau:

1. **Tách biệt suy diễn ký hiệu và trích xuất sự kiện từ văn bản tiếng Việt.**
   Điểm 100% đánh giá suy diễn tất định trên các vị từ `concept_book` đã chuẩn hóa;
   quy trình QA end-to-end từ câu hỏi văn bản tự do còn phụ thuộc thêm vào độ chính xác
   của bước trích xuất sự kiện bằng LLM (entity normalization, fact extraction).

2. **Phạm vi kho tri thức giới hạn ở 6 điều.**
   Kho phủ 6 điều chấm dứt / nghỉ hưu của Bộ luật Lao động 2019
   (Điều 35, 36, 37, 39, 46, 169). Đây là lý do 28/34 câu hỏi vàng cũ
   (`blld_questions.json`) rơi ngoài phạm vi và bị loại khỏi tập đánh giá.

3. **Ngữ nghĩa phủ định khác nhau giữa hai chế độ truy vấn.**
   Static s(CASP) dùng phủ định nhận thức của `library(scasp)` (`-p`, phủ định cổ điển trong s(CASP)),
   trong khi Per-Case Grounded assert `case_fact/1` dưới phép phủ định mặc định phân tầng (*stratified negation-as-failure*)
   của SWI-Prolog (`op(900, fy, not)`). Tiền điều kiện không được assert
   sẽ ánh xạ sang `Insufficient Basis` mà không chặn nhánh mặc định `holds/1`.

4. **Độ mịn của vị từ ngưỡng.**
   Các ca ranh giới như `tu_y_bo_viec_4_ngay` (`lab_gold_b24`) sử dụng vị từ
   đã rời rạc hóa sẵn (`tu_y_bo_viec_4_ngay` vs `tu_y_bo_viec_5_ngay`) thay vì
   ràng buộc số học liên tục CLP(Q) / CLP(FD). Mở rộng sang ràng buộc số học
   thực sự là hướng phát triển tiếp theo, không nằm trong phạm vi đánh giá hiện tại.

