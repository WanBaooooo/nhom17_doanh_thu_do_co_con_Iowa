"""Kiem thu don vi cho module ve bieu do tieu_thu_iowa.bieu_do."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tieu_thu_iowa.bieu_do import BoVeBieuDo, ve_bieu_do
from tieu_thu_iowa.cau_hinh import CauHinh
from tieu_thu_iowa.lop_co_so import BangRongError, LoiDuLieuError, ThieuCotError


def _tao_cau_hinh_mau() -> CauHinh:
    """Tao doi tuong CauHinh nho gon trong bo nho de kiem thu offline.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong CauHinh hop le voi dpi=150 va dinh_dang='png'.

    Ngoai le:
        Khong co.
    """
    return CauHinh(
        {
            "du_an": {"nhom": "17", "thanh_vien": ["25280095"], "cau_hoi": "", "seed": 202617},
            "duong_dan": {"thu_muc_hinh": "ket_qua/hinh"},
            "bo_loc_thoi_gian": {
                "ngay_bat_dau": "2024-10-01",
                "ngay_ket_thuc": "2024-12-31",
                "nam_dan_so": 2024,
                "nhan_ky_phan_tich": "Quý 4/2024",
                "ma_ky_phan_tich": "q4_2024",
            },
            "cot_du_lieu": {},
            "lam_sach": {},
            "phan_tich": {"don_vi_dan_so": 1000, "top_n_quan": 5},
            "bieu_do": {"dpi": 150, "dinh_dang": "png"},
        }
    )


def _tao_du_lieu_mau(so_quan: int = 8) -> pd.DataFrame:
    """Tao DataFrame sach mau mo phong du lieu giao dich hop nhat dan so.

    Tham so:
        so_quan: so luong quan gia lap can tao.

    Tra ve:
        DataFrame day du cac cot can thiet de ve bieu do.

    Ngoai le:
        Khong co.
    """
    cac_nhom = ["Whiskey", "Vodka", "Rum", "Tequila", "Liqueurs"]
    cac_ngay = pd.date_range("2024-10-05", periods=8, freq="10D")
    cac_dong: list[dict[str, object]] = []

    for i in range(so_quan):
        fips = f"19{101 + i * 2:03d}"
        ten_quan = f"COUNTY_{i + 1}"
        dan_so = 15_000 + i * 25_000
        for j, nhom in enumerate(cac_nhom):
            doanh_thu = float((so_quan - i) * 1200 + (j + 1) * 450)
            so_chai = int(doanh_thu / 18)
            cac_dong.append(
                {
                    "invoice_id": f"INV-{i}-{j}",
                    "ordered_on": cac_ngay[(i + j) % len(cac_ngay)],
                    "county_fips_code": fips,
                    "county_name": ten_quan,
                    "population": dan_so,
                    "nhom_san_pham": nhom,
                    "category_name": f"AMERICAN {nhom.upper()}",
                    "sales_dollars": doanh_thu,
                    "sales_bottles": so_chai,
                    "sales_liters": round(so_chai * 0.75, 2),
                }
            )
    return pd.DataFrame(cac_dong)


def test_ve_bieu_do_tao_du_5_tep_png(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do xuat du 5 tep PNG hop le va khong rong.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_mau = _tao_du_lieu_mau(so_quan=16)
    cau_hinh = _tao_cau_hinh_mau()

    ds_hinh = ve_bieu_do(df_mau, tmp_path, cau_hinh=cau_hinh)

    assert len(ds_hinh) == 5
    for tep in ds_hinh:
        assert isinstance(tep, Path)
        assert tep.is_file()
        assert tep.suffix == ".png"
        du_lieu_tep = tep.read_bytes()
        assert len(du_lieu_tep) > 1000
        assert du_lieu_tep[:8] == b"\x89PNG\r\n\x1a\n"


def test_ve_bieu_do_bang_rong_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bang du lieu rong phat ra BangRongError.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_rong = pd.DataFrame(columns=["county_fips_code", "county_name", "sales_dollars"])
    cau_hinh = _tao_cau_hinh_mau()

    with pytest.raises(BangRongError):
        ve_bieu_do(df_rong, tmp_path, cau_hinh=cau_hinh)


def test_ve_bieu_do_thieu_cot_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bang thieu cot bat buoc phat ra ThieuCotError.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_thieu = pd.DataFrame(
        {
            "county_fips_code": ["19153"],
            "county_name": ["POLK"],
            "sales_dollars": [1000.0],
        }
    )
    cau_hinh = _tao_cau_hinh_mau()

    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path, cau_hinh=cau_hinh)


def test_ve_bieu_do_cot_dan_so_toan_nan_bao_loi(tmp_path: Path) -> None:
    """Kiem tra bang co cot population toan NaN phat ra LoiDuLieuError.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_nan = _tao_du_lieu_mau(so_quan=3)
    df_nan["population"] = np.nan
    cau_hinh = _tao_cau_hinh_mau()

    with pytest.raises(LoiDuLieuError):
        ve_bieu_do(df_nan, tmp_path, cau_hinh=cau_hinh)


def test_ve_bieu_do_it_quan_va_khong_co_nhom_san_pham(tmp_path: Path) -> None:
    """Kiem tra ve duoc bieu do khi so quan nho hon 5 va dung category_name.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_it = _tao_du_lieu_mau(so_quan=2).drop(columns=["nhom_san_pham"])
    cau_hinh = _tao_cau_hinh_mau()

    ds_hinh = ve_bieu_do(df_it, tmp_path, cau_hinh=cau_hinh)

    assert len(ds_hinh) == 5
    assert all(tep.is_file() for tep in ds_hinh)


def test_bo_ve_bieu_do_thuoc_tinh_va_repr() -> None:
    """Kiem tra thuoc tinh dpi, dinh_dang va phuong thuc __repr__ cua BoVeBieuDo.

    Tham so:
        Khong co.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    cau_hinh = _tao_cau_hinh_mau()
    bo_ve = BoVeBieuDo(cau_hinh=cau_hinh)

    assert bo_ve.dpi == 150
    assert bo_ve.dinh_dang == "png"
    assert repr(bo_ve) == "BoVeBieuDo(dpi=150)"