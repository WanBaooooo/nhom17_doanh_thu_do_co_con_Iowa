from pathlib import Path

import pandas as pd
import pytest
import yaml

from tieu_thu_iowa.cau_hinh import CauHinh
from tieu_thu_iowa.lop_co_so import BangRongError, LoiDuLieuError, ThieuCotError
from tieu_thu_iowa.phan_tich import BoPhanTich, tong_hop, tra_loi_cau_hoi


def tao_du_lieu_mau_phan_tich() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "county_fips_code": ["19153", "19153", "19113", "19163", "19103", "19013", "19001"],
            "county_name": ["POLK", "POLK", "LINN", "SCOTT", "JOHNSON", "BLACK HAWK", "ADAIR"],
            "category_name": [
                "VODKA",
                "WHISKEY",
                "VODKA",
                "RUM",
                "WHISKEY",
                "LIQUEURS",
                "VODKA",
            ],
            "nhom_san_pham": [
                "Vodka",
                "Whiskey",
                "Vodka",
                "Rum",
                "Whiskey",
                "Liqueurs",
                "Vodka",
            ],
            "population": [500000, 500000, 230000, 175000, 155000, 130000, 7500],
            "sales_bottles": [1000, 500, 460, 350, 310, 260, 15],
            "sales_dollars": [20000.0, 10000.0, 9200.0, 5250.0, 4650.0, 3900.0, 150.0],
            "sales_liters": [750.0, 375.0, 345.0, 262.5, 232.5, 195.0, 11.25],
        }
    )


def test_tong_hop_theo_danh_muc_chuan() -> None:
    df = tao_du_lieu_mau_phan_tich()
    ket_qua = tong_hop(df, ["nhom_san_pham"])

    assert list(ket_qua["nhom_san_pham"]) == ["Vodka", "Whiskey", "Rum", "Liqueurs"]
    vodka = ket_qua.set_index("nhom_san_pham").loc["Vodka"]
    assert vodka["so_giao_dich"] == 3
    assert vodka["tong_so_chai"] == 1475
    assert pytest.approx(vodka["tong_doanh_thu_usd"]) == 29350.0
    assert pytest.approx(vodka["trung_vi_don_usd"]) == 9200.0


def test_tong_hop_thieu_cot_hoac_bien_rong() -> None:
    df = tao_du_lieu_mau_phan_tich()
    with pytest.raises(ThieuCotError):
        tong_hop(df, ["cot_khong_ton_tai"])

    with pytest.raises(ThieuCotError):
        tong_hop(df, [])

    with pytest.raises(BangRongError):
        tong_hop(pd.DataFrame(), ["nhom_san_pham"])


def test_tra_loi_cau_hoi_chi_so_1000_dan_va_top5() -> None:
    df = tao_du_lieu_mau_phan_tich()
    ket_qua = tra_loi_cau_hoi(df)

    assert ket_qua["so_quan_phan_tich"] == 6
    assert ket_qua["quan_cao_nhat"] == "POLK"
    assert pytest.approx(ket_qua["doanh_thu_1000_dan_cao_nhat_usd"]) == 60.0
    assert pytest.approx(ket_qua["so_chai_1000_dan_cao_nhat"]) == 3.0

    assert ket_qua["quan_thap_nhat"] == "ADAIR"
    assert pytest.approx(ket_qua["doanh_thu_1000_dan_thap_nhat_usd"]) == 20.0
    assert pytest.approx(ket_qua["so_chai_1000_dan_thap_nhat"]) == 2.0
    assert pytest.approx(ket_qua["ty_so_cao_tren_thap"]) == 3.0

    for gia_tri in ket_qua.values():
        assert isinstance(gia_tri, (int, float, str)) or gia_tri is None

    ds_top = [ten.strip() for ten in str(ket_qua["top_5_quan_danh_sach"]).split(",")]
    assert len(ds_top) == 5
    assert pytest.approx(ket_qua["top_5_doanh_thu_1000_dan_usd"]) == 44.54
    assert pytest.approx(ket_qua["toan_bang_doanh_thu_1000_dan_usd"]) == 44.38
    assert pytest.approx(ket_qua["top_5_so_chai_1000_dan"]) == 2.42
    assert pytest.approx(ket_qua["toan_bang_so_chai_1000_dan"]) == 2.42


def test_tra_loi_cau_hoi_bien_trung_fips_va_dan_so_khong_hop_le() -> None:
    df = tao_du_lieu_mau_phan_tich()
    df.loc[1, "county_name"] = "POLK COUNTY"
    ket_qua = tra_loi_cau_hoi(df)

    assert ket_qua["so_quan_phan_tich"] == 6
    assert ket_qua["quan_cao_nhat"] == "POLK"
    assert pytest.approx(ket_qua["doanh_thu_1000_dan_cao_nhat_usd"]) == 60.0

    df_dan_so_0 = df.copy()
    df_dan_so_0["population"] = 0
    with pytest.raises(LoiDuLieuError):
        tra_loi_cau_hoi(df_dan_so_0)


def test_bo_phan_tich_getitem_va_cau_hinh_tuy_chinh(tmp_path: Path) -> None:
    du_lieu_ch = yaml.safe_load(Path("cau_hinh.yaml").read_text(encoding="utf-8"))
    du_lieu_ch["phan_tich"]["don_vi_dan_so"] = 100
    du_lieu_ch["phan_tich"]["top_n_quan"] = 2

    tep_yaml = tmp_path / "cau_hinh_test.yaml"
    tep_yaml.write_text(yaml.safe_dump(du_lieu_ch, allow_unicode=True), encoding="utf-8")

    cau_hinh = CauHinh.tu_tep(tep_yaml)
    df = tao_du_lieu_mau_phan_tich()
    bo_pt = BoPhanTich(df, cau_hinh=cau_hinh)

    assert bo_pt.so_dong == 7
    assert list(bo_pt["county_fips_code"]) == list(df["county_fips_code"])
    sub = bo_pt[["county_name", "sales_dollars"]]
    assert list(sub.columns) == ["county_name", "sales_dollars"]

    with pytest.raises(ThieuCotError):
        _ = bo_pt["cot_sai"]

    kq = bo_pt.tra_loi_cau_hoi()
    ds_top = [ten.strip() for ten in str(kq["top_2_quan_danh_sach"]).split(",")]
    assert len(ds_top) == 2
    assert pytest.approx(kq["doanh_thu_1000_dan_cao_nhat_usd"]) == 6.0


def test_xuat_bang_csv_xuat_du_4_tep(tmp_path: Path) -> None:
    df = tao_du_lieu_mau_phan_tich()
    bo_pt = BoPhanTich(df)
    ds_tep = bo_pt.xuat_bang_csv(tmp_path)

    assert len(ds_tep) == 4
    for tep in ds_tep:
        assert tep.is_file()

    b1 = pd.read_csv(tmp_path / "b1_tieu_thu_theo_quan.csv")
    assert "doanh_thu_tren_1000_dan_usd" in b1.columns
    assert "so_chai_tren_1000_dan" in b1.columns

    b3 = pd.read_csv(tmp_path / "b3_top5_quan_vs_toan_bang.csv")
    assert len(b3) == 2