# A07 — Hướng dẫn chạy & Giải trình

## Yêu cầu
- Python 3.10+
- `pandas` (cho Bài 1): `pip install pandas`

## Hướng dẫn chạy

### Bài 1
```bash
python src/bai_1.py
```
Xuất ra `output/clean.csv`, `output/excluded.csv`, và `output/summary.json` từ `db/orders.csv`.

### Bài 2 (`v1`)
Chạy với file JSON:
```bash
python src/starter.py db/sample_v1.json
```
Hoặc qua `stdin`:
```powershell
# Windows (PowerShell)
Get-Content db/sample_v1.json | python src/starter.py
```
```bash
# Linux / macOS
python3 src/starter.py < db/sample_v1.json
```

### Bài 3 (`v2`)
Chạy với file JSON:
```bash
python src/v2.py db/sample_v2.json
```
Hoặc qua `stdin`:
```powershell
# Windows (PowerShell)
Get-Content db/sample_v2.json | python src/v2.py
```
```bash
# Linux / macOS
python3 src/v2.py < db/sample_v2.json
```

### Kiểm thử
```bash
python -m unittest discover -s test -v
```
Truyền file JSON khác qua biến môi trường `TEST_INPUT_JSON`:
```powershell
# Windows (PowerShell)
$env:TEST_INPUT_JSON="db/sample_v1.json"; python -m unittest -v test/test_v1.py
```
```bash
# Linux / macOS
TEST_INPUT_JSON=db/sample_v1.json python3 -m unittest -v test/test_v1.py
```

---

## Giải trình
### Bài 1
- **Sai sót trong `report.txt`:** Báo cáo nháp đếm cả `50` dòng và cộng trực tiếp cột `amount` (`19,680,154 VND`), bỏ qua 5 lỗi (tổng `30` dòng bị loại):
  1. `DUPLICATE` (`5` dòng): tính lặp các `order_id` trùng (`O006`, `O030`, `O012`, `O001`, `O002`).
  2. `STATUS` (`22` dòng): cộng cả đơn `PENDING`, `CANCELLED`, `REFUNDED` thay vì chỉ `COMPLETED`.
  3. `MISSING_AMOUNT` (`1` dòng): `O012` (dòng 25) bị thiếu `amount`.
  4. `NEGATIVE_AMOUNT` (`1` dòng): `O018` (dòng 46) có `amount = -100`.
  5. `CURRENCY` (`1` dòng loại + `1` dòng sai quy đổi): cộng thẳng `200 EUR` (`O024`, không hỗ trợ) và cộng thẳng `27 USD` (`O006`) thay vì quy đổi `27 × 24,700 = 666,900 VND`.
- **Khách hàng doanh thu cao nhất:** `C02` với `2,790,000 VND` (trong tổng `8,956,900 VND` của `20` đơn hợp lệ).
- **Có xác định được lợi nhuận và phân bổ ngân sách không?** **Không.** Doanh thu không đồng nghĩa với lợi nhuận, và việc cấp toàn bộ ngân sách ưu đãi chỉ cho `C02` là thiếu cơ sở vì không biết biên lợi nhuận hay mức độ tăng trưởng/độ nhạy ưu đãi của từng nhóm khách.
- **Dữ liệu cần thêm:** Giá vốn, chi phí vận hành/giao hàng/cổng thanh toán, chi phí khuyến mãi/hoàn hủy trước đó, tổng ngân sách và dữ liệu phản ứng/tỷ lệ chuyển đổi của từng nhóm khách hàng khi nhận ưu đãi.
- **Cách đối chiếu kết quả:**
  - Tổng số dòng: `20` (`clean.csv`) + `30` (`excluded.csv`) = `50` dòng dữ liệu trong `orders.csv`.
  - Tổng doanh thu: `sum(clean.csv["revenue_vnd"]) == summary.json["revenue_vnd"] == sum(revenue_by_customer) == 8,956,900`.
  - Kiểm tra các dòng biên: `O030` (`0 VND`) được giữ; `O006` (`27 USD`) quy đổi thành `666,900`; `O012` dòng 25 ghi `MISSING_AMOUNT`, dòng 42 ghi `DUPLICATE` theo đúng thứ tự ưu tiên.

### Bài 3
*(Phần thay đổi so với `v1`)*
- Thêm trường bắt buộc `eligible` vào đầu vào và kiểm tra hợp lệ: phải là số nguyên (không nhận `bool`, chuỗi, `null`, số thập phân) thỏa `0 <= eligible <= subtotal`; sai trả về `{"id": ..., "error": "INVALID_INPUT"}`.
- Điều kiện (`> 540,000`) và mức giảm tự động (`10%` làm tròn xuống, tối đa `100,000`) dùng `eligible` thay cho `subtotal`.
- Điều kiện miễn phí giao hàng (`subtotal >= 1,110,000`) và công thức `total = subtotal - automatic_discount - voucher_discount + shipping` giữ nguyên theo `subtotal` đầy đủ.
- Khi `eligible == subtotal`, hành vi và kết quả của `v2.py` khớp hoàn toàn với `starter.py`.

---

## Kết quả chạy thực tế
- **Bài 1** (`python src/bai_1.py` → `output/summary.json`):
```json
{
  "valid_orders": 20,
  "revenue_vnd": 8956900,
  "revenue_by_customer": {
    "C01": 1890000,
    "C02": 2790000,
    "C03": 1000000,
    "C04": 640000,
    "C05": 1180000,
    "C06": 220000,
    "C07": 1236900
  }
}
```
- **Bài 2 & Bài 3** (`python src/starter.py db/sample_v1.json` & `python src/v2.py db/sample_v2.json`):
```json
[
  {"id": "S1", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30000},
  {"id": "S2", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 30001},
  {"id": "S3", "automatic_discount": 0, "voucher_discount": 0, "shipping": 30000, "total": 569999}
]
```
- **Kết quả test** (`python -m unittest discover -s test -v`):
```bash
test_cli_file_and_stdin (test_v1.TestBai2V1.test_cli_file_and_stdin) ... ok
test_process_orders_from_json (test_v1.TestBai2V1.test_process_orders_from_json) ... ok
test_cli_file_and_stdin (test_v2.TestBai3V2.test_cli_file_and_stdin) ... ok
test_process_orders_and_v1_parity (test_v2.TestBai3V2.test_process_orders_and_v1_parity) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.407s

OK
```

## Giả định / Giới hạn, Cách dùng AI & Kiểm tra
- **Giả định / Giới hạn:** `orders.csv` có tỷ giá cố định `1 USD = 24,700 VND`; `v2.py` dùng lại các hàm kiểm tra và tính toán từ `starter.py` nên cần đặt cùng thư mục; `test_v1.py` và `test_v2.py` mặc định chỉ đọc `sample_v1.json` và `sample_v2.json`.
- **Cách sử dụng AI:** Hỗ trợ viết code dựa trên khung ghi sẵn trong `bai_1.py`; tách hàm dùng chung giữa `starter.py` và `v2.py`, viết khung unit test và tóm tắt giải trình.
- **Cách kiểm tra kết quả:** Chạy trực tiếp `bai_1.py`, `starter.py`, `v2.py` (cả file và `stdin`), đối chiếu tổng số dòng/tổng doanh thu giữa `orders.csv`, `clean.csv`, `excluded.csv`, `summary.json`, và chạy bộ `unittest`.
