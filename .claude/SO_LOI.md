# Sổ lỗi

Agent ghi mọi lỗi quan sát được vào đây, **không sửa ngay**. Chỉ sửa theo lô khi chủ đề tài cho phép (AGENT_RULES mục 2, luật 3). Mỗi lỗi một dòng; mỗi lỗi phải chỉ được bằng chứng, như đường dẫn trace hay file:dòng.

**Tầng** dùng một trong các giá trị: `parse`, `dan_chieu`, `quy_uoc`, `khai_niem`, `trich`, `lap_luat_le`, `bien_dich`, `dich_cau_hoi`, `suy_luan`, `cap_nhat`, `ha_tang_llm`, `chua_ro`.

**Trạng thái** dùng một trong các giá trị: `mo`, `cho_lo_sua`, `da_sua (commit)`, `khong_sua (lý do)`.

| Mã | Ngày | Bước | Tầng | Triệu chứng | Bằng chứng | Trạng thái |
|---|---|---|---|---|---|---|
| L-001 | 2026-11-29 | 1.1 | parse | Đoạn không ký hiệu giữa hai điểm bị gắn lên khoản cha (D36.K1, D174.K1) | `docs/decisions.md` A68 | da_sua (a6232f2) |
| L-002 | 2026-11-29 | 1.2 | dan_chieu | Chưa nhận dẫn chiếu tới Chương hay Mục (1 ca trong BLLĐ) | Báo cáo cũ | mo |
| L-003 | 2026-11-29 | biên dịch (hướng mới) | bien_dich | `ap_dung(x)` không mang biến tình huống và không có tiền tố văn bản | PIPELINE_REVIEW mục 2.5 | mo |
| L-004 | 2026-11-29 | hỏi đáp (hướng mới) | dich_cau_hoi | Prompt dịch câu hỏi đưa danh sách đầu luật lệ của KB (rò rỉ, trái đặc tả) | PIPELINE_REVIEW mục 2.6 | mo |
| L-005 | 2026-11-29 | hỏi đáp (hướng mới) | suy_luan | Không có nhánh `khong_tra_loi` khi phụ thuộc luật lệ bị cô lập; mã hỏi đáp không nhận ngày τ | Báo cáo hướng mới, mục 4.6 | mo |
| L-006 | 2026-11-30 | 1.5 | chua_ro | D188.K1 ("trừ các tranh chấp lao động sau đây ...") không có cạnh `exception_of` | `data/processed/graph/graph_edges.jsonl` (không có cạnh nào có `o` = D188.K1); báo cáo 1.5 tường minh 0/45 trigger | mo |
| L-007 | 2026-11-30 | 1.5 | chua_ro | D24.K3 ("Không áp dụng thử việc đối với ... dưới 01 tháng") không có cạnh `exception_of`; mẫu v1 không có "không áp dụng" | như trên; `docs/design/pattern_selection.md` | mo |
| L-008 | 2026-11-30 | 1.3 | chua_ro | `delegation_clauses.jsonl` chỉ có đơn vị BLLĐ (44); ngoài BLLĐ regex thấy 59 đơn vị có cụm giao quyền (nghị định 57, thông tư 2) mà Q7 chưa có nguồn | `utils/pattern_scan.py`, `docs/run_reports/pattern_selection/pattern_scan_report.txt` (mục 6) | mo |
| L-009 | 2026-11-30 | 1.5 | chua_ro | VBHN_125 chưa có cạnh `exception_of`: 50 đơn vị chứa "trừ"/"ngoại trừ" (cận trên, regex lẫn nghĩa khác) | như trên | mo |
| L-010 | 2026-11-30 | 1.6 | trich | D25.K1: Q11 ô X = "Không" (đúng ra "Thời gian thử việc" ở tiêu đề Điều); đại lượng bị giới hạn lấy sai; ô X `[[46,46]]` và `cum_so_sanh` `[[46,47]]` dùng chung một âm tiết (tín hiệu máy kiểm được "hai ô cùng một mục chồng nhau": ứng viên cổng cho đợt sau KB, KHÔNG thêm bây giờ) | `docs/run_reports/pattern_selection/trial/trial_summary.md` | mo |
| L-011 | 2026-11-30 | 1.6 | trich | D50: Q10 ô E = "quyền tuyên" (rác), Q1 ô X chứa "quyền" | như trên | mo |
| L-012 | 2026-11-30 | 1.6 | trich | ND_283-2026.D43.K2.b: khoảng `khac` kết thúc sớm một âm tiết ("người lao" thiếu "động;"); nghi lỗi lệch một ở cuối, cổng chưa bắt | như trên | mo |
| L-013 | 2026-11-30 | 1.6 | bien_dich | `xuat` không ghi `cau_hinh.json` nên `sandbox_api` đòi model Sonnet và dừng | log lần thử đầu | da_sua (commit đợt A78) |
| L-014 | 2026-11-30 | 1.6 | chua_ro | Nút có chữ không dưới Điều nào bị bỏ (phụ lục, bảng): ND_90 87, TT_10 188, TT_11 1.985, TT_09 334, TT_19 170, NQ_66 189; 7 đơn vị vượt trần 400 (ND_135 D7.K3.a 459; ND_283 D58.K5 và các điểm 886 đến 932) bị loại khỏi lô | ceiling script tạm, báo cáo `worker` 30/11 | mo |
| L-015 | 2026-11-30 | 1.6 | ha_tang_llm | Cùng prompt và đầu vào, 3 lần chạy cho đầu ra khác nhau ở 8/9 đơn vị; trượt cổng 0/9, 3/9, 1/9; không đặt `temperature` ở nhánh ckey (`llm_client._call_ckey`) | `docs/run_reports/pattern_selection/trial/trial_repeat.md` | mo |
| L-016 | 2026-11-30 | 1.6 | quy_uoc | Luật 8 và cổng 3b(b) bỏ con chỉ mang điều kiện Z; câu dẫn giữ quy tắc vô điều kiện (D53.K2/K3, D107.K3 mâu thuẫn K2.c; ~56 con BLLĐ, ~54 hướng dẫn) | `docs/run_reports/pattern_selection/rasoat_30_11.md` | da_sua (chon-mau-3, QUY_UOC v2); thẻ A4 phải biên dịch thành điều kiện hợp |
| L-017 | 2026-11-30 | 1.1 | parse | Tiêu đề dính chữ qua xuống dòng (ND_12 D8.K4 và ~46), tên Chương/khối ký tên lọt vào [chu] (TT_09 D2.K3, ND_135 D9), khoản-tiêu-đề không có ":" (~21 ND_219), chữ sửa ở `parse_payloads` (ND_70) | như trên | mo |
| L-018 | 2026-11-30 | 1.6 | quy_uoc | Cổng 3 chạy trước 3b: số được mục "phủ" rồi mục bị bỏ thì mất không báo; số ở [cau_dan] không bao giờ bị kiểm; cấu trúc phạt tiền (hành vi ở con, khung ở cha), ngưỡng điều kiện, mẫu mới khác | như trên, mục "Để đợt cuối" | cho_lo_sua (đợt chỉnh cuối) |
