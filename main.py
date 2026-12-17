"""Chương trình menu dòng lệnh đơn thuốc An Khang. Chạy: python main.py"""
from don_thuoc import make_book, add_order, orders_of, top_medicine, cancel_order


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AN KHANG - ĐƠN THUỐC =====")
    print("1. Tạo đơn")
    print("2. Tra cứu theo khách")
    print("3. Hủy đơn")
    print("4. Thoát")


def create_flow(book):
    """Chức năng 1: hỏi số điện thoại và dòng thuốc, tạo đơn."""
    phone_text = input("Số điện thoại: ")
    items_text = input("Thuốc: ")
    code = add_order(book, phone_text, items_text)
    print(f"Đã tạo đơn {code}.")


def lookup_flow(book):
    """Chức năng 2: menu phụ tra cứu theo khách."""
    phone_text = input("Số điện thoại: ")
    print("1. Danh sách đơn  2. Thuốc mua nhiều nhất")
    choice = input("Chọn: ").strip()
    if choice == "1":
        print("Các đơn: " + ", ".join(orders_of(book, phone_text)))
    elif choice == "2":
        medicine, total = top_medicine(book, phone_text)
        print(f"Mua nhiều nhất: {medicine} ({total})")
    else:
        print("Lựa chọn không hợp lệ.")


def cancel_flow(book):
    """Chức năng 3: hủy một đơn theo mã."""
    order_text = input("Mã đơn: ")
    phone = cancel_order(book, order_text)
    print(f"Đã hủy đơn của khách {phone}.")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    book = make_book()
    flows = {"1": create_flow, "2": lookup_flow, "3": cancel_flow}
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "4":
                break
            if choice in flows:
                flows[choice](book)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:  # lỗi dữ liệu: báo rồi quay lại menu
            print("Lỗi: " + str(error))
        except EOFError:  # hết dữ liệu nhập: thoát êm
            break
    print(f"Đang lưu {len(book['orders'])} đơn. Tạm biệt!")


if __name__ == "__main__":
    main()
