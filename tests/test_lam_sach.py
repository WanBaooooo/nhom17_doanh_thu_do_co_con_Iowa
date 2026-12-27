"""Kiem thu don vi, ca bien va kiem thu bat bien tinh tay cho mo-dun lam_sach."""

from pathlib import Path

import pandas as pd
import pytest
import yaml

from tieu_thu_iowa.cau_hinh import CauHinh
from tieu_thu_iowa.lam_sach import (
    BoHopNhat,
    BoLamSach,
    lam_sach,
    thong_ke_lam_sach,
)
from tieu_thu_iowa.lop_co_so import BangRongError, LoiDuLieuError, ThieuCotError
from tieu_thu_iowa.nap import NapJson

DU_LIEU_MAU = Path(__file__).parent / "du_lieu_mau"
TEP_GIAO_DICH = DU_LIEU_MAU / "giao_dich_bat_bien.csv"
TEP_DAN_SO = DU_LIEU_MAU / "dan_so_bat_bien.json"

COT_DAN_SO = ["county_fips_code", "geographic_name", "calendar_year", "population"]


# =====================================================================
# 1. CA BIEN BANG RONG (Toan phu trach)
# Moi ham nhan bang rong deu phai nem BangRongError, khong tra ve ket qua im lang.
# =====================================================================


def test_lam_sach_bang_rong() -> None:
    """lam_sach voi bang rong (khong cot, hoac chi co tieu de) phai nem BangRongError."""
    with pytest.raises(BangRongError, match="Khong the lam sach bang du lieu rong."):
        lam_sach(pd.DataFrame())

    cot = list(pd.read_csv(TEP_GIAO_DICH, nrows=0).columns)
    with pytest.raises(BangRongError, match="Khong the lam sach bang du lieu rong."):
        lam_sach(pd.DataFrame(columns=cot))


def test_thong_ke_lam_sach_bang_rong() -> None:
    """thong_ke_lam_sach voi bang truoc rong (khong cot hoac chi co tieu de) nem BangRongError."""
    df_khong_cot = pd.DataFrame()
    with pytest.raises(BangRongError):
        thong_ke_lam_sach(df_khong_cot, df_khong_cot)

    cot = list(pd.read_csv(TEP_GIAO_DICH, nrows=0).columns)
    df_chi_co_ten_cot = pd.DataFrame(columns=cot)
    with pytest.raises(BangRongError):
        thong_ke_lam_sach(df_chi_co_ten_cot, df_chi_co_ten_cot)


def test_chuan_hoa_danh_muc_bang_rong() -> None:
    """chuan_hoa_danh_muc voi bang rong phai nem BangRongError."""
    with pytest.raises(BangRongError):
        BoLamSach().chuan_hoa_danh_muc(pd.DataFrame())

    cot = list(pd.read_csv(TEP_GIAO_DICH, nrows=0).columns)
    with pytest.raises(BangRongError):
        BoLamSach().chuan_hoa_danh_muc(pd.DataFrame(columns=cot))


def test_hop_nhat_giao_dich_rong() -> None:
    """hop_nhat voi bang giao dich rong phai nem BangRongError."""
    dan_so = NapJson(TEP_DAN_SO).doc()
    with pytest.raises(BangRongError, match="giao_dich"):
        BoHopNhat().hop_nhat(pd.DataFrame(), dan_so)
    with pytest.raises(BangRongError, match="giao_dich"):
        BoHopNhat().hop_nhat(pd.DataFrame(columns=["county_fips_code"]), dan_so)


def test_hop_nhat_dan_so_rong() -> None:
    """hop_nhat voi bang dan so rong phai nem BangRongError."""
    giao_dich = pd.DataFrame({"county_fips_code": ["19153"]})
    with pytest.raises(BangRongError, match="dan_so"):
        BoHopNhat().hop_nhat(giao_dich, pd.DataFrame())
    with pytest.raises(BangRongError, match="dan_so"):
        BoHopNhat().hop_nhat(giao_dich, pd.DataFrame(columns=COT_DAN_SO))


