# Thử cách biểu diễn "luật lệ có kiểu" trên lát 8 Điều (28-29/11/2026)

Đặc tả: `docs/design/typed_rules.md`. Mã: `src/typed_rules.py` (cổng G1-G6, dịch sang s(CASP), hỏi đáp, chấm), test `tests/test_typed_rules.py` (17 test, 0 lỗi). Script gọi model: `utils/llm_runs/typed_rules_build.py` (dựng KB bằng LLM), `typed_rules_m2.py` (M2), `typed_rules_m5.py` (M5). Mọi số dưới đây lấy từ các file trong `docs/run_reports/typed_rules/`.

Lát: BLLĐ 45/2019 Điều 34, 35, 36, 37, 99, 154, 175, 177 (76 đơn vị). 16 câu của `data/eval_dev/blld_questions.json` nằm trọn trong lát: B01 B03 B04 B05 B06 B07 B08 B11 B12 B13 B17 B24 B25 B26 B28 B34. Model: `dungcsnd113/gemini-flash-3.8` qua ckey (tuyến của KB `tach2`).

## 1. Kết quả

| Phép đo | Luật lệ | Dịch câu hỏi | Đúng / 16 | Đúng chặt |
|---|---|---|---|---|
| Mốc: `tach2` (A63, 3 lần) | KB cũ | LLM | 7 / 8 / 7 | |
| Mốc: `ckey` (A63) | KB cũ | LLM | 6 / 8 / 4 (lần 1, 3 thiếu 3 và 4 câu chưa hỏi) | |
| M1 mức trần | gold | gold | 16 | 14 |
| M2 tầng dịch câu hỏi | gold | LLM, 3 lần | 14 / 15 / 13 | 12 / 14 / 12 |
| M4 đầu cuối | LLM (lần 1) | LLM | 13 | 11 |

M4 chỉ có 1 lần: lần 2 dừng vì tuyến trả `402 billing_error` (hai lần liền, 29/11 sáng), lần 3 chưa chạy. Trước đó lần 2 bị treo 7,5 tiếng ở một lời gọi và Điều 36 cụt `max_tokens` (43.894 token ra, phần lớn là suy nghĩ ngầm).

Chi phí cả thử nghiệm: 260 VND, 40 lời gọi (đếm từ `data/llm_cache/typed_rules_*`).

## 2. Đọc kết quả theo tầng

**Cách biểu diễn đủ sức (M1).** Viết tay đúng thì 16/16, kể cả các ca mà KB cũ hỏng: D175.K1.b giữ điều kiện "vì lý do..." ở câu dẫn nên không chặn Điều 36; D37.K1 nhường cho D36.K1.b qua `ap_dung` (B06); ngưỡng số so bằng phép so (B24 4 ngày < 5 ngày, B25 ngày 18 > 14); D154 cho `bi_bac` tự nhiên (B07, B08); quyền của người lao động và của công ty không còn chung tên. Giới hạn: gold do một LLM viết khi thấy đáp án và do một LLM khác mạnh hơn duyệt, nên M1 đo khả năng diễn đạt, không đo độ chính xác.

**Dịch câu hỏi khá tốt (M2, trung bình 14/16).** 13 câu đúng cả 3 lần; không lỗi tên, không lỗi số; cổng dữ kiện không trượt lượt nào. Lỗi còn lại là thiếu dữ kiện ngầm hiểu: B07, B08 thiếu "làm việc tại Việt Nam" (điều kiện có thật ở tiêu đề Điều 154), B13 thiếu "công ty đã đơn phương chấm dứt", "có tổ chức đại diện"; lần 3 thêm 2 lỗi phủ định ở phi.

**Trích luật lệ là chỗ nghẽn (M3, lần 1).** So từng đơn vị với gold (phân loại bởi một LLM, chưa người duyệt, `typed_rules_m3_lan1.txt`): khớp nghĩa 34/69 đơn vị (49%); bỏ 15 đơn vị gói nhiều điều kiện vào một vị từ thì 22/69 (32%). Sai kết luận 18: LLM lấy nội dung nghĩa vụ làm điều kiện ("số ngày báo trước >= 45" thành điều kiện của "phải báo trước" ở D35.K1, D36.K2; `cam` thay cho "không được trả lương" ở D99.K2, D99.K3). Thiếu điều kiện 12 (8 là điều kiện ở tiêu đề Điều 154; D34.K4 mất "bản án có hiệu lực"). Cả 6 cổng không bắt được các lỗi này. Vì 16 câu chỉ hỏi trúng một phần KB, điểm M4 13/16 cao hơn chất lượng thật của KB.

**Cổng độ phủ G4 yếu (M5, chạy trên luật lệ `tach2`).** Báo 694/759 đơn vị (91%); mẫu 20 đọc tay có 17 báo nhầm. Bắt 2/4 lỗi đã biết (D175.K1.b, D162.K1); lọt D177.K4 vì chữ điều kiện có nằm trong trích của luật lệ (gắn vào kết luận) dù thân chỉ còn `employer`. Tức là kiểm "chữ có được trích" không bảo đảm "chữ được dùng làm điều kiện". Số này đo trên trích của `tach2`; trên KB mới, cổng không cô lập đơn vị nào của KB lần 1 mà KB vẫn có 18 đơn vị sai kết luận.

