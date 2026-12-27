# Từ điển dữ liệu (Data Dictionary) - Nhóm 17

## 1. Nguồn 1: Giao dịch đồ uống có cồn bang Iowa năm 2024 (CSV - 23 cột)
Nguồn: *Iowa Liquor Sales, 2024* (Catalog Data.gov, giấy phép CC BY 4.0).

| STT | Tên cột | Kiểu dữ liệu (sau làm sạch, pandas 3.1.2) | Đơn vị | Miền giá trị / Mô tả | Ghi chú xử lý làm sạch |
| :-- | :--- | :--- | :--- | :--- | :--- |
| 1 | `invoice_id` | `str` | Không | Mã định danh hóa đơn (vd: `INV-...`, `RINV-...`) | Giữ nguyên; gắn cờ `tra_hang = True` khi bắt đầu bằng `RINV-` hoặc có ít nhất một cột sản lượng/doanh thu âm (xem ghi chú bên dưới). |
| 2 | `ordered_on` | `datetime64[us]` | Ngày | `2024-10-01` đến `2024-12-31` (Quý 4/2024) | Ép từ chuỗi sang kiểu `datetime64[us]` (mặc định trên pandas 3.1.2); lọc theo `[ngay_bat_dau, ngay_ket_thuc + 1 ngày)`. |
| 3 | `store_no` | `string` (nullable) | Không | Chuỗi số mã cửa hàng | Ép sang pandas nullable `string`, bỏ đuôi `.0`; dùng làm khóa điền bù địa lý theo mode tất định. |
| 4 | `store_name` | `string` (nullable) | Không | Tên cửa hàng bán lẻ | Chuẩn hóa chuỗi (xóa khoảng trắng thừa, viết hoa đồng nhất) và đồng bộ theo `store_no`; thiếu gán `"UNKNOWN"`. |
| 5 | `store_address` | `string` (nullable) | Không | Địa chỉ cửa hàng | Điền bù theo `store_no` (mode tất định), chuẩn hóa chuỗi; còn thiếu gán `"UNKNOWN"`. |
| 6 | `store_city` | `string` (nullable) | Không | Tên thành phố đặt cửa hàng | Điền bù theo `store_no` (mode tất định), chuẩn hóa chuỗi; còn thiếu gán `"UNKNOWN"`. |
| 7 | `store_zip_code` | `string` (nullable) | Không | Mã bưu chính 5 chữ số tại Iowa | Ép sang pandas nullable `string`, bỏ đuôi `.0`; điền bù theo `store_no`, còn thiếu gán `"UNKNOWN"`. |
| 8 | `county_fips_code` | `string` (nullable) | Không | Mã FIPS 5 chữ số của quận (vd: `19153`) | Ép sang pandas nullable `string`, bỏ `.0`, đệm đủ 5 chữ số (`zfill(5)`); điền bù theo `store_no`, dùng làm khóa ghép với bảng dân số. |
| 9 | `county_name` | `string` (nullable) | Không | Tên quận (99 quận tại bang Iowa) | Điền bù theo `store_no`, chuẩn hóa chuỗi viết hoa; còn thiếu gán `"UNKNOWN"`. |
| 10 | `category_code` | `string` (nullable) | Không | Mã danh mục sản phẩm | Ép sang pandas nullable `string`, bỏ đuôi `.0`. |
| 11 | `category_name` | `string` (nullable) | Không | Tên danh mục sản phẩm (44 danh mục) | Chuẩn hóa chuỗi, gom thành `nhom_san_pham` theo `cau_hinh.yaml`; thiếu gán `"UNKNOWN"`. |
| 12 | `vendor_number` | `string` (nullable) | Không | Mã nhà cung cấp | Ép sang pandas nullable `string`, bỏ đuôi `.0`. |
| 13 | `vendor_name` | `string` (nullable) | Không | Tên nhà cung cấp | Chuẩn hóa chuỗi và đồng bộ theo `vendor_number`; thiếu gán `"UNKNOWN"`. |
| 14 | `item_no` | `string` (nullable) | Không | Mã sản phẩm | Ép sang pandas nullable `string`, bỏ đuôi `.0`. |
| 15 | `im_desc` | `string` (nullable) | Không | Mô tả chi tiết tên sản phẩm | Chuẩn hóa chuỗi và đồng bộ theo `item_no`; thiếu gán `"UNKNOWN"`. |
| 16 | `pack` | `int64` | Chai/thùng | Số nguyên dương ($\ge 1$) | Số chai đóng gói trong mỗi thùng. |
| 17 | `bottle_volume_ml` | `int64` / `float64` | ml | Số dương ($> 0$) | Dung tích mỗi chai tính bằng mililít. |
| 18 | `state_bottle_cost` | *(Đã loại bỏ)* | USD | Rỗng 100% trong tập dữ liệu thô | Xóa bỏ ở bước `xu_ly_gia_tri_thieu()`. |
| 19 | `state_bottle_retail` | *(Đã loại bỏ)* | USD | Rỗng 100% trong tập dữ liệu thô | Xóa bỏ ở bước `xu_ly_gia_tri_thieu()`. |
| 20 | `sales_bottles` | `int64` | Chai | Số nguyên (có thể âm ở đơn trả hàng/điều chỉnh) | Giữ nguyên cả đơn âm để phản ánh doanh số ròng thực tế. |
| 21 | `sales_dollars` | `float64` | USD | Số thực (có thể âm ở đơn trả hàng/điều chỉnh) | Doanh thu giao dịch tính bằng đô la Mỹ. |
| 22 | `sales_liters` | `float64` | Lít | Số thực (có thể âm ở đơn trả hàng/điều chỉnh) | Tổng thể tích bán ra tính bằng lít. |
| 23 | `sales_gallons` | `float64` | Gallon | Số thực | Tính lại bằng `sales_liters * 0.264172052` theo `cau_hinh.yaml`. |

