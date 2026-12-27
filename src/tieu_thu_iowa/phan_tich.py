from pathlib import Path

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiCauHinhError, LoiDuLieuError, ThieuCotError


def _chuan_hoa_fips_series(cot: pd.Series) -> pd.Series:
    """Chuan hoa cot county_fips_code ve chuoi 5 chu so (bo duoi .0, zfill(5)).

    Tham so:
        cot: Series chua ma FIPS.

    Tra ve:
        Series chuoi 5 ky tu; giu NA neu gia tri rong hoac thieu.

    Ngoai le:
        Khong co.
    """
    chuoi = cot.astype("string").str.strip()
    chuoi = chuoi.mask(chuoi == "", pd.NA)
    chuoi = chuoi.str.replace(r"\.0+$", "", regex=True)
    la_so = chuoi.str.fullmatch(r"\d+").fillna(False)
    return chuoi.where(~la_so, chuoi.str.zfill(5))


class BoPhanTich:
    """Lop thuc hien tong hop, tinh chi so theo dan so va tra loi cau hoi nghien cuu."""

    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo phan tich voi bang du lieu sach va doi tuong cau hinh.

        Tham so:
            df: bang du lieu giao dich da lam sach va hop nhat dan so.
            cau_hinh: doi tuong CauHinh chua cac tham so phan tich (tuy chon).

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            BangRongError: khi bang du lieu dau vao rong.
            LoiCauHinhError: khi don_vi_dan_so <= 0 hoac top_n_quan < 1.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao cho BoPhanTich khong duoc rong.")
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep()
        self._df = df.copy()

        don_vi = self._cau_hinh.lay("phan_tich", "don_vi_dan_so")
        if don_vi is None:
            don_vi = 1000.0
        self._don_vi_dan_so = float(don_vi)
        if self._don_vi_dan_so <= 0:
            raise LoiCauHinhError("don_vi_dan_so phai > 0.")

        top_n = self._cau_hinh.lay("phan_tich", "top_n_quan")
        if top_n is None:
            top_n = 5
        self._top_n_quan = int(top_n)
        if self._top_n_quan < 1:
            raise LoiCauHinhError("top_n_quan phai >= 1.")

    @property
    def so_dong(self) -> int:
        """Tra ve tong so dong ban ghi trong bang du lieu phan tich.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen la so luong dong cua DataFrame noi bo.

        Ngoai le:
            Khong co.
        """
        return len(self._df)

    @property
    def du_lieu(self) -> pd.DataFrame:
        """Tra ve ban sao bang du lieu noi bo de tranh thay doi ngoai y muon.

        Tham so:
            Khong co.

        Tra ve:
            Ban sao DataFrame dang luu trong BoPhanTich.

        Ngoai le:
            Khong co.
        """
        return self._df.copy()

    def __getitem__(self, khoa: str | list[str]) -> pd.Series | pd.DataFrame:
        """Truy xuat nhanh mot cot hoac nhom cot tu bang du lieu phan tich.

        Tham so:
            khoa: ten mot cot (str) hoac danh sach ten cac cot (list[str]).

        Tra ve:
            Series neu khoa la str, hoac ban sao DataFrame neu khoa la list[str].

        Ngoai le:
            ThieuCotError: khi cot yeu cau khong ton tai trong bang du lieu.
            LoiDuLieuError: khi khoa khong phai str hoac list[str].
        """
        if isinstance(khoa, str):
            if khoa not in self._df.columns:
                raise ThieuCotError(f"Khong tim thay cot '{khoa}' trong du lieu phan tich.")
            return self._df[khoa]
        if isinstance(khoa, list):
            self.kiem_tra_cot(khoa)
            return self._df[khoa].copy()
        raise LoiDuLieuError(
            "Khoa truy cap phai la ten cot (str) hoac danh sach cot (list[str])."
        )

    def kiem_tra_cot(self, cac_cot: list[str]) -> None:
        """Kiem tra su ton tai cua danh sach cot bat buoc trong bang du lieu.

        Tham so:
            cac_cot: danh sach ten cac cot can kiem tra.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            ThieuCotError: khi thieu it nhat mot cot trong danh sach yeu cau.
        """
        thieu = [cot for cot in cac_cot if cot not in self._df.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {', '.join(thieu)}")

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Gom nhom du lieu theo danh sach cot chi dinh va tinh cac chi so thong ke.

        Tham so:
            theo: danh sach ten cac cot dung lam khoa gom nhom.

        Tra ve:
            Bang DataFrame tong hop sap xep giam dan theo tong_doanh_thu_usd.

        Ngoai le:
            ThieuCotError: khi danh sach `theo` rong hoac thieu cot bat buoc.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot gom nhom 'theo' khong duoc rong.")
        cot_can = list(dict.fromkeys([*theo, "sales_bottles", "sales_dollars", "sales_liters"]))
        self.kiem_tra_cot(cot_can)

        bang = (
            self._df.groupby(theo, as_index=False, dropna=False)
            .agg(
                so_giao_dich=("sales_dollars", "count"),
                tong_so_chai=("sales_bottles", "sum"),
                tong_doanh_thu_usd=("sales_dollars", "sum"),
                tong_so_lit=("sales_liters", "sum"),
                trung_vi_don_usd=("sales_dollars", "median"),
            )
            .sort_values(by="tong_doanh_thu_usd", ascending=False)
            .reset_index(drop=True)
        )
        tong_dt = float(bang["tong_doanh_thu_usd"].sum())
        bang["ty_trong_doanh_thu_pct"] = (
            (bang["tong_doanh_thu_usd"] / tong_dt * 100.0).round(2) if tong_dt > 0 else 0.0
        )
        return bang

    def tinh_chi_so_tren_1000_dan(self) -> pd.DataFrame:
        """Tinh doanh thu, so chai va so lit tren don vi dan so cho tung quan.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame chi so theo tung county_fips_code
            sap xep giam dan theo doanh thu binh quan.

        Ngoai le:
            ThieuCotError: khi thieu cac cot ma quan, dan so hoac doanh so.
            LoiDuLieuError: khi khong co ban ghi nao co dan so hop le (> 0).
        """
        cot_can = [
            "county_fips_code",
            "county_name",
            "population",
            "sales_dollars",
            "sales_bottles",
            "sales_liters",
        ]
        self.kiem_tra_cot(cot_can)

        df_hop_le = self._df.dropna(subset=["county_fips_code", "population"]).copy()
        df_hop_le = df_hop_le[df_hop_le["population"] > 0]
        if df_hop_le.empty:
            raise LoiDuLieuError("Khong co dong du lieu nao co dan so hop le (> 0).")

        bang_quan = (
            df_hop_le.groupby("county_fips_code", as_index=False)
            .agg(
                county_name=("county_name", "first"),
                dan_so=("population", "first"),
                so_giao_dich=("sales_dollars", "count"),
                tong_doanh_thu_usd=("sales_dollars", "sum"),
                tong_so_chai=("sales_bottles", "sum"),
                tong_so_lit=("sales_liters", "sum"),
            )
        )

        dan_so_arr = bang_quan["dan_so"].to_numpy(dtype=np.float64)
        usd_arr = bang_quan["tong_doanh_thu_usd"].to_numpy(dtype=np.float64)
        chai_arr = bang_quan["tong_so_chai"].to_numpy(dtype=np.float64)
        lit_arr = bang_quan["tong_so_lit"].to_numpy(dtype=np.float64)

        bang_quan["doanh_thu_tren_1000_dan_usd"] = usd_arr / dan_so_arr * self._don_vi_dan_so
        bang_quan["so_chai_tren_1000_dan"] = chai_arr / dan_so_arr * self._don_vi_dan_so
        bang_quan["so_lit_tren_1000_dan"] = lit_arr / dan_so_arr * self._don_vi_dan_so

        return bang_quan.sort_values(
            by=["doanh_thu_tren_1000_dan_usd", "county_name"],
            ascending=[False, True],
        ).reset_index(drop=True)

    def so_sanh_top5_va_toan_bang(self, bang_quan: pd.DataFrame | None = None) -> pd.DataFrame:
        """So sanh chi so binh quan va ty trong giua nhom top N quan dan dau voi toan bang.

        Tham so:
            bang_quan: bang chi so theo quan da tinh san (tuy chon).

        Tra ve:
            Bang DataFrame gom 2 dong so sanh giua nhom top N quan va toan bang.

        Ngoai le:
            ThieuCotError: khi du lieu thieu cot can thiet de tinh chi so quan.
            LoiDuLieuError: khi khong co du lieu dan so hop le (> 0).
        """
        df_quan = bang_quan if bang_quan is not None else self.tinh_chi_so_tren_1000_dan()
        top_n = df_quan.head(self._top_n_quan)

        tong_dt_bang = float(df_quan["tong_doanh_thu_usd"].sum())
        tong_chai_bang = float(df_quan["tong_so_chai"].sum())
        tong_dan_bang = float(df_quan["dan_so"].sum())

        tong_dt_top = float(top_n["tong_doanh_thu_usd"].sum())
        tong_chai_top = float(top_n["tong_so_chai"].sum())
        tong_dan_top = float(top_n["dan_so"].sum())

        dt_1000_top = (
            round(tong_dt_top / tong_dan_top * self._don_vi_dan_so, 2)
            if tong_dan_top > 0
            else 0.0
        )
        chai_1000_top = (
            round(tong_chai_top / tong_dan_top * self._don_vi_dan_so, 2)
            if tong_dan_top > 0
            else 0.0
        )
        dt_1000_bang = (
            round(tong_dt_bang / tong_dan_bang * self._don_vi_dan_so, 2)
            if tong_dan_bang > 0
            else 0.0
        )
        chai_1000_bang = (
            round(tong_chai_bang / tong_dan_bang * self._don_vi_dan_so, 2)
            if tong_dan_bang > 0
            else 0.0
        )

        ty_trong_dt = round(tong_dt_top / tong_dt_bang * 100.0, 2) if tong_dt_bang > 0 else 0.0
        ty_trong_chai = (
            round(tong_chai_top / tong_chai_bang * 100.0, 2) if tong_chai_bang > 0 else 0.0
        )
        ty_trong_dan = (
            round(tong_dan_top / tong_dan_bang * 100.0, 2) if tong_dan_bang > 0 else 0.0
        )

        return pd.DataFrame(
            [
                {
                    "nhom_so_sanh": f"Top {self._top_n_quan} quan dan dau",
                    "so_quan": int(len(top_n)),
                    "tong_dan_so": int(tong_dan_top),
                    "ty_trong_dan_so_pct": ty_trong_dan,
                    "tong_doanh_thu_usd": round(tong_dt_top, 2),
                    "ty_trong_doanh_thu_pct": ty_trong_dt,
                    "doanh_thu_tren_1000_dan_usd": dt_1000_top,
                    "tong_so_chai": int(tong_chai_top),
                    "ty_trong_so_chai_pct": ty_trong_chai,
                    "so_chai_tren_1000_dan": chai_1000_top,
                },
                {
                    "nhom_so_sanh": str(self._cau_hinh.lay("phan_tich", "nhan_toan_bang")),
                    "so_quan": int(len(df_quan)),
                    "tong_dan_so": int(tong_dan_bang),
                    "ty_trong_dan_so_pct": 100.0,
                    "tong_doanh_thu_usd": round(tong_dt_bang, 2),
                    "ty_trong_doanh_thu_pct": 100.0,
                    "doanh_thu_tren_1000_dan_usd": dt_1000_bang,
                    "tong_so_chai": int(tong_chai_bang),
                    "ty_trong_so_chai_pct": 100.0,
                    "so_chai_tren_1000_dan": chai_1000_bang,
                },
            ]
        )

    def so_sanh_co_cau_danh_muc(self, bang_quan: pd.DataFrame | None = None) -> pd.DataFrame:
        """So sanh co cau ty trong doanh thu theo nhom san pham giua top N quan va toan bang.

        Tham so:
            bang_quan: bang chi so theo quan da tinh san (tuy chon).

        Tra ve:
            Bang DataFrame so sanh doanh thu, ty trong (%) va chenh lech (pp) theo nhom san pham.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            LoiDuLieuError: khi khong co ban ghi dan so hop le (> 0).
        """
        df_quan = bang_quan if bang_quan is not None else self.tinh_chi_so_tren_1000_dan()
        cot_nhom = "nhom_san_pham" if "nhom_san_pham" in self._df.columns else "category_name"
        self.kiem_tra_cot([cot_nhom, "county_fips_code", "population", "sales_dollars"])

        df_hop_le = self._df.dropna(subset=["county_fips_code", "population"]).copy()
        df_hop_le = df_hop_le[df_hop_le["population"] > 0]
        if df_hop_le.empty:
            raise LoiDuLieuError("Khong co dong du lieu nao co dan so hop le (> 0).")

        fips_hop_le = _chuan_hoa_fips_series(df_hop_le["county_fips_code"])
        fips_top_series = _chuan_hoa_fips_series(
            df_quan.head(self._top_n_quan)["county_fips_code"]
        )
        fips_top = set(fips_top_series.dropna().tolist())
        df_top = df_hop_le[fips_hop_le.isin(fips_top)]

        tong_all = float(df_hop_le["sales_dollars"].sum())
        tong_top = float(df_top["sales_dollars"].sum())

        bang_all = (
            df_hop_le.groupby(cot_nhom, as_index=False, dropna=False)["sales_dollars"]
            .sum()
            .rename(columns={"sales_dollars": "doanh_thu_toan_bang_usd"})
        )
        bang_top = (
            df_top.groupby(cot_nhom, as_index=False, dropna=False)["sales_dollars"]
            .sum()
            .rename(columns={"sales_dollars": f"doanh_thu_top{self._top_n_quan}_usd"})
        )

        bang = bang_all.merge(bang_top, on=cot_nhom, how="left").fillna(
            {f"doanh_thu_top{self._top_n_quan}_usd": 0.0}
        )
        bang["ty_trong_toan_bang_pct"] = (
            (bang["doanh_thu_toan_bang_usd"] / tong_all * 100.0).round(2) if tong_all > 0 else 0.0
        )
        bang[f"ty_trong_top{self._top_n_quan}_pct"] = (
            (bang[f"doanh_thu_top{self._top_n_quan}_usd"] / tong_top * 100.0).round(2)
            if tong_top > 0
            else 0.0
        )
        bang["chenh_lech_pp"] = (
            bang[f"ty_trong_top{self._top_n_quan}_pct"] - bang["ty_trong_toan_bang_pct"]
        ).round(2)
        bang["doanh_thu_toan_bang_usd"] = bang["doanh_thu_toan_bang_usd"].round(2)
        bang[f"doanh_thu_top{self._top_n_quan}_usd"] = bang[
            f"doanh_thu_top{self._top_n_quan}_usd"
        ].round(2)

        return bang.sort_values(by="doanh_thu_toan_bang_usd", ascending=False).reset_index(
            drop=True
        )

    def xuat_bang_csv(self, thu_muc_bang: str | Path | None = None) -> list[Path]:
        """Xuat cac bang ket qua phan tich ra tep CSV trong thu muc ket qua.

        Tham so:
            thu_muc_bang: duong dan thu muc luu cac tep CSV (mac dinh lay tu cau hinh).

        Tra ve:
            Danh sach cac doi tuong Path tro den cac tep CSV da xuat.

        Ngoai le:
            ThieuCotError: khi du lieu thieu cot can thiet de tong hop hoac tinh chi so.
            LoiDuLieuError: khi khong co ban ghi dan so hop le (> 0).
        """
        thu_muc = Path(
            thu_muc_bang
            if thu_muc_bang is not None
            else self._cau_hinh.lay("duong_dan", "thu_muc_bang")
        )
        thu_muc.mkdir(parents=True, exist_ok=True)

        bang_quan = self.tinh_chi_so_tren_1000_dan()
        bang_so_sanh = self.so_sanh_top5_va_toan_bang(bang_quan)
        bang_co_cau = self.so_sanh_co_cau_danh_muc(bang_quan)

        cot_nhom = "nhom_san_pham" if "nhom_san_pham" in self._df.columns else "category_name"
        bang_danh_muc = self.tong_hop([cot_nhom])

        bang_b1 = bang_quan.copy()
        for cot in [
            "tong_doanh_thu_usd",
            "tong_so_lit",
            "doanh_thu_tren_1000_dan_usd",
            "so_chai_tren_1000_dan",
            "so_lit_tren_1000_dan",
        ]:
            if cot in bang_b1.columns:
                bang_b1[cot] = bang_b1[cot].round(2)

        bang_b2 = bang_danh_muc.copy()
        for cot in ["tong_doanh_thu_usd", "tong_so_lit", "trung_vi_don_usd"]:
            if cot in bang_b2.columns:
                bang_b2[cot] = bang_b2[cot].round(2)

        cfg_pt = self._cau_hinh.du_lieu.get("phan_tich", {})
        ten_b1 = str(cfg_pt.get("tep_bang_quan") or "b1_tieu_thu_theo_quan.csv")
        ten_b2 = str(cfg_pt.get("tep_bang_danh_muc") or "b2_tong_hop_theo_danh_muc.csv")
        ten_b3 = str(
            cfg_pt.get("tep_bang_so_sanh")
            or f"b3_top{self._top_n_quan}_quan_vs_toan_bang.csv"
        )
        ten_b4 = str(
            cfg_pt.get("tep_bang_co_cau")
            or f"b4_co_cau_danh_muc_top{self._top_n_quan}_vs_toan_bang.csv"
        )

        tep_b1 = thu_muc / ten_b1
        tep_b2 = thu_muc / ten_b2
        tep_b3 = thu_muc / ten_b3
        tep_b4 = thu_muc / ten_b4

        bang_b1.to_csv(tep_b1, index=False, encoding="utf-8")
        bang_b2.to_csv(tep_b2, index=False, encoding="utf-8")
        bang_so_sanh.to_csv(tep_b3, index=False, encoding="utf-8")
        bang_co_cau.to_csv(tep_b4, index=False, encoding="utf-8")

        return [tep_b1, tep_b2, tep_b3, tep_b4]

    def tra_loi_cau_hoi(self) -> dict[str, int | float | str | None]:
        """Tong hop cac chi so phang tra loi cau hoi nghien cuu ve chenh lech giua cac quan.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien phang (moi gia tri la int, float, str hoac None) chua cac chi so chinh.

        Ngoai le:
            ThieuCotError: khi thieu cot bat buoc.
            LoiDuLieuError: khi khong co ban ghi dan so hop le (> 0).
        """
        bang_quan = self.tinh_chi_so_tren_1000_dan()
        bang_so_sanh = self.so_sanh_top5_va_toan_bang(bang_quan)

        quan_cao = bang_quan.iloc[0]
        quan_thap = bang_quan.iloc[-1]
        ty_so = (
            round(
                float(
                    quan_cao["doanh_thu_tren_1000_dan_usd"]
                    / quan_thap["doanh_thu_tren_1000_dan_usd"]
                ),
                2,
            )
            if quan_thap["doanh_thu_tren_1000_dan_usd"] > 0
            else None
        )

        bang_theo_chai = bang_quan.sort_values(
            by=["so_chai_tren_1000_dan", "county_name"],
            ascending=[False, True],
        ).reset_index(drop=True)
        quan_chai_cao = bang_theo_chai.iloc[0]
        quan_chai_thap = bang_theo_chai.iloc[-1]
        ty_so_chai = (
            round(
                float(
                    quan_chai_cao["so_chai_tren_1000_dan"]
                    / quan_chai_thap["so_chai_tren_1000_dan"]
                ),
                2,
            )
            if quan_chai_thap["so_chai_tren_1000_dan"] > 0
            else None
        )

        dong_top = bang_so_sanh.iloc[0]
        dong_bang = bang_so_sanh.iloc[1]
        ds_ten_top = ", ".join(
            str(ten) for ten in bang_quan.head(self._top_n_quan)["county_name"].tolist()
        )
        n = self._top_n_quan

        return {
            "so_quan_phan_tich": int(len(bang_quan)),
            "quan_cao_nhat": str(quan_cao["county_name"]),
            "doanh_thu_1000_dan_cao_nhat_usd": round(
                float(quan_cao["doanh_thu_tren_1000_dan_usd"]), 2
            ),
            "so_chai_1000_dan_cao_nhat": round(float(quan_cao["so_chai_tren_1000_dan"]), 2),
            "quan_thap_nhat": str(quan_thap["county_name"]),
            "doanh_thu_1000_dan_thap_nhat_usd": round(
                float(quan_thap["doanh_thu_tren_1000_dan_usd"]), 2
            ),
            "so_chai_1000_dan_thap_nhat": round(float(quan_thap["so_chai_tren_1000_dan"]), 2),
            "quan_so_chai_cao_nhat": str(quan_chai_cao["county_name"]),
            "so_chai_1000_dan_max": round(float(quan_chai_cao["so_chai_tren_1000_dan"]), 2),
            "quan_so_chai_thap_nhat": str(quan_chai_thap["county_name"]),
            "so_chai_1000_dan_min": round(float(quan_chai_thap["so_chai_tren_1000_dan"]), 2),
            "ty_so_so_chai_cao_tren_thap": ty_so_chai,
            "trung_vi_doanh_thu_1000_dan_usd": round(
                float(bang_quan["doanh_thu_tren_1000_dan_usd"].median()), 2
            ),
            "trung_vi_so_chai_1000_dan": round(
                float(bang_quan["so_chai_tren_1000_dan"].median()), 2
            ),
            "ty_so_cao_tren_thap": ty_so,
            f"top_{n}_quan_danh_sach": ds_ten_top,
            f"top_{n}_doanh_thu_1000_dan_usd": float(dong_top["doanh_thu_tren_1000_dan_usd"]),
            "toan_bang_doanh_thu_1000_dan_usd": float(
                dong_bang["doanh_thu_tren_1000_dan_usd"]
            ),
            f"top_{n}_so_chai_1000_dan": float(dong_top["so_chai_tren_1000_dan"]),
            "toan_bang_so_chai_1000_dan": float(dong_bang["so_chai_tren_1000_dan"]),
            f"top_{n}_ty_trong_doanh_thu_pct": float(dong_top["ty_trong_doanh_thu_pct"]),
            f"top_{n}_ty_trong_so_chai_pct": float(dong_top["ty_trong_so_chai_pct"]),
            f"top_{n}_ty_trong_dan_so_pct": float(dong_top["ty_trong_dan_so_pct"]),
        }

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien tom tat doi tuong BoPhanTich.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta so dong du lieu va cau hinh dang su dung.

        Ngoai le:
            Khong co.
        """
        return f"BoPhanTich(so_dong={self.so_dong}, cau_hinh={self._cau_hinh!r})"


def tong_hop(
    df: pd.DataFrame,
    theo: list[str],
) -> pd.DataFrame:
    """Ham cong khai gom nhom bang du lieu theo danh sach cot va tinh tong hop doanh so.

    Tham so:
        df: bang du lieu giao dich can tong hop.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang DataFrame tong hop da sap xep giam dan theo doanh thu.

    Ngoai le:
        BangRongError: khi bang du lieu dau vao rong.
        ThieuCotError: khi danh sach `theo` rong hoac thieu cot can thiet.
    """
    return BoPhanTich(df).tong_hop(theo)


def tra_loi_cau_hoi(
    df: pd.DataFrame,
) -> dict[str, int | float | str | None]:
    """Ham cong khai tinh toan cac chi so chinh de tra loi cau hoi nghien cuu.

    Tham so:
        df: bang du lieu sach da hop nhat dan so.

    Tra ve:
        Tu dien phang chua ket qua phan tich chenh lech tieu thu giua cac quan va top N quan.

    Ngoai le:
        BangRongError: khi bang du lieu dau vao rong.
        ThieuCotError: khi thieu cot bat buoc.
        LoiDuLieuError: khi khong co ban ghi dan so hop le (> 0).
    """
    return BoPhanTich(df).tra_loi_cau_hoi()