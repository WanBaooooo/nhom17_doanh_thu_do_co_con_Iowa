"""Kiem thu don vi cho module ve bieu do tieu_thu_iowa.bieu_do."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from tieu_thu_iowa.bieu_do import BoVeBieuDo, ve_bieu_do
from tieu_thu_iowa.cau_hinh import CauHinh
from tieu_thu_iowa.lop_co_so import (
    BangRongError,
    LoiCauHinhError,
    LoiDuLieuError,
    ThieuCotError,
)
from tieu_thu_iowa.phan_tich import BoPhanTich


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

    ds_hinh = ve_bieu_do(df_mau, tmp_path)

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

    with pytest.raises(BangRongError):
        ve_bieu_do(df_rong, tmp_path)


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

    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)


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

    with pytest.raises(LoiDuLieuError):
        ve_bieu_do(df_nan, tmp_path)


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

    ds_hinh = ve_bieu_do(df_it, tmp_path)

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


def test_cau_hinh_du_lieu_sao_chep_sau_va_kiem_tra_kieu() -> None:
    """Kiem tra CauHinh chong dot bien deep copy va tu choi kieu sai bang LoiCauHinhError.

    Tham so:
        Khong co.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    goc = _tao_cau_hinh_mau().du_lieu
    cau_hinh = CauHinh(goc)

    goc["phan_tich"]["top_n_quan"] = 999
    assert cau_hinh.lay("phan_tich", "top_n_quan") == 5

    ban_sao = cau_hinh.du_lieu
    ban_sao["phan_tich"]["top_n_quan"] = 888
    assert cau_hinh.lay("phan_tich", "top_n_quan") == 5

    du_lieu_muc_none = _tao_cau_hinh_mau().du_lieu
    du_lieu_muc_none["du_an"] = None
    with pytest.raises(LoiCauHinhError):
        CauHinh(du_lieu_muc_none)

    for dpi_sai in (True, False, None, "abc", 150.5, 100):
        dl = _tao_cau_hinh_mau().du_lieu
        dl["bieu_do"]["dpi"] = dpi_sai
        with pytest.raises(LoiCauHinhError):
            _ = CauHinh(dl).dpi

    for seed_sai in (True, None, "khong_phai_so", 12.5):
        dl = _tao_cau_hinh_mau().du_lieu
        dl["du_an"]["seed"] = seed_sai
        with pytest.raises(LoiCauHinhError):
            _ = CauHinh(dl).seed


