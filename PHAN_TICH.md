# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Tóm tắt hai sổ| Không có| Hệ thống: <n> giao dịch, tổng <tiền> Ngân hàng: <m> giao dịch, tổng <tiền>| Sổ rỗng: 0 giao dịch, tổng 0đ|
| Thêm giao dịch| Chọn sổ (str: 1/2), mã (str: VP + ≥4 chữ số), số tiền (int > 0)| Đã thêm <MÃ> <tiền>. Sổ có <n> giao dịch| - Mã sai: Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên <br> - Trùng mã: Lỗi: Mã <MÃ> đã có trong sổ <br> - Tiền sai: Lỗi: Số tiền phải là số nguyên dương <br> - Menu phụ sai: Lựa chọn không hợp lệ|
| Đối soát| Chọn giải pháp (str: 1/2)| 3 dòng xếp tăng dần theo mã (không đổi sổ)| - Nhóm rỗng: (không có) <br> - 1 hoặc 2 sổ rỗng / khác thứ tự: vẫn đối soát đúng. <br> - Menu phụ sai: Lựa chọn không hợp lệ|
| Đo so sánh| Không có| Bảng n | giải pháp 1 (ms) | giải pháp 2 (ms) kèm tỉ lệ tăng| Không có bẫy nhập liệu|
| Thoát & Menu| Menu chính (1–5), menu phụ (1–2)| 1–4 chạy chức năng; 5 in Đã lưu biên bản đối soát. Tạm biệt! và thoát.| - Menu chính sai: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5 <br> - Menu phụ sai: Lựa chọn không hợp lệ|

## 2. Luồng chương trình

1. Khởi tạo `system, bank = make_books()`.
2. Lặp vô hạn (`while True`): in menu chính, đọc lựa chọn:
   - `1`: Gọi `summary(system)`, `summary(bank)` và in tóm tắt.
   - `2`: Chọn sổ (`1`/`2`) → nhập mã, số tiền → gọi `add_tx(...)` (lỗi thì in `Lỗi: ...`, giữ nguyên sổ).
   - `3`: Chọn giải pháp (`1`/`2`) → gọi `reconcile_v1` hoặc `reconcile_v2` → in 3 nhóm bằng `print_result`.
   - `4`: Gọi `benchmark((1000, 2000, 4000))` và in bảng thời gian.
   - `5`: In lời chào tạm biệt và `break`.
   - Khác: Báo lỗi menu chính và hỏi lại.

## 3. Hai giải pháp đối soát

### Giải pháp 1 - Duyệt lồng nhau

- Ý tưởng: So từng giao dịch của system với cả bank để tìm mã thiếu ở ngân hàng hoặc lệch tiền; rồi so ngược bank với system để tìm mã thiếu ở hệ thống. Sắp xếp tăng dần 3 kết quả, không sửa 2 sổ gốc.

- Minh họa dữ liệu mẫu: Quét SAMPLE_SYSTEM trong SAMPLE_BANK → thấy VP1005 không có ở ngân hàng, VP1003 lệch tiền (89.000đ vs 98.000đ). Quét ngược SAMPLE_BANK → thấy VP1004 không có ở hệ thống.

- Mã giả:  
```text
  cho (code, s_amt) trong system:
      tìm code trong bank → không thấy: thêm only_sys; khác tiền: thêm diff
  cho (code, _) trong bank:
      không thấy trong system → thêm only_bank
  trả về (sorted(only_sys), sorted(only_bank), sorted(diff))
  ```

### Giải pháp 2 - Dùng bảng băm dict

- Ý tưởng: Chuyển 2 sổ thành sys_map, bank_map dạng {mã: số_tiền}. Tra cứu khóa trong dict tốn O(1) nên chỉ cần duyệt tuyến tính từng sổ 1 lượt, sau đó sắp xếp 3 danh sách kết quả. Không sửa 2 sổ gốc.

- Minh họa dự liệu mẫu: Tạo bank_map = {"VP1006": 1200000, "VP1001": 150000, "VP1003": 98000, "VP1004": 45000, "VP1002": 2300000}. Tra từng mã của SAMPLE_SYSTEM trong bank_map → VP1005 vào only_sys, VP1003 vào diff; tra bank_map trong sys_map → VP1004 vào only_bank

- Mã giả: 
```text
  sys_map = dict(system); bank_map = dict(bank)
  only_sys = sorted(c với c trong sys_map nếu c không trong bank_map)
  only_bank = sorted(c với c trong bank_map nếu c không trong sys_map)
  diff = sorted((c, sys_map[c], bank_map[c]) với c chung mà khác tiền)
  trả về (only_sys, only_bank, diff)
  ```


## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)`, `n` gấp đôi tăng ~4 lần.| `O(n + m + k log k)` (~`O(n)`), `n` gấp đôi tăng ~2 lần |
| Bộ nhớ phụ | `O(1)` (ngoài kết quả). | `O(n + m)` (cho 2 `dict`). |
| Độ dễ đọc | Dễ hiểu, trực tiếp. | Ngắn gọn, rõ ràng. |
| Dễ bảo trì | Dễ sửa nhưng chậm khi mở rộng. | Dễ bảo trì và mở rộng. |
| Phù hợp ngày sale | Không phù hợp (100.000 giao dịch quá giờ chốt sổ). | Rất phù hợp (100.000 giao dịch < 2 giây). |

Phiên bản Python, máy đo:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1000 | 17.2 | 1.0 |
| 2000 | 63.9 (x3.7) | 0.5 (x0.5) |
| 4000 | 225.2 (x3.5) | 0.9 (x1.9) |

Lựa chọn và lý do:
