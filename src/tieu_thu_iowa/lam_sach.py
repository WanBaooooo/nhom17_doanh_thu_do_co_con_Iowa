import logging
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiCauHinhError, LoiDuLieuError, ThieuCotError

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
        self._so_ban_ghi_trung_gan_nhat: int | None = None
        self._so_dong_sau_chay_gan_nhat: int | None = None

    def xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai cot rong 100%, dien bu dia ly theo store_no va gan UNKNOWN (Khiem phu trach).

        Tham so:
            df: bang du lieu giao dich ban dau.

        Tra ve:
            Ban sao DataFrame da xu ly gia tri thieu.

        Ngoai le:
            BangRongError: khi bang dau vao rong.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")

        ket_qua = df.copy()

        # 1. Bo 2 cot rong 100% theo cau hinh (state_bottle_cost, state_bottle_retail)
        #    va cac cot khong bat buoc bi rong toan bo (bao ve cot ma dinh danh cho buoc sau)
        cot_loai_cau_hinh: list[str] = (
            self._cau_hinh.lay("cot_du_lieu", "cot_rong_can_loai") or []
        )
        cot_bat_buoc: set[str] = set(
            self._cau_hinh.lay("cot_du_lieu", "giao_dich_bat_buoc") or []
        )
        cot_ma_dinh_danh: set[str] = set(
            self._cau_hinh.du_lieu.get("lam_sach", {}).get("cot_ma_dinh_danh") or []
        )
        cot_bao_ve = (
            cot_bat_buoc
            | cot_ma_dinh_danh
            | {
                "invoice_id",
                "ordered_on",
                "sales_bottles",
                "sales_dollars",
                "sales_liters",
                "category_name",
                "county_name",
            }
        )
        cot_can_xoa = [
            c
            for c in ket_qua.columns
            if c in cot_loai_cau_hinh
            or (ket_qua[c].isna().all() and c not in cot_bao_ve)
        ]
        if cot_can_xoa:
            ket_qua = ket_qua.drop(columns=cot_can_xoa)

        cot_dia_ly_mac_dinh = [
            "store_address",
            "store_city",
            "store_zip_code",
            "county_fips_code",
            "county_name",
        ]
        cau_hinh_lam_sach = self._cau_hinh.du_lieu.get("lam_sach", {})
        cot_dia_ly = cau_hinh_lam_sach.get("cot_dia_ly_dien_bu") or cot_dia_ly_mac_dinh
        cot_dia_ly_co = [c for c in cot_dia_ly if c in ket_qua.columns]
        so_dien_bu = 0

        if "store_no" in ket_qua.columns and cot_dia_ly_co:
            khoa_store = (
                ket_qua["store_no"]
                .astype("string")
                .str.strip()
                .str.replace(r"\.0$", "", regex=True)
            )
            for cot in cot_dia_ly_co:
                thieu_mask = ket_qua[cot].isna()
                truoc_na = int(thieu_mask.sum())
                if truoc_na == 0:
                    continue

                stores_can_bu = khoa_store.loc[thieu_mask].dropna().unique()
                if len(stores_can_bu) == 0:
                    continue

                hop_le_mask = khoa_store.isin(stores_can_bu) & ket_qua[cot].notna()
                if not hop_le_mask.any():
                    continue

                tam = pd.DataFrame(
                    {
                        "_khoa_store": khoa_store.loc[hop_le_mask],
                        "_gia_tri": ket_qua.loc[hop_le_mask, cot],
                    }
                )
                chuoi_kt = tam["_gia_tri"].astype("string").str.strip()
                hop_le_gt = (
                    chuoi_kt.ne("") & chuoi_kt.str.upper().ne("UNKNOWN")
                ).fillna(False)
                tam = tam.loc[hop_le_gt]
                if tam.empty:
                    continue

                dem = tam.value_counts(subset=["_khoa_store", "_gia_tri"]).reset_index(
                    name="_so_lan"
                )
                dem["_khoa_sap_xep"] = dem["_gia_tri"].astype("string")
                dem = dem.sort_values(
                    by=["_khoa_store", "_so_lan", "_khoa_sap_xep"],
                    ascending=[True, False, True],
                )
                ban_do = dem.drop_duplicates(
                    subset=["_khoa_store"], keep="first"
                ).set_index("_khoa_store")["_gia_tri"]

                gia_tri_bu = khoa_store.map(ban_do)
                if ket_qua[cot].dtype == gia_tri_bu.dtype:
                    ket_qua[cot] = ket_qua[cot].fillna(gia_tri_bu)
                else:
                    ket_qua[cot] = (
                        ket_qua[cot]
                        .astype("object")
                        .fillna(gia_tri_bu.astype("object"))
                    )
                sau_na = int(ket_qua[cot].isna().sum())
                so_dien_bu += max(0, truoc_na - sau_na)

        # 3. Gan gia tri mac dinh ("UNKNOWN") cho cac o dia ly va chuoi con thieu
        mac_dinh: str = str(
            self._cau_hinh.lay("lam_sach", "gia_tri_mac_dinh_thieu") or "UNKNOWN"
        )
        cot_chuoi: list[str] = (
            self._cau_hinh.lay("lam_sach", "cot_chuoi_chuan_hoa") or []
        )
        cot_can_gan = list(dict.fromkeys([*cot_dia_ly_co, *cot_chuoi]))
        so_gan_mac_dinh = 0

        for cot in cot_can_gan:
            if cot in ket_qua.columns:
                so_thieu = int(ket_qua[cot].isna().sum())
                if so_thieu > 0:
                    ket_qua[cot] = ket_qua[cot].astype("object").fillna(mac_dinh)
                    so_gan_mac_dinh += so_thieu

        logger.info(
            "Da xu ly gia tri thieu: bo %d cot rong, "
            "dien bu %d o theo store_no, gan '%s' cho %d o.",
            len(cot_can_xoa),
            so_dien_bu,
            mac_dinh,
            so_gan_mac_dinh,
        )
        return ket_qua

    def ep_kieu_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu ngay thang, ma dinh danh, cot so va tinh lai sales_gallons (Tri phu trach).

        Tham so:
            df: bang du lieu giao dich da xu ly gia tri thieu.

        Tra ve:
            Ban sao DataFrame da ep dung kieu du lieu va co cot sales_gallons.

        Ngoai le:
            BangRongError: khi bang du lieu dau vao rong.
            ThieuCotError: khi bang thieu cot bat buoc hoac cot ma dinh danh.
            LoiDuLieuError: khi gia tri ngay o ordered_on hoac gia tri o cac cot so khong hop le.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")

        cot_ma: list[str] = self._cau_hinh.lay("lam_sach", "cot_ma_dinh_danh") or []
        cot_bat_buoc = [
            "ordered_on",
            "sales_bottles",
            "sales_dollars",
            "sales_liters",
            *cot_ma,
        ]
        thieu = [c for c in dict.fromkeys(cot_bat_buoc) if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot bat buoc: {', '.join(thieu)}")

        ket_qua = df.copy()

        ngay_goc = ket_qua["ordered_on"]
        chuoi_ngay = ngay_goc.astype("string").str.strip()
        ngay_ep = pd.to_datetime(chuoi_ngay, format="mixed", errors="coerce")
        so_loi_ngay = int((ngay_goc.notna() & ngay_ep.isna()).sum())
        if so_loi_ngay > 0:
            raise LoiDuLieuError(
                f"Co {so_loi_ngay} gia tri ngay khong hop le o cot ordered_on."
            )
        ket_qua["ordered_on"] = ngay_ep

        for cot in cot_ma:
            chuoi = (
                ket_qua[cot]
                .astype("string")
                .str.strip()
                .str.replace(r"\.0$", "", regex=True)
            )
            if cot == "county_fips_code":
                chuoi = chuoi.str.zfill(5)
            ket_qua[cot] = chuoi

        cac_cot_so = self._cau_hinh.du_lieu.get("lam_sach", {}).get(
            "cot_so_can_ep"
        ) or [
            "pack",
            "bottle_volume_ml",
            "sales_bottles",
            "sales_dollars",
            "sales_liters",
        ]
        for cot in cac_cot_so:
            if cot in ket_qua.columns:
                so_goc = ket_qua[cot]
                so_ep = pd.to_numeric(so_goc, errors="coerce")
                so_loi = int((so_goc.notna() & so_ep.isna()).sum())
                if so_loi > 0:
                    raise LoiDuLieuError(
                        f"Co {so_loi} gia tri so khong hop le o cot {cot}."
                    )
                if np.isinf(so_ep.dropna()).any():
                    raise LoiDuLieuError(
                        f"Cot '{cot}' chua gia tri vo cuc (inf/-inf)."
                    )
                if cot in {"pack", "bottle_volume_ml"} and (so_ep.dropna() <= 0).any():
                    raise LoiDuLieuError(f"Cot '{cot}' phai > 0.")
                ket_qua[cot] = so_ep

        he_so_gallon = float(self._cau_hinh.lay("lam_sach", "he_so_lit_sang_gallon"))
        ket_qua["sales_gallons"] = ket_qua["sales_liters"] * he_so_gallon

        logger.info("Da ep kieu du lieu va tinh gallon cho %d dong.", len(ket_qua))
        return ket_qua

    def xu_ly_don_tra_hang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gan co tra hang va loc bo don am neu cau hinh khong giu lai.

        Tham so:
            df: bang du lieu giao dich da ep kieu du lieu.

        Tra ve:
            Ban sao DataFrame co cot co tra hang va da loc bo don am (neu can).

        Ngoai le:
            BangRongError: khi bang dau vao rong hoac rong sau khi loc don tra hang.
            ThieuCotError: khi thieu cot invoice_id, sales_bottles, sales_dollars, sales_liters.
            LoiCauHinhError: khi cau hinh giu_don_tra_hang hoac tien_to khong hop le.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")

        cot_bat_buoc = ["invoice_id", "sales_bottles", "sales_dollars", "sales_liters"]
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot bat buoc: {', '.join(thieu)}")

        ket_qua = df.copy()

        try:
            tien_to = self._cau_hinh.lay("lam_sach", "tien_to_don_tra_hang")
        except LoiCauHinhError:
            tien_to = "RINV-"
        tien_to_str = str(tien_to).strip().upper()
        if not tien_to_str:
            raise LoiCauHinhError("tien_to_don_tra_hang khong duoc rong.")

        ma_don = ket_qua["invoice_id"].astype("string").str.strip().str.upper()
        la_don_am = (
            ma_don.str.startswith(tien_to_str, na=False)
            | (ket_qua["sales_bottles"] < 0)
            | (ket_qua["sales_dollars"] < 0)
            | (ket_qua["sales_liters"] < 0)
        )

        cot_co = str(self._cau_hinh.lay("lam_sach", "cot_co_tra_hang"))
        giu_don_am = self._cau_hinh.lay("lam_sach", "giu_don_tra_hang")
        if isinstance(giu_don_am, str):
            val = giu_don_am.strip().lower()
            if val in {"true", "1", "yes"}:
                giu_don_am = True
            elif val in {"false", "0", "no"}:
                giu_don_am = False
            else:
                raise LoiCauHinhError(f"giu_don_tra_hang khong hop le: {giu_don_am}")
        else:
            giu_don_am = bool(giu_don_am)

        ket_qua[cot_co] = la_don_am.fillna(False).astype(bool)
        so_don_tra_hang = int(ket_qua[cot_co].sum())
        if not giu_don_am:
            ket_qua = ket_qua.loc[~ket_qua[cot_co]].reset_index(drop=True)
            if ket_qua.empty:
                raise BangRongError("Bang du lieu rong sau khi loc bo don tra hang.")

        logger.info(
            "Da xu ly don tra hang: tong=%d dong, don_tra_hang=%d dong.",
            len(ket_qua),
            so_don_tra_hang,
        )
        return ket_qua

    def _chuan_hoa_chuoi(self, df: pd.DataFrame) -> None:
        """Chuan hoa cot chuoi."""
        gia_tri_mac_dinh: str = self._cau_hinh.lay("lam_sach", "gia_tri_mac_dinh_thieu")
        ds_cot_chuoi: list[str] = self._cau_hinh.lay("lam_sach", "cot_chuoi_chuan_hoa")
        for cot in ds_cot_chuoi:
            if cot in df.columns:
                chuoi = df[cot].fillna(gia_tri_mac_dinh).astype("string")
                df[cot] = chuoi.str.split().str.join(" ").str.upper()

    def _dong_bo(self, df: pd.DataFrame) -> None:
        """Dong bo (ID -> ten) co tan suat lon nhat."""
        gia_tri_mac_dinh = (
            str(self._cau_hinh.lay("lam_sach", "gia_tri_mac_dinh_thieu"))
            .strip()
            .upper()
        )
        cap_mac_dinh = [
            ("store_no", "store_name"),
            ("vendor_number", "vendor_name"),
            ("item_no", "im_desc"),
            ("county_fips_code", "county_name"),
        ]
        cap_cau_hinh = self._cau_hinh.du_lieu.get("lam_sach", {}).get(
            "cap_dong_bo_id_ten"
        )
        cap_dong_bo = (
            [tuple(cap) for cap in cap_cau_hinh] if cap_cau_hinh else cap_mac_dinh
        )

        for cot_id, cot_ten in cap_dong_bo:
            if cot_id in df.columns and cot_ten in df.columns:
                khoa_id = (
                    df[cot_id]
                    .astype("string")
                    .str.strip()
                    .str.replace(r"\.0+$", "", regex=True)
                )
                tam = pd.DataFrame({"id": khoa_id, "ten": df[cot_ten]}).dropna(
                    subset=["id", "ten"]
                )
                id_chuan = tam["id"].astype("string").str.strip().str.upper()
                ten_chuan = tam["ten"].astype("string").str.strip().str.upper()
                tam = tam[
                    (id_chuan != "")
                    & (id_chuan != gia_tri_mac_dinh)
                    & (ten_chuan != gia_tri_mac_dinh)
                ]
                if tam.empty:
                    continue

                tan_suat = (
                    tam.value_counts(subset=["id", "ten"])
                    .reset_index(name="so_lan")
                    .sort_values(
                        by=["id", "so_lan", "ten"],
                        ascending=[True, False, True],
                    )
                )

                # Bang_mode: Anh xa cot_id -> cot_ten co tan suat lon nhat
                bang_mode = tan_suat.drop_duplicates(subset=["id"]).set_index("id")["ten"]

                df[cot_ten] = khoa_id.map(bang_mode).fillna(df[cot_ten])

    def _gan_nhom(self, ten_danh_muc: str) -> str:
        """Gan ten nhom san pham cho tung danh muc."""
        nhom_mac_dinh = self._cau_hinh.lay("lam_sach", "nhom_san_pham_mac_dinh")
        if pd.isna(ten_danh_muc):
            return nhom_mac_dinh

        ten_chuan = str(ten_danh_muc).strip().upper()
        quy_tac_gom = self._cau_hinh.lay("lam_sach", "quy_tac_nhom_san_pham")
        for ten_nhom, ds_tu_khoa in quy_tac_gom.items():
            if any(k in ten_chuan for k in ds_tu_khoa):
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
            BangRongError: khi bang du lieu rong.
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
        nhom_mac_dinh = self._cau_hinh.lay("lam_sach", "nhom_san_pham_mac_dinh")
        ds_danh_muc = ket_qua["category_name"].dropna().unique()
        bang_nhom = {dm: self._gan_nhom(dm) for dm in ds_danh_muc}
        ket_qua["nhom_san_pham"] = (
            ket_qua["category_name"].map(bang_nhom).fillna(nhom_mac_dinh)
        )
        logger.info(
            "Da chuan hoa danh muc va phan nhom san pham cho %d dong.", len(ket_qua)
        )

        return ket_qua

    def chay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chay tuan tu cac buoc lam sach tren ban sao cua df.

        Tham so:
            df: bang du lieu tho dau vao (khong bi sua truc tiep).

        Tra ve:
            Bang du lieu da duoc lam sach va loc theo khoang thoi gian cau hinh.

        Ngoai le:
            BangRongError: khi df rong hoac khong co dong nao trong khoang loc.
        """
        if df.empty:
            raise BangRongError("Khong the lam sach bang du lieu rong.")
        ket_qua = df.copy()
        ket_qua = self.xu_ly_gia_tri_thieu(ket_qua)
        ket_qua = self.ep_kieu_du_lieu(ket_qua)
        ket_qua = self.xu_ly_don_tra_hang(ket_qua)

        ngay_bd = pd.Timestamp(self._cau_hinh.lay("bo_loc_thoi_gian", "ngay_bat_dau"))
        ngay_kt = pd.Timestamp(self._cau_hinh.lay("bo_loc_thoi_gian", "ngay_ket_thuc"))
        if ngay_kt == ngay_kt.normalize():
            dieu_kien_ngay = (ket_qua["ordered_on"] >= ngay_bd) & (
                ket_qua["ordered_on"] < (ngay_kt + pd.Timedelta(days=1))
            )
        else:
            dieu_kien_ngay = (ket_qua["ordered_on"] >= ngay_bd) & (
                ket_qua["ordered_on"] <= ngay_kt
            )
        ket_qua = ket_qua[dieu_kien_ngay].copy()
        if ket_qua.empty:
            raise BangRongError(
                f"Khong co giao dich nao trong khoang {ngay_bd.date()} den {ngay_kt.date()}."
            )

        ket_qua = self.chuan_hoa_danh_muc(ket_qua)
        self._so_ban_ghi_trung_gan_nhat = int(ket_qua.duplicated().sum())
        ket_qua = ket_qua.drop_duplicates().reset_index(drop=True)
        self._so_dong_sau_chay_gan_nhat = len(ket_qua)
        return ket_qua

    def _loc_pham_vi_thong_ke(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame) -> pd.DataFrame:
        """Dong bo pham vi thoi gian cua bang truoc voi bang sau khi thong ke."""
        
        if (
            "ordered_on" not in truoc.columns
            or "ordered_on" not in sau.columns
            or sau.empty
        ):
            return truoc

        ngay_bd = pd.Timestamp(self._cau_hinh.lay("bo_loc_thoi_gian", "ngay_bat_dau"))
        ngay_kt_sau = pd.Timestamp(
            self._cau_hinh.lay("bo_loc_thoi_gian", "ngay_ket_thuc")
        ) + pd.Timedelta(days=1)

        if pd.api.types.is_datetime64_any_dtype(truoc["ordered_on"]):
            ngay_truoc = truoc["ordered_on"]
        else:
            ngay_truoc = pd.to_datetime(
                truoc["ordered_on"].astype("string").str.strip(),
                format="mixed",
                errors="coerce",
            )

        if pd.api.types.is_datetime64_any_dtype(sau["ordered_on"]):
            ngay_sau = sau["ordered_on"]
        else:
            ngay_sau = pd.to_datetime(
                sau["ordered_on"].astype("string").str.strip(),
                format="mixed",
                errors="coerce",
            )

        sau_hop_le = ngay_sau.dropna()
        sau_trong_ky = not sau_hop_le.empty and bool(
            ((sau_hop_le >= ngay_bd) & (sau_hop_le < ngay_kt_sau)).all()
        )
        truoc_trong_ky = (ngay_truoc >= ngay_bd) & (ngay_truoc < ngay_kt_sau)
        co_dong_ngoai_ky = bool((ngay_truoc.notna() & ~truoc_trong_ky).any())

        if sau_trong_ky and co_dong_ngoai_ky:
            pham_vi = truoc.loc[truoc_trong_ky]
            if not pham_vi.empty:
                return pham_vi
        return truoc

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
        if truoc.empty:
            raise BangRongError("Bang du lieu truoc khi lam sach khong duoc rong.")

        pham_vi = self._loc_pham_vi_thong_ke(truoc, sau)

        # 1. Gia tri thieu: so o NA giam tren cac cot con ton tai o ca truoc va sau
        cot_rong: list[str] = (
            self._cau_hinh.lay("cot_du_lieu", "cot_rong_can_loai") or []
        )
        cot_chung: list[str] = [
            c for c in pham_vi.columns if c not in cot_rong and c in sau.columns
        ]
        so_gtri_thieu_truoc = int(pham_vi[cot_chung].isna().sum().sum())
        so_gtri_thieu_sau = int(sau[cot_chung].isna().sum().sum())
        gia_tri_thieu = max(0, so_gtri_thieu_truoc - so_gtri_thieu_sau)

        # Chuan hoa chuoi + dong bo tren pham vi de dem trung lap va danh muc
        ds_cot_chuoi: list[str] = (
            self._cau_hinh.lay("lam_sach", "cot_chuoi_chuan_hoa") or []
        )
        bang_tam = pham_vi.copy()
        self._chuan_hoa_chuoi(bang_tam)
        self._dong_bo(bang_tam)

        # 2. Ban ghi trung: uu tien so dong trung thuc te bi loai o chay(),
        #    neu goi doc lap thi dem tren bang_tam da chuan hoa trong pham vi
        if (
            self._so_ban_ghi_trung_gan_nhat is not None
            and self._so_dong_sau_chay_gan_nhat == len(sau)
        ):
            ban_ghi_trung = self._so_ban_ghi_trung_gan_nhat
        else:
            ban_ghi_trung = int(bang_tam.duplicated().sum())

        # 3. Kieu du lieu sai: so o da duoc ep sang dung kieu giua truoc va sau
        kieu_sai = 0
        if (
            "ordered_on" in pham_vi.columns
            and "ordered_on" in sau.columns
            and not pd.api.types.is_datetime64_any_dtype(pham_vi["ordered_on"])
            and pd.api.types.is_datetime64_any_dtype(sau["ordered_on"])
        ):
            kieu_sai += int(pham_vi["ordered_on"].notna().sum())

        ds_cot_ma: list[str] = self._cau_hinh.lay("lam_sach", "cot_ma_dinh_danh") or []
        for cot in ds_cot_ma:
            if (
                cot in pham_vi.columns
                and cot in sau.columns
                and not pd.api.types.is_string_dtype(pham_vi[cot])
                and pd.api.types.is_string_dtype(sau[cot])
            ):
                kieu_sai += int(pham_vi[cot].notna().sum())

        cot_so_mac_dinh = [
            "pack",
            "bottle_volume_ml",
            "sales_bottles",
            "sales_dollars",
            "sales_liters",
        ]
        cot_so_cau_hinh = self._cau_hinh.du_lieu.get("lam_sach", {}).get(
            "cot_so_can_ep"
        )
        cot_so = list(
            dict.fromkeys([*(cot_so_cau_hinh or cot_so_mac_dinh), "sales_gallons"])
        )
        for cot in cot_so:
            if cot in pham_vi.columns and cot in sau.columns:
                if (
                    not pd.api.types.is_numeric_dtype(pham_vi[cot])
                    and pd.api.types.is_numeric_dtype(sau[cot])
                ):
                    kieu_sai += int(pham_vi[cot].notna().sum())
                elif not pd.api.types.is_numeric_dtype(pham_vi[cot]):
                    so_ep = pd.to_numeric(pham_vi[cot], errors="coerce")
                    kieu_sai += int(so_ep.isna().sum() - pham_vi[cot].isna().sum())

        # 4. Danh muc chuan hoa: so o chuoi bi thay doi sau khi strip/upper/dong bo
        danh_muc_chuan_hoa = 0
        for cot in ds_cot_chuoi:
            if cot in pham_vi.columns:
                co_du_lieu = pham_vi[cot].notna()
                goc = pham_vi.loc[co_du_lieu, cot].astype("string")
                da_sua = bang_tam.loc[co_du_lieu, cot].astype("string")
                danh_muc_chuan_hoa += int((goc != da_sua).sum())

        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }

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
        chuoi = chuoi.mask(chuoi == "", pd.NA)
        chuoi = chuoi.str.replace(r"\.0+$", "", regex=True)
        la_so = chuoi.str.fullmatch(r"\d+").fillna(False)
        return chuoi.mask(la_so, chuoi.str.zfill(5))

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
        nam_series = pd.to_numeric(df_ds["calendar_year"], errors="coerce")
        thieu_nam = nam_series.isna()
        if thieu_nam.any():
            nam_tu_ngay = pd.to_datetime(
                df_ds.loc[thieu_nam, "calendar_year"].astype("string"), errors="coerce"
            ).dt.year 
            nam_series = nam_series.fillna(nam_tu_ngay)

        df_ds = df_ds[nam_series == nam_loc].copy()

        if df_ds.empty:
            raise BangRongError(f"Khong tim thay du lieu dan so cho nam {nam_loc}.")

        df_ds["county_fips_code"] = self.chuan_hoa_ma_fips(df_ds["county_fips_code"])
        df_ds["population"] = pd.to_numeric(df_ds["population"], errors="coerce")
        df_ds = df_ds.dropna(subset=["county_fips_code", "population"])
        df_ds = df_ds[df_ds["population"] > 0]

        if df_ds.empty:
            raise BangRongError(
                f"Khong co ban ghi dan so hop le (> 0) cho nam {nam_loc}."
            )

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
            LoiDuLieuError: khi khoa ben phai khong duy nhat.
            ThieuCotError: khi thieu cot bat buoc o bang giao_dich hoac dan_so.
            BangRongError: khi bang giao_dich hoac dan_so rong (hoac khong co du lieu nam loc).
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