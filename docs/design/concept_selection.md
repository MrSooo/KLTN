# Thẻ bước 1.7: chọn khái niệm (BẢN NHÁP, chờ chủ đề tài duyệt)

Nguồn quyết định: A80 (`docs/decisions.md`), lời chủ đề tài 30/11 và 01/12 ("kết hợp cả 2 cách luôn cho thêm cái để chọn, cứ gọi embedding nó rẻ không sao"). Cái gì không truy được về lời chủ đề tài nằm ở danh sách [THÊM] này; mỗi mục mặc định LÀ CÓ, chủ đề tài gạch bỏ được từng mục.

## [THÊM] (agent tự thêm; vì sao / cái giá)
1. **Khớp nguyên chữ cho MỌI ô, không chỉ chủ thể** (A80 chỉ duyệt ô A). Bớt lượt gọi. Giá: hai nghĩa của cùng một chữ bị gộp.
2. **Khoảng không có ứng viên thì tự thành khái niệm mới, không gọi LLM.** Giá: không.
3. **Ứng viên là hợp của hai cách, tối đa 15:** (a) tối đa 8 theo cosine TF-IDF trên âm tiết đơn và cặp, từ 0,4 (thư viện chuẩn); (b) tối đa 8 theo cosine embedding nghĩa (`text-embedding-3-small`, 256 chiều, qua ckey, như tiền lệ `predicates.py` ở tag `chuoi-cu-truoc-khi-go`), xếp hạng, chỉ cần từ 0,5; bỏ trùng, xếp theo điểm cao hơn của hai, cắt còn 15. Số 8, 15, 0,4, 0,5 do agent chọn, chưa đo. A67 ghi "khoảng 15 ứng viên" và thêm các nguồn khác (đơn vị cha, cùng Điều, `refers_to`...), nhưng chủ đề tài chỉ nói "bộ toàn cục": chưa xác nhận; các nguồn khác KHÔNG làm lần đầu. **Máy không tự gộp theo độ giống**, LLM chọn (xem Số liệu: embedding đo 0,79 cho "người lao động" ~ "người sử dụng lao động", hai vai ngược nhau). Giá: embedding thêm mã tải và một file cache; tuyến đã kiểm sống 01/12 (9 chữ, 6 VND).
4. **Loại của ô (bảng dưới) chỉ để xếp hạng ứng viên, KHÔNG nằm trong mã.**
5. **Ô E của Q10 đi chung luật với Z (nguyên khối); ô S là loại riêng.** E dài như Z (TB 17 âm tiết, 0% lặp). Giá: như Z.
6. **Không gắn khái niệm cho N, M, don_vi, cum_so_sanh, T, dinh_nghia.** Số và toán tử do máy xử lý ở 1.8; dinh_nghia là chữ định nghĩa của thuat_ngu, không là khái niệm. Giá: T và dinh_nghia chưa vào KB lần đầu.
7. **Chuẩn hoá mặt chữ:** NFC, chữ thường, bỏ dấu câu, và bỏ ở HAI ĐẦU các chữ mà mẫu câu của 1.6 đã mang sẵn: đầu `phải`, `được`, `và`, `hoặc` (cộng `khi`, `nếu` với ô điều kiện); cuối `thì`, `phải`, `và`, `hoặc`. Chọn theo số đo trên BLLĐ (chữ đầu: `phải` 115, `được` 81, `khi` 56; chữ cuối: `thì` 66, trên 1.499 khoảng); đây là vá cho ranh giới khoảng của 1.6: ví dụ trong prompt 1.6 bỏ các chữ này RA NGOÀI khoảng (ví dụ 1: Y bắt đầu sau "phải"), nhưng mô hình vẫn đưa vào khoảng ở khoảng 8% khoảng (ghi `SO_LOI.md` L-022); sửa gốc ở đợt chỉnh cuối. Giá: danh sách chọn tay; "trong", "các" giữ nguyên.
7b. **Ô thuật ngữ bỏ thêm chữ `là` ở cuối** [THÊM 11, 01/12]: 11/110 mã nền kết thúc bằng "là" (nguồn là ô thuật ngữ của Q8), 8 mã nằm cạnh bản không có "là". Chỉ áp cho loại thuat_ngu.
7c. **Khoảng cùng (chữ chuẩn hoá, loại) trong một đơn vị hỏi LLM một lần** [THÊM 12, 01/12]: câu trả lời chép cho mọi khoảng cùng chữ; D31 gửi 7 cụm chỉ có 4 chữ khác nhau.
8. **Mỗi lời gọi một đơn vị 1.6, tối đa 8 khoảng cần chọn** (nhiều hơn thì chia theo thứ tự khoảng).
9. **Văn bản hướng dẫn: mỗi văn bản một đợt (theo ngày hiệu lực)**; chỉ áp khi chạy văn bản hướng dẫn, sau BLLĐ (A80).
10. **Ngưỡng chia Chương theo Mục: 200 khoảng** (chủ đề tài chỉ nói "nếu chương quá bự"). Giá: nhiều đợt hơn (32 thay vì 17), mỗi đợt thấy ít khái niệm hơn ở đầu.

