# Đọc mẫu gộp bước 1.7: 48 dòng để đánh nhãn

## Bối cảnh (1 phút)
- Bước 1.6 cắt từ mỗi Điều luật ra các cụm chữ gọi tên một thứ: ai, làm gì, khi nào.
- Cùng một thứ bị viết khác nhau ở nhiều Điều (*đình công*, *tiến hành đình công*, *tổ chức đình công*). Muốn nối luật ở Điều này với luật ở Điều khác thì hai cụm phải trỏ về **cùng một khái niệm**.
- Bước 1.7 gán mã khái niệm cho từng cụm. Chữ giống hệt thì máy tự gán cùng mã. Chữ khác nhau thì LLM chọn "cụm này cùng nghĩa với khái niệm đã có nào đó". **Mỗi dòng trong bảng dưới là một lần LLM đã chọn như vậy.**

## Cách đọc một dòng
- **Chữ trong luật**: cụm chữ lấy từ Điều/khoản ghi ở cột *Điều*.
- **Nhập vào khái niệm**: khái niệm đã có mà LLM gộp cụm đó vào.
- Cột *Loại ô* và *Loại của đích* chỉ là phụ chú, không cần đoán.

## Câu hỏi cho mỗi dòng
> Trong luật này, hai bên có phải **cùng một thứ** không, để một luật gắn với bên phải được áp cho bên trái?

Điền vào cột **Nhãn**:

| Nhãn | Nghĩa |
|---|---|
| **Đ** | Đúng: cùng một thứ, hoặc chỉ khác chữ thừa |
| **S** | Sai: bên trái hẹp hơn, rộng hơn hoặc khác nghĩa bên phải (gộp sẽ làm luật áp nhầm chỗ) |
| **?** | Không đủ thông tin để biết |

Ví dụ minh hoạ (agent tự đọc, **không phải nhãn đã chấm**, không nằm trong bảng):

| Chữ trong luật | Nhập vào khái niệm | Nhãn | Vì sao |
|---|---|---|---|
| tiến hành đình công | đình công | Đ | chỉ thừa chữ "tiến hành" |
| lao động nữ | người lao động | S | luật riêng cho lao động nữ sẽ bị áp cho mọi người lao động |
| thời gian làm việc để tính trợ cấp thôi việc | thời gian | S | quá rộng, mất nghĩa |

Chấm xong: lưu file, chạy `python -X utf8 -I utils/concept_selection_review.py cham <file này>` (hoặc đưa file cho agent). Tên nhóm (A_func, A_nd, B, C, hậu tố K) chỉ để gom thống kê, bỏ qua khi đọc.

## Nhóm A_func: khoảng = đích + chữ chức năng (quần thể 9 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 01 | Đ | D36.K2 | khi đơn phương chấm dứt hợp đồng lao động | **đơn phương chấm dứt hợp đồng lao động** | hanh_vi | hanh_vi |
| 02 | S | D71.K2 | tổ chức đình công | **đình công** | hanh_vi | cum_khac/hanh_vi/thuat_ngu |
| 03 | Đ | D139.K5 | người lao động là | **người lao động** | chu_the | chu_the/cum_khac/thuat_ngu |
| 04 | Đ | D201.K4 | do tổ chức đại diện người lao động | **tổ chức đại diện người lao động** | chu_the | chu_the/cum_khac |
| 05 | Đ | D36.K1 | quyền đơn phương chấm dứt hợp đồng lao động | **đơn phương chấm dứt hợp đồng lao động** | hanh_vi | hanh_vi |
| 06 | Đ | D36.K1 | do người sử dụng lao động | **người sử dụng lao động** | chu_the | chu_the/cum_khac/dieu_kien/doi_tuong/thuat_ngu |

