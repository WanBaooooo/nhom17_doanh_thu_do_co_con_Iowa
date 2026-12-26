# Phan tich muc tieu thu va co cau doanh thu do uong co con tai bang Iowa Quy 4 nam 2024

## Cau hoi phan tich
Trong Quy 4 nam 2024 (01/10/2024-31/12/2024), doanh thu (USD) va so chai do uong co con ban ra tren moi 1.000 dan chenh lech bao nhieu lan giua quan cao nhat va thap nhat o bang Iowa, va co cau ty trong doanh thu theo nhom san pham cua 5 quan co doanh thu tren 1.000 dan cao nhat khac gi so voi toan bang?

## Nguon du lieu
- Nguon 1 (CSV): Iowa Liquor Sales, 2024 - Catalog Data.gov ([https://catalog.data.gov/dataset/iowa-liquor-sales-2024](https://catalog.data.gov/dataset/iowa-liquor-sales-2024)), giay phep CC BY 4.0.
- Nguon 2 (JSON): County Population in Iowa by Year - Catalog Data.gov ([https://catalog.data.gov/dataset/county-population-in-iowa-by-year](https://catalog.data.gov/dataset/county-population-in-iowa-by-year)), giay phep CC BY 4.0.

## Cach chay
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```
(Du lieu tho dat trong `data/raw/` theo huong dan tai `data/raw/CACH_LAY_DU_LIEU.md`.)

## Cau truc thu muc
Theo dung cau truc bat buoc tai Muc 4 voi goi ma nguon `src/tieu_thu_iowa/`.

## Danh sach lop
| Ten lop | Tep chua | Trach nhiem |
| :--- | :--- | :--- |
| `LoiDuAnError` (va cac lop con) | `src/tieu_thu_iowa/lop_co_so.py` | Dinh nghia he thong ngoai le rieng cho chuong trinh. |
| `NapDuLieu` (ABC) | `src/tieu_thu_iowa/lop_co_so.py` | Quy dinh giao dien chung va kiem tra bang cho cac bo nap du lieu. |
| `CauHinh` | `src/tieu_thu_iowa/cau_hinh.py` | Doc va kiem tra toan bo duong dan, nguong va quy tac tu `cau_hinh.yaml`. |
| `NapCsv`, `NapJson` | `src/tieu_thu_iowa/nap.py` | Cai de `NapDuLieu` de doc nguon giao dich CSV va nguon dan so JSON. |
| `BoLamSach`, `BoHopNhat` | `src/tieu_thu_iowa/lam_sach.py` | Xu ly khuyet tat du lieu va hop nhat 2 nguon theo `county_fips_code`. |
| `BoPhanTich` | `src/tieu_thu_iowa/phan_tich.py` | Tong hop chi so tren 1.000 dan va ty trong nhom san pham. |
| `BoVeBieuDo` | `src/tieu_thu_iowa/bieu_do.py` | Xuat cac bieu do PNG do phan giai cao vao `ket_qua/hinh/`. |

## Quyet dinh lam sach du lieu
So lieu thong ke giua du lieu tho (`2,590,975` dong nam 2024) va du lieu sach sau khi loc Quy 4/2024 (`685,345` dong, tu `2024-10-01` den `2024-12-31`), khop voi `ket_qua/tom_tat.json`:

| Nhom khuyet tat | Quyet dinh xu ly | So lieu / Ly do |
| :--- | :--- | :--- |
| Gia tri thieu (`gia_tri_thieu`: 2,110 o) | Loai bo 2 cot rong 100% (`state_bottle_cost`, `state_bottle_retail`); dien bu dia ly (`store_address`, `store_city`, `store_zip_code`, `county_fips_code`, `county_name`) theo `store_no`; gan `"UNKNOWN"` cho cac o chuoi con thieu. | Hai cot gia von/ban le rong hoan toan khong mang thong tin; dien bu theo `store_no` giup giu lai giao dich hop le, cac cua hang khong co ma quan (`UNKNOWN`) van duoc ghi nhan khi ghep trai (`left join`). |
| Ban ghi trung (`ban_ghi_trung`: 0 dong) | Giu buoc `drop_duplicates()` o cuoi quy trinh lam sach va kiem thu tren du lieu bat bien. | Tap giao dich tho 2024 khong co ban ghi trung hoan toan, nhung van bao dam tinh an toan khi tai chay tren du lieu moi. |
| Kieu du lieu sai & don am (`kieu_sai`: 18,135,981 o) | Ep `ordered_on` sang `datetime`, loc pham vi Quy 4/2024 (`2024-10-01` den `2024-12-31`); chuan hoa cac cot ma dinh danh (`county_fips_code` dang chuoi 5 ky tu khong `.0`); tinh lai `sales_gallons = sales_liters * 0.264172052`; giu lai cac don tra hang (`RINV-` / gia tri am) va gan co `tra_hang = True`. | Dam bao khoa `county_fips_code` khop 99/99 quan voi nguon JSON dan so 2024 (`validate="many_to_one"`); giu don tra hang de phan anh dung doanh thu rong thuc te. |
| Danh muc chua chuan hoa (`danh_muc_chuan_hoa`: 645,496 o) | Xoa khoang trang thua, dua ve chu in hoa cac cot chuoi; dong bo ten theo tan suat lon nhat (mode) cho `store_no`, `vendor_number`, `item_no`; gom 44 `category_name` thanh 8 nhom san pham (`Whiskey`, `Vodka`, `Rum`, `Tequila`, `Liqueurs`, `Gin`, `Brandy`, `Khac`) theo `cau_hinh.yaml`. | Loai bo lech chinh ta va nhieu ten goi cung mot cua hang/mat hang, giup so sanh co cau ty trong doanh thu theo nhom san pham chinh xac. |

## Ket qua chinh
Ket qua phan tich Quy 4 nam 2024 tren **99 quan** tai bang Iowa (`685,345` giao dich sach, khop voi `ket_qua/tom_tat.json`):

- **Chenh lech giua quan cao nhat va thap nhat:**
  - Quan cao nhat: **Dickinson** voi **65,041.42 USD / 1.000 dan** va **3,800.53 chai / 1.000 dan**.
  - Quan thap nhat: **Davis** voi **4,190.84 USD / 1.000 dan** va **294.79 chai / 1.000 dan**.
  - Doanh thu tren 1.000 dan giua quan cao nhat va thap nhat chenh lech **15.52 lan** (trung vi toan bang dat **26,651.81 USD / 1.000 dan** va **1,817.58 chai / 1.000 dan**).
- **So sanh Top 5 quan dan dau voi toan bang Iowa:**
  - Top 5 quan chiem **19.84%** dan so toan bang nhung dong gop **29.10%** tong doanh thu va **28.40%** tong so chai ban ra.
  - Muc tieu thu binh quan cua nhom Top 5 dat **56,079.05 USD / 1.000 dan** (**3,692.59 chai / 1.000 dan**), cao hon ro ret so voi muc chung toan bang la **38,247.53 USD / 1.000 dan** (**2,580.20 chai / 1.000 dan**).

| Hang | Quan (County) | Ma FIPS | Doanh thu / 1.000 dan (USD) | So chai / 1.000 dan |
| :--- | :--- | :--- | ---: | ---: |
| 1 | Dickinson | `19059` | 65,041.42 | 3,800.53 |
| 2 | Clinton | `19045` | 64,602.59 | 4,159.51 |
| 3 | Cerro Gordo | `19033` | 57,542.36 | 3,938.23 |
| 4 | Polk | `19153` | 55,208.13 | 3,663.64 |
| 5 | Carroll | `19027` | 47,867.60 | 2,764.44 |

- **Cac tep ket qua duoc xuat tu dong:**
  - Bang CSV (`ket_qua/bang/`): `b1_tieu_thu_theo_quan.csv`, `b2_tong_hop_theo_danh_muc.csv`, `b3_top5_quan_vs_toan_bang.csv`.
  - Bieu do PNG 150 DPI (`ket_qua/hinh/`): `h1_top10_va_bottom5_doanh_thu_1000_dan.png`, `h2_tuong_quan_doanh_thu_va_so_chai_1000_dan.png`, `h3_co_cau_nhom_san_pham_top5_vs_toan_bang.png`, `h4_xu_huong_doanh_thu_theo_tuan_q4_2024.png`, `h5_so_chai_phan_phoi_theo_tuan_q4_2024.png`.

## Moi truong
- Python `3.14.7` (Windows), quan ly thu vien bang `.venv` va `requirements.txt`.
- Seed tai lap co dinh: `202617` (`cau_hinh.yaml`).
- Thoi gian chay toan trinh (`nap` -> `lam-sach` -> `phan-tich` -> `bieu-do`): ~`153` giay tren Windows (duoi nguong 5 phut; chi tiet cap nhat tai `ket_qua/tom_tat.json`).