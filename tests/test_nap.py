"""Kiem thu don vi cho module nap du lieu (src/tieu_thu_iowa/nap.py)."""

import json
from pathlib import Path

import pandas as pd
import pytest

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
        "invoice_id,ordered_on,store_zip_code,county_fips_code,county_name,"
        "category_name,state_bottle_cost,state_bottle_retail,sales_bottles,sales_dollars\n"
        "INV-01,2024-10-05,50309,19153,Polk,VODKA,5.0,7.5,2,15.0\n"
        "INV-02,2024-12-31,52240,19103,Johnson,WHISKEY,10.0,15.0,1,15.0\n",
        encoding="utf-8",
    )
    tep_q2.write_text(
        "invoice_id,ordered_on,store_zip_code,county_fips_code,county_name,"
        "category_name,state_bottle_cost,state_bottle_retail,sales_bottles,sales_dollars\n"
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


def test_nap_du_lieu_csv_va_json() -> None:
    """Ham nap_du_lieu tra ve DataFrame khi truyen duong dan CSV va JSON hop le."""
    df_gd = nap_du_lieu(duong_dan=TEP_CSV_MAU)
    df_ds = nap_du_lieu(duong_dan=TEP_JSON_MAU)

    assert isinstance(df_gd, pd.DataFrame) and not df_gd.empty
    assert isinstance(df_ds, pd.DataFrame) and not df_ds.empty


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Test bien: nap_du_lieu nem ThieuCotError khi tep CSV thieu cot bat buoc."""
    tep_loi = tmp_path / "thieu_cot.csv"
    tep_loi.write_text("invoice_id,ordered_on\nINV-01,2024-10-10\n", encoding="utf-8")

    with pytest.raises(ThieuCotError):
        nap_du_lieu(tep_loi)


def test_nap_du_lieu_dinh_dang_khong_ho_tro(tmp_path: Path) -> None:
    """Test bien: nap_du_lieu nem LoiDuLieuError khi truyen tep khong phai CSV/JSON."""
    tep_yaml = tmp_path / "cau_hinh.yaml"
    tep_yaml.write_text("nam_dan_so: 2024\n", encoding="utf-8")

    with pytest.raises(LoiDuLieuError):
        nap_du_lieu(tep_yaml)


def test_nap_csv_giu_giao_dich_co_gio_ngay_cuoi_h6(tmp_path: Path) -> None:
    """R4/H6: giao dich 2024-12-31 15:30:00 khong bi loai khi ngay_ket_thuc='2024-12-31'."""
    tep = tmp_path / "ngay_cuoi.csv"
    tep.write_text(
        "invoice_id,ordered_on,sales_dollars\n"
        "INV-1,2024-12-31 00:00:00,100.0\n"
        "INV-2,2024-12-31 15:30:00,200.0\n"
        "INV-3,2025-01-01 00:00:00,300.0\n",
        encoding="utf-8",
    )
    df = NapCsv(tep, ngay_bat_dau="2024-10-01", ngay_ket_thuc="2024-12-31").doc()
    assert df["invoice_id"].tolist() == ["INV-1", "INV-2"]


def test_nap_csv_thieu_cot_ordered_on_nem_thieu_cot_error_m3(tmp_path: Path) -> None:
    """R7/M3: loc thoi gian khi cot_bat_buoc=None nhung thieu ordered_on phai nem ThieuCotError."""
    tep = tmp_path / "khong_co_ngay.csv"
    tep.write_text("invoice_id,sales_dollars\nINV-1,50.0\n", encoding="utf-8")
    with pytest.raises(ThieuCotError):
        NapCsv(tep, cot_bat_buoc=None, ngay_bat_dau="2024-10-01").doc()


def test_nap_csv_thu_muc_khong_phan_biet_hoa_thuong_m3(tmp_path: Path) -> None:
    """M3: thu muc chua tep duoi .CSV viet hoa van duoc nap day du."""
    (tmp_path / "DU_LIEU.CSV").write_text(
        "invoice_id,ordered_on,sales_dollars\nINV-1,2024-10-15,10.0\n",
        encoding="utf-8",
    )
    df = NapCsv(tmp_path).doc()
    assert len(df) == 1


def test_nap_json_dict_don_nem_loi_du_lieu_error_m2(tmp_path: Path) -> None:
    """R5/M2: tep JSON la dict 1 ban ghi phai boc thanh LoiDuLieuError."""
    tep = tmp_path / "dict_don.json"
    tep.write_text(
        json.dumps(
            {
                "county_fips_code": "19153",
                "calendar_year": 2024,
                "population": 500000,
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(LoiDuLieuError):
        NapJson(tep, nam_dan_so=2024).doc()


def test_nap_json_calendar_year_tron_int_va_iso_m2(tmp_path: Path) -> None:
    """R6/M2: calendar_year tron so nguyen 2024 va chuoi ISO 2024-07-01 giu du ca 2 dong."""
    tep = tmp_path / "tron_nam.json"
    du_lieu = [
        {"county_fips_code": "19153", "calendar_year": 2024, "population": 500000},
        {
            "county_fips_code": "19059",
            "calendar_year": "2024-07-01T00:00:00.000",
            "population": 18000,
        },
        {"county_fips_code": "19051", "calendar_year": 2023, "population": 9000},
    ]
    tep.write_text(json.dumps(du_lieu), encoding="utf-8")
    df = NapJson(tep, nam_dan_so=2024).doc()
    assert sorted(df["county_fips_code"].tolist()) == ["19059", "19153"]