## Nhóm A_funcK: khoảng = đích + chữ chức năng — đích khác loại ô với khoảng (quần thể 6 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 07 | Đ | D35.K2 | bị quấy rối tình dục tại nơi làm việc | **quấy rối tình dục tại nơi làm việc** | dieu_kien | hanh_vi/thuat_ngu |
| 08 | Đ | D36.K2 | đối với hợp đồng lao động không xác định thời hạn | **hợp đồng lao động không xác định thời hạn** | dieu_kien | thuat_ngu |
| 09 | Đ | D122.K1 | trường hợp là người chưa đủ 15 tuổi | **người chưa đủ 15 tuổi** | dieu_kien | cum_khac |
| 10 | Đ | D147.K1 | từ đủ 15 tuổi đến chưa đủ 18 tuổi | **đủ 15 tuổi đến chưa đủ 18 tuổi** | dieu_kien | cum_khac |
| 11 | Đ | D68.K1 | tổ chức đại diện người lao động tại cơ sở có | **tổ chức đại diện người lao động tại cơ sở** | chu_the | cum_khac/thuat_ngu |
| 12 | Đ | D137.K4 | theo hợp đồng lao động | **hợp đồng lao động** | dieu_kien | chu_the/doi_tuong/thuat_ngu |

## Nhóm A_nd: khoảng = đích + chữ có nội dung (quần thể 48 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 13 | Đ | D220.K1 | hết hiệu lực thi hành | **hết hiệu lực** | trang_thai | trang_thai |
| 14 | S | D73.K3 | tự chấm dứt hoạt động | **chấm dứt** | trang_thai | trang_thai |
| 15 | S | D138.K1 | quyền đơn phương chấm dứt hợp đồng lao động hoặc tạm hoãn thực hiện hợp đồng lao động | **quyền đơn phương chấm dứt hợp đồng lao động** | hanh_vi | hanh_vi |
| 16 | S | D150.K1 | người lao động việt nam | **người lao động** | chu_the | chu_the/cum_khac/thuat_ngu |
| 17 | S | D199.K1 | tổ chức đại diện người lao động là bên tranh chấp lao động tập thể | **tổ chức đại diện người lao động** | chu_the | chu_the/cum_khac |
| 18 | S | D138.K1 | trường hợp đơn phương chấm dứt hợp đồng lao động hoặc tạm hoãn thực hiện hợp đồng lao động | **đơn phương chấm dứt hợp đồng lao động** | hanh_vi | hanh_vi |

## Nhóm A_ndK: khoảng = đích + chữ có nội dung — đích khác loại ô với khoảng (quần thể 34 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 19 | S | D80.K2 | trường hợp thỏa ước lao động tập thể doanh nghiệp hết hiệu lực do người sử dụng lao động chấm dứt hoạt động | **hết hiệu lực** | dieu_kien | trang_thai |
| 20 | S | D203.K2 | chấm dứt đình công | **chấm dứt** | hanh_vi | trang_thai |
| 21 | Đ | D101.K1 | theo điều kiện do hai bên thỏa thuận | **do hai bên thỏa thuận** | dieu_kien | cum_khac |
| 22 | Đ | D93.K3 | nơi có tổ chức đại diện người lao động tại cơ sở khi | **tổ chức đại diện người lao động tại cơ sở** | dieu_kien | cum_khac/thuat_ngu |
| 23 | S | D195.K2 | tranh chấp lao động tập thể về lợi ích | **tranh chấp lao động tập thể** | chu_the | thuat_ngu |
| 24 | S | D137.K4 | thời gian nghỉ | **thời gian** | chu_the | dai_luong |

## Nhóm B: khoảng nằm trong đích dài hơn (quần thể 16 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 25 | S | D191.K2 | giải quyết thông qua thủ tục hòa giải của hòa giải viên lao động | **giải quyết thông qua thủ tục hòa giải của hòa giải viên lao động trước khi yêu cầu hội đồng trọng tài lao động hoặc tòa án giải quyết** | hanh_vi | hanh_vi |
| 26 | Đ | D51.K2 | đồng lao động | **hợp đồng lao động** | doi_tuong | chu_the/doi_tuong/thuat_ngu |
| 27 | Đ | D36.K2 | báo trước | **cần báo trước** | hanh_vi | hanh_vi |
| 28 | Đ | D192.K2 | một trong các phương thức sau để giải quyết tranh | **quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp** | hanh_vi | hanh_vi |
| 29 | Đ | D196.K3 | quyền lựa chọn một trong các phương thức sau để giải quyết tranh | **quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp** | hanh_vi | hanh_vi |
| 30 | Đ | D34.K4 | hợp đồng | **hợp đồng lao động** | doi_tuong | chu_the/doi_tuong/thuat_ngu |

