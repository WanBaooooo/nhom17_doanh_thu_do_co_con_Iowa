# Từ điển dữ liệu (Data Dictionary) - Nhóm 17

## 1. Nguồn 1: Giao dịch đồ uống có cồn bang Iowa năm 2024 (CSV - 23 cột)
Nguồn: *Iowa Liquor Sales, 2024* (Catalog Data.gov, giấy phép CC BY 4.0).

| STT | Tên cột | Kiểu dữ liệu (sau làm sạch) | Đơn vị | Miền giá trị / Mô tả | Ghi chú xử lý làm sạch |
| :-- | :--- | :--- | :--- | :--- | :--- |
| 1 | `invoice_id` | `str` | Không | Mã định danh hóa đơn (vd: `INV-...`, `RINV-...`) | Giữ nguyên; mã bắt đầu bằng `RINV-` gắn cờ `tra_hang = True`. |
| 2 | `ordered_on` | `datetime64[ns]` | Ngày | `2024-10-01` đến `2024-12-31` (Quý 4/2024) | Ép từ chuỗi sang kiểu `datetime`. |
| 3 | `store_no` | `str` | Không | Chuỗi số mã cửa hàng | Ép sang `str`, bỏ đuôi `.0`; dùng làm khóa điền bù địa lý. |
| 4 | `store_name` | `str` | Không | Tên cửa hàng bán lẻ | Chuẩn hóa chuỗi (xóa khoảng trắng thừa, viết hoa/thường đồng nhất); thiếu gán `"UNKNOWN"`. |
| 5 | `store_address` | `str` | Không | Địa chỉ cửa hàng | Điền bù theo `store_no`, còn thiếu gán `"UNKNOWN"`. |
| 6 | `store_city` | `str` | Không | Tên thành phố đặt cửa hàng | Điền bù theo `store_no`, còn thiếu gán `"UNKNOWN"`. |
| 7 | `store_zip_code` | `str` | Không | Mã bưu chính 5 chữ số tại Iowa | Ép sang `str` bỏ `.0`; điền bù theo `store_no`, còn thiếu gán `"UNKNOWN"`. |
| 8 | `county_fips_code` | `str` | Không | Mã FIPS 5 chữ số của quận (vd: `19153`) | Ép sang `str` bỏ `.0`; điền bù theo `store_no`, còn thiếu gán `"UNKNOWN"`. Khóa ghép với bảng dân số. |
| 9 | `county_name` | `str` | Không | Tên quận (99 quận tại bang Iowa) | Điền bù theo `store_no`, chuẩn hóa tên đồng nhất theo mã FIPS; còn thiếu gán `"UNKNOWN"`. |
| 10 | `category_code` | `str` | Không | Mã danh mục sản phẩm | Ép sang `str`, bỏ đuôi `.0`. |
| 11 | `category_name` | `str` | Không | Tên danh mục sản phẩm (44 danh mục) | Chuẩn hóa chuỗi, gom thành `nhom_san_pham` theo `cau_hinh.yaml`; thiếu gán `"UNKNOWN"`. |
| 12 | `vendor_number` | `str` | Không | Mã nhà cung cấp | Ép sang `str`, bỏ đuôi `.0`. |
| 13 | `vendor_name` | `str` | Không | Tên nhà cung cấp | Chuẩn hóa chuỗi; thiếu gán `"UNKNOWN"`. |
| 14 | `item_no` | `str` | Không | Mã sản phẩm | Ép sang `str`, bỏ đuôi `.0`. |
| 15 | `im_desc` | `str` | Không | Mô tả chi tiết tên sản phẩm | Chuẩn hóa chuỗi; thiếu gán `"UNKNOWN"`. |
| 16 | `pack` | `int` | Chai/thùng | Số nguyên dương ($\ge 1$) | Số chai đóng gói trong mỗi thùng. |
| 17 | `bottle_volume_ml` | `float` / `int` | ml | Số dương ($> 0$) | Dung tích mỗi chai tính bằng mililít. |
| 18 | `state_bottle_cost` | *(Đã loại bỏ)* | USD | Rỗng 100% trong tập dữ liệu thô | Xóa bỏ ở bước `xu_ly_gia_tri_thieu()`. |
| 19 | `state_bottle_retail` | *(Đã loại bỏ)* | USD | Rỗng 100% trong tập dữ liệu thô | Xóa bỏ ở bước `xu_ly_gia_tri_thieu()`. |
| 20 | `sales_bottles` | `int` | Chai | Số nguyên (âm nếu là đơn trả hàng `RINV-`) | Giữ nguyên cả đơn âm để phản ánh doanh số thực. |
| 21 | `sales_dollars` | `float` | USD | Số thực (âm nếu là đơn trả hàng `RINV-`) | Doanh thu giao dịch tính bằng đô la Mỹ. |
| 22 | `sales_liters` | `float` | Lít | Số thực (âm nếu là đơn trả hàng `RINV-`) | Tổng thể tích bán ra tính bằng lít. |
| 23 | `sales_gallons` | `float` | Gallon | Số thực | Tính lại bằng `sales_liters * 0.264172052` theo `cau_hinh.yaml`. |

---

## 2. Nguồn 2: Dân số theo quận bang Iowa theo năm (JSON - 4 cột)
Nguồn: *County Population in Iowa by Year* (Catalog Data.gov, giấy phép CC BY 4.0).

| STT | Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị / Mô tả | Ghi chú xử lý |
| :-- | :--- | :--- | :--- | :--- | :--- |
| 1 | `county_fips_code` | `str` | Không | Mã FIPS 5 chữ số của 99 quận bang Iowa | Ép sang `str` bỏ `.0`; dùng làm khóa ghép `many_to_one` với bảng giao dịch. |
| 2 | `geographic_name` | `str` | Không | Tên địa lý của quận (vd: `Polk County, Iowa`) | Dùng đối chiếu tên quận. |
| 3 | `calendar_year` | `int` | Năm | Năm thống kê dân số | Lọc lấy đúng năm `2024` theo `cau_hinh.yaml`. |
| 4 | `population` | `int` | Người | Số nguyên dương ($> 0$) | Dân số ước tính của quận; dùng để tính chỉ số trên mỗi 1.000 dân. |