def test_tong_hop_theo_tuan_loai_ca_tuan_dau_va_tuan_cuoi_thieu_ngay() -> None:
    """Kiem tra _tong_hop_theo_tuan loai tuan bien thieu ngay o ca hai dau.

    Tham so:
        Khong co.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_thieu_hai_dau = pd.DataFrame(
        {
            "ordered_on": pd.to_datetime(
                ["2024-10-06", "2024-10-07", "2024-10-14", "2024-10-21"]
            ),
            "sales_dollars": [100.0, 1000.0, 1200.0, 150.0],
        }
    )
    theo_tuan, ghi_chu = BoVeBieuDo._tong_hop_theo_tuan(df_thieu_hai_dau, "sales_dollars")
    assert theo_tuan["tuan"].dt.strftime("%Y-%m-%d").tolist() == ["2024-10-07", "2024-10-14"]
    assert ghi_chu is not None
    assert "đầu" in ghi_chu and "cuối" in ghi_chu

    df_du_tuan = pd.DataFrame(
        {
            "ordered_on": pd.to_datetime(
                ["2024-10-07", "2024-10-14", "2024-10-21", "2024-10-27"]
            ),
            "sales_dollars": [1000.0, 1100.0, 900.0, 300.0],
        }
    )
    theo_tuan_du, ghi_chu_du = BoVeBieuDo._tong_hop_theo_tuan(df_du_tuan, "sales_dollars")
    assert len(theo_tuan_du) == 3
    assert ghi_chu_du is None


def test_ve_bieu_do_co_cau_nhieu_hon_10_danh_muc_gop_vao_khac(tmp_path: Path) -> None:
    """Kiem tra H3 gop danh muc thu 10+ vao nhom Khac de tong thanh va nhan khop 100%.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    cac_dong = [
        {
            "invoice_id": f"INV-{i}",
            "ordered_on": pd.Timestamp("2024-10-15"),
            "county_fips_code": "19153",
            "county_name": "POLK",
            "population": 500_000,
            "category_name": f"CAT_{i:02d}",
            "sales_dollars": float(100 + i * 10),
            "sales_bottles": 10,
            "sales_liters": 7.5,
        }
        for i in range(15)
    ]
    df_cat = pd.DataFrame(cac_dong)
    bo_ve = BoVeBieuDo(cau_hinh=_tao_cau_hinh_mau())
    bang_quan = BoPhanTich(df_cat, cau_hinh=_tao_cau_hinh_mau()).tinh_chi_so_tren_1000_dan()

    thong_tin_ve: dict[str, object] = {}
    luu_goc = bo_ve._luu_hinh

    def kiem_tra_truoc_luu(fig: plt.Figure, duong_dan: Path) -> Path:
        ax = fig.axes[0]
        nhan_y = [t.get_text() for t in ax.get_yticklabels()]
        do_rong_top = [p.get_width() for p in ax.containers[0]]
        do_rong_bang = [p.get_width() for p in ax.containers[1]]
        nhan_text = [t.get_text() for t in ax.texts]
        thong_tin_ve["nhan_y"] = nhan_y
        thong_tin_ve["tong_top"] = sum(do_rong_top)
        thong_tin_ve["tong_bang"] = sum(do_rong_bang)
        thong_tin_ve["max_bar"] = max(do_rong_bang)
        thong_tin_ve["nhan_text"] = nhan_text
        return luu_goc(fig, duong_dan)

    bo_ve._luu_hinh = kiem_tra_truoc_luu  # type: ignore[method-assign]
    tep = bo_ve._ve_co_cau_nhom_san_pham(df_cat, bang_quan, tmp_path)

    assert tep.is_file()
    nhan_y = thong_tin_ve["nhan_y"]
    assert isinstance(nhan_y, list) and len(nhan_y) == 10
    assert nhan_y[0] == "Khác"
    assert thong_tin_ve["tong_top"] == pytest.approx(100.0, abs=1e-6)
    assert thong_tin_ve["tong_bang"] == pytest.approx(100.0, abs=1e-6)
    assert f"{float(thong_tin_ve['max_bar']):.1f}%" in thong_tin_ve["nhan_text"]


def test_ve_bieu_do_cot_nhom_toan_nan_bao_loi(tmp_path: Path) -> None:
    """Kiem tra H3 nem LoiDuLieuError khi cot nhom_san_pham toan NaN.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_nan = _tao_du_lieu_mau(so_quan=3)
    df_nan["nhom_san_pham"] = np.nan

    with pytest.raises(LoiDuLieuError):
        BoVeBieuDo(cau_hinh=_tao_cau_hinh_mau()).ve_tat_ca(df_nan, tmp_path)


def test_ve_bieu_do_chuan_hoa_fips_va_ten_quan_thieu(tmp_path: Path) -> None:
    """Kiem tra H1/H2/H3 khong crash khi county_name la None va khop FIPS dang float/str.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_bien = _tao_du_lieu_mau(so_quan=4)
    df_bien["county_fips_code"] = df_bien["county_fips_code"].astype(float)
    df_bien.loc[df_bien["county_name"] == "COUNTY_1", "county_name"] = None

    bo_ve = BoVeBieuDo(cau_hinh=_tao_cau_hinh_mau())
    bang_quan = BoPhanTich(df_bien, cau_hinh=_tao_cau_hinh_mau()).tinh_chi_so_tren_1000_dan()
    bang_quan_str = bang_quan.copy()
    bang_quan_str["county_fips_code"] = (
        bang_quan_str["county_fips_code"].astype(int).astype(str)
    )

    tong_top_h3: list[float] = []
    luu_goc = bo_ve._luu_hinh

    def luu_kiem_tra(fig: plt.Figure, duong_dan: Path) -> Path:
        ax = fig.axes[0]
        tong_top_h3.append(sum(p.get_width() for p in ax.containers[0]))
        return luu_goc(fig, duong_dan)

    tep_h1 = bo_ve._ve_top_va_bottom_quan(bang_quan, tmp_path)
    tep_h2 = bo_ve._ve_tuong_quan_doanh_thu_va_so_chai(bang_quan, tmp_path)
    bo_ve._luu_hinh = luu_kiem_tra  # type: ignore[method-assign]
    tep_h3 = bo_ve._ve_co_cau_nhom_san_pham(df_bien, bang_quan_str, tmp_path)

    assert tep_h1.is_file() and tep_h2.is_file() and tep_h3.is_file()
    assert tong_top_h3[0] == pytest.approx(100.0, abs=1e-6)


