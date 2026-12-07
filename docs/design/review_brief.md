# Hồ sơ giao review và chốt pipeline (vòng cuối)

Soạn 07/12/2026, nhánh `quy_uoc_v3`. File này **tự đủ** và thay toàn bộ bản giao hai vòng trước (bản vòng 1: commit `5380810`; bản vòng 2: `d5d76f5`). Chỉ cần đọc từ trên xuống; các file khác là nguồn để kiểm (mục 15).

**Nhãn:** `[ĐÃ CHẠY]` có lệnh hoặc file; `[ĐỌC MÃ]`; `[ĐỌC TÀI LIỆU]`; `[ĐỌC CỦA AGENT]` người đọc nghĩa là agent; `[ĐỀ XUẤT]`; `[CHƯA ĐO]`; `[CHƯA KIỂM]`; `[CHỦ ĐỀ TÀI]` lời hoặc quyết định của chủ đề tài; `[THÊM]` agent tự thêm, chủ đề tài gạch được. Khi các nguồn lệch nhau thì theo thứ tự: mã và dữ liệu trên đĩa, `decisions.md` Phần 0, các mục A mới nhất, rồi file này.

**Mục lục:** 1 Nhiệm vụ · 2 Đề tài và kỳ vọng · 3 Quyết định hiện hành · 4 Pipeline hiện có · 5 Update engine · 6 Dữ liệu · 7 Vì sao hai đợt pipeline trước không đạt · 8 Số đo nền và pilot · 9 Nghiên cứu và bài của nhóm · 10 Thiết kế đang đề xuất · 11 Gold · 12 Review vòng 1 và kết quả kiểm · 13 Hạ tầng và luật làm việc · 14 Câu hỏi phải trả lời · 15 Danh sách đọc · 16 Chỉ mục quyết định · Phụ lục A (lời nguyên văn) · Phụ lục R (review vòng 1).

---

## 1. Nhiệm vụ

### 1.1 Đây là vòng cuối
`[CHỦ ĐỀ TÀI] 07/12`: review và **chốt pipeline một lần này**, sau đó đóng băng quyết định rồi mới làm. Vì vậy:
- Không để việc gì "chờ vòng review sau". Chỗ chưa đủ dữ liệu thì chốt một phương án mặc định, nêu phép đo sẽ kiểm nó, và luật chuyển nhánh ghi sẵn (ra thế này làm gì, ra thế kia làm gì).
- Kế hoạch mô tả **một** pipeline, không phải một thực đơn phương án. Các phương án đã loại chỉ xuất hiện trong phiếu quyết định, kèm lý do loại.
- Trình tự sau đó: chủ đề tài đọc, đóng băng; agent Sonnet làm từng thẻ, chủ đề tài duyệt từng bước.

### 1.2 Bốn nội dung phải review
- **R1. Khung luận văn và vai của s(CASP).** Chọn khung; viết ra từng câu tuyên bố mà luận văn bảo vệ được, bằng chứng mỗi câu cần, và kết quả nào làm câu đó sai.
- **R2. Update engine.** Phải chứng minh điều gì, bằng ca thử nào, và các lỗ ở mục 5 xử lý ra sao.
- **R3. Thước đo.** Gold, mốc so sánh và ngưỡng nhỏ nhất mà một người làm nổi, giải thích được bằng lời thường.
- **R4. Kế hoạch thực thi.** Viết lại kế hoạch K0–K11 của vòng 1 thành bản chạy được (mục 12 chỉ ra các thẻ không chạy được hoặc đang bị luật chặn).

Các bước máy 1.1–1.5 và 2.2–2.4 đã được quyết giữ (QD-008); chỉ review lại chỗ nào làm hỏng R1–R4.

### 1.3 Đầu ra: hai file trong `docs/design/`
`[THÊM]` tên file và khuôn dưới đây.

**(1) `redesign_plan.md`**, theo thứ tự:

a) **Phiếu quyết định** để chủ đề tài đóng băng. Mỗi quyết định gồm: câu hỏi một câu đời thường; một ví dụ lấy từ kho; các phương án, được gì mất gì; **phương án mặc định đề xuất** và lý do; đổi mã QD hay A nào; chặn thẻ nào; câu chữ đề xuất để chủ đề tài chép vào Phần 0 (agent không tự ghi). Phải đủ để đóng băng hết trong một lần đọc. Tối thiểu gồm: khung (R1); update engine (R2); gold và phần việc chủ đề tài tự làm (QD-009, AGENT_RULES §8); QD-005; QD-011, QD-012, QD-020 và việc đóng băng 1.6–1.9; QD-013 đến QD-019; từ vựng; model và tuyến gọi; uỷ quyền nào cho agent còn hiệu lực (mục 3.2); ngưỡng; phạm vi kho (NĐ 90/2019 và NĐ 28/2020 theo luật 2012; NĐ 371/2026; Luật 71/2025). Cái chặn nhiều thẻ nhất đứng đầu.

b) **Trả lời mục 14**, cả 14.1 và 14.2.

c) **Kế hoạch theo thẻ.** Mỗi thẻ là một lượt làm, một thay đổi, và có đủ: (1) mục đích một câu và quyết định phải đóng băng trước; (2) file đọc, file tạo hoặc sửa bằng đường dẫn thật, hàm và chữ ký, định dạng vào ra kèm một ví dụ từ kho; (3) lệnh chạy nguyên văn; (4) test phải viết, tên và điều được khẳng định; (5) kỳ vọng ghi trước khi chạy, có số; (6) luật dừng có số và việc làm khi trượt, không có "sửa cho tới khi đạt"; (7) chủ đề tài đọc hoặc làm gì, bao nhiêu mục, ước bao lâu; (8) có gọi LLM không, nếu có thì số lời gọi, bản nháp prompt chờ duyệt, các trường, cổng máy; (9) không làm gì. Kèm sơ đồ phụ thuộc, đường tối thiểu và thứ tự cắt bỏ khi thiếu thời gian.

**(2) `pipeline_redesign.html`: viết lại tại chỗ** thành bản thiết kế sau review (bản hiện tại giữ trong git ở `d5d76f5`). Một file tự chứa, SVG và CSS nằm trong file, không tải gì từ mạng, nhiều sơ đồ hơn chữ. Gồm: sơ đồ ba luồng (dựng kho, hỏi đáp, cập nhật văn bản mới), mỗi khối ghi do máy tất định, LLM hay người làm, và là giữ, làm mới hay bỏ; một ví dụ đi hết luồng hỏi đáp; sơ đồ phụ thuộc các thẻ với chỗ phải duyệt và chỗ có cổng; bảng đổi gì so với bản trước và vì sao; biểu đồ chỉ vẽ số có nguồn, ghi nhãn và nguồn ngay dưới biểu đồ, số chưa đo thì để trống.

### 1.4 Ràng buộc của phiên review
Không sửa chữ prompt; không đọc, tìm hay suy đoán gold; không chạy `--llm live`; không commit; không ghi Phần 0; không nạp NĐ 371/2026 vào kho; không sửa mã. Số nào định dựa vào thì kiểm trên mã và đĩa (`python -I src/run_all.py --llm off --viewer --tests`, Windows thêm `-X utf8`); không kiểm được thì ghi `[CHƯA KIỂM]`.

---

## 2. Đề tài và kỳ vọng

**Đề tài:** cơ sở tri thức Bộ luật Lao động thích nghi theo ngày hiệu lực. QD-001: (1) dựng KB gốc từ toàn bộ BLLĐ 45/2019; (2) update engine cập nhật KB theo văn bản hướng dẫn mới. QD-002: LLM chỉ hỗ trợ trích ngữ nghĩa, kiến trúc không phụ thuộc một model. Định hướng ban đầu là neural-symbolic (LLM trích, s(CASP) suy luận).

**Kỳ vọng và ràng buộc của chủ đề tài** (diễn đạt lại; nguyên văn ở Phụ lục A và `decisions.md`):

| Nội dung | Nguồn |
|---|---|
| Lõi s(CASP) là kỳ vọng của chủ đề tài, không phải của người hướng dẫn; không hợp bài toán thì không ép. Yêu cầu phản biện thẳng, không chiều ý | A104 |
| Muốn giữ lõi neural-symbolic; RAG hoặc đồ thị làm dự phòng được hoan nghênh; không cần thắng LLM, ngang là đủ; ngại nhất là thiết kế sai | `status.md` (agent tóm tắt lời) |
| Đã đồng ý dùng RAG làm trục | A105 |
| Chấp nhận kết quả xấu; cần số đo trung thực và biết lỗi ở tầng nào | QD-010 |
| Muốn tìm nguyên nhân, không muốn vá lắt nhắt hay chống chế cho qua cổng; sửa phải bao quát, không bám dev | A78, A96, A99, A100 |
| Muốn làm nhanh; không muốn khảo sát kéo dài | A78, A80 |
| Ngại đọc số lượng lớn và tự nhận cách chấm tay chưa nhất quán; không muốn chạy tay các bước có gold | A80; 07/12 |
| BLLĐ 2012 nằm ngoài đề tài | A104 |
| Không lấy mốc nộp bài 15/12 làm giới hạn; chưa nêu hạn nào khác | A106 |
| Người hướng dẫn sẽ chấm sau; chưa hỏi họ về hai bài cập nhật tri thức của nhóm, chủ đề tài chọn cứ làm | 06/12 |
| Cần hiểu và tự bảo vệ được từng bước; duyệt từng bước | quy tắc làm việc |
| Muốn nhìn thiết kế qua sơ đồ và biểu đồ | 07/12 |

---

## 3. Quyết định hiện hành

### 3.1 Phần 0 (chỉ chủ đề tài ghi) `[ĐỌC TÀI LIỆU decisions.md:19-51]`
| Mã | Nội dung | Trạng thái và ghi chú |
|---|---|---|
| QD-001 | Luận văn hai phần: KB gốc từ toàn BLLĐ 2019; update engine theo văn bản hướng dẫn mới | Đã quyết |
| QD-002 | LLM chỉ hỗ trợ trích ngữ nghĩa; không phụ thuộc một model | Đã quyết. Dùng một model cho mọi việc làm yếu bằng chứng (A105) |
| QD-003 | Giữ cấu trúc hai phần; bỏ cách trích cũ (tách mệnh đề, đặt tên vị từ, quy tắc) | Đã quyết |
| QD-004 | Phạm vi KB gốc: toàn bộ BLLĐ 2019 | Đã quyết |
| QD-005 | Không omni-prompt; mỗi lời gọi một tác vụ, ít trường, trường nào cũng được dùng | Đã quyết |
| QD-006 | Lưu trace mọi lời gọi LLM | Đã quyết (A66: không lưu raw response) |
| QD-007 | Hạn chế sửa prompt; trước mốc báo cáo mỗi bước tối đa một vòng | Đã quyết; đã lệch có chủ ý ở A96, A99 |
| QD-008 | Giữ các bước máy 1.1–1.5 và 2.2–2.4 | Đã quyết |
| QD-009 | Gold giữ kín với agent; chủ đề tài tự chấm | Đã quyết; có ngoại lệ một lần (A90–A100); A105 muốn agent soạn gold mới, **chưa ghi Phần 0** |
| QD-010 | Chấp nhận kết quả xấu; ưu tiên số đo trung thực | Đã quyết |
| QD-011 | Cách trích: (a) LLM chọn mẫu câu và khoảng chữ | Đã điền (a) nhưng vẫn nằm trong bảng "Chưa quyết"; thiết kế mới bỏ (a) |
| QD-012 | Bộ khái niệm toàn cục hay theo Chương | Còn mở (A67: "bộ toàn cục"; A102 đề nghị đổi) |
| QD-013 | "Cụ thể thắng chung", ưu tiên giữa `phai`, `-phai`, `cam` | Còn mở, chưa cài |
| QD-014 | Giữ "cấm thắng được" không, phạm vi nào | Còn mở (A64 giữ cho 1.9) |
| QD-015 | Ngày mặc định cho câu hỏi không có ngày | Còn mở (A86 tạm dùng ngày chạy) |
| QD-016 | Chương thử đầu (đề xuất Chương III) | Còn mở |
| QD-017 | Ngưỡng tỉ lệ sai do người đánh dấu | Còn mở, chưa có số |
| QD-018 | Ngưỡng trượt cổng | Còn mở (AGENT_RULES §10 dùng 20%) |
| QD-019 | Trần token và luật chia | Còn mở |
| QD-020 | Duyệt `QUY_UOC.md` v1 | Còn mở trong Phần 0 (thực tế đã tới v3) |

### 3.2 Quyết định ngoài Phần 0 còn ảnh hưởng
- **Đóng băng:** 1.6 (từ 30/11), 1.7, 1.8 (A82), 1.9: ghi "tới đợt chỉnh cuối". Sau đó A96, A99, A101 có mở sửa; sổ không có dòng đóng băng lại hay gỡ hẳn.
- A69: chuỗi đời đầu đã gỡ (tag `chuoi-cu-truoc-khi-go`); không còn mã đối chứng "cập nhật tăng dần bằng dựng lại".
- A65: `AGENT_RULES.md` và `PIPELINE_REVIEW.md` là luật làm việc. A66: framework không gắn cứng vào BLLĐ.
- A105 (chưa vào Phần 0): RAG có cổng làm trục; nhãn "sai" chỉ khi luật quy định trái tường minh; bỏ P4 (hoàn tất phủ định) khỏi kho mới; nạp các văn bản đang có; agent gán gold với bốn điều kiện (mục 11); ngưỡng G0–G9 ghi tạm; đổi model sang Claude Opus qua ckey.
- A106, A107, A108: bỏ mốc 15/12; nạp NĐ 38/2022; đã nạp, đạt 4/4 kỳ vọng.
- Uỷ quyền trong A83–A103: phần đọc gold, sửa prompt, commit được ghi gắn với từng việc hoặc từng phiên; riêng A92/A93 (gặp khó thì hỏi advisor, kể cả duyệt thẻ; không gồm prompt, Phần 0, live, commit) sổ **không ghi hạn**. `[THÊM]` Đề xuất coi tất cả là hết hiệu lực cho kế hoạch mới tới khi chủ đề tài nói lại; đây là một dòng của phiếu quyết định.

