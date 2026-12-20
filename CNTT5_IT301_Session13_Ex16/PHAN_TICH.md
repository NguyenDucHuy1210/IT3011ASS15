# PHÂN TÍCH BÀI TOÁN ĐIỂM ĐÁNH GIÁ TÀI XẾ

## 1. Input/Output

- `ratings`: danh sách bản ghi đánh giá. Dạng chuẩn là tuple/list `(mã_tài_xế, số_sao)`. Chương trình cũng hỗ trợ dict có `driver` hoặc `driver_id`, và `stars` hoặc `rating`.
- `drivers`: danh sách mã tài xế cần thống kê. Mã được bỏ khoảng trắng hai đầu và chuyển thành chữ hoa.
- `threshold`: ngưỡng trung bình để xét cảnh báo.

Một đánh giá hợp lệ cần có mã tài xế là chuỗi không rỗng và số sao là số nguyên trong đoạn [1, 5] (giá trị float như `4.5` bị loại). `0`, `6`, `4.5`, `"5"` và `True` đều bị bỏ qua. Hai hàm averages trả dict `mã: (trung bình, số đánh giá)`, theo thứ tự drivers. Không có đánh giá hợp lệ thì trả `(None, 0)`. Tài xế ngoài drivers không xuất hiện. `warning_lines` trả chuỗi cảnh báo theo thứ tự drivers, chỉ khi có ít nhất 3 đánh giá hợp lệ và trung bình nhỏ hơn threshold; nếu không có ai thì trả `Không có tài xế cần nhắc nhở`.

| Bẫy | Cách xử lý |
|---|---|
| Sao 0, 6, 4.5, "5" | Chỉ nhận số nguyên trong [1,5], bỏ bool, số lẻ thập phân và chuỗi |
| Chưa có đánh giá | `(None, 0)`, không chia 0 |
| Chỉ có 1–2 đánh giá thấp | Không cảnh báo do `count >= 3` |
| Mã khác kiểu chữ / tài xế ngoài danh sách | Chuẩn hóa `strip().upper()` và lọc bằng danh sách drivers |
| Dữ liệu lớn | warning_lines gọi giải pháp 2, O(n+k) trung bình |

## 2. Hai giải pháp

Ký hiệu n là số đánh giá, k là số tài xế.

### Giải pháp 1: quét ratings theo từng tài xế

Ý tưởng: chuẩn hóa danh sách đánh giá một lần, sau đó với mỗi tài xế duyệt toàn bộ danh sách để cộng những đánh giá thuộc tài xế đó. Cách làm dễ hiểu nhưng phải quét lặp lại danh sách.

Ví dụ: TX1001 có tổng 14 và 3 lượt nên trung bình 4.67; TX1002 có tổng 10 và 3 lượt nên 3.33; TX1003 có tổng 11 và 3 lượt nên 3.67; TX1004 không có đánh giá nên `(None, 0)`.

Mã giả:

```text
chuẩn hóa trước mọi đánh giá
result = dict rỗng
CHO MỖI tài xế:
    total = 0; count = 0
    CHO MỖI đánh giá đã chuẩn hóa:
        NẾU mã đánh giá bằng mã tài xế và hợp lệ:
            cộng sao vào total; tăng count
    NẾU count = 0: lưu (None, 0)
    NGƯỢC LẠI: lưu (round(total/count, 2), count)
TRẢ result
```

Độ phức tạp: O(n + k*n) thời gian, O(n+k) bộ nhớ phụ.

### Giải pháp 2: gom nhóm bằng dict trong một lượt

Ý tưởng: tạo set mã tài xế cần tính, duyệt ratings một lần và cập nhật tổng điểm/số lượng trong hai dict. Cuối cùng duyệt drivers để tạo kết quả đúng thứ tự.

Ví dụ sau khi duyệt: totals là TX1001=14, TX1002=10, TX1003=11; counts đều bằng 3. TX1004 không có khóa nên nhận `(None, 0)`.

Mã giả:

```text
chuẩn hóa drivers thành danh sách và set
totals = dict rỗng; counts = dict rỗng
CHO MỖI đánh giá:
    chuẩn hóa và kiểm tra đánh giá
    NẾU hợp lệ và mã nằm trong set:
        cộng sao vào totals[mã]
        tăng counts[mã]
CHO MỖI tài xế theo thứ tự drivers:
    nếu count = 0: lưu (None, 0)
    nếu không: lưu (round(total/count, 2), count)
TRẢ result
```

Độ phức tạp trung bình: O(n+k) thời gian, O(k) bộ nhớ phụ.

## 3. Chạy tay 12 đánh giá

Dữ liệu chạy tay:

| Bước | Bản ghi | Kết quả |
|---:|---|---|
| 1 | TX1001, 5 | Hợp lệ |
| 2 | TX1001, 5 | Hợp lệ |
| 3 | TX1001, 4 | Hợp lệ |
| 4 | TX1002, 3 | Hợp lệ |
| 5 | TX1002, 3 | Hợp lệ |
| 6 | TX1002, 4 | Hợp lệ |
| 7 | TX1003, 4 | Hợp lệ |
| 8 | TX1003, 4 | Hợp lệ |
| 9 | TX1003, 3 | Hợp lệ |
| 10 | TX9999, 5 | Ngoài danh sách |
| 11 | TX1004, 0 | Không hợp lệ |
| 12 | TX1004, "5" | Không hợp lệ |

