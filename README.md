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
*(Cap nhat bang 3 cot sau khi hoan thanh khau lam sach o Tuan 2.)*

## Ket qua chinh
*(Cap nhat so lieu khop voi `ket_qua/tom_tat.json` sau khi chay toan bo pipeline.)*

## Moi truong
- Python 3.14 (Windows) - cap nhat phien ban chinh xac sau khi dong bang code.