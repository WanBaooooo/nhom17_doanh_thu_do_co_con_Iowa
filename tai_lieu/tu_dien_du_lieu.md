# Từ điển dữ liệu — Dự án Phân tích Tiêu thụ Đồ uống có cồn Bang Iowa (Quý 4/2024)

Tài liệu mô tả cấu trúc, kiểu dữ liệu, ý nghĩa và đơn vị tính của hai nguồn dữ liệu thô đầu vào phục vụ quy trình nạp, làm sạch, hợp nhất và phân tích.

---

## 1. Bảng giao dịch bán lẻ đồ uống có cồn (`iowa_liquor_sales_2024_1261_rows/*.csv`)

* **Nguồn lưu trữ:** Thư mục `data/raw/iowa_liquor_sales_2024_1261_rows/` (gồm 5 tệp CSV chia nhỏ theo lô giao dịch năm 2024).
* **Phạm vi lọc đầu vào:** Chỉ giữ các giao dịch phát sinh trong **Quý 4/2024** (`2024-10-01` đến `2024-12-31`).

| Tên cột | Kiểu dữ liệu thô | Kiểu chuẩn sau xử lý | Đơn vị tính | Ý nghĩa & Vai trò trong phân tích | Lỗi thường gặp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `invoice_id` | `str` | `str` | Mã hóa đơn giao dịch duy nhất dùng để kiểm tra trùng lặp | Bắt buộc có; loại bỏ khoảng trắng thừa |
| `ordered_on` | `str` | `datetime` | Ngày (`YYYY-MM-DD`) | Ngày phát sinh đơn hàng, dùng để lọc dữ liệu Quý 4/2024 | Cần chuẩn hóa định dạng ngày hỗn hợp |
| `store_no` | `str` / `int` | `str` | Mã số hiệu cửa hàng bán lẻ tại bang Iowa | Giữ dạng chuỗi để tránh mất số `0` đầu |
| `store_name` | `str` | `str` | Tên thương mại của cửa hàng bán lẻ | Có thể chứa khoảng trắng thừa |
| `store_zip_code` | `str` / `int` | `str` | Mã vùng ZIP nơi đặt cửa hàng | Cần chuẩn hóa 5 chữ số |
| `county_fips_code` | `str` / `int` | `str` | Mã FIPS-Mã chuẩn liên bang định danh quận/hạt (khóa nối chính với bảng dân số) | Chuẩn hóa chuỗi 5 ký tự (ví dụ: `19153`) |
| `county_name` | `str` | `str` | Tên quận/hạt thuộc bang Iowa (ví dụ: `Polk`, `Johnson`) | Viết hoa/thường không đồng nhất (`POLK` vs `Polk`) |
| `category_name` | `str` | `str` | Tên nhóm/dòng sản phẩm đồ uống (44 danh mục gốc) | Cần gom về 5–6 nhóm sản phẩm lớn |
| `state_bottle_cost` | `float` / `str` | `float` | USD (`$`) | Giá nhập vào của bang cho mỗi chai đồ uống | Loại bỏ ký hiệu tiền tệ nếu có |
| `state_bottle_retail` | `float` / `str` | `float` | USD (`$`) | Giá bán lẻ niêm yết của bang cho mỗi chai | Dùng tính biên lợi nhuận gộp |
| `sales_bottles` | `int` / `float` | `int` |Số lượng chai được bán ra trong giao dịch | Loại bỏ giá trị âm hoặc bằng `0` |
| `sales_dollars` | `float` / `str` | `float` | USD (`$`) | Tổng doanh thu bán hàng của giao dịch | Biến mục tiêu chính để tổng hợp doanh thu |
| `sales_liters` | `float` / `str` | `float` | Lít (`L`) | Tổng thể tích đồ uống bán ra quy đổi sang lít | Dùng tính lượng tiêu thụ bình quân đầu người |

---

## 2. Bảng dân số theo quận/hạt (`county_population_in_iowa_by_year_707_rows.json`)

* **Nguồn lưu trữ:** Tệp `data/raw/county_population_in_iowa_by_year_707_rows.json`.
* **Phạm vi lọc đầu vào:** Lọc theo năm tham chiếu **`calendar_year == 2024`** để khớp với kỳ giao dịch năm 2024.

| Tên cột | Kiểu dữ liệu thô | Kiểu chuẩn sau xử lý | Đơn vị tính | Ý nghĩa & Vai trò trong phân tích | Lỗi thường gặp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `county_fips_code` | `str` / `int` | `str` | Mã FIPS | Mã định danh duy nhất của quận/hạt tại Iowa | Dùng làm khóa chính ghép với bảng giao dịch |
| `geographic_name` | `str` | `str` | Văn bản | Tên đầy đủ khu vực hành chính (ví dụ: `Polk County, Iowa`) | Cần tách bỏ hậu tố `County, Iowa` nếu đối chiếu theo tên |
| `calendar_year` | `int` / `str` | `int` | Năm | Năm thống kê dân số | Lọc giá trị `2024` |
| `population` | `int` / `str` | `int` | Người | Tổng dân số ước tính của quận/hạt trong năm tương ứng | Phải lớn hơn `0` để làm mẫu số tính bình quân đầu người |

---

## 3. Quy tắc liên kết giữa hai bảng

* **Khóa nối ưu tiên:** Ghép bảng giao dịch với bảng dân số thông qua mã **`county_fips_code`** (sau khi chuẩn hóa cùng kiểu chuỗi `str` và bỏ khoảng trắng).
* **Khóa nối dự phòng:** Trường hợp thiếu mã FIPS, chuẩn hóa `county_name` (bảng giao dịch) và phần tên quận trong `geographic_name` (bảng dân số) về chữ in hoa, loại bỏ hậu tố `"COUNTY"` và khoảng trắng thừa trước khi ghép.