# Hướng đi neural-symbolic cho KB Bộ luật Lao động: giữ lõi, đổi phạm vi và cách đo

Soạn 06/12/2026, thay bản dài trước. Văn liệu và nguồn nằm ở `docs/research/findings/neural_symbolic_literature_findings.md`. Chưa chạy hệ thống, chưa đo điểm nào. Nhãn: **[ĐÃ CHẠY]** tôi chạy trong phiên này; **[ĐỌC MÃ]** tôi đọc mã, test hoặc tài liệu repo; **[ĐỀ XUẤT]** là ý của tôi, chưa kiểm; **[CHƯA ĐO]**.

## 1. Kết luận một đoạn

Lõi hình thức hoá không đổi: LLM chọn trong tập đóng, máy lắp luật, máy biên dịch sang s(CASP), s(CASP) chứng minh. Hai hướng cũ không hỏng ở lõi đó mà ở **phạm vi** (ép mọi Điều thành luật; khoảng 44% đơn vị rơi vào `khac`/`khong_quy_tac`) và ở **cách đo** (không có baseline, đổi chỉ số giữa chừng). Vì vậy hướng đề xuất chỉ thay ba thứ: (a) chỉ tin phần đã qua cổng và ghi rõ phần nào không được phủ; (b) làm lại phần 2 của đề tài (update engine) ở tầng quy tắc, nơi đã bị gỡ; (c) đo theo yêu cầu của thầy (cập nhật, kiểm soát, đồ thị) thay vì lấy điểm hỏi-đáp làm thước chính. Nếu bạn hy vọng một lõi biểu diễn khác hẳn thì đây không phải hướng đó, và tôi không tìm thấy bằng chứng văn liệu nào cho thấy cần lõi khác.

## 2. Sơ đồ

```
 PHẦN 1. DỰNG KB GỐC (một lần cho BLLĐ)
 ┌────────────────────────────────────────────────────────────────────┐
 │ TẦNG CẤU TRÚC   máy + regex, LLM không vào        [CÓ SẴN, xong]    │
 │  1.1 parse → 1.2 dẫn chiếu → 1.3 điều khoản giao → 1.4 loại Điều    │
 │  → 1.5 ngoại lệ tường minh → ĐỒ THỊ quét được (graph, viewer)       │
 └───────────────────────────────┬────────────────────────────────────┘
                                 ▼
 ┌────────────────────────────────────────────────────────────────────┐
 │ TẦNG QUY TẮC   LLM chọn trong tập đóng, máy làm phần còn lại        │
 │  1.6 LLM chọn mẫu câu + khoảng chữ   → cổng máy ─ trượt → CÔ LẬP    │
 │  1.7 LLM chọn khái niệm              → cổng máy                     │
 │  1.8 máy lắp luật                    1.9 máy biên dịch → s(CASP)    │
 │                                     [CÓ SẴN, đã đóng băng]          │
 └───────────────────────────────┬────────────────────────────────────┘
                                 ▼
 ┌────────────────────────────────────────────────────────────────────┐
 │ BẢN ĐỒ PHỦ                                  [MỚI, máy, không LLM]   │
 │  mỗi đơn vị thuộc đúng một nhóm:                                    │
 │   ● có luật đã qua cổng   ● bị cô lập   ● chỉ có văn bản (không luật)│
 └────────────────────────────────────────────────────────────────────┘

 PHẦN 2. CẬP NHẬT KHI NẠP VĂN BẢN HƯỚNG DẪN (nghị định, thông tư)
  văn bản mới
     │
     ▼
  2.2 nối văn bản → 2.3 đọc chỉ thị sửa/thay/bãi → 2.4 phiên bản theo ngày
     │                                  [CÓ SẴN, máy + regex]
     ▼
  TẬP ĐƠN VỊ BỊ ẢNH HƯỞNG (đơn vị đổi + đơn vị nối với nó)   [MỚI, làm lại]
     │
     ▼
  chạy lại 1.6→1.9 CHỈ cho tập đó ──► so với dựng lại toàn bộ   [MỚI]
     │                                   khác nhau = lỗi (P1)
     ▼
  KIỂM SOÁT: gộp khái niệm trùng • xung đột văn bản hướng dẫn / luật mẹ
     (xếp theo cấp văn bản, ngày hiệu lực, mức cụ thể) • không giải được
     → CÔ LẬP                                                    [MỚI một phần]

 PHẦN 3. TRẢ LỜI
  câu hỏi ──► ngày T (regex) ──► ảnh chụp luật tại T ──► truy hồi + đồ thị
                                                           │
              ┌────────────────────────────────────────────┴──────────┐
              │ chạm đơn vị "có luật đã qua cổng"?                      │
              ▼ CÓ                                                     ▼ KHÔNG / cô lập
   B1 LLM chọn dữ kiện trong tập đóng                       ĐƯỜNG DỰ PHÒNG   [MỚI]
   B2 s(CASP) chứng minh                                     LLM đọc đúng đoạn của T,
   B3 máy gán nhãn:                                          cổng máy: trích dẫn phải có
     có / không / chưa đủ căn cứ / xung đột                  trong đoạn đã đưa vào
   + CÂY CHỨNG MINH                                          nhãn "theo văn bản, không
                                                             chứng minh"
```

