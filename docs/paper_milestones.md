# Lịch ra bài báo (29/11 – 15/12/2026)

Tú làm chính, Duc-Y hỗ trợ. Phân công chi tiết: `docs/work_split.md`.

## Mốc cứng

| Ngày | Mốc |
|---|---|
| **7/12** | Đóng băng bộ heldout. Duc-Y gửi số câu và mã SHA-256 của file, không gửi nội dung. |
| **8/12** | Đóng băng KB: chọn KB có điểm cao nhất trên bộ 34 câu, commit, ghi vào `docs/decisions.md`. |
| **13/12** | Có bản bài đầy đủ. |
| **15/12** | Nộp bài. |

## Theo đợt

| Đợt | Tú | Duc-Y | Đầu ra |
|---|---|---|---|
| 29/11–2/12 | Sửa lỗi D40.K1 và cạnh 1.7 ở D36.K1; chấm lại 34 câu; chốt nơi nộp và sườn bài | Đọc tài liệu; chốt khuôn heldout | Sườn bài, điểm 34 câu mới |
| 3–7/12 | Sửa 1.6A-v2, chạy lại 1.6A đến 1.8, chấm 34 câu; gộp bộ quét lỗi | Soạn heldout; dựng baseline "LLM trả lời thẳng" trong `utils/baselines/` (gọi LLM qua cache, không gọi live) | Heldout đóng băng |
| 8/12 | Đóng băng KB | Chạy thử baseline trên bộ 34 câu | KB đóng băng |
| 9–10/12 | Chạy 1.9 trên heldout 3 lần, chấm | Chạy baseline trên heldout; rà cách chấm | Bảng kết quả |
| 11–14/12 | Viết phương pháp, thực nghiệm, kết quả, giới hạn | Viết related work; đối chiếu số trong bài với `docs/run_reports*`; đọc soát | Bản nộp |

## Luật

1. Đến 6/12 mà bản 1.6A-v2 chưa hơn trên bộ 34 câu thì dùng KB tốt nhất đang có; phần sửa đưa vào mục hướng phát triển.
2. Bài chỉ báo một bảng chính: hệ chính so với baseline trên heldout. Số trên các bộ dev ghi rõ là số phát triển.
3. Chạy thử tuyến ckey trong đợt 3–7/12 để tránh tuyến lỗi đúng lúc đo.
4. Câu heldout phụ thuộc ngày hiệu lực chỉ chiếm phần nhỏ và nằm trong phạm vi tập con `lldnn`, vì KB chưa có quy tắc của các nghị định ngoài tập con này.

## Còn cần chốt

- Nơi nộp và giới hạn số trang.