## Mục đích, đầu vào
**Mục đích:** gắn mỗi khoảng chữ do 1.6 chọn vào một khái niệm trong bộ chung của cả kho, để cùng một thứ ở nhiều Điều mang cùng một mã; 1.8 (lắp luật lệ) và 1.9 (biên dịch s(CASP)) dùng mã này.
**Đầu vào:** `data/processed/pattern_selection/pattern_selection_<doc>.jsonl` (1.6, chỉ dòng `ok`): `muc` (mẫu, khoảng âm tiết), `chu_o` (chữ từng khoảng). Chương của đơn vị: đi lên theo `parent` trong `parse_triples_<doc>.jsonl` tới nút `chuong` (qua Mục nếu có).

## Khoảng nào gắn khái niệm, loại theo TÊN Ô
| Ô | Loại |
|---|---|
| A | `chu_the` |
| D (Q10) | `doi_tuong` |
| X, Y của Q1, Q2, Q4, Q5 | `hanh_vi` |
| X của Q11, Q12 | `dai_luong` |
| Z, chi_khi (Z nguyên khối, A80); E (Q10) [THÊM 5] | `dieu_kien` |
| S (Q10) [THÊM 5] | `trang_thai` |
| thuat_ngu (Q8) | `thuat_ngu` |
| mọi khoảng của `khac` (A80) | `cum_khac` |

## Mã khái niệm (A80: máy sinh từ mặt chữ)
`id = <mặt chữ chuẩn hoá>` (tiếng Việt có dấu, không dịch). Cùng mặt chữ chuẩn hoá = cùng khái niệm, mọi loại: khái niệm định nghĩa ở Q8 (D3) nối được với chủ thể và hành vi dùng cùng chữ. Dạng s(CASP) nhận được quyết ở thẻ 1.9.

## Ai làm gì
1. **Máy:** mặt chữ chuẩn hoá trùng khái niệm đã chốt thì gắn luôn (`cach = exact`) [THÊM 1].
2. **Máy, ứng viên** [THÊM 3]: với khoảng chưa khớp, lấy ứng viên từ các khái niệm chốt SAU đợt trước (IDF cũng chỉ tính từ đó). Không có ứng viên: tự là khái niệm mới, không gọi LLM [THÊM 2].
3. **LLM:** mỗi lời gọi một đơn vị; mỗi khoảng có ứng viên: chọn số thứ tự ứng viên đúng nghĩa hoặc `0` (mới). Đầu ra chỉ một dòng `{"chon":[...]}`.
4. **Máy:** `0` hay không ứng viên thì khái niệm mới nhận mã từ mặt chữ (`cach = moi`); cuối đợt gộp trùng mã.