def test_ve_bieu_do_ma_ky_co_ky_tu_dac_biet_va_dinh_dang_sai(tmp_path: Path) -> None:
    """Kiem tra ma_ky tu lam sach ky tu '/' va dinh_dang sai nem LoiCauHinhError.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    dl = _tao_cau_hinh_mau().du_lieu
    dl["bo_loc_thoi_gian"]["ma_ky_phan_tich"] = "Q4/2024"
    bo_ve = BoVeBieuDo(cau_hinh=CauHinh(dl))
    assert bo_ve.ma_ky == "q4_2024"

    ds_hinh = bo_ve.ve_tat_ca(_tao_du_lieu_mau(so_quan=3), tmp_path)
    assert len(ds_hinh) == 5
    assert all(p.is_file() for p in ds_hinh)

    dl_sai = _tao_cau_hinh_mau().du_lieu
    dl_sai["bieu_do"]["dinh_dang"] = "../png"
    with pytest.raises(LoiCauHinhError):
        _ = BoVeBieuDo(cau_hinh=CauHinh(dl_sai)).dinh_dang


def test_ve_bieu_do_chu_thich_h1_it_quan_va_gia_tri_am_dong_figure(tmp_path: Path) -> None:
    """Kiem tra legend H1 khi <=15 quan, mo rong truc khi co gia tri am va dong Figure.

    Tham so:
        tmp_path: thu muc tam do pytest cung cap.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    df_am = _tao_du_lieu_mau(so_quan=8)
    df_am.loc[df_am["county_name"] == "COUNTY_8", "sales_dollars"] = -5000.0
    df_am.loc[df_am["county_name"] == "COUNTY_8", "sales_bottles"] = -250

    bo_ve = BoVeBieuDo(cau_hinh=_tao_cau_hinh_mau())
    bang_quan = BoPhanTich(df_am, cau_hinh=_tao_cau_hinh_mau()).tinh_chi_so_tren_1000_dan()

    ket_qua_h1: dict[str, object] = {}
    luu_goc = bo_ve._luu_hinh

    def kiem_tra_h1(fig: plt.Figure, duong_dan: Path) -> Path:
        ax = fig.axes[0]
        leg = ax.get_legend()
        ket_qua_h1["labels"] = [t.get_text() for t in leg.get_texts()] if leg else []
        ket_qua_h1["xlim"] = ax.get_xlim()
        return luu_goc(fig, duong_dan)

    bo_ve._luu_hinh = kiem_tra_h1  # type: ignore[method-assign]
    bo_ve._ve_top_va_bottom_quan(bang_quan, tmp_path)

    labels = ket_qua_h1["labels"]
    assert isinstance(labels, list)
    assert "Các quận còn lại" in labels
    assert any("USD" in lb and "." in lb.split()[-2] for lb in labels)
    assert float(ket_qua_h1["xlim"][0]) < 0.0  # type: ignore[index]

    so_fig_truoc = len(plt.get_fignums())
    fig_loi, _ = plt.subplots()
    with pytest.raises(OSError):
        bo_ve._luu_hinh = luu_goc  # type: ignore[method-assign]
        bo_ve._luu_hinh(fig_loi, tmp_path / "thu_muc_khong_ton_tai" / "loi.png")
    assert len(plt.get_fignums()) == so_fig_truoc


def test_cau_hinh_tu_tep_du_khoa_mo_rong_n6() -> None:
    """Kiem tra cau_hinh.yaml co du cac khoa cau hinh mo rong cho lam_sach va phan_tich.

    Tham so:
        Khong co.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong co.
    """
    tep_yaml = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    cau_hinh = CauHinh.tu_tep(tep_yaml)

    cot_dia_ly = cau_hinh.lay("lam_sach", "cot_dia_ly_dien_bu")
    cot_so = cau_hinh.lay("lam_sach", "cot_so_can_ep")
    cap_dong_bo = cau_hinh.lay("lam_sach", "cap_dong_bo_id_ten")
    tep_co_cau = cau_hinh.lay("phan_tich", "tep_bang_co_cau")

    assert isinstance(cot_dia_ly, list) and "county_fips_code" in cot_dia_ly
    assert isinstance(cot_so, list) and "sales_dollars" in cot_so
    assert isinstance(cap_dong_bo, list) and ["store_no", "store_name"] in cap_dong_bo
    assert tep_co_cau == "b4_co_cau_danh_muc_top5_vs_toan_bang.csv"