### 3.3 Chỗ thiết kế đang đề xuất đụng quyết định cũ
QD-005 (lời gọi trích "mỗi Điều, tám trường"); QD-011, QD-012, QD-020 (bỏ mẫu câu làm điểm vào, bỏ khái niệm toàn cục); QD-009 và AGENT_RULES §8 (agent soạn gold); đóng băng 1.6–1.9. Mỗi chỗ là một dòng trong phiếu quyết định.

---

## 4. Pipeline hiện có

Phạm vi: 1.1–1.5, 2.2–2.4, checks, graph chạy trên cả 19 văn bản; **1.6–1.9 và B1–B3 chỉ chạy trên BLLĐ**.

| Bước (module trong `src/`) | Việc | LLM | Trong `run_all` | Số hiện tại | Trạng thái |
|---|---|---|---|---|---|
| 1.1 `parse` | Tách đơn vị, đầu văn bản, khối trích dẫn | không | có | BLLĐ 220 Điều, 638 khoản, 267 điểm, 0 lỗi | giữ |
| 1.2 `refs` | Cạnh cấu trúc và dẫn chiếu, chờ đích | không | có | cả kho 2.106 `refers_to` | giữ |
| 1.3 `delegation` | Điều khoản giao quy định chi tiết (regex) | không | có | BLLĐ 51 chặt, 5 lỏng; `checks` không kiểm bước này | giữ |
| 1.4 `article_type` | Nhãn Điều theo tiêu đề | không | có | 927 Điều và phụ lục | giữ |
| 1.5 `exceptions_explicit`, `exceptions_general` | Cạnh `exception_of`, nút điều kiện | không | có | cả kho 386 cạnh | giữ |
| 2.2 `links` | `based_on`, `details` | **có** (Gemini, hai vai; một model kiểm model kia) | có | 11 `based_on`, 49 `details`, 18 chờ; cạnh của NĐ 38 mới ở mức từ khoá | giữ |
| 2.3 `directives`, `directives_rare` | Đọc chỉ thị sửa đổi | không | qua 2.4 | 0 chỉ thị lạ, 1 không khớp đích | giữ |
| 2.4 `versions` | Kho phiên bản [từ, đến) | không | có | 9.333 đơn vị, 9.462 phiên bản, 261 cạnh, 35 chờ đích | giữ |
| `checks`, `graph`, viewer | Kiểm độc lập, đồ thị gộp, trang xem | không | có | 9.509 nút, 2.813 cạnh | giữ |
| 1.6 `pattern_selection` | LLM chọn mẫu câu Q1–Q12 hoặc `khac` và khoảng chữ; máy chạy cổng | có | **không** | 954 lô; trên đĩa 901 đạt | đóng băng |
| 1.7 `concept_selection` | Gắn khái niệm cho mỗi khoảng, gộp bằng LLM | có | **không** | 2.450 khoảng, 1.639 khái niệm, trong đó 1.389 dùng một lần | đóng băng |
| 1.8 `rule_assembly` | Lắp luật lệ có vai | không | **không** | 591 luật; 471 mục không lắp | đóng băng |
| 1.9 `scasp_compile` | Biên dịch s(CASP), cổng G1–G5 | không | **không** | 550 luật, 905 atom; 28/66 cạnh ngoại lệ không nối; không có chuỗi suy diễn bắc cầu | đóng băng |
| B1 `question_answering` | LLM dịch câu hỏi thành (toán tử, hành vi, đối tượng), rồi chọn điều kiện | có | **không** | dev 110: xem mục 7 | có mã |
| B2, B3 | Chạy s(CASP), máy gán nhãn | không | **không** | như trên; test chưa chạy | có mã |

2.1 chưa thiết kế; 2.5–2.7 đã gỡ. Nguồn: `[ĐỌC MÃ]`, `docs/run_reports/` và báo cáo của agent đọc; số của 1.6–1.9 phần lớn lấy từ báo cáo trên đĩa, `[CHƯA KIỂM]` lại bằng cách chạy.

**KB trên đĩa không khớp mã:** trace 1.6 là `chon-mau-3`, mã hiện là `chon-mau-4` `[ĐÃ CHẠY]`. Bản KB dựng bằng `chon-mau-4` không còn trên đĩa (A102).

**Bẫy gọi live:** `pattern_selection.api_model()` đọc thẳng `api.model` (nay là Opus) và khoá cache có tên model, nên chạy lại 1.6 hoặc B1 sẽ hụt toàn bộ cache; `sandbox_api` luôn gọi live khi hụt; `concept_selection.py chay` mặc định `--llm live` `[ĐỌC MÃ concept_selection.py:636]`. Không chạy các lệnh này.

---

## 5. Update engine

### 5.1 Hiện làm gì
Mỗi văn bản là một sự kiện (`directives.apply_event`). `versions.main` tạo kho rỗng, đọc cả manifest, sắp theo (ngày hiệu lực, ngày ban hành, mã) rồi áp lần lượt `[ĐỌC MÃ]`. Toàn bộ 2.3–2.4 chạy bằng luật viết tay, không gọi LLM; dựng lại cả kho mất khoảng 0,7 giây `[ĐÃ CHẠY]`.

Loại chỉ thị xử lý được (`docs/reference/directive_types.md`): sửa hoặc bổ sung "như sau"; thay hoặc bỏ cụm từ; bãi bỏ đơn vị bằng câu "Bãi bỏ…"; hết hiệu lực cả văn bản; bổ sung danh mục; hết hiệu lực theo chủ đề (chia theo tiêu đề Chương); hiệu lực có điều kiện và kích hoạt; có thời hạn, áp dụng thay; so bản hợp nhất với BLLĐ. Các loại hiếm (16, 19–26) chưa có ca thật, chỉ kiểm bằng ví dụ tự soạn.

### 5.2 Các lỗ đã thấy
| Lỗ | Mức chắc chắn |
|---|---|
| Không có đường nạp thêm vào kho đã có; lần nào cũng dựng lại | `[ĐỌC MÃ versions.py]` |
| Hàng chờ (`pending_links.jsonl`) chỉ được ghi, không chỗ nào đọc lại để nối khi đích xuất hiện (dựng lại thì được giải lại theo thứ tự) | `[ĐỌC MÃ, grep]` |
| Câu "Điều/khoản X của văn bản khác **hết hiệu lực**" luôn vào hàng chờ, **kể cả khi đích đã có trong kho** (biến đích được tính rồi không dùng). Bốn ca hiện có đều trỏ ra ngoài kho nên chưa sai, nhưng văn bản mới viết kiểu này sẽ không được áp | `[ĐỌC MÃ directives.py:525-533; ĐÃ CHẠY pending_links]` |
| Tạm ngưng và đánh số lại giải đích theo chính văn bản mới, nên có thể không áp được lên văn bản khác | agent phụ đọc mã, `[CHƯA KIỂM]` |
| Kích hoạt hiệu lực có điều kiện đòi cụm mô tả nằm nguyên văn trong Điều 1 của văn bản mới | `[ĐỌC MÃ directives.py:621-638]` |
| Câu hiệu lực chỉ được quét ở Điều có nhãn hiệu lực/chuyển tiếp | agent phụ đọc mã, `[CHƯA KIỂM]` |
| Mẫu biểu, phụ lục bị sửa mà kho không có thì chỉ ghi cờ | agent phụ đọc mã |

### 5.3 Đã chứng minh được gì
- **NĐ 38/2022** (thêm ngày 07/12, một dòng manifest, dựng lại) đạt 4/4 kỳ vọng ghi trước `[ĐÃ CHẠY]`: 116/116 đơn vị đóng tại 01/7/2024 do NĐ 74/2024; 123/123 đơn vị NĐ 90/2019 đóng tại 01/7/2022; không văn bản nào khác đổi phiên bản; quan hệ đang chờ của NĐ 74 thành cạnh. Đây là ca **dễ** (một câu hết hiệu lực cả văn bản), không kiểm nạp tăng dần, chưa người nào đối chiếu mức lương với bản gốc. Bốn file test đã đổi theo (A108); 12/12 bước và 22 bộ test đạt ở `off` và `replay`.
- **Chưa chứng minh:** "kho sau khi nạp thêm bằng kho dựng lại". `PIPELINE_REVIEW` C5/M4 đòi khớp 100%.

### 5.4 Ca khó đang có sẵn: NĐ 371/2026 (chưa nạp)
File ở `data/raw/labor/dev/`, chưa có dòng manifest; file dừng ở Điều 15 khoản 6, **thiếu phụ lục** (Mẫu số 01–07). Điều 13 khoản 2 chấm dứt "nội dung về tuyển dụng, quản lý người lao động Việt Nam làm việc cho tổ chức, cá nhân nước ngoài" của NĐ 152/2020, mô tả theo nội dung chứ không kê số Điều (hiện Điều 22–28 NĐ 152 còn 39 đơn vị mở). NĐ 283/2026 Điều 66 khoản 3 đang chờ nghị định này. `[ĐỌC MÃ, chưa chạy, ghi sau khi đã đọc file]` Dự đoán: phần chờ của NĐ 283 **không** được kích hoạt, vì NĐ 283 viết "về tuyển dụng… cho tổ chức" còn Điều 1 NĐ 371 viết "về việc tuyển dụng… cho các tổ chức". Chưa biết câu chấm dứt theo nội dung có được bắt không.

### 5.5 Thay đổi theo ngày thật sự có bao nhiêu `[ĐÃ CHẠY versions.jsonl]`
121 đơn vị có từ hai phiên bản trở lên, đều thuộc NĐ 152; trong đó chỉ **34 đơn vị đổi chữ** (12 đơn vị đổi chuỗi chữ số), 87 đơn vị chỉ đổi trạng thái. **BLLĐ không có đơn vị nào đổi chữ**, chỉ thêm khoản 8a Điều 154 từ 01/01/2026. Phần còn lại của "thích nghi theo ngày" là thay thế nguyên văn bản (xử phạt 28→12→283, lương tối thiểu 90→38→74, lao động nước ngoài 152→219), và kho **không nối** đơn vị cũ với đơn vị mới qua văn bản thay thế.

---

## 6. Dữ liệu

### 6.1 Kho phiên bản, ngày as_of 2026-09-10 `[ĐÃ CHẠY]`
| Văn bản | Nội dung | Hiệu lực từ | Số Điều | Đơn vị | Trạng thái đơn vị |
|---|---|---|---|---|---|
| BLLD_45-2019 | Bộ luật Lao động | 2021-01-01 | 220 | 1.167 | còn hiệu lực |
| ND_90-2019 | Lương tối thiểu vùng 2020 (theo luật 2012) | 2020-01-01 | 6 | 123 | hết, do ND_38-2022 |
| ND_28-2020 | Xử phạt (theo luật 2012) | 2020-04-15 | 58 | 739 | hết, do ND_12-2022 |
| ND_135-2020 | Tuổi nghỉ hưu | 2021-01-01 | 9 | 105 | còn |
| TT_10-2020-BLDTBXH | Hợp đồng lao động, nghề ảnh hưởng sinh sản | 2021-01-01 | 12 | 296 | còn |
| ND_145-2020 | Điều kiện lao động, quan hệ lao động | 2021-02-01 | 115 | 929 | còn |
| ND_152-2020 | Lao động nước ngoài; người Việt làm cho tổ chức nước ngoài | 2021-02-15 | 30 | 274 | 40 còn, 139 hết, 95 tạm ngưng |
| TT_11-2020-BLDTBXH | Danh mục nghề nặng nhọc, độc hại | 2021-03-01 | 3 | 2.212 | còn |
| TT_09-2020-BLDTBXH | Lao động chưa thành niên | 2021-03-15 | 13 | 404 | còn |
| ND_12-2022 | Xử phạt | 2022-01-17 | 64 | 972 | hết, do ND_283-2026 |
| TT_18-2021-BLDTBXH | Giờ làm công việc thời vụ, gia công | 2022-02-01 | 10 | 44 | còn |
| ND_38-2022 | Lương tối thiểu 2022 | 2022-07-01 | 5 | 116 | hết, do ND_74-2024 |
| ND_70-2023 | Sửa ND_152 | 2023-09-18 | 3 | 55 | còn |
| TT_19-2023-BLDTBXH | Bổ sung danh mục nghề | 2024-02-15 | 2 | 178 | còn |
| ND_74-2024 | Lương tối thiểu 2024 | 2024-07-01 | 5 | 27 | còn |
| ND_219-2025 | Lao động nước ngoài | 2025-08-07 | 36 | 254 | còn |
| VBHN_125-2025 | BLLĐ hợp nhất theo Luật 71/2025 | 2026-01-01 | 220 | không tạo đơn vị riêng | dùng để so, thêm khoản 8a |
| NQ_66-16-2026 | Cắt giảm thủ tục (thời hạn đến 28/02/2027) | 2026-04-15 | 19 | 265 | còn |
| ND_283-2026 | Xử phạt | 2026-09-10 | 68 | 1.173 | 1.155 còn, 18 chờ sự kiện |

Tổng 19 văn bản, 9.333 đơn vị: 7.131 còn hiệu lực, 2.089 hết, 95 tạm ngưng, 18 chờ sự kiện. 35 quan hệ chờ đích, phần lớn trỏ tới văn bản thời luật cũ ngoài kho; hai văn bản mới hơn là 35/2022/NĐ-CP và 128/2025/NĐ-CP.

### 6.2 Ngoài kho và chỗ hở
- **Luật 71/2025/QH15** (Công nghiệp công nghệ số): không có file. Với BLLĐ, theo bản hợp nhất, nó chỉ thêm khoản 8a Điều 154 (một nhóm người nước ngoài không cần giấy phép lao động); thay đổi này vào kho bằng so bản hợp nhất, không bằng đọc chỉ thị. Vậy update engine ở cấp luật **chưa có ca thật nào**.
- **NĐ 371/2026:** mục 5.4.
- Chủ đề tài báo sẽ có một số nghị định áp dụng trong năm 2027; chưa có file.
- So mức từ giữa BLLĐ 2019 và VBHN 125/2025: 9 Điều khác chữ, chỉ Điều 154 đổi nội dung; Điều 185 chép "điều 189" thành "điều 89" (nghi lỗi chép, chưa kết luận).
- Ghi chú về NĐ 38 ở dòng NĐ 90 và NĐ 74 của `manifest.csv` đã cũ và đã được sửa ngày 07/12; mã không đọc hai cột ghi chú.