## Chạy theo đợt (A80, và chủ đề tài 01/12 "đồng ý chia theo mục nếu chương quá bự")
Đợt mặc định = một Chương của BLLĐ (17 Chương, số có sẵn trong dữ liệu). **Chương có hơn 200 khoảng chữ cần gắn VÀ có Mục thì mỗi Mục một đợt** [THÊM 10: ngưỡng 200 do agent chọn]; Điều nằm ngoài mọi Mục của Chương đó (nếu có) thành đợt riêng. Đo trên BLLĐ (01/12, 1.508 khoảng + `khac`): bị chia là Chương III (583 khoảng, 5 Mục), V (273, 3 Mục), XI (224, 6 Mục), XIV (357, 5 Mục); Chương VII (158) và VIII (164) có Mục nhưng dưới ngưỡng nên giữ; 13 Chương còn lại không có Mục. **Tổng 32 đợt** (19 đợt từ bốn Chương bị chia + 13 Chương giữ nguyên). Trong đợt mọi lời gọi chạy song song, cùng nhìn bộ khái niệm chốt SAU đợt trước; khái niệm sinh cùng đợt không thấy nhau nhưng trùng mặt chữ thì trùng mã.

## Sổ chung nằm ở đâu, vào prompt thế nào
Sổ chung KHÔNG nằm trong prompt. Nó là các dòng `khai_niem` khác nhau của file đầu ra và một file cache vector, đọc bởi MÁY ở đầu mỗi đợt. Prompt chỉ nhận tối đa 15 ứng viên mỗi khoảng, nên kích thước prompt không tăng theo số khái niệm (BLLĐ khoảng 1.800, thêm văn bản hướng dẫn có thể mười nghìn); thứ tăng là việc tính cosine của máy (tiền lệ: 32 giây cho 2.441 chữ bằng Python thuần).

## Đầu ra (mỗi trường có bước dùng)
Một file `data/processed/concept_selection/links_<doc>.jsonl`, mỗi dòng một khoảng, ba trường:
- `vi_tri`: địa chỉ của khoảng trong đầu ra 1.6, dạng `BLLD_45-2019.D100.K1#0.A.0` = đơn vị `#` số thứ tự mục mẫu `.` ô `.` số thứ tự khoảng trong ô. **Dùng:** 1.8 lắp luật lệ từ mục mẫu của 1.6, cần biết "A của mục này là khái niệm nào" nên phải khớp đúng khoảng. Một đơn vị có thể mang nhiều mục (Q1 và Q2) và một ô có nhiều khoảng, nên không bỏ được địa chỉ. Với mục `khac` (không có ô, chỉ có `khoang`) dạng là `...#<mục>.khoang.<k>`.
- `khai_niem`: mã khái niệm. **Dùng:** 1.8, 1.9.
- `cach`: `exact | llm | moi`. **Dùng:** chỉ cho số đo (tỉ lệ dùng lại) và kiểm; 1.8 không đọc.

KHÔNG có: `dot` (suy được từ Chương của đơn vị), danh bạ `concepts.jsonl` (suy được từ `khai_niem` khác nhau; `mat_chu`, `don_vi_dau`, `loai` suy được từ `vi_tri` và 1.6), vì chưa bước sau nào có thẻ dùng riêng chúng. Thêm khi một thẻ bước sau cần.
Cache vector: `data/llm_cache/embeddings/text-embedding-3-small-256.json.gz` (theo chữ chuẩn hoá; chạy lại là đọc cache, không gọi mạng).

### Ví dụ thật: `BLLD_45-2019.D100.K1` (Chương VI)
1.6 cho khoảng A = "người sử dụng lao động là chủ chính phải". Sau chuẩn hoá thành "người sử dụng lao động là chủ chính", ứng viên có "người sử dụng lao động"; nếu LLM chọn nó thì dòng ghi là
`{"vi_tri":"BLLD_45-2019.D100.K1#0.A.0","khai_niem":"người sử dụng lao động","cach":"llm"}`; nếu chọn `0` thì `khai_niem` là "người sử dụng lao động là chủ chính", `cach` là `moi`.

## Cổng (chỉ hình dạng, chưa kiểm nghĩa)
Mỗi khoảng cần chọn có đúng một câu trả lời, số trong 0 đến số ứng viên của khoảng. Trượt cổng thì cô lập đơn vị (các khoảng của nó không có khái niệm; 1.8 cô lập luật lệ phụ thuộc), ghi lý do. Luật dừng (AGENT_RULES 10): trượt cổng hơn 20%, cụt hơn 10%, tuyến lỗi quá 2 lần liền.

