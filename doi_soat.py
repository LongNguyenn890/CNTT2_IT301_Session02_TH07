"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    
    code = code_text.strip().upper()
    
    if not (code.startswith("VP") and len(code) >= 6 and code[2:].isdigit()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    
    if any(tx[0] == code for tx in book):
        raise ValueError(f"Mã {code} đã có trong sổ")
    
    try:
        amount = int(amount_text.strip())
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương")

    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    
    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    return len(book), sum(tx[1] for tx in book)


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    mismatched = []

    for s_code, s_amount in system:
        found = False
        for b_code, b_amount in bank:
            if s_code == b_code:
                found = True
                if s_amount != b_amount:
                    mismatched.append((s_code, s_amount, b_amount))
                break
        if not found:
            only_system.append(s_code)

    for b_code, _ in bank:
        found = False
        for s_code, _ in system:
            if b_code == s_code:
                found = True
                break
        if not found:
            only_bank.append(b_code)

    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda item: item[0])
    return only_system, only_bank, mismatched


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    sys_map = {code: amount for code, amount in system}
    bank_map = {code: amount for code, amount in bank}

    only_system = sorted(code for code in sys_map if code not in bank_map)
    only_bank = sorted(code for code in bank_map if code not in sys_map)
    mismatched = sorted(
        (code, s_amount, bank_map[code])
        for code, s_amount in sys_map.items()
        if code in bank_map and s_amount != bank_map[code]
    )
    return only_system, only_bank, mismatched


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = (timeit.timeit(lambda: reconcile_v1(system, bank), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda: reconcile_v2(system, bank), number=number) / number) * 1000
        rows.append((n, ms_v1, ms_v2))
    return rows