> **Ghi chú thực tế về đơn trả hàng / điều chỉnh (`RINV-` vs dấu âm):**
> Tiền tố `RINV-` không đồng nhất 100% với giá trị âm. Trong Quý 4/2024 có **772** dòng được gắn cờ `tra_hang = True`, gồm **768** dòng mang tiền tố `RINV-` (trong đó có **5** dòng `RINV-` mang giá trị dương, ví dụ `RINV-05472600031`) và **4** dòng `INV-` thường mang giá trị âm. Tính trên cả năm 2024 có **2.977** dòng `RINV-`, **2.983** dòng mang giá trị âm, **9** dòng `RINV-` dương và **15** dòng `INV-` âm. Do đó quy tắc gắn cờ `tra_hang = True` của dự án kết hợp cả hai điều kiện: `invoice_id` bắt đầu bằng `RINV-` **hoặc** `sales_bottles < 0` / `sales_dollars < 0` / `sales_liters < 0`.

---

## 2. Nguồn 2: Dân số theo quận bang Iowa theo năm (JSON - 4 cột)
Nguồn: *County Population in Iowa by Year* (Catalog Data.gov, giấy phép CC BY 4.0).

| STT | Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị / Mô tả | Ghi chú xử lý |
| :-- | :--- | :--- | :--- | :--- | :--- |
| 1 | `county_fips_code` | `string` (nullable) | Không | Mã FIPS 5 chữ số của 99 quận bang Iowa | Ép sang pandas nullable `string`, bỏ `.0`, đệm 5 chữ số; dùng làm khóa ghép `many_to_one` với bảng giao dịch. |
| 2 | `geographic_name` | `string` (nullable) | Không | Tên hành chính đầy đủ của quận (vd: `Polk County, Iowa`) | Hợp nhất sang bảng dữ liệu sạch để đối chiếu tên quận. |
| 3 | `calendar_year` | `int64` | Năm | Năm thống kê dân số | Lọc lấy đúng năm `2024` theo `cau_hinh.yaml` (không giữ lại trong bảng đầu ra sau hợp nhất). |
| 4 | `population` | `int64` | Người | Số nguyên dương ($> 0$; năm 2024 từ 3.606 đến 516.185) | Dân số ước tính của 99 quận; hợp nhất vào dữ liệu sạch để tính chỉ số trên mỗi 1.000 dân. |

---

## 3. Các cột phát sinh & hợp nhất trong dữ liệu đầu ra (`data/processed/du_lieu_sach.parquet` - 25 cột)
Tập dữ liệu sạch sau pipeline gồm **685.345 dòng** và **25 cột** = 23 cột CSV gốc − 2 cột rỗng 100% bị loại (`state_bottle_cost`, `state_bottle_retail`) + 2 cột tạo mới (`tra_hang`, `nhom_san_pham`) + 2 cột hợp nhất từ nguồn dân số (`geographic_name`, `population`).

| STT | Tên cột | Kiểu dữ liệu (pandas 3.1.2) | Nguồn tạo | Miền giá trị / Mô tả |
| :-- | :--- | :--- | :--- | :--- |
| 1 | `tra_hang` | `bool` | `BoLamSach.xu_ly_don_tra_hang` | `True` nếu đơn có tiền tố `RINV-` hoặc có ít nhất một cột sản lượng/doanh thu âm; ngược lại `False` (Q4/2024: 772 dòng `True`). |
| 2 | `nhom_san_pham` | `string` (nullable) | `BoLamSach.chuan_hoa_danh_muc` | Nhóm sản phẩm gom từ 44 `category_name` theo thứ tự từ khóa trong `cau_hinh.yaml`: `Whiskey`, `Vodka`, `Liqueurs`, `Tequila`, `Rum`, `Brandy`, `Gin`, `Khac`. |
| 3 | `geographic_name` | `string` (nullable) | `BoHopNhat.hop_nhat` (từ JSON dân số) | Tên địa lý đầy đủ của quận tại Iowa (vd: `Polk County, Iowa`), khớp 99/99 quận với `county_fips_code`. |
| 4 | `population` | `int64` | `BoHopNhat.hop_nhat` (từ JSON dân số) | Dân số ước tính năm 2024 của 99 quận tại bang Iowa (3.606 đến 516.185 người), dùng làm mẫu số tính chỉ số trên mỗi 1.000 dân. |