## Cỡ lời gọi
Chữ đơn vị ≤ 400 âm tiết, ≤ 8 khoảng, ≤ 15 ứng viên mỗi khoảng; trần đầu vào dự kiến 6.000 token [ước, CHƯA ĐO; đo ở lần thử 5 đơn vị], vượt thì chia lời gọi theo thứ tự khoảng, không đợi lỗi. Đầu ra ≤ 1.000 token. Số lời gọi: [CHƯA ĐO]. Vì sàn embedding 0,5 thấp hơn điểm của các cặp rác (0,54 đến 0,63), gần như mọi khoảng chưa khớp đều có ứng viên, nên [THÊM 2] (không ứng viên thì không gọi) thực tế chỉ áp ở đợt đầu: gần như mọi đơn vị còn khoảng chưa khớp đều gọi LLM, cận trên khoảng 700 lời gọi trên BLLĐ (mô phỏng), khoảng 100 nghìn VND theo giá một lượt 1.6 (158 VND) [ước, chưa đo].

## Thử trước khi chạy cả BLLĐ (AGENT_RULES 4.10)
Thử 5 đơn vị chọn theo đặc điểm máy: một đơn vị nhiều chủ thể A, một Q8 định nghĩa, một `khac`, một có Z dài, một câu dẫn có đơn vị con. In trace; chủ đề tài đọc, đồng ý rồi mới chạy 17 đợt. Vì đợt đầu rỗng, thử trên bộ khái niệm dựng từ Chương I và II cho có ứng viên thật.

## Số đo (ghi trước khi chạy)
Số khoảng theo `cach`; số khái niệm; tỉ lệ khoảng dùng lại khái niệm có sẵn; số khái niệm chỉ dùng một lần theo loại; số token vào mỗi lời gọi (tối đa, trung vị); tỉ lệ trượt cổng, cụt. Không có luật "đạt", chỉ báo số (như QD-017).

## Rủi ro đã biết, không làm
- **Rủi ro:** (1) phân mảnh: một việc viết nhiều cách ra nhiều khái niệm (bước đặt tên vị từ cũ tái dùng 3 đến 12%); LLM chỉ chọn trong danh sách đóng, độ phủ ứng viên chưa đo; (2) Z và E nguyên khối: gần như mỗi khái niệm dùng một lần; (3) 8, 15, 0,4, 0,5 và danh sách chữ bỏ là số chọn tay; (4) khớp nguyên chữ gộp hai nghĩa của cùng một chữ; (5) 1.7 chỉ nhìn chữ khoảng và chữ đơn vị; (6) **[ĐỀ XUẤT] cập nhật:** vì chạy theo đợt, đổi một đơn vị ở Chương I đổi ảnh chụp bộ khái niệm của mọi đợt sau, nên sửa BLLĐ có thể kéo theo trích lại hàng loạt ở 2.6; ghi cho thẻ 2.6; (7) embedding là dịch vụ ngoài: đổi model là đổi ứng viên (ghi model và số chiều vào tên file cache).
- **Không làm:** tách Z thành điều kiện nhỏ, khái niệm cho T và dinh_nghia, ứng viên từ quan hệ giữa đơn vị, đặt tên bằng LLM, dịch sang tiếng Anh, gộp tự động theo độ giống, chạy văn bản hướng dẫn (sau khi dựng KB trên BLLĐ, A80), sửa prompt 1.6 hay `QUY_UOC.md`.

