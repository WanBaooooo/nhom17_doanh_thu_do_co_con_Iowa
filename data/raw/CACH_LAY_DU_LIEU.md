# Hướng dẫn lấy và đối chiếu dữ liệu thô (`data/raw`)

Hiện tại `.gitignore` chỉ loại trừ thư mục dữ liệu trung gian `data/interim/`. Toàn bộ **9 tệp CSV giao dịch năm 2024** đã được chia nhỏ theo hậu tố `_a`/`_b` (mỗi tệp < 100 MB, tổng 553.730.962 bytes ≈ 553,7 MB, 2.590.975 dòng), tệp **JSON dân số** (424.797 bytes, 3.465 dòng) và tệp đầu ra `data/processed/du_lieu_sach.parquet` đều được theo dõi trực tiếp trong kho Git để thành viên/người chấm có thể chạy tái lập ngay mà không cần tải thủ công.

Trường hợp cần tải lại bản gốc từ nguồn mở để kiểm chứng, vui lòng tham khảo 2 nguồn dưới đây và đặt đúng đường dẫn theo `cau_hinh.yaml`.

## 1. Nguồn tải dữ liệu
1. **Giao dịch đồ uống có cồn bang Iowa 2024 (CSV):**
   - Link tải: https://catalog.data.gov/dataset/iowa-liquor-sales-2024
   - Giấy phép: CC BY 4.0
   - Vị trí lưu: `data/raw/iowa_liquor_sales_2024_1261_rows/` (gồm 9 tệp CSV đã tách nhỏ `< 100 MB/tệp` từ 5 tệp `part_0001..0005.csv` ban đầu để phù hợp giới hạn dung lượng tệp của GitHub)

2. **Dân số các quận bang Iowa theo năm (JSON):**
   - Link tải: https://catalog.data.gov/dataset/county-population-in-iowa-by-year
   - Giấy phép: CC BY 4.0
   - Vị trí lưu: `data/raw/county_population_in_iowa_by_year_707_rows.json`

## 2. Đối chiếu kích thước và mã kiểm tra SHA-256 (9 tệp CSV + 1 tệp JSON)

| Tên tệp | Loại | Kích thước (Bytes) | Mã SHA-256 |
| :--- | :--- | ---: | :--- |
`county_population_in_iowa_by_year_707_rows.json` | JSON | 424,797 | `DD8D5EB1302397D738FC9E3717245E3EADBC773E8855ED935ECB318D26B7B45F` |
| `iowa_liquor_sales_2024_1261_rows_part_0001.csv` | CSV | 107,026,264 | `CAA78F2A8450868C9F6538C8B59061B99103518F00C472C390DDA7DC2B130D51` |
| `iowa_liquor_sales_2024_1261_rows_part_0001_a.csv` | CSV | 53,769,489 | `F34211E6C931C194B2A4C04884244914447CC2D9AB9FABDEF57D70FD1BB6DE1B` |
| `iowa_liquor_sales_2024_1261_rows_part_0001_b.csv` | CSV | 53,760,697 | `0371467179C699B78E619F165276199160C62B2B3ABD5CFE8AF691A987BD3918` |
| `iowa_liquor_sales_2024_1261_rows_part_0002.csv` | CSV | 91,583,653 | `C1FAFE2C83D969C642594F288BB036B4E714C0BCE47C5006E6581DF4A065438F` |
| `iowa_liquor_sales_2024_1261_rows_part_0003.csv` | CSV | 108,137,115 | `F75F5EB56FA86EA089F2E3FDD1BE52D708291992958CA4A4D2386700B217D5FD` |
| `iowa_liquor_sales_2024_1261_rows_part_0003_a.csv` | CSV | 54,283,944 | `158984736853108DF33F118DE84845EDFA69A45CFCDAA9CC7121FDAEB30050F8` |
| `iowa_liquor_sales_2024_1261_rows_part_0003_b.csv` | CSV | 54,361,927 | `EE421B86C6B0857AE1356EE95BCABD8D208DDBBEE76E5448C5B2C7C3F5E8BA15` |
| `iowa_liquor_sales_2024_1261_rows_part_0004.csv` | CSV | 112,323,249 | `8029134542E72B270F61E200A63D8ABCC9A900CD1AD3CF96DDA5677814A2BF8F` |
| `iowa_liquor_sales_2024_1261_rows_part_0004_a.csv` | CSV | 56,350,873 | `8C59C65AC222F4ACAFC9918122304D282D47E12BF5BCC9DBABD5315B610AFDB0` |
| `iowa_liquor_sales_2024_1261_rows_part_0004_b.csv` | CSV | 56,500,167 | `9CCAD45B3E297E5500E6ACBEB73D964EEC72E5D225C6815C24D555EA890810E3` |
| `iowa_liquor_sales_2024_1261_rows_part_0005.csv` | CSV | 132,926,601 | `49A9A2590503EE0D6FAD5DFBBE8FF61E986F14F518C4FBF4B68C7E1D99A27ADF` |
| `iowa_liquor_sales_2024_1261_rows_part_0005_a.csv` | CSV | 66,819,490 | `BEE5EBEC4E1CA6B39E51219ADC8BC676EA2FAD9036C4E370C509996B3E150654` |
| `iowa_liquor_sales_2024_1261_rows_part_0005_b.csv` | CSV | 66,729,766 | `B5895FD7A8154D29C7CC98FAC29AF2FAAEB054DB24313E3EDE857246E31F47E8` |