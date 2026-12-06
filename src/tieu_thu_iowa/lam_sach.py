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
            BangRongError: khi bang du lieu rong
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
        self._so_dong_khong_khop = 0

    @property
    def so_dong_khong_khop(self) -> int:
        """Tra ve so dong giao dich khong tim thay dan so tuong ung o lan chay gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong dong thieu thong tin dan so sau khi ghep.

        Ngoai le:
            Khong co.
        """
        return self._so_dong_khong_khop

    @staticmethod
    def chuan_hoa_ma_fips(cot: pd.Series) -> pd.Series:
        """Chuan hoa ma county_fips_code ve chuoi 5 chu so de doi chieu khoa.

        Tham so:
            cot: Series chua ma FIPS tu bang giao dich hoac bang dan so.

        Tra ve:
            Series dang chuoi 5 ky tu (vi du '19153'), giu nguyen NA neu thieu.

        Ngoai le:
            Khong co.
        """
        chuoi = cot.astype("string").str.strip()
        chuoi = chuoi.str.replace(r"\.0$", "", regex=True)
        return chuoi.str.zfill(5)
    
    def _kiem_tra_cot(self, df: pd.DataFrame, ds_cot: list[str], ten_bang: str) -> None:
        """Kiem tra bang khong rong va co du cac cot bat buoc.

        Tham so:
            df: bang du lieu can kiem tra.
            ds_cot: danh sach ten cot bat buoc.
            ten_bang: ten dinh danh cua bang de ghi thong bao loi.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            BangRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu it nhat mot cot bat buoc.
        """
        if df.empty:
            raise BangRongError(f"Bang '{ten_bang}' rong, khong the hop nhat.")
        thieu = [c for c in ds_cot if c not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang '{ten_bang}' thieu cac cot bat buoc: {', '.join(thieu)}"
            )

    def chuan_hoa_dan_so(self, dan_so: pd.DataFrame) -> pd.DataFrame:
        """Loc bang dan so theo nam cau hinh va dam bao duy nhat moi quan.

        Tham so:
            dan_so: bang du lieu dan so tho doc tu tep JSON.

        Tra ve:
            Ban sao DataFrame dan so sach gom 3 cot: county_fips_code,
            geographic_name va population.

        Ngoai le:
            BangRongError: khi bang dan so rong hoac khong co du lieu nam can loc.
            ThieuCotError: khi thieu cot trong dan_so_bat_buoc.
            LoiDuLieuError: khi ma county_fips_code bi trung lap trong cung nam.
        """
        cot_bat_buoc: list[str] = self._cau_hinh.lay("cot_du_lieu", "dan_so_bat_buoc")
        self._kiem_tra_cot(dan_so, cot_bat_buoc, "dan_so")

        nam_loc = int(self._cau_hinh.lay("bo_loc_thoi_gian", "nam_dan_so"))
        df_ds = dan_so.copy()
        nam_series = pd.to_datetime(df_ds["calendar_year"], errors= "coerce").dt.year
        df_ds = df_ds[nam_series == nam_loc].copy()

        if df_ds.empty:
            raise BangRongError(f"Khong tim thay du lieu dan so cho nam {nam_loc}.")

        df_ds["county_fips_code"] = self.chuan_hoa_ma_fips(df_ds["county_fips_code"])
        df_ds["population"] = pd.to_numeric(df_ds["population"], errors="coerce")
        df_ds = df_ds.dropna(subset=["county_fips_code", "population"])

        if df_ds["county_fips_code"].duplicated().any():
            raise LoiDuLieuError(
                f"Bang dan so nam {nam_loc} bi trung ma county_fips_code."
            )

        cot_giu = ["county_fips_code", "geographic_name", "population"]
        return df_ds[cot_giu].reset_index(drop=True)
        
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

        self._kiem_tra_cot(giao_dich, ["county_fips_code"], "giao_dich")
        df_gd = giao_dich.copy()
        df_gd["county_fips_code"] = self.chuan_hoa_ma_fips(df_gd["county_fips_code"])

        df_ds_sach = self.chuan_hoa_dan_so(dan_so)

        ket_qua = pd.merge(
            df_gd,
            df_ds_sach,
            on="county_fips_code",
            how="left",
            validate="many_to_one",
        )

        self._so_dong_khong_khop = int(ket_qua["population"].isna().sum())
        logger.info(
            "Hop nhat xong: vao=%d dong giao dich, ra=%d dong, "
            "khong khop dan so=%d dong.",
            len(df_gd),
            len(ket_qua),
            self._so_dong_khong_khop,
        )
        return ket_qua

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo hop nhat.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop va cau hinh.

        Ngoai le:
            Khong co.
        """
        return f"BoHopNhat(cau_hinh={repr(self._cau_hinh)})"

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