## Số liệu (mô phỏng và đo trên BLLĐ, không LLM, 01/12; chỉ để tham khảo)
- Mô phỏng theo đợt, 1.508 khoảng (ô A, D, X, Y, Z, chi_khi, E, S, thuat_ngu, X của Q11; không có `khac`; IDF chỉ từ ảnh chụp trước mỗi đợt): khớp nguyên chữ 278 (18%); còn lại có ứng viên theo cosine TF-IDF từ 0,3: 682, từ 0,4: 442, từ 0,5: 276.
- 8 cặp lấy tay, độ trùng đơn / cosine TF-IDF / cosine embedding (embedding đo 01/12 trên 7 cặp): "người sử dụng lao động là chủ chính" ~ "người sử dụng lao động" 0,62 / 0,46 / 0,86; "người lao động" ~ "người sử dụng lao động" (hai vai ngược nhau) 0,60 / 0,33 / 0,79; "sa thải" ~ "bị xử lý kỷ luật sa thải" (cùng nghĩa) — / — / 0,62; "phải có mặt tại nơi làm việc" ~ "có việc làm" (rác) 0,43 / 0,10 / 0,54; "đơn phương chấm dứt hợp đồng lao động" ~ "thỏa ước lao động tập thể" (không liên quan) — / — / 0,57.
- Đọc: cosine TF-IDF tách được cặp vai ngược và rác nhưng không thấy khác chữ cùng nghĩa; cosine embedding thấy được cùng nghĩa khác chữ nhưng cặp cùng nghĩa (0,62) ngang cặp không liên quan (0,57 đến 0,63) và cặp vai ngược (0,79) còn cao hơn: không có ngưỡng nào tách đúng, nên dùng để XẾP HẠNG ứng viên và để LLM quyết. Chỉ 7 đến 8 cặp, chưa đủ để chốt các ngưỡng.
- Khoảng chữ ở hai đầu của 1.499 khoảng ô: đầu `người` 290, `phải` 115, `được` 81, `khi` 56, `trong` 55; cuối `động` 457, `thì` 66, `việc` 58, `này` 44. `khac`: 893 khoảng, 21 chỉ gồm số và đơn vị (không có luật riêng cho chúng).

## Thẻ bản sửa 1.7: lọc gộp sau khi chạy (ĐÃ DUYỆT 01/12, mã đã viết và chạy, ĐÓNG BĂNG; số đo thật ở `docs/decisions.md` A80, bullet cuối)

Nguồn: `docs/decisions.md` A80, hai bullet cuối ("Nhãn 48 dòng đã chốt" và "Chính sách sửa 1.7: phương án 3, lọc sau", lời chủ đề tài 01/12 "chọn 3, lọc sau, soạn thẻ đi"). Phương án 3 = bác gộp LLM nhóm C (không bao nhau) và nhóm A có chữ thừa là chữ có nội dung; giữ nhóm B và nhóm A có chữ thừa toàn chữ chức năng.

### [THÊM] (agent tự thêm; mặc định LÀ CÓ, chủ đề tài gạch bỏ được từng mục)
1. **Danh sách cụm chữ chức năng, 11 cụm:** `trường hợp`, `thi hành`, `đối với`, `từ`, `quyền`, `khi`, `có`, `là`, `do`, `bị`, `theo`. Đây là phán đoán của agent, có tham khảo chữ thừa của các dòng nhóm A trong 48 dòng: lấy chữ thừa của #01, 03-12 (nhãn Đ) và `thi hành` của #13 (Đ); cố ý KHÔNG lấy "điều kiện" của #21 và "nơi" của #22 (hai dòng nhãn Đ nên bị bác, tính vào "mất Đ"). Danh sách cũ `FUNC` bỏ "tổ chức", "thực hiện", "sử dụng" (chữ có nội dung) và "tiến hành", "ngày", "việc"... (chưa ai gán nhãn; "tiến hành" có 2 ca nhóm A, thêm vào nếu chủ đề tài muốn). Giá: danh sách, nhãn Đ/S (do agent đề xuất, chủ đề tài nhận hết) và phép kiểm 42/48 dưới đây cùng từ MỘT người đọc (agent) và danh sách chọn sau khi thấy 48 dòng, nên 42/48 KHÔNG phải kiểm độc lập; chỉ 23 lần gộp (khoảng) ngoài `cum_khac` nhờ danh sách này mà được giữ.
2. **`cum_khac` không bị lọc** (A71/A80: nó chỉ dùng cho nhận diện ở bước hỏi đáp, gộp sai ở đó ít hại hơn). Giá: 154 lần gộp LLM của `cum_khac` (83 nhóm A, 61 C, 10 B) giữ nguyên và CHƯA đo đúng sai (mẫu nhãn bỏ `cum_khac`).
3. **Hình chữ tính theo ranh giới từ** (cùng cách đã dùng để chia nhóm mẫu 48 dòng), không phải chuỗi con (cách chuỗi con ra 228 ca nhóm A so với 203 ở lần rà trước, cả hai gồm `cum_khac`). Giá: một vài ca ranh giới từ coi là C có thể coi là A theo chuỗi con.
4. **Hậu tố K (đích khác loại ô) không tham gia quyết định**: phương án 3 giữ/bác theo nhóm A/B/C bất kể K (đúng như bảng phương án đã báo).
5. **Giá trị mới `cach = loc`** cho lần gộp LLM bị máy bác; trường `khai_niem` của dòng đó là chữ chuẩn hoá của chính khoảng (như `moi`). Giá: một giá trị mới ở trường mà 1.8 không đọc (chỉ số đo đọc).
6. **Hàm phân nhóm hình chữ chuyển vào `src/concept_selection.py` (một chỗ duy nhất)**; `utils/concept_selection_review.py` import lại và bỏ `FUNC` cũ. Giá: `cham` đọc nhóm từ tiêu đề file nên nhãn đã chốt không đổi; KHÔNG chạy lại `mau` (nhóm cũ dùng `FUNC` cũ).