Vai trò từng bên (yêu cầu 9, 10): **LLM** chỉ chọn mẫu câu, khoảng chữ, khái niệm, dữ kiện trong tập đóng, và đọc đoạn ở đường dự phòng. **Máy** làm cấu trúc, ngày, lắp luật, biên dịch, chứng minh, cổng, gán nhãn, cô lập, so tăng dần với dựng lại.

## 3. Từng bước: cái gì có sẵn, cái gì đổi

| Bước | File | Trạng thái [ĐỌC MÃ] | Việc đề xuất |
|---|---|---|---|
| 1.1–1.5 cấu trúc | `parse.py`, `refs.py`, `delegation.py`, `article_type.py`, `exceptions_*.py` | CÓ SẴN, xong (18 văn bản, 10.202 đơn vị) | Không đổi |
| 2.2 nối văn bản | `links.py` | CÓ SẴN: cạnh `based_on`, `details`, `filled_by`; hai model kiểm chéo, cạnh nghi vấn gắn cờ `isolated` | Không đổi |
| 2.3–2.4 chỉ thị, phiên bản | `directives.py`, `versions.py` | CÓ SẴN: 26 loại chỉ thị, `Store.snapshot(date)` | **Thêm test** tăng dần == dựng lại (xem mục 5) |
| 1.6–1.9 | `pattern_selection.py`, `concept_selection.py`, `rule_assembly.py`, `scasp_compile.py` | CÓ SẴN, 572 luật lúc đóng băng, 591 sau vòng 1 (A99); cô lập ở 1.6 (16 `co_lap`), ở 1.8 (36 mục lúc 572 luật) | **Không sửa thêm lõi.** Thêm đầu dò xung đột (mục 4) |
| Bản đồ phủ | (script mới) | MỚI | Đọc đầu ra 1.6/1.8, đếm ba nhóm, không LLM |
| 2.5–2.7 update engine | từng có `affected.py`, `update.py` | **ĐÃ GỠ ở A69** (cùng chuỗi hướng 1) | Làm lại ở tầng quy tắc. Tiền lệ: ở hướng 1, 2.7 đã đạt trên tập con ở 18 ngày, và bỏ quan hệ khái niệm ra 20 sai khác (decisions A42, commit `deba8a00`) |
| Xung đột hướng dẫn / luật mẹ | — | MỚI | Xếp bằng siêu dữ liệu, cần tra Luật Ban hành VBQPPL trước |
| B1–B3 | `question_answering.py` | CÓ SẴN | Thêm định tuyến + đường dự phòng + nhãn "xung đột" (QD-013) |
| Baseline | — | [CHƯA ĐO] | Bậc thang trước mọi thay đổi: luôn "sai"; LLM đọc đúng Điều vàng; LLM đọc kết quả BM25. Chạm quy tắc gold: chủ đề tài quyết người chạy |

## 4. Vì sao s(CASP), không phải clingo

Bản trước của tôi đề xuất clingo làm chính. **Sai**, tôi rút lại. Lý do giữ s(CASP):
- Đã nằm trong mã (`scasp_compile.py`, `question_answering.py`) và đã cài trên máy này (swipl 11.0.1, `scasp`) **[ĐÃ CHẠY]**. CONTRIBUTING cho phép nó như ngoại lệ duy nhất của quy tắc "chỉ stdlib"; clingo sẽ cần ngoại lệ mới và chưa cài (`which clingo`: không có) **[ĐÃ CHẠY]**.
- Tốc độ: A84 đo 0,14–0,8 giây mỗi tình huống, một tình huống một tệp **[ĐỌC MÃ, chưa chạy lại]**.
- Cây chứng minh có sẵn, đúng yêu cầu giải thích.
- Lý do tôi nêu cho clingo (kênh cài đặt, một bài sửa-lỗi ASP không phải luật) yếu; lý do chống s(CASP) (không dừng ở miền sự kiện) không áp dụng khi mỗi câu một tình huống.

clingo chỉ có thể đáng xét sau này cho **gỡ lỗi cả KB** (tìm tập luật tối thiểu gây mâu thuẫn). Không cần cho đề tài hiện tại.

