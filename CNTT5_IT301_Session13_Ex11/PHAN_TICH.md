# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `shared_devices` | `logins`: iterable các cặp `(account, device)` (`str`); `limit`: `int` ($\ge 2$) | `dict[str, list[str]]` thiết bị $\rightarrow$ danh sách tài khoản duy nhất theo thứ tự gặp lần đầu, chỉ giữ thiết bị có `len >= limit` | `limit < 2` (hoặc `bool`): `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins` rỗng: `{}`; trùng/khác hoa-thường/khoảng trắng: gộp thành 1 |
| `suspicious_accounts` | `logins`: iterable các cặp `(account, device)`; `limit`: `int` ($\ge 2$) | `list[str]` tài khoản không trùng theo thứ tự xuất hiện trong `shared_devices` | `limit < 2`: `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins` rỗng hoặc không đạt ngưỡng: `[]`; tài khoản ở nhiều thiết bị: chỉ xuất hiện 1 lần |
| `alert_lines` | `logins`: iterable các cặp `(account, device)`; `limit`: `int` ($\ge 2$) | `list[str]` dạng `Thiết bị <DEV>: <k> tài khoản (<DS>)` | `limit < 2`: `ValueError("Ngưỡng phải từ 2 trở lên")`; không có thiết bị đáng ngờ / rỗng: `["Không có thiết bị đáng ngờ"]` |

## 2. Chạy tay shared_devices(logins, 3)

Nhật ký đầu vào:
`[("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"), ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]`

| Lượt | Cặp đã gặp (`seen_pairs`) | Tài khoản theo thiết bị (`device_accounts`) |
|---|---|---|
| 1. `("KH001", "dev-a1")` | `{("KH001", "DEV-A1")}` | `{"DEV-A1": ["KH001"]}` |
| 2. `("KH002", "DEV-B7")` | `..., ("KH002", "DEV-B7")` | `{"DEV-A1": ["KH001"], "DEV-B7": ["KH002"]}` |
| 3. `("KH003", "DEV-A1")` | `..., ("KH003", "DEV-A1")` | `{"DEV-A1": ["KH001", "KH003"], "DEV-B7": ["KH002"]}` |
| 4. `("KH001", "DEV-A1")` | Đã có $\rightarrow$ bỏ qua | Không đổi |
| 5. `("KH004", "DEV-A1 ")` | `..., ("KH004", "DEV-A1")` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002"]}` |
| 6. `("KH005", "DEV-C3")` | `..., ("KH005", "DEV-C3")` | `..., "DEV-C3": ["KH005"]` |
| 7. `("KH002", "DEV-C3")` | `..., ("KH002", "DEV-C3")` | `..., "DEV-C3": ["KH005", "KH002"]` |
| 8. `("kh006", "DEV-B7")` | `..., ("KH006", "DEV-B7")` | `..., "DEV-B7": ["KH002", "KH006"]` |
| 9. `("KH005", "DEV-B7")` | `..., ("KH005", "DEV-B7")` | `..., "DEV-B7": ["KH002", "KH006", "KH005"]` |

Lọc `len >= 3`: `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}`.

## 3. Khóa tuple và kiểm tra đăng nhập lại

- Dùng `set` chứa các cặp `(account, device)` đã chuẩn hóa để kiểm tra trùng trong thời gian trung bình $O(1)$.
- Khóa phải là `tuple` (immutable, hashable) chứ không thể là `list` (unhashable), vì `set` yêu cầu phần tử băm được để tính hash và so sánh khóa.

## 4. So sánh list và set các cặp

- **`account in accounts_of[device]` (duyệt `list`):** với thiết bị có $m$ tài khoản, mỗi lần kiểm tra tốn $O(m)$ (trường hợp xấu nhất quét hết danh sách). Nếu có nhiều lượt đăng nhập lặp lại trên cùng thiết bị, chi phí tích lũy tăng nhanh.
- **Tra trên `set` các cặp `(account, device)`:** mỗi lần kiểm tra và chèn tốn trung bình $O(1)$ (trường hợp xấu nhất hiếm gặp $O(n)$ khi đụng độ hash lớn). Với dữ liệu 400.000 lượt đăng nhập, cách dùng `set` giữ tổng thời gian xử lý tuyến tính (~2.27s trong lần đo thử).

## 5. Vị trí kiểm tra limit

Kiểm tra `limit` phải nằm ở đầu hàm (`_validate_limit(limit)`) để fail-fast: tránh duyệt qua toàn bộ `logins` (có thể lên tới 400.000 bản ghi) và cấp phát `set`/`dict` vô ích khi tham số đã không hợp lệ.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Kịch bản mẫu, `limit=3` | `{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}` | Khớp |
| `[("kh001", "dev-a1"), ("KH001", "DEV-A1 "), ("KH002", "DEV-A1")]`, `limit=2` | `{"DEV-A1": ["KH001", "KH002"]}` | Khớp |
| `[("KH001", "DEV-1"), ("KH002", "DEV-1"), ("KH001", "DEV-2"), ("KH003", "DEV-2")]`, `limit=2` | `suspicious_accounts`: `["KH001", "KH002", "KH003"]` | Khớp |
| Kịch bản mẫu, `limit=1` | `ValueError("Ngưỡng phải từ 2 trở lên")` | Khớp |
| Kịch bản mẫu, `limit=0` | `ValueError("Ngưỡng phải từ 2 trở lên")` | Khớp |
| `[]`, `limit=2` | `shared={}`, `susp=[]`, `alerts=["Không có thiết bị đáng ngờ"]` | Khớp |
| 400.000 lượt đăng nhập / 50.000 thiết bị, `limit=3` | Xong trong < 3s | ~2.270s (49.334 thiết bị đạt ngưỡng) |

## 7. Độ phức tạp

Gọi $N$ là số lượt đăng nhập, $D$ là số thiết bị khác nhau, $U$ là số cặp `(account, device)` duy nhất, $R$ là số tài khoản đáng ngờ.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `shared_devices` | $O(N)$ trung bình (duyệt 1 lượt, hash/lookup `set` và `dict` $O(1)$) | $O(U + D)$ cho `seen_pairs`, `device_accounts` và dict kết quả |
| `suspicious_accounts` | $O(N + R)$ trung bình | $O(U + D + R)$ cho `seen_accounts` và danh sách kết quả |
| `alert_lines` | $O(N + R)$ trung bình | $O(U + D + R)$ cho các dòng cảnh báo |