### 6.3 Điều khoản chuyển tiếp `[ĐỌC CỦA AGENT, từ kho; chưa phép thử nào]`
Đây là chỗ lọc theo **một** ngày có thể không đủ:
| Đơn vị | Quy tắc | Lọc [từ, đến) theo ngày sự việc |
|---|---|---|
| `ND_28-2020.D57`, `ND_12-2022.D63` | Áp dụng nghị định mới nếu không quy định trách nhiệm hoặc quy định nhẹ hơn (D63 còn đòi: đã phát hiện, chưa ra quyết định xử phạt) | không đủ: phải so hai mức phạt |
| `ND_283-2026.D67.K2` | Hành vi bắt đầu trước, còn diễn ra khi nghị định mới có hiệu lực thì áp dụng nghị định mới | không đủ: phải biết hành vi còn tiếp diễn |
| `ND_283-2026.D67.K1` | Hành vi đã kết thúc trước thì áp dụng văn bản tại lúc có hành vi | đủ |
| `ND_219-2025.D34.K1-K2` | Giấy phép đã cấp dùng tiếp tới hết hạn; hồ sơ đã nộp giải quyết theo quy định cũ | không đủ: phải biết ngày cấp, ngày nộp |
| `NQ_66-16-2026.D18` | Hồ sơ đã tiếp nhận trước thì theo luật lúc tiếp nhận | cần ngày nộp, không phải ngày hỏi |
| `ND_135-2020.D7` | Chuyển tiếp về tuổi nghỉ hưu theo tháng sinh | phụ thuộc dữ kiện cá nhân |

### 6.4 Quy tắc áp dụng văn bản
Điều 58 Luật 64/2025/QH15 (chủ đề tài cung cấp, chưa đối chiếu bản gốc; nguyên văn ở Phụ lục A): áp dụng theo thời điểm hành vi hoặc sự kiện, hồi tố chỉ khi văn bản ghi; văn bản cấp cao hơn thắng; cùng cơ quan thì văn bản ban hành sau thắng; điều ước quốc tế (trừ Hiến pháp); ngoại lệ do Quốc hội quy định. Điều này không nêu "cụ thể thắng chung". Chưa cài vào mã.

---

## 7. Vì sao hai đợt pipeline trước không đạt

### 7.1 Đợt một (đã gỡ, A69)
Tách mệnh đề, đặt tên vị từ, sinh quy tắc. Gần 30 vòng sửa không tiến. `PIPELINE_REVIEW.md` §2 ghi nguyên nhân quy trình: thước đo do LLM soạn và LLM chấm; cổng kiểm hình dạng được báo như kiểm đúng nghĩa; một prompt làm nhiều việc; liên kết toàn cục ẩn.

### 7.2 Đợt hai (1.6–1.9, B1–B3)
Dev 110 câu, một bộ nhãn theo BLLĐ 2019, nhiễu khoảng ±2, dev đã bị nhìn nhiều lần. Ba cột: đúng nhãn có căn cứ / đúng nhãn / số câu trả lời.

| Mốc | Kết quả |
|---|---|
| Nền | 9 / 12 / 33 |
| Sau vòng sửa 1 | 12 / 17 / 41 |
| Sau vòng sửa 2 | 12 / 18 / 38 |
| Sửa quy ước mẫu câu (ba lần chạy) | 13,13,13 / 19,19,18 / 37,38,38 |

`[ĐỌC TÀI LIỆU decisions.md A94–A102]`. Bốn lỗi chồng nhau (đếm máy cộng ba người đọc là agent, đồng ý 82–87%; đó là độ đồng ý, không phải độ đúng):
1. Ép mỗi đơn vị vào một mẫu câu làm mất hoặc sai ý.
2. Khái niệm là đoạn chữ thô: 93% atom chỉ xuất hiện ở một Điều, 45% có dấu hiệu rác; gộp bằng LLM ước 66 đúng, 190 sai trên 256 cặp (mẫu 48 dòng).
3. Luật vỡ khi lắp: 106/591 luật đứt hoặc cô lập.
4. Câu hỏi phải khớp chính xác đầu luật; nới khớp thì đúng có căn cứ 12→15 nhưng câu trả lời sai 23→44.

Phân loại 110 câu ở mốc nền: 37 câu đơn vị quyết định không có mệnh đề, 14 sai nghĩa, 15 cần nhiều bước, 17 căn cứ rỗng, 11 lỗi dịch câu hỏi, còn lại là nhóm khác. Kết luận lúc đó: vá từng chỗ không nâng điểm vì xác suất qua cả chuỗi là tích.

**Hoàn tất phủ định (P4)** là một thành phần ở B2: điều kiện không được nêu thì coi là không thoả. Đó không phải suy luận nhiều bước. Trên KB cũ P4 trả lời 12 câu, đúng nhãn 4, đúng lý do 1.

### 7.3 Số đã rút, không được dùng
"Trần 89–92%"; "30 câu nằm sau lỗi gold, trần khoảng 50/110"; truy hồi 57/68; "43 câu ngoài kho" (thuộc bộ nhãn khác, đúng là 20); "mọi câu hỏi ngày 2024–2026" (thực tế 2019–2026); nhánh symbolic đúng 52–57% và 63–79%. Một số phần thân của báo cáo nghiên cứu trong `docs/research/` còn giữ số cũ.

---

## 8. Số đo nền và pilot (06/12)

**Điều kiện:** BLLĐ 220 Điều, dev 110 câu (chỉ BLLĐ 81, ngoài kho 20, cần văn bản hướng dẫn 9; có căn cứ BLLĐ 91; nhãn sai 59, đúng 47, không đủ 4), model `deepseek-v4.1-flash` qua ckey, 1–2 lần chạy. Script không lưu tên model máy chủ báo nên **không truy được model thật**. Không lọc ngày, không người đọc nghĩa. `[ĐÃ CHẠY]` theo `pilot_thuc_nghiem.md` và A104.

| Cấu hình | Nhãn đúng /110 | Nhãn đúng và Điều trích đúng |
|---|---|---|
| Pipeline symbolic đợt hai (mốc nền, chấm lại trong pilot) | 12 | 8 |
| Luôn đáp "sai" | 59 | — |
| LLM đóng sách | 96–97 | 45 |
| RAG BM25 top-3 Điều | 94–95 | 62–63 |
| Symbolic có cấu trúc trả lời trước, RAG lo phần còn lại | 76–78 | — |

- Truy hồi BM25 lấy đủ Điều căn cứ ở top-3/5/10: 65/71/75 trên 91; ở mức Khoản top-5: 56/91.
- Trích quy phạm theo vai (một lời gọi mỗi Điều): 220/220 JSON hợp lệ, 817 quy phạm, 97,4% khoảng chữ khớp nguyên văn, độ phủ ký tự trung vị 82%, p10 46%; 306 có điều kiện, 155 có số, 37 có ngoại lệ, 44 cờ "đóng". **Chưa đo đúng nghĩa.**
- Đánh giá symbolic có cấu trúc: phủ 62–72 câu, đúng 63–69% so với RAG khoảng 91–92% trên cùng tập; trích dẫn không thắng RAG. Bước chọn cực không ổn định: hai lời nhắc cho "không" 56/91 và 14/91, trùng nhau 41/91.
- Sửa đổi giả định (16 câu agent viết, một lần): đóng sách 11/16, RAG trên văn bản cũ 7/16, RAG trên văn bản đã sửa 14/16, nhánh cấu trúc 4–10/14. Cỡ mẫu không đủ để kết luận.
- RAG và đóng sách đồng ý 92/110, trong đó đúng 88.
- Cỡ mẫu: 110 câu từ khoảng 74 tình huống (chưa đối chiếu đĩa); chỉ phát hiện được chênh lệch cặp cỡ 10 câu.

---

## 9. Nghiên cứu và bài của nhóm

### 9.1 Văn liệu `[ĐỌC TÀI LIỆU]`; phần lớn là preprint 2026, nhiều bài chỉ đọc tóm tắt
| Kết luận | Nguồn chính |
|---|---|
| LLM tự dịch luật sang Prolog không thắng ổn định việc đọc thẳng | Jurayj, arXiv 2508.21051 (AAAI 2026) |
| Luật do người mã hoá: thua ở suy ra đúng/sai (86,80 so 94,85), thắng ở phép tính số và khi luật bị đổi | arXiv 2605.16052 |
| Không hệ logic nào thắng LLM mạnh ổn định ở nhãn đúng/sai luật thành văn | tổng hợp COLIEE Task 4 và hai bài trên |
| Lọc theo ngày đưa kết quả câu theo ngày từ 24% lên 87% | Prior, arXiv 2605.23497 (ICAIL 2026) |
| Dựng văn bản hợp nhất bằng LLM sai nhiều (khớp tuyệt đối 50,3% một bước, 20,5% nhiều bước) | Prior et al., NLLP 2025 |
| Đồ thị chủ yếu giúp câu nhiều bước | GraphRAG-Bench và liên quan |
| Gộp khái niệm bằng độ tương đồng vector rủi ro với phủ định, trái nghĩa | arXiv 2504.00584 |

Phiên bản hoá đơn vị luật đã có người làm. Kiểm "nạp tăng dần bằng dựng lại" thì **chưa tìm thấy** công bố, với tìm kiếm hạn chế. Có bộ hỏi đáp công khai trùng miền, **không được mở**.

### 9.2 Ba bài của nhóm người hướng dẫn (gốc repo)
| Bài | Phương pháp | Số công bố | Điểm cần lưu ý |
|---|---|---|---|
| PAPER_02 (giao thông) | Đồ thị bộ ba, gộp đồng nghĩa bằng PhoBERT, ký tự đại diện | đúng 137/180 | không có baseline, không nêu người chấm |
| PAPER_03 (hình sự) | LLM tách câu, cổng cosine, luật theo bốn dạng | 85–96% theo sáu loại câu | 96,36% của 22 câu là 21,2 câu; không nêu nguồn câu, người chấm |
| PAPER_04 (đất đai; luật Ấn Độ) | Toán tử thêm/sửa/xoá không có ngày, phủ định mặc định, phân xử ba nguyên tắc | 73,1% trên 119 câu đất đai | không có thí nghiệm cho cập nhật, ngoại lệ, phân xử |

Cả ba không công bố mã, prompt, phân tích lỗi; thước đo khác đề tài. Hướng đang đề xuất: dùng lại khung khe và từ vựng, bỏ cổng cosine và toán tử xoá. Hai bài **cập nhật tri thức** của nhóm (KSE 2024, SN Computer Science 2025) **chưa ai đọc** và không có trong repo; đây là điểm chặn mọi tuyên bố tính mới. Theo ghi chú qua công cụ tóm tắt, nhóm còn một hệ BLLĐ 2019 (PeerJ 2024, 62% trên 209 câu) `[CHƯA KIỂM]`.

---

## 10. Thiết kế đang đề xuất (chưa phải Phần 0; đây là thứ cần review, không phải điều đã chốt)

**Lõi:** RAG có lọc theo ngày trên kho phiên bản làm trục; trích quy phạm theo vai làm lớp cấu trúc; cổng tất định; s(CASP) có điều kiện.
- **Dựng kho:** giữ 1.1–1.5; kho phiên bản đã có sẵn; chỉ mục BM25 Điều và Khoản, bắt buộc lọc theo ngày τ trước khi xếp hạng; trích quy phạm (nguồn, loại, chủ thể, hành vi, điều kiện, ngoại lệ, cờ đóng, số), mọi ô là khoảng chữ khớp từng byte; từ vựng đóng nhỏ (vai, đại lượng, thuật ngữ Điều 3), chủ đề tài duyệt; bỏ mẫu câu làm điểm vào, bỏ khái niệm toàn cục và gộp bằng LLM.
- **Hỏi đáp:** xác định τ → truy hồi lọc ngày → nhánh 1: RAG trả nhãn, căn cứ, đoạn trích (**đây là nhãn được báo cáo**) → cổng tất định (đoạn trích là chuỗi con nguyên văn, đơn vị còn hiệu lực tại τ, số khớp) → nhánh 2 đối chiếu rẻ để xếp độ tin → nhánh 3 có điều kiện cho câu có số hoặc điều kiện đóng: máy hoặc s(CASP) kết luận, không ghi đè nhãn.
- **Cập nhật:** trích chỉ thị sửa đổi, đóng khoảng cũ, mở bản mới, không xoá, chỉ trích lại phần bị chạm, so với dựng lại.

**Vai s(CASP): còn mở.** Agent đề xuất "người kiểm của RAG"; chủ đề tài hỏi vì sao không để s(CASP) giải trước và chưa nhận đề xuất. Review vòng 1 đề xuất phương án C: s(CASP) quyết văn bản và phiên bản áp dụng, RAG trả lời nội dung.

**Cổng đề xuất (chưa đóng băng):**
| Cổng | Đo gì | Ngưỡng tạm | Hiện tại |
|---|---|---|---|
| G0 | Mọi mốc so trên cùng bộ nhãn, khoảng tin cậy theo tình huống | không kết luận trên số tạm | chưa có |
| G1 | Đếm trên đĩa số câu qua mốc, ngoài kho, rỗng căn cứ | có báo cáo | chưa |
| G2 | Truy hồi lọc ngày không tệ hơn nền | không thấp hơn 65/71/75 | chưa lọc ngày |
| G3 | Trích quy phạm: khớp byte, phủ, người đọc 100 mục | khoảng được nhận khớp 100%; lỗi nghĩa ≤5/100 | 97,4%, chưa người đọc |
| G4 | Cổng trích dẫn bắt câu trích sai | bắt ≥50%, báo nhầm ≤10% | chưa chạy |
| G5 | s(CASP) phải hơn đối chiếu rẻ | hơn có ý nghĩa, hoặc nhận là không thêm gì | trượt |
| G6 | Cực ổn định khi đổi cách diễn đạt | trùng ≥90% | 45% |
| G7 | Sửa đổi giả định: symbolic so RAG | chênh có ý nghĩa | n=16, không đủ |
| G8 | Gold thời gian ≥60 cặp tối thiểu, ≥30 câu "không đủ" | thắng "RAG lọc ngày" mới được nói hơn | chưa có gold |
| G9 | Test chạy một lần, ngưỡng đóng băng trước | không chỉnh sau khi nhìn | — |
| GU | Nạp thêm một văn bản cho cùng kho với dựng lại | 100% | chưa có đường nạp thêm |

---

