# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

Quy ước: SĐT được bỏ mọi khoảng trắng rồi kiểm tra `0` + 9 chữ số; mã đơn/mã thuốc viết hoa trước khi so sánh.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tạo đơn | SĐT (str), dòng thuốc (str, vd `PARA x2, VITC x1`) | `Đã tạo đơn DT0004.` | Bẫy 1: `Lỗi: Thuốc lặp trong đơn: PARA` (`PARA`, `para` là một). Bẫy 2: `Lỗi: Dòng thuốc sai dạng: <phần sai>` (thiếu `x`, SL 0 hoặc 11, mã dưới 2 ký tự, ký tự lạ, dòng rỗng giữa hai dấu phẩy). SĐT sai: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Bẫy 3: đơn lỗi không lấy mã, đơn sau vẫn là số liền sau. |
| 2.1 Tra: danh sách đơn | SĐT (str), chọn `1` | `Các đơn: DT0001, DT0003` (theo thứ tự tạo) | Bẫy 4: khách hết đơn hoặc chưa từng có: `Lỗi: Khách <số> chưa có đơn` |
| 2.2 Tra: thuốc nhiều nhất | SĐT (str), chọn `2` | `Mua nhiều nhất: VITC (4)`; hòa thì lấy thuốc xuất hiện trước | như trên |
| 2. Menu phụ sai | chọn khác 1, 2 | `Lựa chọn không hợp lệ.` | |
| 3. Hủy đơn | mã đơn (str, không phân biệt hoa thường) | `Đã hủy đơn của khách 0912345678.` | Bẫy 4: hủy lại đơn đã hủy / mã không tồn tại: `Lỗi: Không có đơn <MÃ>` |
| 4. Thoát | | `Đang lưu <n> đơn. Tạm biệt!` | |
| Menu chính sai | chọn khác 1-4 | | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |
| Bẫy 5: chuỗi nhà thuốc | 30.000 đơn, 3.000 khách, 3.000 lần tra | | Tra bằng `by_phone[phone]`, không duyệt `orders`; xong trong dưới 3 giây |

Mọi lỗi dữ liệu là `ValueError` do hàm nghiệp vụ ném; `main.py` bắt, in `Lỗi: <thông báo>` rồi quay lại menu, không dừng chương trình.

## 2. Luồng chương trình

```
main:
    book = make_book()
    lặp:
        in menu; đọc lựa chọn
        4 -> thoát vòng lặp, in "Đang lưu n đơn. Tạm biệt!"
        1 -> đọc SĐT, dòng thuốc -> add_order -> in "Đã tạo đơn <mã>."
        2 -> đọc SĐT, in menu phụ, đọc chọn:
                1 -> orders_of ; 2 -> top_medicine ; khác -> "Lựa chọn không hợp lệ."
        3 -> đọc mã đơn -> cancel_order -> in "Đã hủy đơn của khách <SĐT>."
        khác -> "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
        (ValueError ở bất kỳ nhánh nào -> in "Lỗi: <thông báo>", quay lại menu)

add_order(book, phone_text, items_text):
    phone = chuẩn hóa và kiểm tra SĐT            # lỗi -> ValueError, chưa đụng sổ
    items = parse_items(items_text)              # lỗi -> ValueError, chưa đụng sổ
    code = "DT%04d" % book["next"]; book["next"] += 1
    orders[code] = {phone, items}; by_phone.setdefault(phone, []).append(code)

parse_items(text):
    seen = set()
    với mỗi phần tách bởi ",": bỏ khoảng trắng đầu/cuối
        không khớp "MÃ(2-8 chữ/số) x SL" hoặc SL ngoài 1..10 -> "Dòng thuốc sai dạng: <phần>"
        MÃ viết hoa; MÃ đã có trong seen -> "Thuốc lặp trong đơn: <MÃ>"
        thêm vào seen và kết quả

orders_of:     phone -> by_phone.get(phone); rỗng/None -> "Khách <số> chưa có đơn"
top_medicine:  cộng SL theo thuốc trên các đơn của khách (dict giữ thứ tự xuất hiện),
               chọn tổng lớn nhất, chỉ thay khi lớn hơn hẳn nên hòa thì giữ thuốc trước
cancel_order:  mã không có trong orders -> "Không có đơn <MÃ>"
               xóa khỏi orders, xóa mã khỏi by_phone[phone]; list rỗng thì xóa khóa phone
```

## 3. Hai dict sau từng thao tác

Mỗi đơn lưu `{phone, items}`; viết tắt `P`=0912345678, `Q`=0987654321.

| Thao tác | orders | by_phone |
|---|---|---|
| `make_book()` (next = 4) | DT0001: P, [(PARA,2),(VITC,1)]; DT0002: Q, [(AMOX,1)]; DT0003: P, [(VITC,3)] | P: [DT0001, DT0003]; Q: [DT0002] |
| Tra P, chọn 1 | không đổi | không đổi, đọc `by_phone[P]` -> `DT0001, DT0003` |
| Tra P, chọn 2 | không đổi | không đổi; PARA 2, VITC 1+3=4 -> `VITC (4)` |
| Tạo đơn Q: `PARA x1, VITC x2, para x3` | không đổi (lỗi lặp PARA) | không đổi; next vẫn 4 |
| Tạo đơn Q: `AMOX 2` | không đổi (sai dạng) | không đổi; next vẫn 4 |
| Tạo đơn Q: `AMOX x2` (SĐT `0987 654 321`) | thêm DT0004: Q, [(AMOX,2)] | Q: [DT0002, DT0004]; next = 5 |
| Tra khách 0900000000 | không đổi | không đổi, không có khóa -> "chưa có đơn" |
| Hủy `dt0001` | còn DT0002, DT0003, DT0004 | P: [DT0003]; Q: [DT0002, DT0004] |
| Hủy `DT0009` | không đổi | không đổi -> "Không có đơn DT0009" |
| Tra P, chọn 1 | không đổi | -> `Các đơn: DT0003` |

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

**Vì sao tạo mã đơn sau khi kiểm tra xong.** Mã lấy từ `book["next"]`. Nếu lấy mã (hoặc tăng `next`) trước khi kiểm tra SĐT và dòng thuốc thì mỗi đơn lỗi làm mất một số, mã đơn bị nhảy (DT0004 lỗi thì đơn tiếp theo thành DT0005, sổ mất DT0004). Kiểm tra trước, chỉ khi cả SĐT lẫn dòng thuốc hợp lệ mới lấy mã và tăng `next`, nên đơn lỗi không để lại dấu vết trong sổ và mã luôn liên tục.

**Big-O.** Gọi N là tổng số đơn của cả chuỗi, k là số đơn của một khách.

| Cách | Tra đơn của một khách | 3.000 lần tra (N=30.000, k=10) |
|---|---|---|
| List các đơn, duyệt hết | O(N) mỗi lần (so SĐT từng đơn) | khoảng 3.000 x 30.000 = 90 triệu phép so sánh |
| Dict `by_phone[phone]` | O(1) tìm khóa + O(k) sao chép list kết quả | khoảng 3.000 x 10 = 30 nghìn thao tác |

Thêm đơn O(1) (`setdefault` + `append`). Hủy đơn O(k) do `list.remove` trên list của một khách, không phụ thuộc N. Thuốc mua nhiều nhất O(tổng số dòng thuốc của khách đó).