### Khuôn thẻ
- **Bước:** bản sửa 1.7, lọc gộp sau khi chạy (không phải bước mới; tên đặt cho thẻ này, [THÊM]; chạy trong `concept_selection.py chay`).
- **Mục đích:** bỏ các lần gộp bằng LLM mà hình chữ cho thấy gần như chắc là gộp sai (trên nhãn đã chốt: nhóm C và CK đúng 1 trên 12 dòng, nhóm A_nd và A_ndK đúng 3 trên 12), để chữ đó thành khái niệm riêng thay vì bị áp nhầm luật của khái niệm khác.
- **Đầu vào:** `links` (`{vi_tri: (mã, cách, loại)}`) và các khoảng (`Span.norm`, `Span.loai`) của mọi đợt, sau `apply_results`, trước `write_outputs`. Không đọc thêm file nào.
- **Đầu ra:** vẫn `data/processed/concept_selection/links_<doc>.jsonl`, ba trường `vi_tri`, `khai_niem`, `cach`. `cach` thêm giá trị `loc`. Số khái niệm, báo cáo "gộp bằng LLM" và các số đo tính lại từ links đã lọc (không dùng `registry` cũ). 1.8 và 1.9 dùng `vi_tri` và `khai_niem` như cũ.
- **Ai làm:** máy, không LLM, không mạng; chạy sau mọi đợt nên replay vẫn trúng cache (lời nhắc `chon-khai-niem-2` không đổi, khoá cache không đổi, KHÔNG nâng `PROMPT_VERSION`).
- **Luật quyết định (cho mỗi dòng `cach = llm` có loại khác `cum_khac`)**, với `p` = chữ chuẩn hoá của khoảng, `t` = mã đích:
  1. `t` nằm trọn (ranh giới từ) trong `p` và `p` dài hơn: phần chữ thừa trước `t` và phần chữ thừa sau `t` mỗi phần PHẢI tự ghép trọn được bằng các cụm chức năng ở [THÊM 1] (không ghép chung hai phần, để "đối" ở một bên và "với" ở bên kia không thành "đối với") thì **giữ**, ngược lại **bác**.
  2. `p` nằm trọn trong `t` và `t` dài hơn: **giữ**.
  3. Còn lại: **bác**.
  Bác = `khai_niem` thành `p`, `cach` thành `loc`.