## 11. Gold
**Vấn đề của bộ hiện có** (không nêu nội dung): chỉ 4 nhãn "không đủ"; 20 câu ngoài kho mà gold hầu như gán đúng hoặc sai, đóng sách đúng 16/20; 29 câu thuộc thời BLLĐ 2012 nhưng chấm theo nhãn BLLĐ 2019; 74 tình huống cho 110 câu, một nguồn duy nhất; chưa có độ đồng thuận gán nhãn; nguồn là trang công khai nên model có thể đã thấy. Chủ đề tài đồng ý thiết kế gold đang có vấn đề.

**Đề xuất `[ĐỀ XUẤT]`, chưa duyệt từng mục:** ba tập con báo riêng (lõi; ranh giới theo ngày; không đủ hoặc ngoài kho); nhãn theo cặp (tình huống, τ) kèm mã phiên bản căn cứ và ngày sự việc; cặp tối thiểu hai bên một mốc; ≥30 câu "không đủ căn cứ" viết có chủ đích; nguồn viết từ văn bản luật, không thu thập hỏi đáp từ web; bảng mốc so gồm luôn sai, luôn đúng, chỉ mệnh đề, đóng sách, RAG không lọc ngày, RAG lọc ngày, oracle Điều, chỉ symbolic.

**Điều kiện chủ đề tài đã đồng ý cho việc agent gán gold:** agent gán chỉ thấy luật và tình huống; người gán thứ hai ngoài họ Claude; chủ đề tài đọc mọi ca bất đồng và một mẫu ca đồng ý; ghi rõ "agent soạn, chủ đề tài duyệt". Việc này đụng AGENT_RULES §8 và chưa ghi Phần 0.

**Chấm mà agent không đọc gold:** mã đã có cơ chế (biến `KLTN_HELDOUT_DIR`, chế độ `"heldout": true` của `sandbox_api`, bộ chấm chỉ in số tổng; A85–A88).

**Baseline P0** (đo lại đóng sách và RAG bằng model mới): bộ chạy pilot đã vá nằm ngoài repo trên máy của chủ đề tài, lưu tên model máy chủ báo, bộ chấm chỉ in số tổng; **chưa chạy trên gold thật** và không đi theo repo. Chủ đề tài nói không chạy tay nữa và giao cách chạy cho phiên review (C13).

---

## 12. Review vòng 1 và kết quả kiểm

Bản review vòng 1 (Fable 5.2) chép nguyên văn ở Phụ lục R, gồm phản biện thiết kế, phương án C, bảng ngưỡng thay thế và kế hoạch K0–K11. Bảng dưới là agent kiểm lại; agent cùng họ model nên **không phải kiểm độc lập**. Mã: T = "Tóm tắt một trang"; P = mục 1.2; M = mục 2; Đ = mục 5; K = mục 6 của Phụ lục R. "Ý kiến" là chưa kiểm được bằng mã hay đĩa. Số trong bảng tả kho **trước** khi nạp NĐ 38; "mục N" trong bảng là mục của bản giao vòng 1.

| Điểm | Kết quả | Nhãn, bằng chứng |
|---|---|---|
| T1 kho phiên bản đã có | Đúng: 9.217 đơn vị, 9.346 phiên bản, 260 cạnh. Vòng 1 có kể 2.2–2.4 ở mục 2 nhưng mục 4 và P1 viết như việc mới | `[ĐÃ CHẠY]` `docs/run_reports/versions/versions_report.txt` |
| T2 update engine không có cổng | Đúng. Yêu cầu khớp 100% đã có ở `PIPELINE_REVIEW` (C5, M4), bị rơi khỏi bảng G | `[ĐỌC TÀI LIỆU]` |
| T3 NĐ 90/2019 không bị đóng | Đúng: 123 đơn vị `effective_to` rỗng; NĐ 74/2024 có 27 đơn vị mở từ 01/7/2024. Đã đóng sau khi nạp NĐ 38 (mục 5.3 của hồ sơ này) | `[ĐÃ CHẠY]` `data/processed/versions/versions.jsonl` |
| T4 phương án C | Ý kiến. Độ dày: xem K7 và mục 6.3 của hồ sơ này | |
| T5 bốn ngưỡng vô nghĩa | Ý kiến, chưa kiểm | |
| T6 trích mỗi Điều 8 trường trái QD-005 | Đúng với chữ của mục 4; mục 10b sót | `[ĐỌC TÀI LIỆU]` |
| T7 giấu nhãn vô ích khi Claude soạn gold | Ý kiến | |
| T8 sáu việc chủ đề tài phải tự làm | Chờ chủ đề tài; xem Phụ lục A | |
| P1 bản ghi quy phạm chưa chứng minh giúp RAG | Đúng là chưa có phép đo trong mục 5 | `[ĐỌC TÀI LIỆU]` |
| P2 G4 kiểm hiệu lực là thừa | Ý kiến | |
| P3 G4 không bắt trích đúng chữ sai Điều | Ý kiến | |
| P4 nhánh đối chiếu là LLM xếp độ tin LLM | Ý kiến | |
| P5 một câu có nhiều ngày | Ý kiến | |
| P6 không có cổng cho bước xác định ngày | Đúng với bảng mục 10 | `[ĐỌC TÀI LIỆU]` |
| P7 mỗi Điều một lời gọi | Như T6 | |
| P8 độ phủ p10 46% nghĩa là có thể sót quy phạm | Ý kiến; số lấy từ mục 5, chưa kiểm lại | |
| M1 coi kho phiên bản là việc sẽ làm | Như T1 | |
| M2 lỗ chuỗi; Luật 71/2025 không có | Đúng: manifest không có dòng cho Luật 71/2025, chỉ có VBHN 125. NĐ 38: đã nạp | `[ĐÃ CHẠY]` `manifest.csv` |
| M3 loại NĐ 90, 28 vì "theo BLLĐ 2012" có thể quá tay | Chờ chủ đề tài (chuyện dùng làm cặp tối thiểu trong gold). Riêng NĐ 90/2019 ở lại kho: nó là văn bản bị NĐ 38/2022 thay. | |
| M4 thay đổi ít và lệch chủ đề | Số khớp: NĐ 70 chạm 34, NĐ 219 chạm 95, đóng 739 và 972, BLLĐ thêm 1 đơn vị | `[ĐÃ CHẠY]` versions_report |
| M5 không nối đơn vị cũ–mới qua nghị định thay thế | Đúng: chỉ có 13 cạnh `replaces` mức đơn vị, từ NĐ 70 sang NĐ 152; 28→12→283 chỉ ở mức văn bản | `[ĐÃ CHẠY]` `version_edges.jsonl` |
| M6 người gán thứ hai qua ckey không chứng minh được | Ý kiến | |
| M7 ckey không tái lập | Ý kiến; chủ đề tài đã nói không cần cảnh báo ckey | |
| M8 chặn gọi live chỉ bằng ghi chú | Đúng: `build_client(d, "live", ...)` đặt cứng | `[ĐỌC MÃ src/sandbox_api.py:326]` |
| M9 thử phản thực sinh máy | Ý kiến | |
| M10 chạy lại nền trên dev cũ ít thông tin | Ý kiến | |
| M11 53 file cache chưa theo dõi | Máy Windows này không có file chưa theo dõi nào trong `data/llm_cache`; chưa rõ 53 file ở đâu | `[ĐÃ CHẠY git status]` |
| Đ1 bỏ hết người khỏi thước đo | Chờ chủ đề tài (Phụ lục A) | |
| Đ2 chưa hỏi người hướng dẫn | Chủ đề tài đã trả lời "chưa, cứ làm đi" (Phụ lục A, Q9) | |
| Đ3 một tuyến ckey | Chờ chủ đề tài | |
| Đ4 chưa có hạn nộp | Có `paper_milestones.md` (15/12) mà vòng 1 sót; chủ đề tài bỏ mốc (A106) | `[ĐỌC TÀI LIỆU]` |
| K0 gỡ chặn quản trị | Việc đang bị luật chặn: agent soạn hay chấm gold (QD-009, AGENT_RULES 8, `.claude/CLAUDE.md`); trích mỗi Điều và bỏ mẫu câu (QD-005, 011, 012, 020; đóng băng 1.6–1.9 ở A78, A80, A82, A83); sửa prompt, `--llm live` | `[ĐỌC TÀI LIỆU]` |
| K1 điều tra kho | Cổng tổng khớp số trên đĩa. Chưa đếm "ca lọc khoảng xử lý sai" mà K7 cần | |
| K2 đối chứng cập nhật | Không chạy được như đã viết (mục 5.2 của hồ sơ này) | `[ĐỌC MÃ]` |
| K3 chấm lại nền | Đụng QD-009; A90–A94, A98 có ủy quyền một lần cho dev, chưa xét còn hiệu lực không | |
| K4 chẩn đoán nhiễm nguồn | Chưa kiểm | |
| K5 chỉ mục lọc ngày | Cổng "lọc và không lọc y hệt" sẽ trượt trên mã đúng nếu kho chỉ-BLLĐ gồm khoản 8a Điều 154 (có từ 01/01/2026) | `[ĐÃ CHẠY versions.jsonl]` |
| K6 cổng trích dẫn | Chưa kiểm | |
| K7 lớp áp dụng s(CASP) | Dừng khi dưới 10 ca nhưng không bước nào đếm số ca đó. 10 file dưới luật có chữ "chuyển tiếp", chỉ 6 có Điều mang tiêu đề chuyển tiếp (NĐ 12 Đ63, NĐ 135 Đ7, NĐ 219 Đ34, NĐ 28 Đ57, NĐ 283 Đ67, NQ 66.16 Đ18); 4 file còn lại chưa đọc | `[ĐÃ CHẠY git grep]` |
| K8 gold mới | Bị chặn như ở K0 | |
| K9 thử hai cách trích | Bị chặn như ở K0 | |
| K10 phản thực | Cần K9 | |
| K11 đóng băng và test | Bảng có nấc "thêm bản ghi quy phạm" cần K9, mà K9 không thuộc đường tối thiểu | `[ĐỌC TÀI LIỆU]` |

Mục 3 (bảng ngưỡng thay thế) và mục 4 (trả lời mục 11) của Phụ lục R: ý kiến, chưa kiểm; ngưỡng vẫn CHƯA đóng băng.

Việc review vòng 1 chưa biết và nay đã có: NĐ 38 đã nạp; các lỗ ở mục 5.2; số thay đổi thật ở mục 5.5; điều khoản chuyển tiếp ở mục 6.3; các câu hỏi của chủ đề tài ở mục 14.

---

## 13. Hạ tầng và luật làm việc

### 13.1 Hạ tầng
- Python 3.10+, chỉ thư viện chuẩn; chạy bằng `python -I`. SWI-Prolog 10+ cùng pack `scasp` (cần cho 1.9, B2); đường dẫn Windows được chép cứng trong mã. Máy Windows của chủ đề tài có cài; test thiếu `swipl` sẽ in "bỏ qua" mà vẫn tính đạt.
- `docs/llm_config.md`: `api.model = tranhieu13102003/claude-opus-5.5` qua **ckey, dịch vụ trung gian bên thứ ba**; tên tuyến không chứng minh model thật. `[CHỦ ĐỀ TÀI]` không dùng deepseek nữa; không cần hỏi lại hạn mức hay cảnh báo về ckey.
- Phiên review có thể chạy trên máy khác: chỉ có repo đã push; `data/processed/` không nằm trong git, dựng lại bằng `run_all --llm off`. Gold và khoá API không đi theo repo.
- Máy Windows từng báo lỗi RAM (30/11).

### 13.2 Luật mà mọi thẻ trong kế hoạch phải tuân (`.claude/AGENT_RULES.md`)
- Chưa có thẻ được duyệt thì không viết mã (§3). Một lần chạy đổi một thứ (2.2); không sửa theo từng câu sai (2.3); qua cổng không phải là đúng (2.4); không dùng LLM chấm LLM (2.5); không thêm heuristic toàn cục hay mở phạm vi ngoài thẻ (2.6, 2.7); không bịa số (2.9); bế tắc thì hỏi (2.10).
- Lời gọi LLM (§4): một việc, khoảng năm trường trở xuống, trần token ghi trước, bắt đầu ra cụt bằng máy, lưu trace, khoá cache theo model, bước, phiên bản, băm; thử năm đầu vào và chờ người đọc trước khi chạy lớn. Sửa chữ prompt đã chạy thì nâng `PROMPT_VERSION`.
- Số đo (§6): ngưỡng ghi trước, ít nhất ba lần chạy, trong vùng nhiễu thì ghi "không phân biệt được", người duyệt nghĩa trên mẫu có seed.
- Báo cáo (§7): tối đa một trang, bốn nhãn, có "Điều tôi không chắc" và "Điều tôi không đồng ý".
- Gold (§8): ngoài repo, agent không đọc hay đoán; test tối đa ba lần. §10: dừng khi trượt cổng trên 20%, đầu ra cụt trên 10%, thẻ mâu thuẫn mã, tuyến lỗi liên tiếp.
- Dự án: không `--llm live` khi chủ đề tài chưa bảo; không commit hay push khi chưa được bảo, commit không có dòng ghi công; khoá API chỉ ở biến môi trường; mỗi lượt làm một bước rồi dừng.

---

## 14. Câu hỏi phải trả lời

Trả lời trước, lý do sau. Không biết thì nói không biết và nói cách đo. Agent soạn hồ sơ cùng họ model với người review, nên hai bên đồng ý không phải là kiểm chứng: với mỗi kết luận chính, chỉ cho chủ đề tài cách tự kiểm mà không phải tin ai.

### 14.1 Câu hỏi của chủ đề tài (nguyên văn ở Phụ lục A)
| Mã | Câu hỏi |
|---|---|
| C1 | Nếu bỏ s(CASP) thì đề tài còn suy luận tất định không? |
| C2 | Tính neural-symbolic của đề tài còn lại gì, nhất là phần symbolic? |
| C3 | Pipeline mới dùng gì để giải quyết các vấn đề của hai đợt trước? |
| C4 | Khi một câu hỏi đến thì lúc nào dùng RAG, lúc nào dùng suy luận tất định? |
| C5 | Vì sao không để s(CASP) giải trước, kiểm thấy sai mới dùng RAG? Dùng RAG ngay từ đầu thì có kiểm chứng được câu trả lời không? |
| C6 | "Từ vựng cần người duyệt" nghĩa là gì; có phải đọc hàng ngàn khái niệm để loại rác không? |
| C7 | Nếu người duyệt từ vựng sai và làm mất nghĩa thì sao? |
| C8 | "Suy luận nhiều bước" là gì, có phải suy luận khả huỷ; bỏ đi thì có mất khả năng trả lời câu hỏi ngoại lệ lồng nhau? |
| C9 | Vì sao còn vin vào BLLĐ 2012 khi văn bản cập nhật liên tục; chỉ dùng 2019 được không? |
| C10 | Chừa một số nghị định áp dụng năm 2027 để thử việc nạp sau này: làm thế nào? |
| C11 | Agent gán gold chính xác hơn người gán tay: có nên và với điều kiện gì? |
| C12 | Các ngưỡng nghĩa là gì? Giải thích mỗi ngưỡng bằng một ví dụ đếm. |
| C13 | Chủ đề tài không chạy tay nữa: baseline P0 và các bước chấm chạy thế nào để agent không đọc gold, và phần nào vẫn bắt buộc chủ đề tài làm? |