### Giải pháp 1: trạng thái sau mỗi tài xế

| Sau tài xế | TX1001 (tổng, lượt) | TX1002 | TX1003 | TX1004 | Lượt quét ratings |
|---|---:|---:|---:|---:|---:|
| TX1001 | (14,3) | (0,0) | (0,0) | (0,0) | 1 |
| TX1002 | (14,3) | (10,3) | (0,0) | (0,0) | 2 |
| TX1003 | (14,3) | (10,3) | (11,3) | (0,0) | 3 |
| TX1004 | (14,3) | (10,3) | (11,3) | (0,0) | 4 |

Tổng cộng 4 lượt duyệt danh sách, tương đương 4 × 12 = 48 lần kiểm tra bản ghi.

### Giải pháp 2: trạng thái sau mỗi đánh giá

| Bước | Đánh giá vừa đọc | TX1001 | TX1002 | TX1003 | TX1004 |
|---:|---|---:|---:|---:|---:|
| 1 | TX1001=5 | (5,1) | (0,0) | (0,0) | (0,0) |
| 2 | TX1001=5 | (10,2) | (0,0) | (0,0) | (0,0) |
| 3 | TX1001=4 | (14,3) | (0,0) | (0,0) | (0,0) |
| 4 | TX1002=3 | (14,3) | (3,1) | (0,0) | (0,0) |
| 5 | TX1002=3 | (14,3) | (6,2) | (0,0) | (0,0) |
| 6 | TX1002=4 | (14,3) | (10,3) | (0,0) | (0,0) |
| 7 | TX1003=4 | (14,3) | (10,3) | (4,1) | (0,0) |
| 8 | TX1003=4 | (14,3) | (10,3) | (8,2) | (0,0) |
| 9 | TX1003=3 | (14,3) | (10,3) | (11,3) | (0,0) |
| 10 | TX9999=5 | (14,3) | (10,3) | (11,3) | (0,0) |
| 11 | TX1004=0 | (14,3) | (10,3) | (11,3) | (0,0) |
| 12 | TX1004="5" | (14,3) | (10,3) | (11,3) | (0,0) |

Giải pháp 2 duyệt ratings 1 lượt, tức 12 lần đọc bản ghi.

## 4. Đo timeit

Đo một lần gọi hàm với từng cỡ dữ liệu, mỗi n có k=n/10 tài xế. Thời gian thực tế phụ thuộc máy và phiên bản Python.

- Python: 3.13.5
- Máy đo: Linux-6.18.64-x86_64-with-glibc2.41
- Đơn vị: giây/lần gọi.

| n đánh giá | k tài xế | Giải pháp 1 (giây) | Giải pháp 2 (giây) |
|---:|---:|---:|---:|
| 10,000 | 1,000 | 0.2059 | 0.0072 |
| 20,000 | 2,000 | 0.7761 | 0.0094 |
| 40,000 | 4,000 | 3.0565 | 0.0189 |

### Đếm phép so sánh mã tài xế

Đếm theo mô hình thuật toán: giải pháp 1 so sánh mã mỗi đánh giá với từng tài xế (n×k); giải pháp 2 kiểm tra membership trong set một lần cho mỗi đánh giá (n). Đây là số phép kiểm tra logic, không phải số lệnh CPU.

| n | k | Giải pháp 1: so sánh | Giải pháp 2: membership |
|---:|---:|---:|---:|
| 10,000 | 1,000 | 10,000,000 | 10,000 |
| 20,000 | 2,000 | 40,000,000 | 20,000 |
| 40,000 | 4,000 | 160,000,000 | 40,000 |

## 5. Bảng so sánh 5 tiêu chí

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian Big-O | O(n+k*n) | O(n+k) trung bình |
| Bộ nhớ phụ Big-O | O(n+k) do chuẩn hóa ratings và kết quả | O(k) cho set, totals, counts và kết quả |
| Kết quả đo | Tăng nhanh khi k tăng vì lặp quét | Nhanh hơn do chỉ quét ratings một lần |
| Dễ đọc, bảo trì | Dễ hiểu với người mới, nhưng lặp thao tác | Cần hiểu dict/set, các bước rõ ràng và dễ mở rộng |
| Phù hợp bối cảnh | Dữ liệu nhỏ, dùng để đối chiếu | Phù hợp 200.000 đánh giá, 20.000 tài xế, mục tiêu 2 giây |

## 6. Lựa chọn

Chọn giải pháp 2 cho `warning_lines`. Với 200.000 đánh giá và 20.000 tài xế, giải pháp 1 có thể phải thực hiện khoảng 4 tỷ phép so sánh mã; giải pháp 2 chỉ duyệt ratings một lần và tra cứu set/dict trung bình O(1), nên có thời gian trung bình O(n+k). Giải pháp 1 vẫn được giữ lại để thể hiện cách làm thứ hai và so sánh kết quả trên dữ liệu ngẫu nhiên.

## 7. Chạy chương trình

```bash
python diem_danh_gia.py
pytest -q
```

Kết quả demo:

```text
{'TX1001': (4.67, 3), 'TX1002': (3.33, 3), 'TX1003': (3.67, 3), 'TX1004': (None, 0)}
TX1002: 3.33 sao (3 đánh giá) - cần nhắc nhở
TX1003: 3.67 sao (3 đánh giá) - cần nhắc nhở
True
```
