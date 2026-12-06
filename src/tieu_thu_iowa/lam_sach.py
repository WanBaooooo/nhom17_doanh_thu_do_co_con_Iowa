"""Khung lop lam sach, hop nhat du lieu va thong ke khuyet tat."""

import logging
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError, LoiDuLieuError

logger = logging.getLogger(__name__)

class BoLamSach:
    """Thuc hien lam sach du lieu giao dich theo 3 nhom khuyet tat."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo lam sach voi cau hinh cua du an.

        Tham so:
            cau_hinh: doi tuong CauHinh; neu None se doc tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiCauHinhError: khi khong doc duoc tep cau hinh mac dinh.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep()

    def xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai cot rong 100% va tach dong thieu thong tin quan (Khiem phu trach).

        Tham so:
            df: bang du lieu giao dich ban dau.

        Tra ve:
            Ban sao DataFrame da xu ly gia tri thieu.

        Ngoai le:
            BangRongError: khi bang dau vao rong.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")
        raise NotImplementedError("Khiem hoan thien xu_ly_gia_tri_thieu o Tuan 2.")

    def xu_ly_kieu_va_don_am(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu ngay, ma FIPS/ZIP va xu ly don tra hang am (Tri phu trach).

        Tham so:
            df: bang du lieu da qua buoc xu ly gia tri thieu.

        Tra ve:
            Ban sao DataFrame dung kieu du lieu va da xu ly don am.

        Ngoai le:
            ThieuCotError: khi thieu cot can ep kieu.
        """
        raise NotImplementedError("Tri hoan thien xu_ly_kieu_va_don_am o Tuan 2.")

    def _chuan_hoa_chuoi(self, df: pd.DataFrame) -> None:
        """Chuan hoa cot chuoi."""
        gia_tri_mac_dinh : str = self._cau_hinh.lay("lam_sach", "gia_tri_mac_dinh_thieu")

        ds_cot_chuoi : list[str] = self._cau_hinh.lay("lam_sach", "cot_chuoi_chuan_hoa")
        for cot in ds_cot_chuoi:
            if cot in df.columns:
                chuoi = df[cot].fillna(gia_tri_mac_dinh).astype("string")
                df[cot] = chuoi.str.split().str.join(" ").str.upper()

    def _dong_bo(self, df: pd.DataFrame) -> None:
        """Dong bo (ID -> ten) co tan suat lon nhat"""
        cap_dong_bo = [
            ("store_no", "store_name"),
            ("vendor_number", "vendor_name"),
            ("item_no", "im_desc"),
        ]

        for cot_id, cot_ten in cap_dong_bo:
            if cot_id in df.columns and cot_ten in df.columns:
                tan_suat = df.value_counts(subset=[cot_id, cot_ten]).reset_index()

                # Bang_mode: Anh xa cot_id -> cot_ten co tan suat lon nhat
                bang_mode = tan_suat.drop_duplicates(subset=[cot_id]).set_index(cot_id)[cot_ten]

                df[cot_ten] = df[cot_id].map(bang_mode).fillna(df[cot_ten])


    def _gan_nhom(self, ten_danh_muc: str) -> str:
        """Gan ten nhom san pham cho tung danh muc"""
        nhom_mac_dinh = self._cau_hinh.lay("lam_sach", "nhom_san_pham_mac_dinh")
        if pd.isna(ten_danh_muc):
            return nhom_mac_dinh

        quy_tac_gom = self._cau_hinh.lay("lam_sach", "quy_tac_nhom_san_pham")
        for ten_nhom, ds_tu_khoa in quy_tac_gom.items():
            if any(k in ten_danh_muc for k in ds_tu_khoa):
                return ten_nhom
        return nhom_mac_dinh
    
    def chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa ten quan va gom 44 category_name ve nhom chinh (Toan phu trach).

        Tham so:
            df: bang du lieu da ep kieu.

        Tra ve:
            Ban sao DataFrame da chuan hoa danh muc.

        Ngoai le:
            ThieuCotError: khi thieu cot category_name hoac county_name.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong")
        cot_can_co = ["category_name", "county_name"]
        thieu = [c for c in cot_can_co if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot bat buoc: {', '.join(thieu)}")
        
        ket_qua = df.copy()
        self._chuan_hoa_chuoi(ket_qua)
        self._dong_bo(ket_qua)
        ket_qua["nhom_san_pham"] = ket_qua["category_name"].map(self._gan_nhom)
        logger.info("Da chuan hoa danh muc va phan nhom san pham cho %d dong.", len(ket_qua))
        
        return ket_qua   

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chay tuan tu cac buoc lam sach tren ban sao cua df.

        Tham so:
            df: bang du lieu tho dau vao (khong bi sua truc tiep).

        Tra ve:
            Bang du lieu da duoc lam sach.

        Ngoai le:
            BangRongError: khi df rong.
        """
        if df.empty:
            raise BangRongError("Khong the lam sach bang du lieu rong.")
        ket_qua = df.copy()
        ket_qua = self.xu_ly_gia_tri_thieu(ket_qua)
        ket_qua = self.xu_ly_kieu_va_don_am(ket_qua)
        ket_qua = self.chuan_hoa_danh_muc(ket_qua)
        return ket_qua.drop_duplicates().reset_index(drop=True)

    def thong_ke(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame,
    ) -> dict[str, int]:
        """Tinh so lieu 4 nhom khuyet tat da xu ly giua truoc va sau (Toan phu trach).

        Tham so:
            truoc: bang du lieu truoc khi lam sach.
            sau: bang du lieu sau khi lam sach.

        Tra ve:
            Tu dien gom dung 4 khoa: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            BangRongError: khi bang truoc rong.
        """
        raise NotImplementedError("Toan hoan thien thong_ke o Tuan 2.")

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo lam sach.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop va cau hinh.

        Ngoai le:
            Khong co.
        """
        return f"BoLamSach(cau_hinh={self._cau_hinh!r})"


class BoHopNhat:
    """Hop nhat bang giao dich va bang dan so theo county_fips_code (Toan phu trach)."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo hop nhat du lieu.

        Tham so:
            cau_hinh: doi tuong CauHinh cua du an.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiCauHinhError: khi khong doc duoc cau hinh mac dinh.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep()

    def hop_nhat(
        self,
        giao_dich: pd.DataFrame,
        dan_so: pd.DataFrame,
    ) -> pd.DataFrame:
        """Ghep bang giao dich voi bang dan so quan bang khoa county_fips_code.

        Tham so:
            giao_dich: bang giao dich Quy 4 da lam sach.
            dan_so: bang dan so 99 quan nam 2024.

        Tra ve:
            Bang du lieu sau khi hop nhat kem cot population.

        Ngoai le:
            LoiDuLieuError: khi khoa ben phai khong duy nhat hoac bang rong.
        """
        raise NotImplementedError("Toan hoan thien hop_nhat o Tuan 2.")


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Ham cong khai lam sach du lieu theo muc 5.2.

    Tham so:
        df: bang du lieu tho dau vao.

    Tra ve:
        Bang du lieu da lam sach (khong sua df goc).

    Ngoai le:
        BangRongError: khi df rong.
    """
    return BoLamSach().chay(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Ham cong khai thong ke so lieu lam sach theo muc 5.2.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien co dung 4 khoa so nguyen theo muc 5.2.

    Ngoai le:
        BangRongError: khi bang truoc rong.
    """
    return BoLamSach().thong_ke(truoc, sau)