### 14.2 Vấn đề agent đề nghị phản biện
- **H1. Còn gì là neural-symbolic?** Update engine không gọi LLM. Nếu nhánh s(CASP) trả lời nội dung không đạt và lớp áp dụng mỏng, "neural" chỉ còn RAG, "symbolic" chỉ còn lọc ngày. Có đủ không? Nếu không, thêm gì là nhỏ nhất mà thật?
- **H2. Đường "nạp tăng dần" có đáng viết không?** Dựng lại cả kho mất chưa đến một giây, phần đắt chỉ là trích bằng LLM. Tuyên bố đúng là "kho tăng dần bằng kho dựng lại" hay "văn bản mới chỉ buộc trích lại đúng đơn vị bị chạm"?
- **H3. Ca nào làm update engine trượt?** NĐ 38 là ca dễ. Xét NĐ 371 (mục 5.4) và các lỗ mục 5.2. Đó có phải chỗ phần neural nên vào update engine không? Đưa vào hàng chờ người thì tính đạt hay trượt?
- **H4. Đi hết một ví dụ thật.** Lương tối thiểu tháng vùng I tại 01/6/2021, 01/01/2023, 01/01/2025 là 4.420.000 (NĐ 90 Điều 3), 4.680.000 (NĐ 38), 4.960.000 (NĐ 74) `[ĐÃ CHẠY versions.jsonl; chưa đối chiếu bản gốc]`. Bước nào máy, bước nào LLM, cái gì kiểm được, cái gì không.
- **H5. Lớp áp dụng theo thời gian có đủ dày không?** Dựa trên mục 6.3: bao nhiêu loại câu hỏi mà lọc khoảng theo một ngày trả sai; s(CASP) làm được gì mà vài hàm Python không làm được? Không có thì nói thẳng.
- **H6. Đo mà không trông nhiều vào công người.** Cặp câu theo ngày có sinh bằng máy được không, khi chỉ 34 đơn vị đổi chữ và phần còn lại là thay nguyên văn bản? Nhãn sinh từ chính kho đang đo thì kho sai không lộ ra: phá vòng đó thế nào? Việc người bắt buộc làm là bao nhiêu giờ, không làm thì bỏ tuyên bố nào?
- **H7. Từ vựng đóng** có thật cần không? Nếu cần mà duyệt sai thì mất gì, phát hiện bằng cách nào?
- **H8. Ngoại lệ.** Kho có 386 cạnh `exception_of`. Bỏ suy luận khả huỷ thì loại câu hỏi nào không trả lời được hoặc không giải thích được?
- **H9. Chuỗi đợt hai** (đúng nhãn có căn cứ 9 ở mốc nền, 12–13 sau các vòng sửa; mục 7.2): đưa vào luận văn như kết quả âm, làm mốc so, hay bỏ? Viết sao cho trung thực mà không phải chạy lại?
- **H10. Giữ agent thực thi khỏi lặp lỗi:** rào nào trong thẻ để không vá theo từng lỗi, không báo "cổng đạt" thành "đúng", không làm quá một thẻ khi chưa duyệt?
- **H11. Bước 2.2** dùng một model kiểm model khác (trái chữ `CONTRIBUTING` "không dùng LLM kiểm LLM") và văn bản mới thì cần gọi live. Giữ, đổi hay bỏ?
- **H12. Hai bài cập nhật của nhóm** chưa đọc: trước khi đóng băng khung, chủ đề tài phải kiểm điều gì trong đó, và khung nào vẫn đứng được nếu nhóm đã làm phiên bản hoá?
- **H13. Nếu là người chấm,** câu hỏi khó nhất cho đề tài này là gì, và hiện trả lời được chưa?
- **H14. Một model cho mọi việc** (soạn gold, trích, trả lời, đối chiếu): tương quan lỗi đến đâu, giảm bằng gì, và QD-002 chứng minh bằng gì?
- **H15. Điều 58 và ngày áp dụng.** τ là ngày sự việc chứ không phải ngày hỏi: cài vào bước nào, xử câu hỏi có nhiều ngày hoặc không có ngày ra sao, đo bằng cặp nào?
- **H16. Giữ kín test khi agent là người soạn:** sửa AGENT_RULES §8 thế nào, rào nào là rào kỹ thuật thật chứ không chỉ là lời dặn?

---

## 15. Danh sách đọc (mọi file được git theo dõi đều rơi vào một dòng)
**Nên đọc:**
| File | Vì sao |
|---|---|
| `README.md`, `CONTRIBUTING.md` | tổng quan, quy tắc (một phần lỗi thời) |
| `.claude/*` | luật cứng, quy ước mẫu câu, sổ lỗi |
| `docs/status.md` | các mục đầu; phần sau là lịch sử |
| `docs/decisions.md` | Phần 0 và chỉ mục mục 16 |
| `docs/design/review_brief.md`, `docs/design/pipeline_redesign.html` | hồ sơ này; sơ đồ cần viết lại |
| `docs/design/pipeline_design.md`, `docs/design/steps_1_1_to_1_5.md`, `docs/reference/directive_types.md` | mô hình dữ liệu, bước máy, loại chỉ thị |
| `docs/run_reports/versions/*` | số của kho phiên bản |
| `docs/research/reports/KB luật lai RAG symbolic.md`, `docs/research/research_notes/KB luật lai RAG symbolic/*`, `docs/research/post_mortem/*` | bằng chứng cho thiết kế (có chỗ còn số cũ, mục 7.3) |
| `docs/llm_config.md` | model, tuyến |

**Đọc khi cần:**
| File | Vì sao |
|---|---|
| `docs/design/concept_selection.md`, `pattern_selection.md`, `question_answering.md`, `rule_assembly.md`, `scasp_compile.md`, `typed_rules.md` | thẻ của chuỗi đợt hai |
| `docs/overview.md`, `docs/roadmap.md`, `docs/reference/method.md`, `labor_code_survey.md` | một phần lỗi thời |
| `docs/research/findings/*`, `docs/research/proposal.md` (đã bị thay), các báo cáo và ghi chú còn lại | nghiên cứu trước |
| `PAPER_02/03/04`, `paper.tex`, `docs/HuongDan_VietLai_S3_S4.md`, `method_writing_guide.md`, `DRAFT_PAPER_METHODS_LATEX.pdf` | bài của nhóm, bản thảo |
| `docs/run_reports/*` còn lại, `src/*`, `tests/*`, `utils/*`, `data/raw/labor/*`, `data/subsets/*` | mã, dữ liệu, báo cáo |

**Bỏ qua:**
| File | Vì sao |
|---|---|
| `docs/paper_milestones.md` | mốc đã bỏ (A106) |
| `main.tex`, `samplepaper.tex`, `Scientific Paper Writing Cookbook*.md` | khuôn và hướng dẫn viết |
| `graphify-out/*`, `data/llm_cache/*`, `.gitignore`, `.gitattributes` | công cụ sinh, cache, cấu hình |
| `reference/teammate_y/*` | Bộ luật Dân sự bản tiếng Anh, chưa tích hợp |

**Không được mở:** `data/eval_dev/*`; gold và heldout ở bất cứ đâu; nhánh của đồng đội. `decisions.md` có vài dòng nhắc nơi để dữ liệu đo: không đi theo các đường dẫn đó.

## 16. Chỉ mục `decisions.md` (A1–A64 là lịch sử, A65)
| Chủ đề | Mục |
|---|---|
| Luật làm việc, phạm vi, gỡ chuỗi đời đầu | A65, A66, A67, A69, A71 |
| Bước 1.1 | A68 |
| Bước 1.6 | A70, A72–A79 |
| Bước 1.7, 1.8, 1.9 | A80; A81, A82; A83, A84 |
| Hỏi đáp B1–B3 | A85–A89 |
| Gold, chấm, uỷ quyền | A90–A94, A97, A98 |
| Chẩn đoán và sửa trên dev | A95, A96, A99–A102 |
| Thiết kế lại và vòng review | A103 (một phần bị đính chính), A104–A109 |

---

## Phụ lục A. Lời chủ đề tài, nguyên văn
Giữ nguyên chữ và lỗi chính tả, để người review thấy đúng điều được hỏi.

- "1. Nếu từ bỏ c(sasp) thì đề tài còn suy luận tất định không?"
- "2. tính neuron symbolic của đề tài sẽ còn gì? Đặc biệt là tính symbolic"
- "3. pipeline mới dùng gì để giải quyết các vấn đề của 2 đợt pipeline trước?"
- "4. từ vựng cần người duyệt là sao? t sẽ đọc hàng ngàn khái niệm và duyệt xem có phải khái niệm rác không à?"
- "5. t đồng ý với việc dùng RAG"
- Q1: "đồng ý dùng rag, nhưng t chưa hiểu khi có câu hỏiv ào thì khi nào dùng rag khi nào dùng suy luận tất định?"
- Q2: "đồng ý, bộ gold này cũng đang có vấn đề trong thiết kế"
- Q3: "từ vựng là khái niệm sẽ dùng chung ở trên à? việc t duyệt sẽ giúp đỡ rác nhưng lỡ t duyệt ngu gây mất nghĩ thì sap"
- Q4: "suy luận nhiều bước là gì? l;à suy luận khả huỷ hả, bỏ đi thì đề tài mất khả năng trả lời caua hỏi ngoại lệ lồng nhau sao?"
- Q5: "VBPL cập nhật theo năm mà, cần gì cứ vinh vào cái BLLĐ 2012 vậy, dùng hẳn 2019 đi, sắp tới chắc chắn có VBHD cập nhật luật này, tình trạng nghị định gần đây cũng cho thấy rõ điều đó"
- Q6: "nạp cũng được, nhưng chắc chừa 1 2 văn bản nghị định 2027 để test vụ nạp sau này", rồi nói rõ "ý t là sẽ có 1 số vb nđ áp dung trog 2027"
- Q7: "dùng agent độc lập gán đi, nó gán còn chính xác hơn t gán thủ công"
- Q9: "chưa, cứ làm đi, t sẽ nộp lại cho người hướng dẫn chấm mà"
- Q10: "đọc qa mấy cái ngưỡng không hiểu gì hết, nên thôi theo đề xuất đi"
- "từ từ, t còn 1 thắc mắc, sao k để bộ suy luận casp giải trước nếu kiểm tra có sai thì mới dùng rag? nếu dùng rag luôn từ đầu thì k kiểm chứng được câu trả lời rồi nhỉ?" Về đề xuất "s(CASP) là người kiểm của RAG" chủ đề tài đáp: "t chưa chắc hãy hỏi fable".
- "không test tay nữa". Về cách chạy baseline P0 mà không đọc gold: "để fable luôn".
- Điều 58 Luật 64/2025/QH15, bản chủ đề tài dán (chưa đối chiếu bản gốc):
  > Điều 58. Áp dụng văn bản quy phạm pháp luật
  >
  > 1. Văn bản quy phạm pháp luật được áp dụng từ thời điểm bắt đầu có hiệu lực.
  >
  > 2. Văn bản quy phạm pháp luật được áp dụng đối với hành vi, sự kiện xảy ra tại thời điểm mà văn bản đó đang có hiệu lực. Trường hợp văn bản quy phạm pháp luật có quy định hiệu lực trở về trước thì áp dụng theo quy định đó.
  >
  > 3. Trường hợp các văn bản quy phạm pháp luật có quy định khác nhau về cùng một vấn đề thì áp dụng văn bản có hiệu lực pháp lý cao hơn.
  >
  > 4. Trường hợp các văn bản quy phạm pháp luật do cùng một cơ quan ban hành có quy định khác nhau về cùng một vấn đề thì áp dụng quy định của văn bản quy phạm pháp luật ban hành sau.
  >
  > 5. Việc áp dụng văn bản quy phạm pháp luật trong nước không được cản trở việc thực hiện điều ước quốc tế mà nước Cộng hòa xã hội chủ nghĩa Việt Nam là thành viên. Trường hợp văn bản quy phạm pháp luật trong nước và điều ước quốc tế mà nước Cộng hòa xã hội chủ nghĩa Việt Nam là thành viên có quy định khác nhau về cùng một vấn đề thì áp dụng quy định của điều ước quốc tế đó, trừ Hiến pháp.
  >
  > 6. Việc áp dụng pháp luật khác với quy định tại các khoản 1, 2, 3, 4 và 5 Điều này do Quốc hội quy định.
- Các câu còn lại tối 06/12 (đổi model, ckey là bên thứ ba, không hỏi lại hạn mức): xem mục 13.1.

Ngày 07/12:
- "bỏ qa mốc này đi đừng lấy nó làm giới hạn"
- "là t chủ động bỏ ra để test update engine đó." Sau đó đổi: "thôi đổi ý rồi, nạp luôn đi, KB đánh version là được, để biết được là update engine có tác dụng"

---

## Phụ lục R. Bản review vòng 1 (Fable 5.2), chép nguyên văn
Các tham chiếu "mục 4", "mục 10", "mục 11", "10b" trong bản này trỏ tới bản giao vòng 1: `git show 5380810:docs/design/review_brief.md`.

<!-- BAT DAU PHU LUC R -->
# Phản biện thiết kế A105 và kế hoạch chạy từng bước

Phiên review theo `docs/design/review_brief.md` (commit `c48bf0a`, nhánh `quy_uoc_v3`), 07/12/2026, model Fable 5.2.
File này chưa commit, nằm ngoài nhánh `quy_uoc_v3` (để ở gốc working tree `main`). Sau khi đọc nên gộp vào `docs/status.md` hoặc xoá.