def test_chuan_hoa_dan_so_bang_rong() -> None:
    """chuan_hoa_dan_so voi bang dan so rong phai nem BangRongError."""
    with pytest.raises(BangRongError):
        BoHopNhat().chuan_hoa_dan_so(pd.DataFrame())
    with pytest.raises(BangRongError):
        BoHopNhat().chuan_hoa_dan_so(pd.DataFrame(columns=COT_DAN_SO))


def test_chuan_hoa_dan_so_rong_sau_khi_loc_nam() -> None:
    """Dan so khong rong nhung khong co dong nao cua nam can loc phai nem BangRongError."""
    dan_so = NapJson(TEP_DAN_SO).doc()
    chi_nam_2023 = dan_so[dan_so["calendar_year"].str.startswith("2023")]
    assert not chi_nam_2023.empty

    with pytest.raises(BangRongError, match="Khong tim thay du lieu dan so"):
        BoHopNhat().chuan_hoa_dan_so(chi_nam_2023)

    giao_dich = pd.DataFrame({"county_fips_code": ["19113"]})
    with pytest.raises(BangRongError, match="Khong tim thay du lieu dan so"):
        BoHopNhat().hop_nhat(giao_dich, chi_nam_2023)


# =====================================================================
# 2. KIEM THU BAT BIEN TINH TAY (Toan phu trach)
#
# Dap so tinh tay tren giao_dich_bat_bien.csv voi cau_hinh.yaml.
# thong_ke doi chieu giua 'truoc' (loc ve pham vi Q4 gom 6 dong, bo INV-006
# ngay 2024-09-10) va 'sau = lam_sach(truoc)' (5 dong):
#   gia_tri_thieu      = 3   INV-003 thieu 3 o (store_address, store_city,
#                            store_zip_code); sau lam_sach duoc dien bu du -> 0.
#   ban_ghi_trung      = 1   INV-001 lap hai lan, giong het tung o.
#   kieu_sai           = 41  ordered_on 6 o + cot ma da ep sang string:
#                            store_no 6, store_zip_code 5 (tru o NA o INV-003),
#                            county_fips_code 6, category_code 6,
#                            vendor_number 6, item_no 6.
#   danh_muc_chuan_hoa = 4   INV-001 (2 dong) x store_name, vendor_name co hai dau
#                            cach lien nhau.
# Nhom san pham (sau lam_sach, 5 dong Q4): Vodka, Whiskey, Rum, Rum, Liqueurs.
# Hop nhat voi dan so 2024: INV-005 (fips 19999) la dong duy nhat khong khop.
# =====================================================================


def test_thong_ke_lam_sach_bat_bien() -> None:
    """Doi chieu thong_ke_lam_sach va nhom san pham voi so lieu tinh tay tren tep mau."""
    truoc = pd.read_csv(TEP_GIAO_DICH)
    ban_goc = truoc.copy()

    sau = lam_sach(truoc)
    ket_qua = thong_ke_lam_sach(truoc, sau)

    assert ket_qua == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 1,
        "kieu_sai": 41,
        "danh_muc_chuan_hoa": 4,
    }
    assert all(type(gia_tri) is int for gia_tri in ket_qua.values())

    pd.testing.assert_frame_equal(truoc, ban_goc)
    assert list(sau["nhom_san_pham"]) == [
        "Vodka",
        "Whiskey",
        "Rum",
        "Rum",
        "Liqueurs",
    ]


def test_hop_nhat_bat_bien_khoa_khong_khop() -> None:
    """Ghep 6 giao dich (da bo trung) voi dan so 2024: 5 dong khop, INV-005 khong khop."""
    sau = BoLamSach().chuan_hoa_danh_muc(pd.read_csv(TEP_GIAO_DICH)).drop_duplicates()
    dan_so = NapJson(TEP_DAN_SO).doc()

    bo_hop_nhat = BoHopNhat()
    df_ghep = bo_hop_nhat.hop_nhat(sau, dan_so)
    dan_theo_don = df_ghep.set_index("invoice_id")["population"]

    assert len(df_ghep) == 6
    assert bo_hop_nhat.so_dong_khong_khop == 1
    assert dan_theo_don["INV-001"] == 230500
    assert dan_theo_don["INV-003"] == 510000
    assert pd.isna(dan_theo_don["INV-005"])


