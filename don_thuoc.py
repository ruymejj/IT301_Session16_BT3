"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""
import re

# Mẫu một dòng thuốc: mã 2-8 chữ/số, chữ x, số lượng (chỉ chữ số ASCII)
ITEM_PATTERN = re.compile(r"([A-Za-z0-9]{2,8})\s+[xX]\s*([0-9]+)", re.ASCII)
# Mẫu số điện thoại: 10 chữ số, bắt đầu bằng 0
PHONE_PATTERN = re.compile(r"0[0-9]{9}", re.ASCII)


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def normalize_phone(phone_text):
    """Bỏ mọi khoảng trắng, kiểm tra 10 chữ số bắt đầu bằng 0; trả số điện thoại đã chuẩn hóa."""
    phone = "".join(phone_text.split())
    if not PHONE_PATTERN.fullmatch(phone):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    items = []
    seen = set()  # các mã thuốc đã gặp, để phát hiện thuốc lặp
    for part in text.split(","):
        part = part.strip()
        match = ITEM_PATTERN.fullmatch(part)
        if match is None or not 1 <= int(match.group(2)) <= 10:
            raise ValueError("Dòng thuốc sai dạng: " + part)
        code = match.group(1).upper()
        if code in seen:
            raise ValueError("Thuốc lặp trong đơn: " + code)
        seen.add(code)
        items.append((code, int(match.group(2))))
    return items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    # Kiểm tra xong toàn bộ dữ liệu rồi mới lấy mã đơn
    phone = normalize_phone(phone_text)
    items = parse_items(items_text)
    code = "DT%04d" % book["next"]
    book["next"] += 1
    book["orders"][code] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(code)
    return code


def orders_of(book, phone_text):
    """List mã đơn của khách theo thứ tự tạo."""
    phone = normalize_phone(phone_text)
    codes = book["by_phone"].get(phone)
    if not codes:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(codes)


def top_medicine(book, phone_text):
    """(mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau thì thuốc xuất hiện trước."""
    totals = {}  # dict giữ thứ tự chèn = thứ tự thuốc xuất hiện lần đầu
    for order_code in orders_of(book, phone_text):
        for medicine, quantity in book["orders"][order_code]["items"]:
            totals[medicine] = totals.get(medicine, 0) + quantity
    best = None
    for medicine, total in totals.items():
        if best is None or total > best[1]:  # chỉ thay khi lớn hơn hẳn nên hòa thì giữ thuốc trước
            best = (medicine, total)
    return best


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của đơn."""
    code = order_text.strip().upper()
    if code not in book["orders"]:
        raise ValueError("Không có đơn " + code)
    phone = book["orders"].pop(code)["phone"]
    codes = book["by_phone"][phone]
    codes.remove(code)
    if not codes:  # khách hết đơn thì xóa khỏi dict để tra cứu báo chưa có đơn
        del book["by_phone"][phone]
    return phone
