from pathlib import Path

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiDuLieuError, ThieuCotError


class BoPhanTich:
    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh | None = None) -> None:
        if df.empty:
            raise BangRongError("Bang du lieu dau vao cho BoPhanTich khong duoc rong.")
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep()
        self._df = df.copy()

    @property
    def so_dong(self) -> int:
        return len(self._df)

    @property
    def du_lieu(self) -> pd.DataFrame:
        return self._df.copy()

    def __getitem__(self, khoa: str | list[str]) -> pd.Series | pd.DataFrame:
        if isinstance(khoa, str):
            if khoa not in self._df.columns:
                raise ThieuCotError(f"Khong tim thay cot '{khoa}' trong du lieu phan tich.")
            return self._df[khoa]
        if isinstance(khoa, list):
            self.kiem_tra_cot(khoa)
            return self._df[khoa].copy()
        raise TypeError("Khoa truy cap phai la ten cot (str) hoac danh sach cot (list[str]).")

    def kiem_tra_cot(self, cac_cot: list[str]) -> None:
        thieu = [cot for cot in cac_cot if cot not in self._df.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {', '.join(thieu)}")

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        if not theo:
            raise ThieuCotError("Danh sach cot gom nhom 'theo' khong duoc rong.")
        cot_can = list(dict.fromkeys([*theo, "sales_bottles", "sales_dollars", "sales_liters"]))
        self.kiem_tra_cot(cot_can)

        return (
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

    def tinh_chi_so_tren_1000_dan(self) -> pd.DataFrame:
        cot_can = [
            "county_fips_code",
            "county_name",
            "population",
            "sales_dollars",
            "sales_bottles",
            "sales_liters",
        ]
        self.kiem_tra_cot(cot_can)

        df_hop_le = self._df.dropna(subset=["population"]).copy()
        df_hop_le = df_hop_le[df_hop_le["population"] > 0]
        if df_hop_le.empty:
            raise LoiDuLieuError("Khong co dong du lieu nao co dan so hop le (> 0).")

        bang_quan = (
            df_hop_le.groupby(["county_fips_code", "county_name"], as_index=False)
            .agg(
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

        bang_quan["doanh_thu_tren_1000_dan_usd"] = np.round(usd_arr / dan_so_arr * 1000.0, 2)
        bang_quan["so_chai_tren_1000_dan"] = np.round(chai_arr / dan_so_arr * 1000.0, 2)
        bang_quan["so_lit_tren_1000_dan"] = np.round(lit_arr / dan_so_arr * 1000.0, 2)

        return bang_quan.sort_values(
            by="doanh_thu_tren_1000_dan_usd", ascending=False
        ).reset_index(drop=True)

    def so_sanh_top5_va_toan_bang(self, bang_quan: pd.DataFrame | None = None) -> pd.DataFrame:
        df_quan = bang_quan if bang_quan is not None else self.tinh_chi_so_tren_1000_dan()
        top5 = df_quan.head(5)

        tong_dt_bang = float(df_quan["tong_doanh_thu_usd"].sum())
        tong_chai_bang = float(df_quan["tong_so_chai"].sum())
        tong_dan_bang = float(df_quan["dan_so"].sum())

        tong_dt_top5 = float(top5["tong_doanh_thu_usd"].sum())
        tong_chai_top5 = float(top5["tong_so_chai"].sum())
        tong_dan_top5 = float(top5["dan_so"].sum())

        dt_1000_top5 = round(tong_dt_top5 / tong_dan_top5 * 1000.0, 2) if tong_dan_top5 > 0 else 0.0
        chai_1000_top5 = round(tong_chai_top5 / tong_dan_top5 * 1000.0, 2) if tong_dan_top5 > 0 else 0.0
        dt_1000_bang = round(tong_dt_bang / tong_dan_bang * 1000.0, 2) if tong_dan_bang > 0 else 0.0
        chai_1000_bang = round(tong_chai_bang / tong_dan_bang * 1000.0, 2) if tong_dan_bang > 0 else 0.0

        ty_trong_dt = round(tong_dt_top5 / tong_dt_bang * 100.0, 2) if tong_dt_bang > 0 else 0.0
        ty_trong_chai = round(tong_chai_top5 / tong_chai_bang * 100.0, 2) if tong_chai_bang > 0 else 0.0
        ty_trong_dan = round(tong_dan_top5 / tong_dan_bang * 100.0, 2) if tong_dan_bang > 0 else 0.0

        return pd.DataFrame(
            [
                {
                    "nhom_so_sanh": "Top 5 quan dan dau",
                    "so_quan": int(len(top5)),
                    "tong_dan_so": int(tong_dan_top5),
                    "ty_trong_dan_so_pct": ty_trong_dan,
                    "tong_doanh_thu_usd": round(tong_dt_top5, 2),
                    "ty_trong_doanh_thu_pct": ty_trong_dt,
                    "doanh_thu_tren_1000_dan_usd": dt_1000_top5,
                    "tong_so_chai": int(tong_chai_top5),
                    "ty_trong_so_chai_pct": ty_trong_chai,
                    "so_chai_tren_1000_dan": chai_1000_top5,
                },
                {
                    "nhom_so_sanh": "Toan bang Iowa",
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

    def xuat_bang_csv(self, thu_muc_bang: str | Path | None = None) -> list[Path]:
        thu_muc = Path(
            thu_muc_bang
            if thu_muc_bang is not None
            else self._cau_hinh.lay("duong_dan", "thu_muc_bang")
        )
        thu_muc.mkdir(parents=True, exist_ok=True)

        bang_quan = self.tinh_chi_so_tren_1000_dan()
        bang_so_sanh = self.so_sanh_top5_va_toan_bang(bang_quan)

        cot_nhom = "nhom_san_pham" if "nhom_san_pham" in self._df.columns else "category_name"
        bang_danh_muc = self.tong_hop([cot_nhom])

        tep_b1 = thu_muc / "b1_tieu_thu_theo_quan.csv"
        tep_b2 = thu_muc / "b2_tong_hop_theo_danh_muc.csv"
        tep_b3 = thu_muc / "b3_top5_quan_vs_toan_bang.csv"

        bang_quan.to_csv(tep_b1, index=False, encoding="utf-8")
        bang_danh_muc.to_csv(tep_b2, index=False, encoding="utf-8")
        bang_so_sanh.to_csv(tep_b3, index=False, encoding="utf-8")

        return [tep_b1, tep_b2, tep_b3]

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        bang_quan = self.tinh_chi_so_tren_1000_dan()
        bang_so_sanh = self.so_sanh_top5_va_toan_bang(bang_quan)

        quan_cao = bang_quan.iloc[0]
        quan_thap = bang_quan.iloc[-1]
        ty_so = (
            round(
                float(quan_cao["doanh_thu_tren_1000_dan_usd"] / quan_thap["doanh_thu_tren_1000_dan_usd"]),
                2,
            )
            if quan_thap["doanh_thu_tren_1000_dan_usd"] > 0
            else 0.0
        )

        dong_top5 = bang_so_sanh.iloc[0]
        dong_bang = bang_so_sanh.iloc[1]
        ds_top5 = [
            {
                "county_fips_code": str(dong["county_fips_code"]),
                "county_name": str(dong["county_name"]),
                "doanh_thu_tren_1000_dan_usd": float(dong["doanh_thu_tren_1000_dan_usd"]),
                "so_chai_tren_1000_dan": float(dong["so_chai_tren_1000_dan"]),
            }
            for _, dong in bang_quan.head(5).iterrows()
        ]

        return {
            "so_quan_phan_tich": int(len(bang_quan)),
            "quan_cao_nhat": str(quan_cao["county_name"]),
            "doanh_thu_1000_dan_cao_nhat_usd": float(quan_cao["doanh_thu_tren_1000_dan_usd"]),
            "so_chai_1000_dan_cao_nhat": float(quan_cao["so_chai_tren_1000_dan"]),
            "quan_thap_nhat": str(quan_thap["county_name"]),
            "doanh_thu_1000_dan_thap_nhat_usd": float(quan_thap["doanh_thu_tren_1000_dan_usd"]),
            "so_chai_1000_dan_thap_nhat": float(quan_thap["so_chai_tren_1000_dan"]),
            "trung_vi_doanh_thu_1000_dan_usd": round(
                float(bang_quan["doanh_thu_tren_1000_dan_usd"].median()), 2
            ),
            "trung_vi_so_chai_1000_dan": round(
                float(bang_quan["so_chai_tren_1000_dan"].median()), 2
            ),
            "ty_so_cao_tren_thap": ty_so,
            "top_5_quan": ds_top5,
            "top_5_vs_toan_bang": {
                "top_5_doanh_thu_1000_dan_usd": float(dong_top5["doanh_thu_tren_1000_dan_usd"]),
                "toan_bang_doanh_thu_1000_dan_usd": float(dong_bang["doanh_thu_tren_1000_dan_usd"]),
                "top_5_so_chai_1000_dan": float(dong_top5["so_chai_tren_1000_dan"]),
                "toan_bang_so_chai_1000_dan": float(dong_bang["so_chai_tren_1000_dan"]),
                "ty_trong_doanh_thu_top5_pct": float(dong_top5["ty_trong_doanh_thu_pct"]),
                "ty_trong_so_chai_top5_pct": float(dong_top5["ty_trong_so_chai_pct"]),
                "ty_trong_dan_so_top5_pct": float(dong_top5["ty_trong_dan_so_pct"]),
            },
        }

    def __repr__(self) -> str:
        return f"BoPhanTich(so_dong={self.so_dong}, cau_hinh={self._cau_hinh!r})"


def tong_hop(
    df: pd.DataFrame,
    theo: list[str],
    cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    return BoPhanTich(df, cau_hinh=cau_hinh).tong_hop(theo)


def tra_loi_cau_hoi(
    df: pd.DataFrame,
    cau_hinh: CauHinh | None = None,
) -> dict[str, object]:
    return BoPhanTich(df, cau_hinh=cau_hinh).tra_loi_cau_hoi()