Nhãn: `[ĐỌC MÃ]` kèm file:dòng; `[ĐỌC BÁO CÁO]` số lấy từ file do mã sinh trong repo; `[ĐỌC TÀI LIỆU]` lấy từ tài liệu viết tay trong repo, tôi không kiểm lại; `[TÍNH TAY]`; `[ĐỀ XUẤT]`; `[CHƯA ĐO]`; `[TRÍ NHỚ]` kiến thức của tôi, phải đối chiếu văn bản gốc.

## Phiên này đã làm gì và không làm gì

- Đã đọc: `README.md`, `.claude/AGENT_RULES.md`, `.claude/PIPELINE_REVIEW.md`, `docs/status.md` (3 mục đầu), `docs/design/pipeline_redesign.html` (bản bỏ thẻ HTML), `docs/decisions.md` Phần 0 và A85–A89, A100–A105, `review_brief.md`, `data/raw/labor/manifest.csv`, `docs/run_reports/versions/versions_report.txt`, diff của commit.
- Không làm: không chạy mã, không chạy test, không gọi LLM, không sửa prompt, không commit, không mở gold. Không đọc `docs/research/` (báo cáo, ghi chú, `pilot_scripts/`), nên mọi số pilot bên dưới là `[ĐỌC TÀI LIỆU]`.
- Người review cũng là một model họ Claude, giống agent soạn thiết kế. Đây không phải phản biện độc lập về họ model.
- Trong repo có `data/eval_dev/blld_questions.json` và `data/eval_dev/typed_rules_gold/` (tôi chỉ thấy tên file, không mở). Theo tên thì đây là bộ 34 câu và gold lát 8 Điều đã bỏ (AGENT_RULES §9), nhưng bản giao không nói. Nên ghi rõ trong bản giao để phiên sau không mở nhầm.

## Tóm tắt một trang

1. **Kho có phiên bản đã có sẵn, không phải việc mới của P1.** `versions_report.txt` ghi 9.217 đơn vị, 9.346 phiên bản, 260 cạnh cập nhật trên đủ 18 văn bản, kèm 15 mốc kiểm đạt `[ĐỌC BÁO CÁO]`. Việc mới của P1 chỉ là chỉ mục lọc ngày và cổng trích dẫn.
2. **Tuyên bố (2) của luận văn (update engine) không có cổng nào trong G0–G9.** Đây là phần tất định, không cần gold, không phụ thuộc model, và là phần dễ bảo vệ nhất. Tôi đề nghị đưa nó lên đầu, trước mọi lời gọi LLM.
3. **Kho hiện có một lỗ làm sai hiệu lực theo ngày.** NĐ 74/2024 "đóng 0" đơn vị và không có sự kiện nào đóng NĐ 90/2019 `[ĐỌC BÁO CÁO]`. Tôi suy ra: từ 01/7/2022 trở đi kho vẫn coi mức lương tối thiểu của NĐ 90/2019 là còn hiệu lực. Lọc ngày trên kho này sẽ trả mức lương cũ cho câu hỏi năm 2023 và trả hai nghị định cùng lúc cho câu hỏi năm 2025. Cần kiểm trên đầu ra `versions/` trước khi dựng chỉ mục.
4. **Thứ tự s(CASP) và RAG: tôi đề nghị phương án thứ ba.** s(CASP) đứng trước, nhưng chỉ để quyết "văn bản nào, phiên bản nào áp dụng cho sự việc này" (Điều 58, điều khoản chuyển tiếp, hiệu lực có điều kiện). RAG đọc phần đã chọn rồi trả lời. Lý do ở mục 1.
5. **Bốn ngưỡng vô nghĩa hoặc không đo được với thiết kế hiện tại:** G2 (lọc ngày không đổi gì trên dev), G4 (mẫu số gần bằng 0 với model mạnh), G6 (đo nhầm thứ), G8 (hai vế so sánh là một). G5 và G7 thiếu công suất. Chi tiết và bản thay ở mục 3.
6. **Lời gọi trích "mỗi Điều, 8 trường" trái QD-005 và AGENT_RULES 4.1, 4.2.** Mục 10b của bản giao không liệt kê xung đột này.
7. **Gold do Claude soạn thì giấu nhãn với agent Claude không có tác dụng.** Cùng model, cùng văn bản luật, agent dựng hệ tự suy lại được nhãn. Phải niêm cả câu hỏi test tới lúc chạy một lần trên commit đã đóng băng.
8. **Kế hoạch này cần chủ đề tài tự làm ít nhất 6 việc đọc và duyệt** (mục 5). Việc nào không làm thì tuyên bố tương ứng phải bỏ; không có cách cho agent làm thay.

## 1. Phản biện thiết kế (mục 4 của bản giao)

### 1.1 Thứ tự s(CASP) và RAG (câu 0)

Bằng chứng cho "RAG trước" yếu hơn bản giao trình bày, nhưng kết luận "không để nhánh symbolic của pilot trả lời trước" vẫn đứng.

- Số 76–78 so với 94 đo một nhánh do agent dựng trong pilot, trong đó LLM chọn quy phạm và phán điều kiện, máy kết luận `[ĐỌC TÀI LIỆU]`. Nó không đo s(CASP). Lỗi chính là bước chọn cực do LLM làm (56/91 so với 14/91 giữa hai lời nhắc).
- Trên dev này LLM đóng sách được 96–97, RAG được 94–95 `[ĐỌC TÀI LIỆU]`. Nghĩa là thước nhãn không đo việc đọc luật. Số 94 không chứng minh RAG tốt; nó chứng minh câu hỏi dễ với trí nhớ của model. Chỉ cột trích dẫn (62–63 so với 45 so với 8) phụ thuộc vào luật.
- Lập luận "lúc chạy không có tín hiệu báo s(CASP) sai" đúng cho nhánh trả lời nội dung. Nó không đúng cho việc chọn phiên bản áp dụng, vì việc đó kiểm được bằng máy.

Ba phương án và cái mất của mỗi phương án:

| Phương án | Được | Mất |
|---|---|---|
| A. s(CASP) trả lời nội dung trước, RAG dự phòng (ý chủ đề tài) | Đúng kỳ vọng "symbolic là lõi" | Số pilot 76–78 so với 94; không có tín hiệu từ chối; phải dựng lại lớp biểu diễn đã hỏng bốn chỗ; rủi ro kết quả âm lớn ở cuối |
| B. RAG trước, s(CASP) kiểm ở lớp hẹp (đề xuất agent) | Nhãn cao trên dev; ít việc | s(CASP) gần như chắc thành kết quả âm (mục 3, G5 và G7); luận văn dễ bị gọi là "RAG có siêu dữ liệu"; tuyên bố (1) của QD-001 thành phụ |
| C. s(CASP) quyết phiên bản áp dụng, RAG trả lời nội dung `[ĐỀ XUẤT]` | s(CASP) đứng trước ở chỗ nó tất định và kiểm được; gắn thẳng vào tuyên bố (2); có cây chứng minh "áp dụng văn bản X vì…"; bộ luật nhỏ, người đọc hết được | Lớp này có thể mỏng: nếu kho chỉ có vài ca chuyển tiếp thì Python lọc khoảng là đủ và s(CASP) thừa `[CHƯA ĐO]`; không đáp ứng kỳ vọng "symbolic suy luận nội dung luật" |

Vì sao tôi nghiêng về C: kho đã chứa đúng loại quy tắc có ngoại lệ mà lập trình logic làm tốt. `manifest.csv` ghi NĐ 12/2022 "chuyển tiếp: áp dụng văn bản có lợi cho người vi phạm", NĐ 283/2026 "hiệu lực có điều kiện (Điều 66 khoản 2, 3)", NQ 66.16/2026 "áp dụng thay văn bản khác, có thời hạn, tự hết khi có văn bản thay", NĐ 152/2020 "hết hiệu lực theo chủ đề hai lần". 10 trong 17 văn bản dưới luật có ít nhất một chỗ ghi "chuyển tiếp" (`git grep -c 'chuyển tiếp'` trên `data/raw/labor`, đã chạy). Lọc ngày thuần không xử lý được các ca này. C có thể kết hợp với B: nhánh số của B vẫn thử, nhưng không còn là chỗ duy nhất s(CASP) có mặt.

Tôi không chắc C đủ dày. Bước K1 bên dưới đếm số ca trước khi quyết.

### 1.2 Các điểm khác của thiết kế

- **Bản ghi quy phạm chưa có bằng chứng là giúp RAG.** Nhánh 1 đọc "đơn vị + bản ghi quy phạm". Chưa có phép đo nào so RAG có và không có bản ghi `[CHƯA ĐO]`. Nếu không giúp, cả P2 (trích 817 quy phạm, người đọc 100) chỉ phục vụ nhánh 3 có điều kiện. Nên đo phép so này trước khi tốn công đọc.
- **Cổng G4 kiểm "đơn vị còn hiệu lực tại τ" là kiểm thừa.** Truy hồi đã lọc theo τ nên mọi đơn vị đưa cho model đều còn hiệu lực. Cổng chỉ có tác dụng khi model trích từ trí nhớ một đơn vị ngoài tập truy hồi, hoặc ở nhánh đối chứng không lọc ngày.
- **Cổng G4 không bắt được lỗi trích dẫn phổ biến nhất.** Lỗi thường gặp là trích đúng nguyên văn một Điều không liên quan. So chuỗi con không thấy lỗi đó.
- **Nhánh 2 (đồng ý với đóng sách) là dùng LLM để xếp độ tin của LLM.** Nó không vi phạm chữ của luật 2.5 vì không dùng làm số đo, nhưng số "96% ở độ phủ 84%" phụ thuộc việc đóng sách nhớ được nguồn gold. Trên gold viết mới từ văn bản luật, số này sẽ khác `[CHƯA ĐO]`.
- **Một ngày τ cho một câu hỏi là giản lược.** Tình huống lao động thường có nhiều ngày (ký hợp đồng, vi phạm, chấm dứt). Điều 58 khoản 2 gắn việc áp dụng vào thời điểm hành vi `[ĐỌC TÀI LIỆU, bản dán chưa đối chiếu]`. Gold mới nên ghi ngày của từng sự kiện, và đánh dấu câu có hơn một ngày liên quan.
- **Không có cổng cho bước xác định τ.** Cả đường hỏi đáp phụ thuộc τ, nhưng G0–G9 không đo nó.
- **Trích quy phạm mỗi Điều một lời gọi** với nguồn, loại, chủ thể, hành vi, điều kiện, ngoại lệ, cờ đóng, số là 8 trường cho nhiều quy phạm một lượt. AGENT_RULES 4.2 đặt trần khoảng 5 trường, 4.1 cấm lời gọi làm nhiều việc, QD-005 là quyết định Phần 0. PIPELINE_REVIEW mục 5c đề xuất "mỗi lời gọi một Khoản, câu dẫn làm ngữ cảnh chỉ đọc", và mục 6 khuyên thử cả hai cách trên một Chương. Phép thử đó chưa làm cho sơ đồ mới.
- **Độ phủ p10 = 46%** `[ĐỌC TÀI LIỆU]` nghĩa là ở một phần mười số Điều, hơn nửa chữ không nằm trong ô nào. Đọc 100 quy phạm đã trích không tìm ra quy phạm bị bỏ sót. Lỗi K1 của chuỗi cũ (37 câu có đơn vị quyết định không có mệnh đề) là lỗi bỏ sót. Cần đọc từ phía luật: lấy mẫu Điều, người liệt kê quy phạm, so với bản trích.

## 2. Điều agent có thể đã hiểu sai hoặc bỏ sót (mục 3 và 8 của bản giao)

1. **Coi kho phiên bản là việc sẽ làm.** Mục 4.A và P1 mô tả "kho đơn vị có khoảng hiệu lực" như phần mới. 2.2–2.4 đã làm việc này và QD-008 giữ chúng.
2. **Lỗ chuỗi được ghi như ghi chú, không như lỗi đúng sai.** Bản giao viết "38/2022 KHÔNG có". Hệ quả trên kho (điểm 3 ở tóm tắt) không được nêu. Tương tự, Luật 71/2025 (văn bản sửa Điều 154) không có trong `manifest.csv`; kho chỉ có bản hợp nhất. Nên thay đổi duy nhất của BLLĐ đi vào kho bằng so bản hợp nhất, không bằng đọc chỉ thị sửa đổi. Vậy update engine ở cấp luật chưa có ca thật nào.
3. **"NĐ 90/2019 và NĐ 28/2020 ban hành theo BLLĐ 2012 nên số mốc sạch ít hơn" có thể là loại quá tay.** Một nghị định ban hành theo luật cũ nhưng còn hiệu lực trong năm 2021 vẫn là luật áp dụng tại τ thuộc 2021. Kho ghi NĐ 28/2020 hết hiệu lực 17/01/2022 `[ĐỌC BÁO CÁO]`. Loại hay giữ là quyết định của chủ đề tài, nhưng lý do "ban hành theo luật 2012" tự nó chưa đủ.
4. **Số thay đổi ở cấp đơn vị ít và lệch chủ đề.** Sự kiện có "chạm" đơn vị: NĐ 70/2023 chạm 34, NĐ 219/2025 chạm 95. Hai nghị định xử phạt và NĐ 283 thay nguyên văn bản (đóng 739 và 972 đơn vị). BLLĐ có 1 đơn vị mới `[ĐỌC BÁO CÁO]`. Vậy "thích nghi theo ngày" sẽ được đo gần như hoàn toàn trên nghị định về lao động nước ngoài, xử phạt và lương tối thiểu, không trên BLLĐ. Luận văn phải nói thẳng điều này; QD-004 ghi phạm vi KB gốc là BLLĐ.
5. **Cặp tối thiểu qua văn bản thay thế cần nối đơn vị cũ với đơn vị mới.** Khi NĐ 12/2022 thay NĐ 28/2020, mã đơn vị hai bên khác nhau. Tôi chưa thấy tài liệu nào nói kho nối "mức phạt cho hành vi X" giữa ba nghị định xử phạt `[CHƯA ĐO]`.
6. **Điều kiện (2) của gold không kiểm được qua ckey.** Người gán thứ hai "ngoài họ Claude" nếu gọi qua ckey thì tên tuyến không chứng minh model thật, như chính `llm_config.md` ghi. Một LLM làm người gán thứ hai cho ra "độ đồng ý giữa hai model", không phải độ đồng thuận gán nhãn.
7. **Rủi ro tái lập của ckey nặng hơn mức bản giao ghi.** Nếu tuyến đổi model phía sau, số trong luận văn không ai chạy lại được, kể cả tác giả. Chủ đề tài đã nói không cần cảnh báo về ckey; tôi ghi một lần ở đây vì nó chạm QD-002 và lần chạy test cuối.
8. **Cảnh báo "hụt cache thì gọi LIVE Opus" chỉ nằm trong tài liệu.** `pattern_selection.api_model()` đọc thẳng `^api.model` `[ĐỌC MÃ src/pattern_selection.py:692-697]` và `sandbox_api` dựng client ở chế độ `live` `[ĐỌC MÃ src/sandbox_api.py:78, 326]`. Một agent Sonnet không đọc ghi chú sẽ gọi 954 lô. Nên chặn bằng mã: có cờ "chỉ cache", hụt một lô thì dừng.
9. **Sửa đổi giả định n=16 khó thắng dù tăng n.** Khi văn bản đã sửa nằm trong ngữ cảnh, RAG chỉ việc đọc nó (14/16). Văn liệu cho thấy symbolic hơn khi quy tắc đổi trái với điều model nhớ. Phép thử nên là luật phản thực: đổi con số trong đơn vị luật thành giá trị không có thật, đặt dữ kiện nằm giữa giá trị cũ và mới, nhãn lật theo cấu tạo. Sinh bằng máy từ khuôn nên cỡ mẫu lớn, không do Claude viết nghĩa.
10. **Chạy lại baseline bằng Opus trên dev cũ cho ít thông tin.** Dev đã bị nhìn, 29 câu thuộc thời 2012, đóng sách ngang RAG. Nó không trả lời được "symbolic có thua với model mạnh không" vì nhánh symbolic cũng phải chạy lại. Giá trị còn lại là chẩn đoán nhiễm nguồn, qua baseline "chỉ mệnh đề".
11. **53 file cache chưa theo dõi, chưa rõ nguồn** (`status.md` mục 07/12) vẫn để ngỏ.