- **Cổng (chỉ hình dạng, không kiểm nghĩa):** số dòng và tập `vi_tri` không đổi; mọi dòng `loc` có `khai_niem` bằng chữ chuẩn hoá của khoảng; không dòng `exact`/`moi` bị đổi; chạy hai lần cho cùng kết quả; `cum_khac` không có dòng `loc`.
- **Khi trượt:** mã dừng báo, không ghi đè links cũ.
- **Số đo (ghi trước khi chạy; không có ngưỡng "đạt"):** số lần gộp giữ/bác theo nhóm (A chức năng, A nội dung, B, C); `cach` trước và sau; số khái niệm và số khái niệm ở ≥ 2 Điều (lệnh `concept_selection_review.py do`) trước và sau; số chữ bị gắn vào hơn một khái niệm sau lọc; đối chiếu với 48 dòng đã nhãn (đã giữ Đ, đã bác S, đã mất Đ, đã lọt S). Báo thêm vào báo cáo `concept_selection_report_<doc>.txt`.
- **Số dự kiến (chạy khô trên links BLLĐ có sẵn, 01/12, không ghi file; đơn vị là LẦN GỘP = khoảng):** trong 471 lần gộp LLM: 154 `cum_khac` không động tới; 317 còn lại giữ 59 (23 nhóm A chức năng, 36 nhóm B), bác 258 (97 nhóm A nội dung, 161 nhóm C). Lần chạy khô ghép chung hai phần chữ thừa (khác luật tách hai phần ở trên): số thật sau khi viết mã có thể lệch vài ca và sẽ thay các số này. Trên 48 dòng đã nhãn (đơn vị là CẶP duy nhất): giữ 21 Đ, bác 21 S, mất 3 Đ (#21, #22, #42), lọt 3 S (#25, #31, #33, nhóm B và BK). Các số ước "43 cặp giữ, khoảng 8 sai, mất khoảng 32 đúng" ở báo cáo trước tính theo `FUNC` cũ, theo CẶP; số đo sau lọc thay chúng.
- **Kiểm thử (`tests/`):** ca hình chữ cố định rút từ 48 dòng (A chức năng giữ, A nội dung bác, B giữ, C bác, đích trùng chữ không đổi); tính chất của hậu kỳ (cổng ở trên) trên links nhỏ dựng tay; replay `chay` cho cùng kết quả hai lần.
- **Rủi ro đã biết:** (1) danh sách chức năng chọn tay sau khi thấy mẫu; (2) nhóm B giữ lại vẫn lọt S (3/6 dòng B và BK trên nhãn, khoảng 8 trên 43 cặp giữ theo ước lượng trước), nên bộ lọc giảm chứ không dứt gộp sai; (3) mất khoảng 32 gộp đúng ước lượng (ví dụ #42 "các bên" → "hai bên"), thành phân mảnh; (4) `cum_khac` chưa đo; (5) mỗi nhóm 6 dòng nên khoảng tin rộng; (6) bộ lọc chạy sau nên các đợt sau đã thấy ứng viên như cũ (đúng điều ta cần để replay trúng cache), nhưng mã của chữ bị bác không từng là ứng viên của đợt sau; nếu chạy live lại về sau thì bộ khái niệm nền khác, ghi nhận để so; (7) cùng một chữ gắn hai khái niệm (28 chữ trước lọc): luật quyết định theo từng cặp (chữ, đích) nên một cặp có thể giữ, một cặp bác, chữ đó còn hai mã; chỉ báo số, không xử lý.
- **Không làm:** gọi LLM; sửa prompt 1.6 hay 1.7, `QUY_UOC.md`, cổng 1.6; áp cho `cum_khac`; chạy lại `mau`; xử lý chữ gắn nhiều khái niệm; đổi ứng viên hay ngưỡng; chạy văn bản hướng dẫn. (Dòng "chạy 1.8 trước khi chủ đề tài đọc số sau lọc" trong bản nháp đã bỏ 01/12: chủ đề tài cho đóng băng và sang 1.8 nếu advisor đồng ý, advisor đồng ý.)

## Bản nháp prompt `chon-khai-niem-1` (chữ prompt do chủ đề tài duyệt; chưa có file prompt)
```
Bạn gắn các cụm chữ của một đơn vị luật tiếng Việt vào khái niệm đã có.

Đầu vào gồm chữ của đơn vị rồi một danh sách CỤM, mỗi cụm có các ỨNG VIÊN đánh số từ 1.
Với mỗi cụm, chọn số thứ tự của ứng viên mang ĐÚNG NGHĨA với cụm trong đơn vị này, hoặc 0 nếu không ứng viên nào đúng nghĩa.
Chỉ dựa vào chữ được đưa. Cùng chữ nhưng khác nghĩa thì chọn 0. Đừng chọn ứng viên chỉ vì chung vài chữ.

Đầu ra: chỉ một đối tượng JSON, không chữ nào khác: {"chon":[<số cho cụm 1>, <số cho cụm 2>, ...]}
Số phần tử đúng bằng số cụm.
```
Khuôn đầu vào (máy dựng): `[don_vi] <chữ>`, rồi mỗi cụm `[cum k, loai] <chữ cụm>` kèm các dòng `  1. <mặt chữ ứng viên>`.