def test_lam_sach_toan_trinh_bat_bien() -> None:
    """Kiem thu bat bien cho ham tong lam_sach(df) tren tep mau 7 dong."""
    truoc = pd.read_csv(TEP_GIAO_DICH)
    ban_goc = truoc.copy()

    df_sach = lam_sach(truoc)

    pd.testing.assert_frame_equal(truoc, ban_goc)

    # 2. Xoa 1 dong trung (INV-001 lap); xoa 2 cot rong 100%
    assert len(df_sach) == 5
    assert "INV-006" not in df_sach["invoice_id"].values
    assert "state_bottle_cost" not in df_sach.columns
    assert "state_bottle_retail" not in df_sach.columns
    assert "nhom_san_pham" in df_sach.columns

    don_theo_ma = df_sach.set_index("invoice_id")
    assert don_theo_ma.loc["INV-001", "county_fips_code"] == "19113"
    assert pd.api.types.is_datetime64_any_dtype(df_sach["ordered_on"])
    assert don_theo_ma.loc["RINV-004", "sales_bottles"] == -2


def test_thong_ke_lam_sach_khong_tron_pham_vi_va_trung_sau_chuan_hoa() -> None:
    """thong_ke khong dem nham NA ngoai pham vi thoi gian/cot bi xoa 
    va bat trung lap sau chuan hoa."""
    df_mau = pd.DataFrame(
        {
            "invoice_id": ["INV-Q1", "INV-Q4"],
            "ordered_on": ["2024-02-15", "2024-10-15"],
            "store_no": [1, 2],
            "store_name": ["A", "B"],
            "store_address": [None, "100 MAIN"],
            "store_city": [None, "AMES"],
            "store_zip_code": [50010.0, 50010.0],
            "county_fips_code": [19169.0, 19169.0],
            "county_name": ["STORY", "STORY"],
            "category_code": [1031200, 1031200],
            "category_name": ["VODKA", "VODKA"],
            "vendor_number": [260, 260],
            "vendor_name": ["V", "V"],
            "item_no": [1, 1],
            "im_desc": ["D", "D"],
            "sales_bottles": [1, 1],
            "sales_dollars": [10.0, 10.0],
            "sales_liters": [1.0, 1.0],
            "cot_phu_rong": [None, None],
        } 
    )
    tk_loc = thong_ke_lam_sach(df_mau, lam_sach(df_mau))
    assert tk_loc["gia_tri_thieu"] == 0

    df_trung = pd.concat([df_mau.iloc[[1]], df_mau.iloc[[1]]], ignore_index=True)
    df_trung.loc[1, "store_name"] = "  B  "
    tk_trung = thong_ke_lam_sach(df_trung, lam_sach(df_trung))
    assert tk_trung["ban_ghi_trung"] == 1

    tk_khong_doi = thong_ke_lam_sach(df_mau, df_mau.copy())
    assert tk_khong_doi["kieu_sai"] == 0