## 3. Ngưỡng G0–G9: cái nào vô nghĩa, bản thay đề xuất

Chủ đề tài nói chưa hiểu ngưỡng, nên mỗi dòng có một câu đời thường. Tất cả là `[ĐỀ XUẤT]`; chủ đề tài sửa rồi mới đóng băng.

| Cổng | Vấn đề của bản hiện tại | Bản thay |
|---|---|---|
| G0 | Dùng được. | Thêm: báo độ rộng khoảng tin cậy. Với 110 câu từ khoảng 74 tình huống, khoảng 95% của một tỉ lệ quanh 85% rộng cỡ ±7 đến ±8 điểm `[TÍNH TAY, ước]`. Hai cấu hình chênh dưới 10 câu thì ghi "không phân biệt được". RAG 94–95 và đóng sách 96–97 thuộc loại này. |
| G1 | Dùng được, nên làm đầu tiên. | Thêm đếm từ kho: số đơn vị có từ 2 phiên bản chữ, theo văn bản; số quan hệ chờ đích (hiện 36); số điều khoản chuyển tiếp. |
| G2 | Vô nghĩa trên dev: kho chỉ-BLLĐ có một mốc đổi, lọc ngày không đổi kết quả. Khi nạp 17 văn bản thì kho khác, không so được với 65/71/75. | G2a (kiểm mã): trên kho chỉ-BLLĐ, bật và tắt lọc ngày phải cho danh sách y hệt. G2b (đo): trên gold mới, tỉ lệ câu mà top-k chứa đúng phiên bản của đơn vị căn cứ. |
| G3 | "100% khoảng được nhận khớp byte" đúng theo định nghĩa (khoảng không khớp thì không được nhận). "≤5/100" chưa nói đơn vị đếm. 5/100 cho khoảng tin cậy 2,2% đến 11,2% `[TÍNH TAY, Wilson]`: qua cổng vẫn có thể sai 1 trong 9. | Báo tỉ lệ bị loại và độ phủ. Định nghĩa lỗi: một quy phạm sai nếu bất kỳ ô nào sai nghĩa. Thêm chiều bỏ sót: người đọc 20 Điều ngẫu nhiên từ phía luật. Với phần sẽ biên dịch sang s(CASP) (155 quy phạm có số): đọc toàn bộ, không lấy mẫu. |
| G4 | Với model mạnh, trích bịa chữ rất hiếm nên "bắt ≥50% câu trích sai" có mẫu số gần 0; phần lớn trích sai là sai Điều, cổng không thấy. | Coi G4 là kiểm mã: tiêm lỗi nhân tạo (đổi 1 ký tự trong đoạn trích, đổi mã sang phiên bản đã đóng, đổi con số) thì cổng phải bắt 100%. Trên đầu ra thật: báo tỉ lệ gắn cờ ở nhánh không lọc ngày, chỉ mô tả, không đặt ngưỡng. |
| G5 | Mốc 96% ở 84% đo trên dev bị nhiễm; n≈110 không phát hiện chênh dưới 10 điểm. Gần chắc ra "không kết luận được". | Đo lại mốc trên gold mới. Ghi trước: "không kết luận được" thì xử như trượt, s(CASP) nội dung về vai truy vết. |
| G6 | Thiết kế mới lấy cực từ trường `loai` qua bảng, không để LLM chọn. "Ba cách diễn đạt" của lời nhắc là ba prompt, mỗi prompt cần duyệt và nâng phiên bản. Trùng nhau cũng không có nghĩa là đúng. | Đo hai thứ: (a) cùng prompt chạy 3 lần, trường `loai` trùng bao nhiêu; (b) người gán `loai` cho 50 quy phạm không thấy đầu ra, so với máy. |
| G7 | "Vài chục câu" thiếu công suất: muốn thắng có ý nghĩa cần khoảng 12 cặp lệch với tỉ lệ 10:2 `[TÍNH TAY, McNemar chính xác p=0,039]`. Nếu RAG đúng 90% thì cần hơn 100 câu. | Dùng luật phản thực sinh máy (mục 2 điểm 9), n ≥ 200. Ngưỡng: nhánh số sai ít hơn RAG ít nhất 10 câu trên cùng tập; không thì ghi "không hơn". |
| G8 | "KB theo ngày" và "RAG lọc ngày" trong thiết kế mới là một thứ. | So các nấc: kho chỉ bản mới nhất; kho mọi phiên bản không lọc; có lọc ngày; thêm lớp áp dụng (phương án C); thêm bản ghi quy phạm. Tuyên bố của luận văn là mức tăng giữa các nấc trên nhóm cặp lật nhãn. |
| G9 | Dùng được. | Thêm: ghi mã commit đóng băng trước khi mở niêm test; câu hỏi test cũng niêm. |

Cổng còn thiếu `[ĐỀ XUẤT]`:

- **GU, cập nhật:** nạp tăng dần và dựng lại phải cho cùng kho tại mọi mốc. Ngưỡng 100%, đây là kiểm mã.
- **Gτ, ngày:** trên gold mới, hệ lấy đúng ngày sự việc hoặc gắn cờ "không rõ" đúng chỗ.
- **GM, model:** chạy lại nguyên cấu hình đóng băng với một họ model khác, không đổi cổng, không đổi prompt. Báo cả hai số. Đây là bằng chứng duy nhất khả thi cho QD-002.
- **GA, từ chối:** trên tập "không đủ căn cứ" (≥30 câu), tỉ lệ từ chối đúng.

## 4. Trả lời các câu hỏi ở mục 11 của bản giao

- **Câu 0.** Mục 1.1.
- **Câu 1.** Mục 3. Thứ tự pha: đưa cập nhật tất định và điều tra kho lên trước mọi lời gọi LLM (K1, K2). Gold là việc dài nhất vì chờ người, phải bắt đầu ngay ở K0.
- **Câu 2.** Khung B một mình khó đứng như luận văn neural-symbolic: phần symbolic có xác suất cao là kết quả âm. Khung so sánh có kiểm soát thuần phụ thuộc gold, mà gold là mắt xích yếu nhất. Tôi đề nghị trục là kho có phiên bản cộng lớp áp dụng tất định cộng update engine có đối chứng; hỏi đáp là bộ đo với các nấc ở G8; nhánh số là thí nghiệm phụ, chấp nhận kết quả âm.
- **Câu 3.** Tương quan có ba tầng: Claude viết câu hỏi mà Claude thấy tự nhiên; Claude gán nhãn; Claude trả lời. Giảm bằng: câu phản thực và cặp tối thiểu sinh từ khuôn (trí nhớ không giúp); một lát câu do người viết (30 câu) để so điểm giữa hai lát; người gán thứ hai là người; GM cho QD-002.
- **Câu 4.** Ca thử khi chưa có văn bản 2027: (a) bỏ-một-văn-bản: dựng 17 rồi nạp văn bản thứ 18, làm 18 lần; (b) đổi thứ tự nạp, gồm cả nạp văn bản cũ sau văn bản mới; so băm kho tại mọi mốc. Cần định nghĩa "giống": kho tất định bằng nhau từng byte; phần trích LLM bằng nhau với cùng cache. Dao động giữa hai lần gọi LLM là số đo riêng, không thuộc tuyên bố này. Lỗ chuỗi: bổ sung NĐ 38/2022, Luật 71/2025, NĐ 371/2026 nếu lấy được; chưa lấy được thì ghi bản ghi "đã bị thay bởi văn bản ngoài kho từ ngày D" để kho đóng đúng khoảng.
- **Câu 5.** Phiên soạn gold tách hẳn phiên dựng hệ, chỉ thấy văn bản luật. File nằm ngoài repo. Test: niêm cả câu hỏi lẫn nhãn. Sửa AGENT_RULES §8: thêm vai "agent soạn gold" không được đụng mã pipeline, và vai "agent dựng" không được mở thư mục gold; ghi rõ đây là luật, không phải rào kỹ thuật, vì agent có quyền shell đọc được mọi file trên máy. Muốn có rào thật thì chấm ở nơi agent không có quyền đọc (tài khoản hệ điều hành khác, hoặc một workflow CI riêng giữ gold làm bí mật và chỉ in số tổng).
- **Câu 6.** Điều 3 có 9 khoản là phần nhỏ. Mặc định "Giữ" khiến mọi mục chủ đề tài không kịp đọc đều lọt; tôi đề nghị mặc định "Bỏ" cho mục xuất hiện ở dưới 2 Điều, "Giữ" cho phần còn lại, và đếm quy mô (K1) trước khi hứa "duyệt toàn bộ".
- **Câu 7.** Cài ở lớp áp dụng (K7), trước truy hồi. Chỉ cài sau khi chủ đề tài đối chiếu bản gốc Điều 58. Đo bằng cặp cùng sự việc, hai ngày hai bên mốc, và ca chuyển tiếp của NĐ 12/2022 và NĐ 283/2026.
- **Câu 8.** Thứ tự K1 → K2 → K3 ở mục 6: ba bước đầu không gọi LLM, không cần gold.
- **Câu 9.** Agent chạy được bước chấm qua `KLTN_HELDOUT_DIR` và bộ chấm chỉ in số tổng. Thêm ba ràng buộc: bộ chấm từ chối tập con; ghi sổ mỗi lần chấm; hạn số lần chấm mỗi pha ghi trước. Không có ba điều này, chấm lặp trên các tập con sẽ lộ nhãn từng câu. Phần chủ đề tài vẫn phải làm: mục 5.

## 5. Điều tôi không đồng ý với chủ đề tài

1. **"Không muốn tự chạy tay các bước có gold" và "agent gán gold".** Hai điều này cộng lại bỏ hết người khỏi thước đo, đúng nguyên nhân gốc 2.1 và 2.7 của PIPELINE_REVIEW. Tối thiểu chủ đề tài phải tự làm: (a) đối chiếu Điều 58 với bản gốc; (b) đọc toàn bộ luật của lớp áp dụng; (c) đọc 155 quy phạm có số nếu giữ nhánh số; (d) đọc mọi ca hai người gán bất đồng và một mẫu ca đồng ý; (e) viết 30 câu lát người; (f) ghi Phần 0 và đóng băng ngưỡng. Việc nào không làm thì bỏ tuyên bố tương ứng.
2. **"Cứ làm" khi chưa hỏi người hướng dẫn về hai bài KSE 2024 và SN CS 2025.** Phần tôi đề nghị làm trục (cập nhật có phiên bản) chính là chủ đề của hai bài đó. Hỏi trước rẻ hơn viết lại sau.
3. **Một tuyến ckey cho mọi việc.** Mục 2 điểm 6 và 7. Ít nhất lần chạy test đóng băng và lần GM nên đi qua một API chính thức.
4. **Chưa có hạn nộp trong tài liệu nào tôi đọc.** Không có hạn thì không cắt được phạm vi. Mục 6 có đánh dấu đường tối thiểu.

## 6. Kế hoạch từng bước cho agent Sonnet

Quy ước chung: mỗi bước một thẻ, chủ đề tài duyệt thẻ rồi mới viết mã (AGENT_RULES §3). Lệnh có sẵn: `python -I src/run_all.py --llm off --viewer --tests`, `python -I tests/test_<module>.py` (Windows thêm `-X utf8`). Tên script mới là `[ĐỀ XUẤT]`. Bước ghi "LLM" phải thử 5 đầu vào, in trace, chờ chủ đề tài đọc (4.10), chạy 3 lần (6.2), và chỉ chạy khi chủ đề tài cho `--llm live`. "Advisor" là điểm dừng hỏi advisor trước khi báo kết quả. Đường tối thiểu: K0, K1, K2, K5, K6, K7, K8, K11.

```
Bước: K0 Gỡ chặn quản trị
Mục đích: Phần 0 và luật khớp với hướng mới trước khi viết mã.
Đầu vào: review này; review_brief.md mục 10b.
Đầu ra: decisions.md Phần 0 (mở lại QD-011, QD-012, QD-020; quyết QD-013, QD-015; nới hay giữ QD-005 cho lời gọi trích);
        AGENT_RULES §8 bản mới; hạn nộp; ngưỡng đóng băng ở mục 3. Dùng bởi: mọi bước sau.
Ai làm: người (chủ đề tài). Agent chỉ soạn diff đề xuất.
Cổng: không có.
Khi trượt: bước nào đụng quyết định chưa ghi thì không chạy.
Số đo: không có.
Rủi ro đã biết: bỏ qua bước này là lặp lỗi "quyết ngầm" (PIPELINE_REVIEW 2.3).
Không làm: agent không tự ghi Phần 0.
```

