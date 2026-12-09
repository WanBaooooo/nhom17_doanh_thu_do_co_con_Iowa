# Hướng dẫn lấy dữ liệu thô (data/raw)

Do dữ liệu thô có dung lượng lớn nên thư mục `data/` được loại trừ trong `.gitignore`. Để tái lập kết quả, vui lòng tải 2 nguồn dữ liệu dưới đây và đặt đúng đường dẫn theo `cau_hinh.yaml`.

## 1. Nguồn tải dữ liệu
1. **Giao dịch đồ uống có cồn bang Iowa 2024 (CSV):**
   - Link tải: https://catalog.data.gov/dataset/iowa-liquor-sales-2024
   - Giấy phép: CC BY 4.0
   - Vị trí lưu: `data/raw/iowa_liquor_sales_2024_1261_rows/`

2. **Dân số các quận bang Iowa theo năm (JSON):**
   - Link tải: https://catalog.data.gov/dataset/county-population-in-iowa-by-year
   - Giấy phép: CC BY 4.0
   - Vị trí lưu: `data/raw/county_population_in_iowa_by_year_707_rows.json`

## 2. Đối chiếu kích thước và mã kiểm tra SHA-256

| Tên tệp | Loại | Kích thước (Bytes) | Mã SHA-256 |
| :--- | :--- | ---: | :--- |
| `iowa_liquor_sales_2024_1261_rows_part_0001.csv` | CSV | 107,026,264 | `CAA78F2A8450868C9F6538C8B59061B99103518F00C472C390DDA7DC2B130D51` |
| `iowa_liquor_sales_2024_1261_rows_part_0002.csv` | CSV | 91,154,609 | `7FE5F34B783B594F5BFC643C65FC30CA3A43EE63BB780C7BFF746D8B6B957DBD` |
| `iowa_liquor_sales_2024_1261_rows_part_0003.csv` | CSV | 108,137,115 | `F75F5EB56FA86EA089F2E3FDD1BE52D708291992958CA4A4D2386700B217D5FD` |
| `iowa_liquor_sales_2024_1261_rows_part_0004.csv` | CSV | 112,323,249 | `8029134542E72B270F61E200A63D8ABCC9A900CD1AD3CF96DDA5677814A2BF8F` |
| `iowa_liquor_sales_2024_1261_rows_part_0005.csv` | CSV | 132,926,601 | `49A9A2590503EE0D6FAD5DFBBE8FF61E986F14F518C4FBF4B68C7E1D99A27ADF` |
| `county_population_in_iowa_by_year_707_rows.json` | JSON | 424,797 | `DD8D5EB1302397D738FC9E3717245E3EADBC773E8855ED935ECB318D26B7B45F` |