def test_bo_hop_nhat_chuan_hoa_fips_va_dan_so_bien() -> None:
    """chuan_hoa_ma_fips khong ep rong thanh 00000; chuan_hoa_dan_so loc population <= 0."""
    kq_fips = BoHopNhat.chuan_hoa_ma_fips(
        pd.Series(["", "  ", "19153.00", "123", "NA", "UNKNOWN", None])
    )
    assert pd.isna(kq_fips.iloc[0])
    assert pd.isna(kq_fips.iloc[1])
    assert pd.isna(kq_fips.iloc[6])
    assert kq_fips.iloc[2] == "19153"
    assert kq_fips.iloc[3] == "00123"
    assert kq_fips.iloc[4] == "NA"
    assert kq_fips.iloc[5] == "UNKNOWN"

    bo_hn = BoHopNhat()
    df_ds = pd.DataFrame(
        {
            "county_fips_code": ["19153", "19113", "19001"],
            "geographic_name": ["Polk", "Linn", "Adair"],
            "calendar_year": [2024, 2024, 2024],
            "population": [500000, 0, -500],
        }
    )
    df_sach = bo_hn.chuan_hoa_dan_so(df_ds)
    assert df_sach["population"].tolist() == [500000]

    with pytest.raises(BangRongError):
        bo_hn.chuan_hoa_dan_so(df_ds.iloc[1:].copy())



# ==============================================================
# TEST EP KIEU DU LIEU & XU LY DON TRA HANG (TRI)
# ==============================================================


def test_ep_kieu_du_lieu_bang_rong_va_thieu_cot() -> None:
    """ep_kieu_du_lieu nem BangRongError khi rong va ThieuCotError khi thieu cot."""
    bo_lam_sach = BoLamSach()
    with pytest.raises(BangRongError):
        bo_lam_sach.ep_kieu_du_lieu(pd.DataFrame())

    df_thieu = pd.DataFrame({"invoice_id": ["INV-001"], "ordered_on": ["2024-10-01"]})
    with pytest.raises(ThieuCotError):
        bo_lam_sach.ep_kieu_du_lieu(df_thieu)


def test_ep_kieu_du_lieu_va_tinh_gallon() -> None:
    """Ep dung ngay thang, 6 ma dinh danh va tinh chinh xac sales_gallons."""
    df_mau = pd.DataFrame(
        {
            "invoice_id": ["INV-001", "RINV-002"],
            "ordered_on": ["2024-10-15", "2024-11-20"],
            "store_no": [2501.0, 4129.0],
            "store_zip_code": [52402.0, 50309.0],
            "county_fips_code": [19113.0, 19153.0],
            "category_code": [1011100.0, 1031100.0],
            "vendor_number": [260.0, 434.0],
            "item_no": [11296.0, 36308.0],
            "sales_bottles": [12, -3],
            "sales_dollars": [180.0, -45.0],
            "sales_liters": [10.0, -2.25],
            "sales_gallons": [0.0, 0.0],
        }
    )
    ban_goc = df_mau.copy()

    ket_qua = BoLamSach().ep_kieu_du_lieu(df_mau)

    pd.testing.assert_frame_equal(df_mau, ban_goc)
    assert pd.api.types.is_datetime64_any_dtype(ket_qua["ordered_on"])
    assert list(ket_qua["store_no"]) == ["2501", "4129"]
    assert list(ket_qua["store_zip_code"]) == ["52402", "50309"]
    assert list(ket_qua["county_fips_code"]) == ["19113", "19153"]
    assert list(ket_qua["category_code"]) == ["1011100", "1031100"]
    assert list(ket_qua["vendor_number"]) == ["260", "434"]
    assert list(ket_qua["item_no"]) == ["11296", "36308"]
    assert pytest.approx(ket_qua.loc[0, "sales_gallons"], rel=1e-7) == 10.0 * 0.264172052
    assert pytest.approx(ket_qua.loc[1, "sales_gallons"], rel=1e-7) == -2.25 * 0.264172052


def test_xu_ly_don_tra_hang_tren_tep_mau() -> None:
    bo_lam_sach = BoLamSach()
    truoc = pd.read_csv(TEP_GIAO_DICH)
    da_ep_kieu = bo_lam_sach.ep_kieu_du_lieu(truoc)
    ket_qua = bo_lam_sach.xu_ly_don_tra_hang(da_ep_kieu)

    assert len(ket_qua) == 7
    assert "tra_hang" in ket_qua.columns
    assert ket_qua["tra_hang"].dtype == bool

    theo_ma = ket_qua.set_index("invoice_id")
    assert bool(theo_ma.loc["RINV-004", "tra_hang"]) is True
    assert bool(theo_ma.loc["INV-002", "tra_hang"]) is False
    assert theo_ma.loc["RINV-004", "sales_bottles"] == -2
    assert theo_ma.loc["RINV-004", "county_fips_code"] == "19153"