```
Bước: K1 Điều tra kho
Mục đích: biết có bao nhiêu mốc đổi theo ngày thật trước khi tốn LLM hay soạn gold.
Đầu vào: data/processed/versions/ (dựng bằng run_all --llm off), manifest.csv.
Đầu ra: docs/run_reports/census/census_report.txt: theo từng văn bản, số đơn vị có ≥2 phiên bản chữ, có đổi con số hay không;
        danh sách quan hệ chờ đích; văn bản không bao giờ bị đóng dù đã bị thay ngoài kho; số điều khoản chuyển tiếp,
        hiệu lực có điều kiện, hiệu lực có thời hạn. Dùng bởi: K5, K7, K8.
Ai làm: máy.
Cổng: (hình dạng) tổng khớp versions_report: 9.217 đơn vị, 9.346 phiên bản, 260 cạnh.
Khi trượt: tổng lệch thì dừng, báo, không sửa versions.py.
Số đo: các số đếm ở trên.
Rủi ro đã biết: "đổi con số" dò bằng regex, có báo nhầm.
Không làm: không gọi LLM, không đọc gold, không sửa 2.2–2.4.
Luật dừng ghi trước: dưới 30 đơn vị đổi con số hoặc điều kiện thì hạ mục tiêu cặp tối thiểu, hoặc chủ đề tài bổ sung văn bản.
Advisor: trước khi báo. Chủ đề tài: quyết xử lý lỗ NĐ 38/2022, Luật 71/2025, NĐ 371/2026.
```

```
Bước: K2 Đối chứng cập nhật tất định (cổng GU)
Mục đích: chứng minh nạp tăng dần cho cùng kho với dựng lại, trên phần không có LLM.
Đầu vào: 18 văn bản, mã 2.2–2.4.
Đầu ra: docs/run_reports/update_equivalence/report.txt: với mỗi cách nạp, băm kho tại từng mốc. Dùng bởi: K11, luận văn.
Ai làm: máy.
Cổng: (kiểm mã) bỏ-một-văn-bản 18 lần và ≥20 hoán vị thứ tự nạp có seed: băm bằng nhau 100%.
Khi trượt: ghi đơn vị lệch và cặp văn bản gây lệch; không phát hành; đây là lỗi mã, sửa mã có test.
Số đo: số cách nạp khớp trên tổng.
Rủi ro đã biết: 2.2 có dùng LLM (README) nên phải chạy --llm replay; nếu kết quả phụ thuộc thứ tự nạp theo thiết kế thì ghi rõ
        thứ tự nào được coi là chuẩn.
Không làm: không sửa prompt 2.2; không gọi live.
Advisor: nếu có lệch.
```

```
Bước: K3 Chấm lại nền trên một bộ nhãn (cổng G0)
Mục đích: mọi số nền có khoảng tin cậy theo tình huống.
Đầu vào: pred đã có của các cấu hình cũ (ngoài repo), gold dev qua KLTN_HELDOUT_DIR.
Đầu ra: bảng số tổng kèm khoảng bootstrap theo tình huống. Dùng bởi: K4, K11.
Ai làm: máy; agent chạy bộ chấm chỉ in số tổng.
Cổng: bộ chấm từ chối tập con; mỗi lần chấm ghi một dòng vào sổ trong thư mục giấu.
Khi trượt: không tìm được mã tình huống trên đĩa thì dừng, hỏi chủ đề tài.
Số đo: nhãn đúng, nhãn+căn cứ, độ rộng khoảng.
Rủi ro đã biết: agent chính đã thấy gold dev (A100); số chỉ là mốc tham chiếu.
Không làm: không in theo câu; không chạy trên test.
```

```
Bước: K4 Chẩn đoán nhiễm nguồn bằng model mới (không thuộc đường tối thiểu)
Mục đích: biết thước dev cũ đo trí nhớ đến mức nào.
Đầu vào: 110 câu dev; api.model hiện hành.
Đầu ra: bốn số: luôn sai, chỉ-mệnh-đề (không tình huống, không luật), đóng sách, RAG top-3. Dùng bởi: phần hạn chế của luận văn.
Ai làm: LLM, một tác vụ mỗi lời gọi; prompt cần duyệt; trần token ghi trong thẻ.
Cổng: (hình dạng) JSON hợp lệ, nhãn trong tập đóng; trace có model_bao.
Khi trượt: trượt cổng >20% hoặc cụt >10% thì dừng (AGENT_RULES §10).
Số đo: bốn số, 3 lần chạy, báo cả ba.
Rủi ro đã biết: tuyến thật không kiểm được.
Không làm: không dùng số này để chọn thiết kế; không chỉnh prompt theo kết quả.
Chủ đề tài: cho phép --llm live.
```

```
Bước: K5 Chỉ mục lọc ngày (cổng G2a)
Mục đích: truy hồi chỉ trả đơn vị còn hiệu lực tại τ.
Đầu vào: kho versions; τ.
Đầu ra: hàm truy hồi BM25 Điều+Khoản có tham số τ; test. Dùng bởi: K6, K9, K10, K11.
Ai làm: máy.
Cổng: (kiểm mã) trên kho chỉ-BLLĐ, có và không lọc cho danh sách y hệt với mọi τ ≥ 01/01/2021;
        trên kho 18 văn bản, không đơn vị nào ngoài khoảng [từ, đến) xuất hiện.
Khi trượt: sửa mã.
Số đo: không có số đo chất lượng ở bước này (G2b chờ gold mới).
Rủi ro đã biết: lỗ NĐ 90/2019 (K1) làm kết quả sai mà cổng vẫn đạt.
Không làm: không embedding; không gộp khái niệm.
```

```
Bước: K6 Cổng trích dẫn tất định (cổng G4)
Mục đích: bắt trích dẫn không có thật, đã hết hiệu lực, hoặc sai con số.
Đầu vào: câu trả lời (nhãn, mã đơn vị, đoạn trích), kho, τ.
Đầu ra: hàm cổng trả đạt hoặc lý do trượt; test tiêm lỗi. Dùng bởi: K11.
Ai làm: máy.
Cổng: (kiểm mã) ba loại lỗi tiêm (đổi 1 ký tự; mã đơn vị đã đóng; đổi con số) bị bắt 100%; câu trả lời hợp lệ dựng tay không bị gắn cờ.
Khi trượt: sửa mã.
Số đo: tỉ lệ gắn cờ trên đầu ra thật, chỉ mô tả.
Rủi ro đã biết: không bắt được trích đúng chữ nhưng sai Điều; báo cáo phải nói rõ.
Không làm: không dùng LLM trong cổng.
```

```
Bước: K7 Lớp áp dụng theo thời gian bằng s(CASP) (phương án C)
Mục đích: với một ngày sự việc, quyết văn bản và phiên bản nào áp dụng, có cây chứng minh.
Đầu vào: kho versions; census K1; Điều 58 bản đã đối chiếu; các điều khoản chuyển tiếp trong kho.
Đầu ra: bộ luật s(CASP) viết tay, mỗi luật kèm câu tiếng Việt và mã đơn vị nguồn; hàm chọn Π_τ. Dùng bởi: K5 (thay lọc khoảng thuần), K11.
Ai làm: người duyệt từng luật; agent soạn; máy chạy.
Cổng: (hình dạng) biên dịch được, không vòng phụ thuộc not; (nghĩa) chủ đề tài đọc toàn bộ luật; ca thử do chủ đề tài viết trước khi chạy.
Khi trượt: luật nào chưa được đọc thì không vào bộ.
Số đo: số ca trong gold mới mà kết quả khác lọc khoảng thuần; đúng bao nhiêu.
Rủi ro đã biết: lớp có thể quá mỏng. Luật dừng ghi trước: K1 đếm dưới 10 ca mà lọc khoảng thuần xử lý sai thì không dựng lớp này,
        ghi lý do, s(CASP) chỉ còn nhánh số.
Không làm: không để LLM viết luật vào bộ mà không qua người đọc; không mã hoá "cụ thể thắng chung" khi chưa có căn cứ văn bản.
Advisor: sau khi soạn luật. Chủ đề tài: đối chiếu Điều 58, đọc luật, viết ca thử.
```

```
Bước: K8 Gold mới
Mục đích: có thước đo cho theo ngày, từ chối và căn cứ.
Đầu vào: văn bản luật; census K1; khuôn câu được duyệt.
Đầu ra (ngoài repo): ba tập (lõi; cặp theo ngày; không đủ hoặc ngoài kho) và lát 30 câu do người viết; mỗi câu có ngày sự việc,
        nhãn, mã phiên bản căn cứ; chia dev và test theo tình huống, hai câu của một cặp cùng tập; test niêm cả câu hỏi. Dùng bởi: K9–K11.
Ai làm: phiên agent soạn (tách biệt, chỉ thấy luật); người gán thứ hai là người; chủ đề tài phân xử.
Cổng: (hình dạng) lược đồ, mã đơn vị có trong kho, phiên bản hiệu lực tại ngày ghi; (nghĩa) kappa nhãn và Jaccard căn cứ trên 40–50 câu phân tầng.
Khi trượt: kappa thấp thì sửa hướng dẫn gán, gán lại mẫu mới; không sửa từng câu cho khớp.
Số đo: cỡ từng tập, kappa, Jaccard, số ca phân xử.
Rủi ro đã biết: Claude soạn, Claude trả lời; lát người viết là đối chứng.
Không làm: không thu thập hỏi đáp từ web; agent dựng hệ không mở thư mục này; không đưa chữ gold vào repo.
Chủ đề tài: duyệt khuôn câu, viết 30 câu, đọc ca bất đồng và mẫu ca đồng ý.
```

```
Bước: K9 Trích quy phạm: thử hai cách trên Chương III (không thuộc đường tối thiểu)
Mục đích: quyết có cần bản ghi quy phạm không, và trích theo Điều hay theo Khoản.
Đầu vào: Chương III BLLĐ; hai prompt chờ duyệt (mỗi Điều; mỗi Khoản có câu dẫn làm ngữ cảnh chỉ đọc).
Đầu ra: bản ghi quy phạm hai cách; bản dịch ngược tiếng Việt bằng khuôn. Dùng bởi: K10; nhánh RAG có bản ghi ở K11.
Ai làm: LLM trích; máy kiểm; người đọc.
Cổng: (hình dạng) khớp byte, phân hoạch, số mục; (nghĩa) chủ đề tài đọc 40 quy phạm mỗi cách và 10 Điều từ phía luật để tìm bỏ sót.
Khi trượt: lỗi nghĩa vượt ngưỡng đã đóng băng thì chỉ giữ chữ gốc cho RAG.
Số đo: tỉ lệ loại, độ phủ, tỉ lệ sai và tỉ lệ sót do người đánh dấu, 3 lần chạy.
Rủi ro đã biết: lời gọi mỗi Điều trái QD-005 nếu K0 chưa nới.
Không làm: không chạy 220 Điều trước khi có kết quả Chương III; không sửa prompt quá một vòng.
Luật dừng ghi trước: trên dev gold mới, RAG có bản ghi không hơn RAG không có bản ghi thì không trích cả bộ luật cho nhánh 1.
```

```
Bước: K10 Nhánh số và phép thử phản thực (cổng G7; không thuộc đường tối thiểu)
Mục đích: đo s(CASP) có hơn RAG khi con số trong luật bị đổi trái trí nhớ model.
Đầu vào: quy phạm có số đã được người đọc (K9); khuôn sinh câu phản thực.
Đầu ra: ≥200 cặp sinh máy; kết quả hai nhánh. Dùng bởi: luận văn.
Ai làm: máy sinh câu; LLM chọn quy phạm và điền dữ kiện bằng lựa chọn đóng; s(CASP) kết luận.
Cổng: khuôn sinh câu do chủ đề tài duyệt; nhãn lật theo cấu tạo, người kiểm 20 cặp.
Khi trượt: nhánh số không hơn RAG ≥10 câu thì ghi kết quả âm, không vá.
Số đo: đúng trên cặp, bảng lệch McNemar.
Rủi ro đã biết: nhãn sinh từ khuôn có thể sai ở ca biên (đúng bằng ngưỡng).
Không làm: không dùng bản ghi quy phạm để sinh nhãn của chính phép thử.
```

```
Bước: K11 Đóng băng và test một lần (cổng G8, G9, GM, GA, Gτ)
Mục đích: số cuối của luận văn.
Đầu vào: commit đóng băng; gold test niêm.
Đầu ra: bảng các nấc: bản mới nhất; mọi phiên bản không lọc; lọc ngày; thêm lớp áp dụng; thêm bản ghi quy phạm; cùng đóng sách và luôn sai.
Ai làm: máy và LLM; chạy ở nơi agent dựng không đọc được gold.
Cổng: mã commit và ngưỡng ghi vào decisions.md trước khi mở niêm; trace có model_bao.
Khi trượt: báo như ra, không chạy lại, không chỉnh.
Số đo: nhãn, độ phủ, F2 căn cứ, từ chối đúng, đúng τ; riêng nhóm cặp lật nhãn; khoảng bootstrap theo tình huống; lặp lại với họ model thứ hai.
Rủi ro đã biết: tuyến ckey không tái lập được.
Không làm: không dùng kết quả test để sửa gì.
Chủ đề tài: mở niêm, chạy hoặc bấm chạy, ký số.
```

## 7. Điều tôi không chắc

- Suy luận về NĐ 90/2019 dựa trên dòng "đóng 0" của báo cáo; tôi chưa mở đầu ra `versions/` để xem `effective_to` của từng đơn vị.
- Lớp áp dụng (phương án C) có đủ ca để đáng dùng s(CASP) hay không: `[CHƯA ĐO]`, K1 trả lời.
- Thời gian hiệu lực của NĐ 90/2019 và việc NĐ 38/2022 thay nó từ 01/7/2022 là `[TRÍ NHỚ]`.
- Tôi không đọc `pilot_scripts/` nên không kiểm được cách tính các số pilot, kể cả cách chấm câu có căn cứ gold rỗng.
- Ước lượng độ rộng khoảng tin cậy ở G0 và cỡ mẫu ở G7 là tính tay với giả định đơn giản.
- Tôi không biết hạn nộp, nên không biết đường tối thiểu có vừa thời gian không.
- `status.md` tôi chỉ đọc 50 dòng đầu; `decisions.md` chỉ đọc Phần 0, A85–A89 và A100–A105.
<!-- HET PHU LUC R -->
