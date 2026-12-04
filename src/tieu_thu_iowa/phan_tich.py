
import numpy as np
import pandas as pd

try:
    from .cau_hinh import ThieuCotError
except ImportError:
    class ThieuCotError(Exception):
        pass


class BoPhanTich:
    def __init__(self, df: pd.DataFrame) -> None:
        self._df = df.copy()

    @property
    def so_dong(self) -> int:
        return len(self._df)

    def kiem_tra_cot(self, cac_cot: list[str]) -> None:
        thieu = [cot for cot in cac_cot if cot not in self._df.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {thieu}")

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        if not theo:
            raise ThieuCotError("Danh sach cot gom nhom `theo` khong duoc rong.")
        self.kiem_tra_cot(theo)

        if self._df.empty:
            return pd.DataFrame(
                columns=theo
                + [
                    "so_giao_dich",
                    "tong_so_chai",
                    "tong_doanh_thu_usd",
                    "tong_so_lit",
                    "trung_vi_don_usd",
                ]
            )

        return (
            self._df.groupby(theo, as_index=False)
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

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        bang_quan = self.tinh_chi_so_tren_1000_dan()
        if bang_quan.empty:
            raise ThieuCotError("Khong co du lieu hop le sau khi loc dan so de tra loi cau hoi.")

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

        return {
            "so_quan_phan_tich": int(len(bang_quan)),
            "quan_cao_nhat": str(quan_cao["county_name"]),
            "doanh_thu_1000_dan_cao_nhat_usd": float(quan_cao["doanh_thu_tren_1000_dan_usd"]),
            "so_chai_1000_dan_cao_nhat": float(quan_cao["so_chai_tren_1000_dan"]),
            "quan_thap_nhat": str(quan_thap["county_name"]),
            "doanh_thu_1000_dan_thap_nhat_usd": float(quan_thap["doanh_thu_tren_1000_dan_usd"]),
            "trung_vi_doanh_thu_1000_dan_usd": round(
                float(bang_quan["doanh_thu_tren_1000_dan_usd"].median()), 2
            ),
            "ty_so_cao_tren_thap": ty_so,
        }

    def __repr__(self) -> str:
        return f"BoPhanTich(so_dong={self.so_dong})"


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    return BoPhanTich(df).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    return BoPhanTich(df).tra_loi_cau_hoi()