def test_ep_kieu_du_lieu_ngay_khong_hop_le() -> None:
    df_loi = pd.DataFrame(
        {
            "invoice_id": ["INV-001"],
            "ordered_on": ["khong-phai-ngay"],
            "store_no": [2501.0],
            "store_zip_code": [52402.0],
            "county_fips_code": [19113.0],
            "category_code": [1011100.0],
            "vendor_number": [260.0],
            "item_no": [11296.0],
            "sales_bottles": [6],
            "sales_dollars": [90.0],
            "sales_liters": [4.5],
        }
    )
    with pytest.raises(LoiDuLieuError, match="ordered_on"):
        BoLamSach().ep_kieu_du_lieu(df_loi)


def test_ep_kieu_du_lieu_so_khong_hop_le() -> None:
    """Gia tri khong phai so o cot so phai nem LoiDuLieuError."""
    df_loi = pd.DataFrame(
        {
            "invoice_id": ["INV-001"],
            "ordered_on": ["2024-10-15"],
            "store_no": [2501.0],
            "store_zip_code": [52402.0],
            "county_fips_code": [19113.0],
            "category_code": [1011100.0],
            "vendor_number": [260.0],
            "item_no": [11296.0],
            "sales_bottles": [6],
            "sales_dollars": ["khong-phai-so"],
            "sales_liters": [4.5],
        }
    )
    with pytest.raises(LoiDuLieuError, match="sales_dollars"):
        BoLamSach().ep_kieu_du_lieu(df_loi)


def test_xu_ly_don_tra_hang_bang_rong_va_thieu_cot() -> None:
    """xu_ly_don_tra_hang nem BangRongError khi rong va ThieuCotError khi thieu cot."""
    bo_lam_sach = BoLamSach()
    with pytest.raises(BangRongError):
        bo_lam_sach.xu_ly_don_tra_hang(pd.DataFrame())

    df_thieu = pd.DataFrame({"ordered_on": ["2024-10-01"], "sales_bottles": [2]})
    with pytest.raises(ThieuCotError):
        bo_lam_sach.xu_ly_don_tra_hang(df_thieu)


def test_xu_ly_don_tra_hang_gan_co_va_giu_don_tren_tep_mau() -> None:
    """Gan dung co tra_hang (bool) va giu nguyen don am theo cau hinh mac dinh."""
    truoc = pd.read_csv(TEP_GIAO_DICH)
    ban_goc = truoc.copy()

    ket_qua = BoLamSach().xu_ly_don_tra_hang(truoc)

    pd.testing.assert_frame_equal(truoc, ban_goc)
    assert len(ket_qua) == 7
    assert "tra_hang" in ket_qua.columns
    assert ket_qua["tra_hang"].dtype == bool

    theo_ma = ket_qua.set_index("invoice_id")
    assert bool(theo_ma.loc["RINV-004", "tra_hang"]) is True
    assert bool(theo_ma.loc["INV-002", "tra_hang"]) is False
    assert theo_ma.loc["RINV-004", "sales_bottles"] == -2


def test_xu_ly_don_tra_hang_loc_bo_khi_khong_giu() -> None:
    """Loc bo don co tien to RINV- hoac gia tri am khi giu_don_tra_hang la False."""
    du_lieu_ch = yaml.safe_load(
        (Path(__file__).resolve().parents[1] / "cau_hinh.yaml").read_text(
            encoding="utf-8"
        )
    )
    du_lieu_ch["lam_sach"]["giu_don_tra_hang"] = False
    bo_lam_sach = BoLamSach(cau_hinh=CauHinh(du_lieu_ch))

    df_mau = pd.DataFrame(
        {
            "invoice_id": ["INV-001", "RINV-002", "INV-003"],
            "sales_bottles": [6, 2, -1],
            "sales_dollars": [90.0, 30.0, 15.0],
            "sales_liters": [4.5, 1.5, 0.75],
        }
    )

    ket_qua = bo_lam_sach.xu_ly_don_tra_hang(df_mau)

    assert len(ket_qua) == 1
    assert list(ket_qua["invoice_id"]) == ["INV-001"]
    assert list(ket_qua.index) == [0]
    assert bool(ket_qua.loc[0, "tra_hang"]) is False


