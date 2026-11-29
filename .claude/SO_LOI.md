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
