# Hướng dẫn lấy và đối chiếu dữ liệu thô (`data/raw`)

Theo hướng dẫn cập nhật của giảng viên (chỉ nộp đường dẫn kho GitHub thay cho tệp nén `.zip` và đưa trực tiếp dữ liệu thô lên kho để thuận tiện chấm bài), `.gitignore` loại trừ toàn bộ dữ liệu trung gian và dữ liệu đã xử lý sinh ra từ mã (`data/interim/`, `data/processed/`), môi trường ảo (`.venv/`), bộ đệm (`__pycache__/`) và tệp trình chiếu nguồn (`*.pptx`). Toàn bộ **9 tệp CSV giao dịch năm 2024** đã được chia nhỏ theo hậu tố `_a`/`_b` (mỗi tệp < 100 MB, tổng 553.730.962 bytes ≈ 553,7 MB, 2.590.975 dòng), tệp **JSON dân số** (424.797 bytes, 3.465 dòng) trong `data/raw/` cùng thư mục `ket_qua/` của lần chạy cuối được theo dõi trực tiếp trên GitHub để giảng viên có thể đối chiếu ngay hoặc xóa `data/interim/`, `data/processed/`, `ket_qua/` và chạy tái lập toàn bộ chỉ bằng một lệnh.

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
| `county_population_in_iowa_by_year_707_rows.json` | JSON | 424,797 | `DD8D5EB1302397D738FC9E3717245E3EADBC773E8855ED935ECB318D26B7B45F` |
| `iowa_liquor_sales_2024_1261_rows_part_0001_a.csv` | CSV | 53,769,489 | `F34211E6C931C194B2A4C04884244914447CC2D9AB9FABDEF57D70FD1BB6DE1B` |
| `iowa_liquor_sales_2024_1261_rows_part_0001_b.csv` | CSV | 53,760,697 | `0371467179C699B78E619F165276199160C62B2B3ABD5CFE8AF691A987BD3918` |
| `iowa_liquor_sales_2024_1261_rows_part_0002.csv` | CSV | 91,583,653 | `C1FAFE2C83D969C642594F288BB036B4E714C0BCE47C5006E6581DF4A065438F` |
| `iowa_liquor_sales_2024_1261_rows_part_0003_a.csv` | CSV | 54,283,944 | `158984736853108DF33F118DE84845EDFA69A45CFCDAA9CC7121FDAEB30050F8` |
| `iowa_liquor_sales_2024_1261_rows_part_0003_b.csv` | CSV | 54,361,927 | `EE421B86C6B0857AE1356EE95BCABD8D208DDBBEE76E5448C5B2C7C3F5E8BA15` |
| `iowa_liquor_sales_2024_1261_rows_part_0004_a.csv` | CSV | 56,350,873 | `8C59C65AC222F4ACAFC9918122304D282D47E12BF5BCC9DBABD5315B610AFDB0` |
| `iowa_liquor_sales_2024_1261_rows_part_0004_b.csv` | CSV | 56,500,167 | `9CCAD45B3E297E5500E6ACBEB73D964EEC72E5D225C6815C24D555EA890810E3` |
| `iowa_liquor_sales_2024_1261_rows_part_0005_a.csv` | CSV | 66,819,490 | `BEE5EBEC4E1CA6B39E51219ADC8BC676EA2FAD9036C4E370C509996B3E150654` |
| `iowa_liquor_sales_2024_1261_rows_part_0005_b.csv` | CSV | 66,729,766 | `B5895FD7A8154D29C7CC98FAC29AF2FAAEB054DB24313E3EDE857246E31F47E8` |