**Phép thử trên s(CASP) [ĐÃ CHẠY, chương trình nhỏ viết trong phiên này, không phải KB thật]:**
1. Chỉ có `q :- p, not e` và `-q :- r`, có `p`: `q` có 1 mô hình, `-q` 0. Không có dữ kiện nào: cả hai 0. Vậy "có / không / chưa đủ căn cứ" lấy được bằng phủ định cổ điển `-q`, không cần phủ định theo thất bại.
2. Khi cả hai vế cùng đúng, `q` và `-q` đều 0 mô hình: **trông y như "chưa đủ căn cứ"**. Máy không tự phân biệt xung đột với chưa đủ căn cứ nếu chỉ hỏi `q` và `-q`.
3. Cách phân biệt chạy được: chương trình viết vế thân thành vị từ riêng (`body_pos`, `body_neg`); hỏi cả hai cùng lúc. Có mô hình = xung đột; không = chưa đủ căn cứ [ĐỀ XUẤT, thử trên chương trình nhỏ].
4. Xung đột làm hỏng **mọi truy vấn về `q`**, kể cả tình huống không liên quan trong cùng tệp (`q(s2)` cũng ra 0). Truy vấn không dính `q` vẫn chạy. Đây là lý do thiết kế "mỗi câu hỏi một tệp" của A84 là bắt buộc, không chỉ để cho nhanh.

## 5. Điều đã kiểm và điều chưa

**Đã kiểm [ĐÃ CHẠY / ĐỌC MÃ]:** s(CASP) cài và chạy được; ba giá trị bằng `-q`; xung đột trông như "chưa đủ căn cứ" và cách dò; `versions.py` chỉ có một vòng gấp tuần tự trên các sự kiện (`--until`), test hiện có chỉ kiểm chạy hai lần ra file giống nhau (`test_chain_is_deterministic_on_disk`), **chưa có test nạp văn bản lên kho đã có rồi so với dựng lại**; 2.5–2.7 đã gỡ khỏi repo; 18 văn bản trong manifest gồm sửa đổi, thay thế, hợp nhất, hiệu lực có điều kiện, tức đủ cho yêu cầu 7 và 8.

**Chưa kiểm:**
- Mọi điểm hỏi-đáp của hướng này [CHƯA ĐO]. Không biết đường dự phòng có kéo hệ gần LLM thuần hay không; nếu dự phòng nhường LLM mỗi lần bất đồng thì giá trị của phần symbolic nằm ở tính tất định, giải thích và kiểm soát cập nhật, không ở điểm.
- Văn liệu: không có bài nào đo hệ lai có dự phòng trên văn bản luật. Cái đã biết rõ: kết quả logic so với LLM đọc thẳng **đảo theo mô hình, theo ai viết luật và theo loại tác vụ** (SARA: o3 + Prolog 75 so với đọc thẳng 56; GPT-5 thì 53 so với 76; bảng và nhãn ở file findings). Tức không có bằng chứng buộc phải bỏ logic, cũng không có bằng chứng nó thắng.
- Luật Ban hành văn bản quy phạm pháp luật (cấp văn bản, hồi tố, xung đột) **chưa được tra** ở bất kỳ đâu. Không mã hoá quy tắc ưu tiên trước khi tra.
- Phép thử s(CASP) ở mục 4 chỉ trên chương trình đồ chơi; chưa chạy trên `scasp_compile` của KB thật.

## 6. Điều đóng góp có thể báo cáo

Tất cả là [CHƯA TÌM THẤY] trong văn liệu theo các truy vấn đã ghi ở file findings, không phải "chưa ai làm":
1. **Tăng dần == dựng lại ở tầng quy tắc** cho KB luật có sửa đổi theo ngày. Kiểm bằng máy, không cần bộ hỏi-đáp. Tiền lệ trong chính repo (hướng 1).
2. **Phát hiện xung đột giữa văn bản hướng dẫn và luật mẹ** bằng siêu dữ liệu, có nhãn "cần xem lại" cho ca cần đọc nghĩa.
3. **Cô lập có đo**: bao nhiêu đơn vị bị cô lập, câu hỏi nào rơi vào đó.

Hạng thấp, rủi ro cao: đường cong phủ-so-chính-xác và dự phòng hai tín hiệu (cần gold, chạm chính sách giữ kín).

## 7. Cần bạn quyết

1. Chấp nhận hướng "giữ lõi, đổi phạm vi và cách đo", hay muốn tìm lõi biểu diễn khác (tôi không có văn liệu đỡ cho hướng sau)?
2. Câu hỏi chạm đơn vị cô lập: trả "chưa đủ căn cứ" (giữ tất định, dev chỉ có 4/110 nhãn này nên điểm sẽ thấp) hay sang đường dự phòng?
3. Làm lại update engine ở tầng quy tắc có là việc ưu tiên số một của phần 2 không?
4. "Xung đột" có thành nhãn thứ tư không (QD-013, QD-014 đang để trống)?
5. Ai chạy bậc thang baseline trên gold (chạm QD-009).
6. Có tra Luật Ban hành VBQPPL trước khi mã hoá ưu tiên, và ai tra.