**Bộ khái niệm chưa dùng chung được.** Khái niệm dùng ở >= 2 Điều: gold 23/142 (16%), LLM 14/102 (14%). Giả định "bộ khái niệm nhỏ dùng chung" chưa có số đỡ.

## 3. Kết luận

1. Hướng biểu diễn có vai, có được/phải/cấm, có số: diễn đạt được cả 16 câu (M1).
2. Phép so cùng điều kiện với KB cũ là M4: KB do LLM dựng, LLM dịch câu hỏi, 13/16 (một lần) so với `tach2` 7/8/7. Một lần chạy, nên chưa biết dao động.
3. M2 (khoảng 87%) chỉ là trần của tầng dịch câu hỏi KHI KB đúng: bộ khái niệm gold do LLM viết khi thấy đáp án nên tên khái niệm sát với dữ kiện chuẩn. Dịch bằng bộ khái niệm do LLM dựng yếu hơn: ở M4, B03 và B25 ra phi null vì KB LLM không có khái niệm khớp.
4. Chưa thể nói cách làm mới đã tốt: KB do LLM dựng chỉ khớp nghĩa khoảng một nửa số đơn vị, và không cổng máy nào hiện có kiểm được nghĩa. Đây là chỗ phải giải trước khi áp cho toàn bộ luật.
5. Số liệu mỏng: M4 một lần, M3 một lần, 16 câu, gold LLM viết LLM duyệt.

## 4. Điểm cần chủ đề tài quyết
- "Cụ thể thắng chung" giữa `phai` và `-phai` (D35.K1 phải báo trước, D35.K2 không cần): gold mã hoá từng luật lệ bằng `not ap_dung(d35_k2)`, chưa là tiên đề máy. Chỉ "cấm thắng được" đã được duyệt.
- Câu hỏi "có quyền chấm dứt không cần báo trước" (B26) là hai ý; gold đổi phi thành `-phai(a, bao_truoc(h))`.
- Có tiếp tục không, và nếu có thì sửa tầng trích theo hướng nào (mục 5).

## 5. Việc tiếp theo đề xuất (chưa làm)
- Gắn trích vào từng literal thay vì cả luật lệ, để cổng kiểm được "mỗi đoạn mang nội dung là một điều kiện hay kết luận cụ thể" (sửa lỗ D177.K4 của G4).
- Cổng hình dạng cho nghĩa vụ: con số "ít nhất N ngày" phải nằm trong hạng hành vi của kết luận `phai`, không trong thân; luật lệ có điều kiện là chính hành vi của kết luận thì trượt. Đây vẫn là kiểm hình dạng, cần đo bằng M3 trước và sau.
- Chạy lại M4 lần 2, 3 khi tuyến hết lỗi 402 (cache giữ phần đã xong); Điều 36 cần chia theo Khoản ngay từ đầu.
- Cổng cho dẫn chiếu "theo quy định tại X" (cạnh `refers_to` của 1.2): hiện D35.K2.dd, D35.K2.e, D36.K1.d, D34.K12 gói dẫn chiếu thành một vị từ kín.

## 6. Giới hạn và lỗi phụ phát hiện
- Bước 1.1 gán nhầm đoạn đuôi của D36.K1.b ("Khi sức khỏe của người lao động bình phục thì...") lên D36.K1. Định nghĩa câu dẫn được sửa thành "chữ cha tới hết dòng đầu tiên kết thúc bằng dấu hai chấm" để né lỗi này; lỗi gốc ở 1.1 chưa sửa.
- `ap_dung(x)` không mang biến (không buộc cùng hợp đồng hay cùng người); `ap_dung(d35)`, `ap_dung(d36)` cấp Điều gần như luôn đúng.
- Căn cứ có thể thừa (s(CASP) liệt kê `ap_dung` không nằm trên đường chứng minh) hoặc thiếu (luật lệ bị vượt như D37.K1 ở B06 không vào căn cứ).
- Gold có chỗ đáng ngờ do LLM phân loại M3 chỉ ra: D34.K5 thiếu "theo bản án có hiệu lực"; D154.K9 rỗng; D34.K4 đọc "hoặc" thành "và"; D177.K3 "sau 30 ngày" lấy `>= 30`.
- Lát 8 Điều không thử được luật lệ của Điều khác chen vào; T5 (ngoại lệ ngầm) chưa thử.
- Vòng sửa T3 của lần 1 chạy khi G4(b) còn dùng định nghĩa câu dẫn cũ. Đã so `llm_lan1/rules_truoc_sua.json` với `rules.json`: 7 đơn vị đổi qua vòng sửa; 7 Điểm con của D36.K1 không đổi, D36.K1 chỉ thêm trích câu dẫn. Phân loại M3 của D36.K1.* không bị lỗi đó làm lệch.
- Kiểm rò đáp án (máy, trên bản ghi cache): lời nhắc dịch câu hỏi không chứa `giai_thich`, `dap_an`, `can_cu`, tên nhãn hay dữ kiện gold; lời nhắc trích luật lệ không chứa ví dụ từ 8 Điều của lát.