## Nhóm BK: khoảng nằm trong đích dài hơn — đích khác loại ô với khoảng (quần thể 12 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 31 | S | D143.K3 | người | **người lao động** | dai_luong | chu_the/cum_khac/thuat_ngu |
| 32 | Đ | D138.K1 | lao động nữ mang thai | **người lao động nữ mang thai** | chu_the | cum_khac |
| 33 | S | D10.K1 | tự do lựa chọn việc làm | **tự do lựa chọn việc làm nơi làm việc nghề nghiệp học nghề nâng cao trình độ nghề nghiệp** | hanh_vi | cum_khac |
| 34 | Đ | D192.K2 | yêu cầu hội đồng trọng tài lao động giải quyết | **yêu cầu hội đồng trọng tài lao động giải quyết theo quy định tại điều 189 của bộ luật này** | hanh_vi | cum_khac |
| 35 | Đ | D172.K1 | thành lập | **thành lập theo quy định của pháp luật có** | hanh_vi | cum_khac |
| 36 | Đ | D122.K5 | xử lý kỷ luật lao động | **xử lý kỷ luật lao động đối với người lao động vi phạm kỷ luật lao động** | hanh_vi | cum_khac |

## Nhóm C: khác chữ, không bao nhau (quần thể 74 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 37 | S | D99.K1 | trả đủ tiền lương | **người sử dụng lao động trả lương** | hanh_vi | cum_khac/hanh_vi |
| 38 | S | D188.K7 | bên tranh chấp có | **các bên** | chu_the | chu_the |
| 39 | S | D97.K3 | trả lương theo thỏa thuận | **người sử dụng lao động trả lương** | hanh_vi | cum_khac/hanh_vi |
| 40 | S | D107.K3 | trong một số ngành nghề công việc hoặc trường hợp sau đây | **trong trường hợp sau đây** | dieu_kien | dieu_kien |
| 41 | S | D201.K4 | gây khó khăn cản trở hoặc can thiệp vào quá trình tổ chức đại diện người lao động tiến hành lấy ý kiến về đình công | **không được gây khó khăn cản trở hoặc can thiệp vào quá trình tổ chức đại diện người lao động thảo luận lấy ý kiến người lao động** | hanh_vi | hanh_vi |
| 42 | Đ | D79.K2 | các bên | **hai bên** | chu_the | chu_the |

## Nhóm CK: khác chữ, không bao nhau — đích khác loại ô với khoảng (quần thể 57 cặp)

| # | Nhãn | Điều | Chữ trong luật | Nhập vào khái niệm | Loại ô | Loại của đích |
|---|---|---|---|---|---|---|
| 43 | S | D51.K1 | tiến hành sửa đổi bổ sung phần của hợp đồng lao động bị tuyên bố vô hiệu để phù hợp với thỏa ước lao động tập thể hoặc pháp luật về lao động | **sửa đổi bổ sung một số điều khoản của hợp đồng lao động** | hanh_vi | cum_khac |
| 44 | S | D68.K3 | tự nguyện kết hợp với nhau để yêu cầu thương lượng tập thể | **yêu cầu tổ chức đại diện người lao động thương lượng với mục đích ký kết thỏa ước lao động tập thể** | hanh_vi | cum_khac |
| 45 | S | D137.K4 | trong thời gian nuôi con dưới 12 tháng tuổi | **người lao động đang nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi** | dieu_kien | cum_khac |
| 46 | S | D137.K1 | mang thai từ tháng thứ 07 hoặc từ tháng thứ 06 nếu làm việc ở vùng cao vùng sâu vùng xa biên giới hải đảo | **người lao động nữ mang thai** | dieu_kien | cum_khac |
| 47 | S | D201.K1 | lấy ý kiến của toàn thể người lao động hoặc thành viên ban lãnh đạo của các tổ chức đại diện người lao động tham gia thương lượng | **đối với thỏa ước lao động tập thể có nhiều doanh nghiệp đối tượng lấy ý kiến bao gồm toàn bộ người lao động tại các doanh nghiệp tham gia thương lượng hoặc toàn bộ thành viên ban lãnh đạo của các tổ chức đại diện người lao động tại các doanh nghiệp tham gia thương lượng** | hanh_vi | cum_khac |
| 48 | S | D50 | tòa án nhân dân | **tổ chức có tư cách pháp nhân** | chu_the | cum_khac |