# =====================================================================
# 3. CA BIEN COT TOAN GIA TRI THIEU & XU LY GIA TRI THIEU (KHIEM)
# =====================================================================


def test_xu_ly_gia_tri_thieu_bang_rong() -> None:
    """xu_ly_gia_tri_thieu voi bang rong phai nem BangRongError."""
    bo_lam_sach = BoLamSach()
    with pytest.raises(BangRongError):
        bo_lam_sach.xu_ly_gia_tri_thieu(pd.DataFrame())


def test_xu_ly_cot_toan_gia_tri_thieu() -> None:
    """Kiem tra ca bien cot toan gia tri thieu, dien bu theo store_no va gan UNKNOWN."""
    bo_lam_sach = BoLamSach()
    df_mau = pd.DataFrame(
        {
            "store_no": ["1001", "1001", "1002"],
            "county_name": ["POLK", None, None],
            "county_fips_code": ["19153", None, None],
            "state_bottle_cost": [None, None, None],
            "state_bottle_retail": [None, None, None],
        }
    )
    ban_goc = df_mau.copy()

    ket_qua = bo_lam_sach.xu_ly_gia_tri_thieu(df_mau)

    # 1. Khong lam thay doi bang goc
    pd.testing.assert_frame_equal(df_mau, ban_goc)

    # 2. Loai bo 2 cot rong 100%
    assert "state_bottle_cost" not in ket_qua.columns
    assert "state_bottle_retail" not in ket_qua.columns

    # 3. Dien bu dong 1 theo store_no = 1001
    assert ket_qua.loc[1, "county_name"] == "POLK"
    assert ket_qua.loc[1, "county_fips_code"] == "19153"

    # 4. Gan UNKNOWN cho dong 2 (store_no = 1002 khong co thong tin dia ly)
    assert ket_qua.loc[2, "county_name"] == "UNKNOWN"
    assert ket_qua.loc[2, "county_fips_code"] == "UNKNOWN"


def test_lam_sach_chay_giu_giao_dich_gio_ngay_31_12_h6() -> None:
    """R4b/H6: BoLamSach.chay khong loai bo giao dich 2024-12-31 15:30:00."""
    bo = BoLamSach()
    df = pd.DataFrame(
        {
            "invoice_id": ["INV-1", "INV-2"],
            "ordered_on": ["2024-12-31 00:00:00", "2024-12-31 15:30:00"],
            "store_no": ["100", "100"],
            "store_name": ["STORE A", "STORE A"],
            "store_address": ["1 MAIN ST", "1 MAIN ST"],
            "store_city": ["DES MOINES", "DES MOINES"],
            "store_zip_code": ["50309", "50309"],
            "county_fips_code": ["19153", "19153"],
            "county_name": ["POLK", "POLK"],
            "category_code": ["1011100", "1011100"],
            "category_name": ["AMERICAN VODKAS", "AMERICAN VODKAS"],
            "vendor_number": ["260", "260"],
            "vendor_name": ["VENDOR A", "VENDOR A"],
            "item_no": ["1001", "1001"],
            "im_desc": ["ITEM A", "ITEM A"],
            "pack": [12, 12],
            "bottle_volume_ml": [750, 750],
            "sales_bottles": [2, 3],
            "sales_dollars": [20.0, 30.0],
            "sales_liters": [1.5, 2.25],
        }
    )
    ket_qua = bo.chay(df)
    assert ket_qua["invoice_id"].tolist() == ["INV-1", "INV-2"]


