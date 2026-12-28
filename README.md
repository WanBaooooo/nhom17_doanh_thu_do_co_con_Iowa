# Phan tich muc tieu thu va co cau doanh thu do uong co con tai bang Iowa Quy 4 nam 2024

## Cau hoi phan tich
Trong Quy 4 nam 2024 (01/10/2024-31/12/2024), doanh thu (USD) va so chai do uong co con ban ra tren moi 1.000 dan chenh lech bao nhieu lan giua quan cao nhat va thap nhat o bang Iowa, va co cau ty trong doanh thu theo nhom san pham cua 5 quan co doanh thu tren 1.000 dan cao nhat khac gi so voi toan bang?

## Nguon du lieu
- Nguon 1 (CSV): Iowa Liquor Sales, 2024 - Catalog Data.gov ([https://catalog.data.gov/dataset/iowa-liquor-sales-2024](https://catalog.data.gov/dataset/iowa-liquor-sales-2024)), giay phep CC BY 4.0.
- Nguon 2 (JSON): County Population in Iowa by Year - Catalog Data.gov ([https://catalog.data.gov/dataset/county-population-in-iowa-by-year](https://catalog.data.gov/dataset/county-population-in-iowa-by-year)), giay phep CC BY 4.0.

## Cach chay
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```
(Du lieu tho da duoc dat san trong `data/raw/`; huong dan tai lai va ma bam SHA-256 xem tai `data/raw/CACH_LAY_DU_LIEU.md`.)

## Cau truc thu muc
```text
nhom17_doanh_thu_do_co_con_Iowa/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- pytest.ini
|-- .gitignore
|-- data/
|   |-- raw/          # 9 tep CSV giao dich 2024 + 1 tep JSON dan so + CACH_LAY_DU_LIEU.md
|   |-- external/     # thu muc bang tra cuu ngoai
|   |-- interim/      # du lieu trung gian sinh tu ma (loai trong .gitignore)
|   `-- processed/    # du_lieu_sach.parquet sinh tu ma (loai trong .gitignore)
|-- src/
|   `-- tieu_thu_iowa/
|       |-- __init__.py
|       |-- cau_hinh.py
|       |-- lop_co_so.py
|       |-- nap.py
|       |-- lam_sach.py
|       |-- phan_tich.py
|       `-- bieu_do.py
|-- tests/
|   |-- du_lieu_mau/
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   |-- 1.0-khao-sat-ban-dau.ipynb
|   `-- 2.0-khao-sat-sau-lam-sach.ipynb
|-- ket_qua/          # sinh tu ma khi chay chay.py (loai trong .gitignore)
|   |-- hinh/         # 5 bieu do PNG (h1..h5)
|   |-- bang/         # 4 bang CSV (b1..b4)
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop
| Ten lop | Tep chua | Trach nhiem |
| :--- | :--- | :--- |
| `LoiDuAnError` | `src/tieu_thu_iowa/lop_co_so.py` | Lop ngoai le goc cho toan bo chuong trinh phan tich. |
| `LoiCauHinhError` | `src/tieu_thu_iowa/lop_co_so.py` | Ngoai le phat ra khi tep `cau_hinh.yaml` thieu khoa hoac sai kieu gia tri. |
| `LoiDuLieuError` | `src/tieu_thu_iowa/lop_co_so.py` | Ngoai le goc cho cac loi lien quan den du lieu dau vao hoac dinh dang sai. |
| `ThieuCotError` | `src/tieu_thu_iowa/lop_co_so.py` | Ngoai le phat ra khi bang du lieu thieu it nhat mot cot bat buoc. |
| `BangRongError` | `src/tieu_thu_iowa/lop_co_so.py` | Ngoai le phat ra khi bang du lieu rong hoac khong con ban ghi sau khi loc. |
| `NapDuLieu` | `src/tieu_thu_iowa/lop_co_so.py` | Lop truu tuong (`ABC`) quy dinh giao dien `doc()` va kiem tra bang cho cac bo nap. |
| `CauHinh` | `src/tieu_thu_iowa/cau_hinh.py` | Doc, sao chep an toan va kiem tra toan bo duong dan, nguong, quy tac tu `cau_hinh.yaml`. |
| `NapCsv` | `src/tieu_thu_iowa/nap.py` | Cai de `NapDuLieu` de doc mot tep hoac thu muc nhieu tep CSV giao dich. |
| `NapJson` | `src/tieu_thu_iowa/nap.py` | Cai de `NapDuLieu` de doc tep JSON dan so va loc theo `nam_dan_so`. |
| `BoNapDuLieu` | `src/tieu_thu_iowa/nap.py` | Dieu phoi tu dong viec chon `NapCsv` hoac `NapJson` theo dinh dang duong dan. |
| `BoLamSach` | `src/tieu_thu_iowa/lam_sach.py` | Xu ly gia tri thieu, ep kieu, gan co don tra hang, chuan hoa danh muc va thong ke lam sach. |
| `BoHopNhat` | `src/tieu_thu_iowa/lam_sach.py` | Chuan hoa bang dan so va ghep voi bang giao dich theo khoa `county_fips_code`. |
| `BoPhanTich` | `src/tieu_thu_iowa/phan_tich.py` | Tinh chi so tieu thu tren 1.000 dan, so sanh Top 5 quan voi toan bang va xuat bang CSV. |
| `BoVeBieuDo` | `src/tieu_thu_iowa/bieu_do.py` | Xuat 5 bieu do PNG do phan giai tu 150 DPI tro len phuc vu truc tiep cau hoi phan tich. |
| `LoiChayChuongTrinhError` | `chay.py` | Ngoai le phat ra khi thieu tep trung gian hoac loi tham so trong quy trinh chay CLI. |

## Quyet dinh lam sach du lieu
So lieu thong ke trong pham vi Quy 4/2024 (`685,345` dong sach loc tu `2,590,975` dong giao dich nam 2024, tu `2024-10-01` den `2024-12-31`), khop 100% voi `thong_ke_lam_sach` trong `ket_qua/tom_tat.json`:

| Khuyet tat gap phai | Cach xu ly | Ly do chon cach do |
| :--- | :--- | :--- |
| Gia tri thieu (`gia_tri_thieu`: `1,340` o trong Quy 4; `2,110` o tren ca nam) va 2 cot rong 100% (`state_bottle_cost`, `state_bottle_retail`) | Loai bo 2 cot rong 100%; dien bu 5 cot dia ly (`store_address`, `store_city`, `store_zip_code`, `county_fips_code`, `county_name`) theo mode tat dinh cua `store_no`; gan `"UNKNOWN"` cho cac o chuoi con thieu (`0` o). | Xoa dong co o dia ly thieu se lam mat giao dich that cua cua hang; dien bu theo mode cua `store_no` khoi phuc chinh xac ma quan de ghep 100% voi bang dan so ma khong bia gia tri so. |
| Ban ghi trung (`ban_ghi_trung`: `0` dong) | Thuc hien `drop_duplicates()` sau buoc chuan hoa chuoi va dong bo ten theo ma dinh danh; kiem chung bang ca kiem thu bat bien tinh tay. | Trong Quy 4/2024 khong phat sinh dong trung hoan toan, nhung dat buoc khu trung sau khi chuan hoa chuoi giup ngan trung lap an do lech khoang trang khi chay tren du lieu moi. |
| Kieu du lieu sai va don tra hang (`kieu_sai`: `4,796,879` o) | Ep `ordered_on` sang `datetime`, chuan hoa 6 cot ma dinh danh sang chuoi (bo duoi `.0`, dem `county_fips_code` du 5 chu so), kiem tra cac cot so va tinh lai `sales_gallons = sales_liters * 0.264172052`; gan co `tra_hang = True` cho `772` dong don am / `RINV-` trong Quy 4 va giu lai. | Neu de `county_fips_code` o kieu so thuc (`19153.0`) se lech khoa khi `merge` voi JSON dan so (`"19153"`); giu don tra hang phan anh dung doanh thu va san luong rong thuc te thay vi thoi phong doanh so. |
| Danh muc chua chuan hoa (`danh_muc_chuan_hoa`: `173,342` o) | Thu gon khoang trang thua, dua ve chu in hoa; dong bo ten theo gia tri xuat hien nhieu nhat (mode) cua `store_no`, `vendor_number`, `item_no`, `county_fips_code`; gom 44 `category_name` thanh 8 `nhom_san_pham` (`Whiskey`, `Vodka`, `Rum`, `Tequila`, `Liqueurs`, `Gin`, `Brandy`, `Khac`) theo `cau_hinh.yaml`. | Neu khong dong bo va gom nhom, cung mot cua hang hoac dong ruou bi tach thanh nhieu nhan khac nhau, lam phan manh va sai lech ty trong co cau doanh thu giua Top 5 quan va toan bang. |

## Ket qua chinh
Ket qua phan tich Quy 4 nam 2024 tren **99 quan** tai bang Iowa (`685,345` giao dich sach, khop 100% voi `ket_qua/tom_tat.json`):

- **1. Chenh lech doanh thu va so chai tren moi 1.000 dan giua quan cao nhat va thap nhat:**
  - **Ve doanh thu / 1.000 dan:** Quan cao nhat la **Dickinson** (`19059`) voi **65,041.42 USD / 1.000 dan** (kem `3,800.53` chai / 1.000 dan); quan thap nhat la **Davis** (`19051`) voi **4,190.84 USD / 1.000 dan** (`294.79` chai / 1.000 dan) -> chenh lech **15.52 lan** (trung vi 99 quan dat **26,651.81 USD / 1.000 dan**).
  - **Ve so chai / 1.000 dan:** Quan cao nhat la **Clinton** (`19045`) voi **4,159.51 chai / 1.000 dan** (hang 2 ve doanh thu voi `64,602.59` USD / 1.000 dan); quan thap nhat la **Davis** (`19051`) voi **294.79 chai / 1.000 dan** -> chenh lech **14.11 lan** (trung vi 99 quan dat **1,817.58 chai / 1.000 dan**).

- **2. So sanh quy mo tieu thu cua Top 5 quan dan dau voi toan bang Iowa (`b3_top5_quan_vs_toan_bang.csv`):**
  - Top 5 quan co doanh thu / 1.000 dan cao nhat (**Dickinson, Clinton, Cerro Gordo, Polk, Carroll**) chiem **19.84%** dan so toan bang (`643,258 / 3,241,488` nguoi) nhung dong gop **29.10%** tong doanh thu (`36,073,299.45 / 123,978,925.10` USD) va **28.40%** tong so chai (`2,375,289 / 8,363,687` chai).
  - Muc tieu thu binh quan cua nhom Top 5 dat **56,079.05 USD / 1.000 dan** (**3,692.59 chai / 1.000 dan**), cao hon ro ret so voi muc chung toan bang la **38,247.53 USD / 1.000 dan** (**2,580.20 chai / 1.000 dan**).

| Hang | Quan (County) | Ma FIPS | Doanh thu / 1.000 dan (USD) | So chai / 1.000 dan |
| :--- | :--- | :--- | ---: | ---: |
| 1 | Dickinson | `19059` | 65,041.42 | 3,800.53 |
| 2 | Clinton | `19045` | 64,602.59 | 4,159.51 |
| 3 | Cerro Gordo | `19033` | 57,542.36 | 3,938.23 |
| 4 | Polk | `19153` | 55,208.13 | 3,663.64 |
| 5 | Carroll | `19027` | 47,867.60 | 2,764.44 |

- **3. Khac biet ve co cau ty trong doanh thu theo nhom san pham giua Top 5 quan va toan bang (`b4_co_cau_danh_muc_top5_vs_toan_bang.csv`):**
  - Ca Top 5 quan va toan bang deu lay **Whiskey** va **Vodka** lam tru cot (chiem tong cong `56.67%` doanh thu o Top 5 va `57.98%` o toan bang), nhung ty trong **Whiskey** tai Top 5 thap hon toan bang **-2.51 diem %** (`35.85%` so voi `38.36%`).
  - Nguoc lai, Top 5 quan co ty trong cao hon o cac dong **Tequila** (`11.75%` vs `9.44%`, **+2.31 diem %**), **Vodka** (`20.82%` vs `19.62%`, **+1.20 diem %**), **Liqueurs** (`10.26%` vs `9.60%`, **+0.66 diem %**), **Brandy** (`3.38%` vs `2.96%`, **+0.42 diem %**) va **Gin** (`2.22%` vs `1.89%`, **+0.33 diem %**), trong khi nhom **Khac** (**-1.60 diem %**) va **Rum** (**-0.81 diem %**) chiem ty trong thap hon.

| Nhom san pham | Ty trong Top 5 (%) | Ty trong Toan bang (%) | Chenh lech (diem %) |
| :--- | ---: | ---: | ---: |
| Whiskey | 35.85 | 38.36 | -2.51 |
| Vodka | 20.82 | 19.62 | +1.20 |
| Tequila | 11.75 | 9.44 | +2.31 |
| Liqueurs | 10.26 | 9.60 | +0.66 |
| Khac | 8.34 | 9.94 | -1.60 |
| Rum | 7.38 | 8.19 | -0.81 |
| Brandy | 3.38 | 2.96 | +0.42 |
| Gin | 2.22 | 1.89 | +0.33 |

- **4. Cac tep ket qua duoc xuat tu dong:**
  - Bang CSV (`ket_qua/bang/`): `b1_tieu_thu_theo_quan.csv`, `b2_tong_hop_theo_danh_muc.csv`, `b3_top5_quan_vs_toan_bang.csv`, `b4_co_cau_danh_muc_top5_vs_toan_bang.csv`.
  - Bieu do PNG 150 DPI (`ket_qua/hinh/`): `h1_top10_va_bottom5_doanh_thu_1000_dan.png`, `h2_tuong_quan_doanh_thu_va_so_chai_1000_dan.png`, `h3_co_cau_nhom_san_pham_top5_vs_toan_bang.png`, `h4_xu_huong_doanh_thu_theo_tuan_q4_2024.png`, `h5_so_chai_phan_phoi_theo_tuan_q4_2024.png`.

## Moi truong
- Python `3.14.7` tren Windows 11 (quan ly thu vien bang `.venv` va `requirements.txt`).
- Seed tai lap co dinh: `202617` (`cau_hinh.yaml`).
- Thoi gian chay toan trinh (`nap` -> `lam-sach` -> `phan-tich` -> `bieu-do`): `84.49` giay (khop `ket_qua/tom_tat.json`, duoi nguong 5 phut).
