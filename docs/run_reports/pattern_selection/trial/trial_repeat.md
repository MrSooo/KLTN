# Lặp lại lần thử chon-mau-2 (cùng prompt, cùng đầu vào, 3 lần chạy; `--lan` 1, 2, 3)

`[ĐÃ CHẠY, 9 đơn vị × 3 lần]` 30/11, `deepseek-v4.1-flash` qua ckey, không đặt `temperature` (mặc định của máy chủ). Cột là MÃ MẪU sau cổng; chữ từng ô xem trace của lần 1 ở `trial_summary.md` (lần 2, 3 ở cache `data/llm_cache/sandbox_api/`, nhãn lan2 và lan3).

| Đơn vị | Lần 1 | Lần 2 | Lần 3 |
|---|---|---|---|
| D23.K3 | khong_quy_tac | khong_quy_tac | khong_quy_tac |
| D43.K2.b | khac | khong_quy_tac | TỪ CHỐI: mục 0: cum_so_sanh 'đến' ngoài từ điển |
| D16.K2 | Q2 | Q2 | Q2 |
| D25.K1 | Q11 | TỪ CHỐI: mục 0: cum_so_sanh 'quá' ngoài từ điển | Q11 |
| D35.K1 | Q1+Q2 | TỪ CHỐI: khong_quy_tac không đi cùng mẫu khác | Q1+Q2 |
| D35.K2.a | Q4 (bỏ Q1) | Q4 (bỏ Q1) | Q4 |
| D42.K1 | khong_quy_tac | khong_quy_tac | Q8 |
| D49.K1 | khong_quy_tac | Q10 | Q10 |
| D50 | Q1+Q10 | TỪ CHỐI: mục 1: Q10 thiếu ô bắt buộc ['E'] | Q1+Q10 |

Trượt cổng theo lần: 0/9, 3/9, 1/9 (luật dừng AGENT_RULES 10: > 20%). Chỉ D23.K3 giống nhau cả ba lần; 8/9 đơn vị có đầu ra khác nhau giữa các lần chạy.
**Ổn định (lặp lại mọi lần):** D25.K1 ô X luôn là âm tiết 46 ("Không"); D50 luôn có Q10 (và ô E rỗng hay rác); D43.K2.b không bao giờ trùng nhau. **Không ổn định:** D49.K1 là `khong_quy_tac` một lần, Q10 hai lần (trái luật 7 của prompt); D42.K1 là Q8 một lần trong ba; D43.K2.b là `khac`, `khong_quy_tac` hay Q11; thứ tự và ô của D16.K2, D35.K1 đổi từng lần; D35.K1 một lần kèm `khong_quy_tac` cùng Q1+Q2 (cổng loại).
**Hạn chế:** chỉ 9 đơn vị, chọn theo đặc điểm máy (nhiều ca khó chủ ý), không có gold, không phải tỉ lệ lỗi của toàn kho.
