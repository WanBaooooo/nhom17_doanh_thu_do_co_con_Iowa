"""Kiem thu don vi cho module nap du lieu (src/tieu_thu_iowa/nap.py)."""

import json
from pathlib import Path

import pandas as pd
import pytest

from tieu_thu_iowa.cau_hinh import CauHinh
from tieu_thu_iowa.lop_co_so import BangRongError, LoiDuLieuError, ThieuCotError
from tieu_thu_iowa.nap import NapCsv, NapJson, nap_du_lieu

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
TEP_CSV_MAU = THU_MUC_MAU / "giao_dich_mau.csv"
TEP_JSON_MAU = THU_MUC_MAU / "dan_so_mau.json"


def test_kich_thuoc_tep_mau_nho_hon_100kb() -> None:
    """Hai tep du lieu mau phai ton tai va co dung luong duoi 100 KB."""
    assert TEP_CSV_MAU.is_file()
    assert TEP_JSON_MAU.is_file()
    assert TEP_CSV_MAU.stat().st_size < 100 * 1024
    assert TEP_JSON_MAU.stat().st_size < 100 * 1024


def test_nap_csv_tep_mau_va_loc_quy_4(tmp_path: Path) -> None:
    """NapCsv doc nhieu tep CSV trong thu muc va loc dung khoang ngay Quy 4/2024."""
    tep_q4 = tmp_path / "gd_q4.csv"
    tep_q2 = tmp_path / "gd_q2.csv"

    tep_q4.write_text(
        "invoice_id,ordered_on,store_zip_code,county_fips_code,county_name,category_name,state_bottle_cost,state_bottle_retail,sales_bottles,sales_dollars\n"
        "INV-01,2024-10-05,50309,19153,Polk,VODKA,5.0,7.5,2,15.0\n"
        "INV-02,2024-12-31,52240,19103,Johnson,WHISKEY,10.0,15.0,1,15.0\n",
        encoding="utf-8",
    )
    tep_q2.write_text(
        "invoice_id,ordered_on,store_zip_code,county_fips_code,county_name,category_name,state_bottle_cost,state_bottle_retail,sales_bottles,sales_dollars\n"
        "INV-03,2024-05-15,50309,19153,Polk,VODKA,5.0,7.5,2,15.0\n",
        encoding="utf-8",
    )

    bo_nap = NapCsv(
        duong_dan=tmp_path,
        cot_bat_buoc=["invoice_id", "ordered_on", "sales_dollars"],
        ngay_bat_dau="2024-10-01",
        ngay_ket_thuc="2024-12-31",
    )
    df = bo_nap.doc()

    assert len(df) == 2
    assert set(df["invoice_id"]) == {"INV-01", "INV-02"}


def test_nap_csv_thieu_cot_bao_loi(tmp_path: Path) -> None:
    """NapCsv nem ThieuCotError khi tep CSV thieu cot bat buoc."""
    tep_loi = tmp_path / "thieu_cot.csv"
    tep_loi.write_text("invoice_id,ordered_on\nINV-01,2024-10-10\n", encoding="utf-8")

    bo_nap = NapCsv(duong_dan=tep_loi, cot_bat_buoc=["invoice_id", "sales_dollars"])
    with pytest.raises(ThieuCotError):
        bo_nap.doc()


def test_nap_csv_duong_dan_khong_ton_tai() -> None:
    """NapCsv nem LoiDuLieuError khi duong dan khong ton tai."""
    with pytest.raises(LoiDuLieuError):
        NapCsv(duong_dan="duong/dan/khong/ton/tai.csv")


def test_nap_json_loc_theo_nam(tmp_path: Path) -> None:
    """NapJson doc dung danh sach ban ghi va loc theo nam dan so."""
    tep_json = tmp_path / "dan_so.json"
    du_lieu = [
        {
            "county_fips_code": "19153",
            "geographic_name": "Polk County, Iowa",
            "calendar_year": 2024,
            "population": 510000,
        },
        {
            "county_fips_code": "19153",
            "geographic_name": "Polk County, Iowa",
            "calendar_year": 2023,
            "population": 505000,
        },
    ]
    tep_json.write_text(json.dumps(du_lieu), encoding="utf-8")

    bo_nap = NapJson(
        duong_dan=tep_json,
        cot_bat_buoc=["county_fips_code", "calendar_year", "population"],
        nam_dan_so=2024,
    )
    df = bo_nap.doc()

    assert len(df) == 1
    assert int(df.iloc[0]["population"]) == 510000


def test_nap_json_rong_bao_loi(tmp_path: Path) -> None:
    """NapJson nem BangRongError khi tep JSON la danh sach rong."""
    tep_rong = tmp_path / "rong.json"
    tep_rong.write_text("[]", encoding="utf-8")

    bo_nap = NapJson(duong_dan=tep_rong, cot_bat_buoc=["county_fips_code"])
    with pytest.raises(BangRongError):
        bo_nap.doc()


def test_nap_du_lieu_tu_cau_hinh() -> None:
    """Ham nap_du_lieu tra ve cap (df_giao_dich, df_dan_so) khi truyen CauHinh."""
    cau_hinh = CauHinh(
        {
            "du_an": {"nhom": "17", "seed": 202617},
            "duong_dan": {
                "thu_muc_giao_dich_tho": str(TEP_CSV_MAU),
                "tep_dan_so_tho": str(TEP_JSON_MAU),
            },
            "bo_loc_thoi_gian": {
                "ngay_bat_dau": "2024-10-01",
                "ngay_ket_thuc": "2024-12-31",
                "nam_dan_so": 2024,
            },
            "cot_du_lieu": {
                "giao_dich_bat_buoc": ["invoice_id", "ordered_on", "sales_dollars"],
                "dan_so_bat_buoc": ["county_fips_code", "calendar_year", "population"],
            },
            "lam_sach": {},
            "phan_tich": {},
            "bieu_do": {"dpi": 150},
        }
    )

    df_gd, df_ds = nap_du_lieu(cau_hinh)
    assert isinstance(df_gd, pd.DataFrame) and not df_gd.empty
    assert isinstance(df_ds, pd.DataFrame) and not df_ds.empty