def test_xu_ly_gia_tri_thieu_khong_xoa_cot_ma_dinh_danh_rong_m4() -> None:
    """R8/M4: category_code rong 100% khong bi xoa de tranh crash o ep_kieu_du_lieu."""
    bo = BoLamSach()
    df = pd.DataFrame(
        {
            "invoice_id": ["INV-1"],
            "ordered_on": ["2024-10-10"],
            "store_no": ["100"],
            "store_zip_code": ["50309"],
            "county_fips_code": ["19153"],
            "category_code": [None],
            "vendor_number": ["260"],
            "item_no": ["1001"],
            "sales_bottles": [1],
            "sales_dollars": [10.0],
            "sales_liters": [0.75],
            "cot_phu_rong_hoan_toan": [None],
        }
    )
    sau_thieu = bo.xu_ly_gia_tri_thieu(df)
    assert "category_code" in sau_thieu.columns
    assert "cot_phu_rong_hoan_toan" not in sau_thieu.columns
    sau_ep = bo.ep_kieu_du_lieu(sau_thieu)
    assert len(sau_ep) == 1


def test_dien_bu_dia_ly_dung_mode_tat_dinh_m5() -> None:
    """M5: dien bu dia ly theo store_no chon mode (hoa thi theo alphabet), khong lay first()."""
    bo = BoLamSach()
    df = pd.DataFrame(
        {
            "store_no": ["5545", "5545", "5545", "5545", "5671", "5671", "5671"],
            "store_address": [
                "1202 SUGAR GROVE AVE",
                "602 SUGAR GROVE AVE",
                "602 SUGAR GROVE AVE",
                None,
                "902 SOUTH LOCUST",
                "900 S LOCUST",
                None,
            ],
            "store_city": ["DALLAS CENTER"] * 4 + ["GLENWOOD"] * 3,
            "store_zip_code": ["50063"] * 4 + ["51534"] * 3,
            "county_fips_code": ["19049"] * 4 + ["19129"] * 3,
            "county_name": ["DALLAS"] * 4 + ["MILLS"] * 3,
        }
    )
    ket_qua = bo.xu_ly_gia_tri_thieu(df)
    assert ket_qua.loc[3, "store_address"] == "602 SUGAR GROVE AVE"
    assert ket_qua.loc[6, "store_address"] == "900 S LOCUST"


def test_thong_ke_dem_dung_ban_ghi_trung_sau_chuan_hoa_m5() -> None:
    """R10/M5: 2 dong trung nhau sau khi chuan hoa khoang trang phai bao ban_ghi_trung == 1."""
    bo = BoLamSach()
    df = pd.DataFrame(
        {
            "invoice_id": ["INV-1", "INV-1"],
            "ordered_on": ["2024-10-10", "2024-10-10"],
            "store_no": ["100", " 100 "],
            "store_name": ["STORE A", "  STORE A  "],
            "store_address": ["1 MAIN ST", "1 MAIN ST"],
            "store_city": ["DES MOINES", "DES MOINES"],
            "store_zip_code": ["50309", "50309"],
            "county_fips_code": ["19153", "19153"],
            "county_name": ["POLK", "POLK"],
            "category_code": ["1011100", "1011100"],
            "category_name": ["AMERICAN VODKAS", "AMERICAN VODKAS"],
            "vendor_number": ["260", "260"],
            "vendor_name": ["VENDOR A", "VENDOR A"],
            "item_no": ["1001", "1001"],
            "im_desc": ["ITEM A", "ITEM A"],
            "pack": [12, 12],
            "bottle_volume_ml": [750, 750],
            "sales_bottles": [2, 2],
            "sales_dollars": [20.0, 20.0],
            "sales_liters": [1.5, 1.5],
        }
    )
    df_sach = bo.chay(df)
    tk = bo.thong_ke(df, df_sach)
    assert len(df_sach) == 1
    assert tk["ban_ghi_trung"] == 1
