"""Lop va ham ve bieu do truc quan hoa ket qua phan tich."""

from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")

from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiCauHinhError, LoiDuLieuError, ThieuCotError
from .phan_tich import BoPhanTich


class BoVeBieuDo:
    """Tao va luu cac bieu do PNG do phan giai cao vao thu muc ket qua."""

    MAU_CHINH = "#1B4F72"
    MAU_PHU = "#2E86C1"
    MAU_XANH_NGOC = "#117A65"
    MAU_NEN_NGOC = "#48C9B0"
    MAU_NHAN = "#D35400"
    MAU_THAP = "#C0392B"
    MAU_XAM = "#7F8C8D"
    MAU_LUOI = "#D5D8DC"

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo ve bieu do voi tham so tu cau_hinh.yaml.

        Tham so:
            cau_hinh: doi tuong CauHinh chua dpi, top_n_quan va dinh dang anh.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiCauHinhError: khi khong doc duoc tep cau hinh.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.tu_tep()

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai DPI cua bieu do.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen DPI tu 150 tro len.

        Ngoai le:
            Khong co.
        """
        return self._cau_hinh.dpi

    @property
    def dinh_dang(self) -> str:
        """Tra ve dinh dang tep anh xuat ra tu cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi ten dinh dang tep anh (mac dinh 'png').

        Ngoai le:
            LoiCauHinhError: khi thieu khoa bieu_do.dinh_dang hoac sai dinh dang.
        """
        gia_tri = str(self._cau_hinh.lay("bieu_do", "dinh_dang")).strip().lower().lstrip(".")
        if not gia_tri or not re.fullmatch(r"[a-z0-9]+", gia_tri):
            raise LoiCauHinhError(f"Dinh dang bieu do khong hop le: '{gia_tri}'.")
        return gia_tri

    @property
    def nhan_ky(self) -> str:
        """Tra ve nhan ky phan tich hien thi tren tieu de bieu do.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi nhan ky phan tich (mac dinh 'Quý 4/2024').

        Ngoai le:
            Khong co.
        """
        bo_loc = self._cau_hinh.du_lieu.get("bo_loc_thoi_gian", {})
        return str(bo_loc.get("nhan_ky_phan_tich", "Quý 4/2024"))

    @property
    def ma_ky(self) -> str:
        """Tra ve hau to ky phan tich an toan dung cho ten tep anh xuat ra.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi ma ky phan tich da lam sach ky tu dac biet (mac dinh 'q4_2024').

        Ngoai le:
            Khong co.
        """
        bo_loc = self._cau_hinh.du_lieu.get("bo_loc_thoi_gian", {})
        gia_tri_goc = str(bo_loc.get("ma_ky_phan_tich", "q4_2024")).strip().lower()
        ma_sach = re.sub(r"[^a-z0-9_-]+", "_", gia_tri_goc).strip("_")
        return ma_sach or "ky_phan_tich"

    @staticmethod
    def _chuan_hoa_ma_fips(cot: pd.Series) -> pd.Series:
        """Chuan hoa ma FIPS ve chuoi 5 chu so khong con duoi .0 de doi chieu."""
        chuoi = cot.astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
        la_so = chuoi.str.fullmatch(r"\d+", na=False)
        return chuoi.where(~la_so, chuoi.str.zfill(5))

    @staticmethod
    def _dinh_dang_ten_quan(gia_tri: object) -> str:
        """Chuyen ten quan sang chuoi an toan de hien thi nhan tren bieu do."""
        if pd.isna(gia_tri):
            return "Không rõ"
        chuoi = str(gia_tri).strip()
        return chuoi.title() if chuoi else "Không rõ"

    @staticmethod
    def _tinh_gioi_han_truc(
        gia_tri_min: float,
        gia_tri_max: float,
        he_so_dem_tren: float = 1.18,
        he_so_dem_duoi: float = 1.18,
    ) -> tuple[float, float]:
        """Tinh gioi han truc giu goc 0 khi khong am va mo rong khi co gia tri am."""
        can_duoi = gia_tri_min * he_so_dem_duoi if gia_tri_min < 0.0 else 0.0
        if gia_tri_max > 0.0:
            can_tren = gia_tri_max * he_so_dem_tren
        elif gia_tri_min < 0.0:
            can_tren = max(abs(gia_tri_min) * 0.12, 1.0)
        else:
            can_tren = 1.0
        return can_duoi, can_tren

    @staticmethod
    def _tinh_vi_tri_nhan_phan_tan(
        x: float,
        y: float,
        ten_nhan: str,
        kich_thuoc_diem: float,
        x_lim: tuple[float, float],
        y_lim: tuple[float, float],
        tat_ca_diem: list[tuple[float, float, float]],
        cac_nhan_da_dat: list[tuple[float, float, float, float]],
    ) -> tuple[float, float, str]:
        """Chon do lech (dx, dy) va can le nhan dong tranh de diem va cat vien."""
        rong_x = max(x_lim[1] - x_lim[0], 1e-9)
        cao_y = max(y_lim[1] - y_lim[0], 1e-9)
        nx = (x - x_lim[0]) / rong_x
        ny = (y - y_lim[0]) / cao_y
        ban_kinh = float(np.sqrt(max(kich_thuoc_diem, 1.0) / np.pi))
        dem_x = ban_kinh + 5.0
        dem_y = ban_kinh * 0.65 + 5.0
        rong_nhan = max(0.055, min(0.24, len(ten_nhan) * 0.0115))
        cao_nhan = 0.042

        ung_vien = [
            (dem_x, dem_y, "left"),
            (dem_x, -dem_y - 3.0, "left"),
            (dem_x + 2.0, -2.0, "left"),
            (-dem_x, dem_y, "right"),
            (-dem_x, -dem_y - 3.0, "right"),
            (-dem_x - 2.0, -2.0, "right"),
            (0.0, ban_kinh + 8.0, "center"),
            (0.0, -(ban_kinh + 13.0), "center"),
        ]

        tot_nhat = ung_vien[0]
        hop_chon = (nx, nx + rong_nhan, ny, ny + cao_nhan)
        diem_thap_nhat = float("inf")

        for idx, (dx, dy, can_le) in enumerate(ung_vien):
            ax_x = nx + dx * 0.0017
            ax_y = ny + dy * 0.0026
            if can_le == "left":
                x0, x1 = ax_x, ax_x + rong_nhan
            elif can_le == "right":
                x0, x1 = ax_x - rong_nhan, ax_x
            else:
                x0, x1 = ax_x - rong_nhan / 2.0, ax_x + rong_nhan / 2.0
            y0, y1 = ax_y - cao_nhan * 0.45, ax_y + cao_nhan * 0.55

            phat = idx * 0.02
            if x0 < 0.02:
                phat += (0.02 - x0) * 60.0 + 4.0
            if x1 > 0.985:
                phat += (x1 - 0.985) * 60.0 + 4.0
            if y0 < 0.03:
                phat += (0.03 - y0) * 60.0 + 4.0
            if y1 > 0.96:
                phat += (y1 - 0.96) * 60.0 + 4.0

            # Phat manh neu hop nhan cham vao bat ky diem nao tren bieu do
            for ox, oy, o_r in tat_ca_diem:
                rx = o_r * 0.0018 + 0.012
                ry = o_r * 0.0028 + 0.014
                if (x0 - rx) < ox < (x1 + rx) and (y0 - ry) < oy < (y1 + ry):
                    phat += 18.0

            # Phat neu hop nhan de len nhan da dat truoc do
            for lx0, lx1, ly0, ly1 in cac_nhan_da_dat:
                if (x0 - 0.01) < lx1 and (x1 + 0.01) > lx0 and (y0 - 0.01) < ly1 and (
                    y1 + 0.01
                ) > ly0:
                    phat += 25.0

            if phat < diem_thap_nhat:
                diem_thap_nhat = phat
                tot_nhat = (dx, dy, can_le)
                hop_chon = (x0, x1, y0, y1)

        cac_nhan_da_dat.append(hop_chon)
        return tot_nhat

    @staticmethod
    def _dinh_dang_truc_chung(ax: plt.Axes) -> None:
        """Ap dung kieu trinh bay sach se cho mot truc toa do.

        Tham so:
            ax: doi tuong matplotlib Axes can dinh dang.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#5D6D7E")
        ax.spines["bottom"].set_color("#5D6D7E")
        ax.tick_params(colors="#2C3E50", labelsize=9.5)

    @staticmethod
    def _lam_tron_tong_100(
        ty_trong: np.ndarray,
        so_chu_so: int = 1,
    ) -> np.ndarray:
        """Lam tron mang ty trong phan tram sao cho tong chinh xac bang 100%.

        Su dung phuong phap so du lon nhat (Largest Remainder / Hamilton) de
        tranh sai so cong don 99.9% hoac 100.1% khi hien thi nhan phan tram.

        Tham so:
            ty_trong: mang numpy chua cac gia tri phan tram (tong ~100).
            so_chu_so: so chu so thap phan can giu lai (mac dinh 1).

        Tra ve:
            Mang numpy da lam tron co tong bang dung 100.0 (hoac toan 0 neu rong).

        Ngoai le:
            Khong co.
        """
        gia_tri = np.asarray(ty_trong, dtype=float)
        if gia_tri.size == 0 or float(gia_tri.sum()) <= 0.0:
            return np.zeros_like(gia_tri, dtype=float)

        he_so = 10**so_chu_so
        tong_muc_tieu = 100 * he_so
        chuan_hoa = gia_tri / float(gia_tri.sum()) * tong_muc_tieu
        phan_nguyen = np.floor(chuan_hoa).astype(int)
        phan_du = chuan_hoa - phan_nguyen

        so_don_vi_thieu = int(tong_muc_tieu - int(phan_nguyen.sum()))
        if so_don_vi_thieu > 0:
            chi_so_tang = np.argsort(-phan_du)[:so_don_vi_thieu]
            phan_nguyen[chi_so_tang] += 1

        return phan_nguyen.astype(float) / he_so

    @staticmethod
    def _tong_hop_theo_tuan(
        df: pd.DataFrame,
        cot_gia_tri: str,
    ) -> tuple[pd.DataFrame, str | None]:
        """Tong hop chi so theo tuan (Thu Hai - Chu Nhat) va loai tuan bien thieu ngay.

        Neu tuan dau hoac tuan cuoi trong khoang thoi gian khong du 7 ngay lich
        (vi du tuan dau 01/10-06/10 thieu Thu Hai 30/09 hoac tuan cuoi 30/12-31/12),
        tuan thieu ngay duoc bo khoi chuoi ve bieu do (nhung luon giu toi thieu
        2 tuan neu co) de tranh lam meo xu huong va duong trung binh tuan.

        Tham so:
            df: DataFrame co cot 'ordered_on' va cot_gia_tri.
            cot_gia_tri: ten cot so lieu can tinh tong theo tuan.

        Tra ve:
            Bo hai gom DataFrame (cot 'tuan', cot_gia_tri) va chuoi ghi chu cac
            tuan thieu ngay da loai bo (hoac None neu khong loai tuan nao).

        Ngoai le:
            ThieuCotError: khi thieu cot 'ordered_on' hoac cot_gia_tri.
            BangRongError: khi khong co moc thoi gian hop le.
        """
        thieu = [c for c in ("ordered_on", cot_gia_tri) if c not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cot de ve xu huong theo tuan: {', '.join(thieu)}"
            )

        df_tg = df[["ordered_on", cot_gia_tri]].copy()
        df_tg["ordered_on"] = pd.to_datetime(df_tg["ordered_on"], errors="coerce")
        df_tg = df_tg.dropna(subset=["ordered_on"])
        if df_tg.empty:
            raise BangRongError("Khong co moc thoi gian hop le trong cot 'ordered_on'.")

        df_tg["tuan"] = df_tg["ordered_on"].dt.to_period("W-SUN").apply(lambda p: p.start_time)
        theo_tuan = (
            df_tg.groupby("tuan", as_index=False)[cot_gia_tri]
            .sum()
            .sort_values("tuan")
            .reset_index(drop=True)
        )

        cac_ghi_chu: list[str] = []
        if len(theo_tuan) > 2:
            ngay_dau = df_tg["ordered_on"].min().normalize()
            ngay_cuoi = df_tg["ordered_on"].max().normalize()
            tuan_dau = pd.Timestamp(theo_tuan["tuan"].iloc[0]).normalize()
            cuoi_tuan_dau = tuan_dau + pd.Timedelta(days=6)
            tuan_cuoi = pd.Timestamp(theo_tuan["tuan"].iloc[-1]).normalize()

            so_ngay_tuan_dau = int((cuoi_tuan_dau - ngay_dau).days) + 1
            so_ngay_tuan_cuoi = int((ngay_cuoi - tuan_cuoi).days) + 1

            bo_tuan_dau = so_ngay_tuan_dau < 7
            bo_tuan_cuoi = so_ngay_tuan_cuoi < 7

            if bo_tuan_dau and bo_tuan_cuoi and len(theo_tuan) == 3:
                if so_ngay_tuan_dau <= so_ngay_tuan_cuoi:
                    bo_tuan_cuoi = False
                else:
                    bo_tuan_dau = False

            if bo_tuan_dau:
                theo_tuan = theo_tuan.iloc[1:].reset_index(drop=True)
                cac_ghi_chu.append(
                    f"đầu {ngay_dau.strftime('%d/%m')}–"
                    f"{cuoi_tuan_dau.strftime('%d/%m')} ({so_ngay_tuan_dau} ngày)"
                )
            if bo_tuan_cuoi:
                theo_tuan = theo_tuan.iloc[:-1].reset_index(drop=True)
                cac_ghi_chu.append(
                    f"cuối {tuan_cuoi.strftime('%d/%m')}–"
                    f"{ngay_cuoi.strftime('%d/%m')} ({so_ngay_tuan_cuoi} ngày)"
                )

        ghi_chu_bo_tuan = (
            "Không vẽ tuần thiếu ngày: " + ", ".join(cac_ghi_chu)
            if cac_ghi_chu
            else None
        )
        return theo_tuan, ghi_chu_bo_tuan

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu bieu do ra tep anh va luon giai phong bo nho matplotlib.

        Tham so:
            fig: doi tuong Figure can luu.
            duong_dan: duong dan tep dich.

        Tra ve:
            Doi tuong Path cua tep anh da luu.

        Ngoai le:
            Khong co.
        """
        try:
            fig.tight_layout()
            fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight", facecolor="white")
        finally:
            plt.close(fig)
        return duong_dan

    def _ve_top_va_bottom_quan(
        self,
        bang_quan: pd.DataFrame,
        thu_muc: Path,
    ) -> Path:
        """Ve bieu do cot ngang so sanh cac quan cao nhat va thap nhat.

        Tham so:
            bang_quan: DataFrame chi so tieu thu tren 1.000 dan theo quan.
            thu_muc: thu muc luu tep anh.

        Tra ve:
            Duong dan tep anh bieu do H1.

        Ngoai le:
            Khong co.
        """
        so_quan = len(bang_quan)
        if so_quan <= 15:
            df_ve = bang_quan.copy()
            so_top = min(5, so_quan)
            la_nhom_day_du = False
        else:
            top10 = bang_quan.head(10).copy()
            bottom5 = bang_quan.tail(5).copy()
            df_ve = pd.concat([top10, bottom5], ignore_index=True)
            so_top = 10
            la_nhom_day_du = True

        df_ve = df_ve.iloc[::-1].reset_index(drop=True)
        so_bottom = len(df_ve) - so_top

        if la_nhom_day_du:
            mau_cot = [self.MAU_THAP] * so_bottom + [self.MAU_CHINH] * so_top
        else:
            mau_cot = [self.MAU_PHU] * so_bottom + [self.MAU_CHINH] * so_top

        fig_cao = max(5.2, 0.44 * len(df_ve) + 1.8)
        fig, ax = plt.subplots(figsize=(10.5, fig_cao))

        vi_tri = np.arange(len(df_ve))
        gia_tri = df_ve["doanh_thu_tren_1000_dan_usd"].to_numpy(dtype=float)
        ten_quan = [self._dinh_dang_ten_quan(ten) for ten in df_ve["county_name"]]

        cac_cot = ax.barh(vi_tri, gia_tri, color=mau_cot, height=0.68, edgecolor="none")
        ax.set_yticks(vi_tri)
        ax.set_yticklabels(ten_quan)
        can_trai, can_phai = self._tinh_gioi_han_truc(
            float(gia_tri.min()),
            float(gia_tri.max()),
            he_so_dem_tren=1.18,
            he_so_dem_duoi=1.24,
        )
        ax.set_xlim(can_trai, can_phai)
        if can_trai < 0.0:
            ax.axvline(0.0, color="#5D6D7E", linewidth=0.9)

        trung_vi = float(bang_quan["doanh_thu_tren_1000_dan_usd"].median())
        ax.axvline(trung_vi, color=self.MAU_XAM, linestyle="--", linewidth=1.3)

        bien_do = max(abs(float(gia_tri.min())), abs(float(gia_tri.max())), 1.0)
        khoang_dem = max(bien_do * 0.015, 0.2)
        for cot, val in zip(cac_cot, gia_tri):
            vi_tri_x = val - khoang_dem if val < 0.0 else val + khoang_dem
            can_ngang = "right" if val < 0.0 else "left"
            ax.text(
                vi_tri_x,
                cot.get_y() + cot.get_height() / 2.0,
                f"{val:,.1f}",
                va="center",
                ha=can_ngang,
                fontsize=8.8,
                color="#1C2833",
            )

        cao_nhat = float(bang_quan["doanh_thu_tren_1000_dan_usd"].iloc[0])
        thap_nhat = float(bang_quan["doanh_thu_tren_1000_dan_usd"].iloc[-1])
        ty_so = cao_nhat / thap_nhat if thap_nhat > 0 else 0.0

        ten_cao = self._dinh_dang_ten_quan(bang_quan["county_name"].iloc[0])
        ten_thap = self._dinh_dang_ten_quan(bang_quan["county_name"].iloc[-1])
        tieu_de_phu = f"Chênh lệch cao nhất / thấp nhất: {ty_so:.2f} lần ({ten_cao} vs {ten_thap})"
        ax.set_title(
            f"Doanh thu đồ uống có cồn trên 1.000 dân theo quận ({self.nhan_ky})\n"
            + tieu_de_phu,
            fontsize=12,
            fontweight="bold",
            color="#1B2631",
            pad=12,
        )
        ax.set_xlabel("Doanh thu trên 1.000 dân (USD)", fontsize=10, fontweight="bold")
        ax.set_ylabel("Quận (County)", fontsize=10, fontweight="bold")
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.grid(axis="x", linestyle=":", color=self.MAU_LUOI, alpha=0.9)
        ax.set_axisbelow(True)

        chu_thich = [
            Patch(facecolor=self.MAU_CHINH, label=f"Top {so_top} quận cao nhất"),
            Line2D(
                [0],
                [0],
                color=self.MAU_XAM,
                linestyle="--",
                lw=1.3,
                label=f"Trung vị toàn bang: {trung_vi:,.2f} USD",
            ),
        ]
        if la_nhom_day_du:
            chu_thich.insert(1, Patch(facecolor=self.MAU_THAP, label="5 quận thấp nhất"))
        elif so_bottom > 0:
            chu_thich.insert(1, Patch(facecolor=self.MAU_PHU, label="Các quận còn lại"))
        ax.legend(
            handles=chu_thich,
            loc="lower right",
            frameon=True,
            facecolor="white",
            framealpha=0.92,
        )
        self._dinh_dang_truc_chung(ax)

        tep_ra = thu_muc / f"h1_top10_va_bottom5_doanh_thu_1000_dan.{self.dinh_dang}"
        return self._luu_hinh(fig, tep_ra)

    def _ve_tuong_quan_doanh_thu_va_so_chai(
        self,
        bang_quan: pd.DataFrame,
        thu_muc: Path,
    ) -> Path:
        """Ve bieu do phan tan giua so chai va doanh thu tren 1.000 dan.

        Tham so:
            bang_quan: DataFrame chi so tieu thu tren 1.000 dan theo quan.
            thu_muc: thu muc luu tep anh.

        Tra ve:
            Duong dan tep anh bieu do H2.

        Ngoai le:
            Khong co.
        """
        top_n = int(self._cau_hinh.lay("phan_tich", "top_n_quan"))
        df_ve = bang_quan.copy().reset_index(drop=True)
        la_top = df_ve.index < min(top_n, len(df_ve))

        dan_so = df_ve["dan_so"].to_numpy(dtype=float)
        kich_thuoc = 45.0 + 360.0 * np.sqrt(dan_so / max(dan_so.max(), 1.0))

        fig, ax = plt.subplots(figsize=(10.2, 6.4))

        df_con_lai = df_ve.loc[~la_top]
        if not df_con_lai.empty:
            ax.scatter(
                df_con_lai["so_chai_tren_1000_dan"],
                df_con_lai["doanh_thu_tren_1000_dan_usd"],
                s=kich_thuoc[~la_top],
                color=self.MAU_PHU,
                alpha=0.62,
                edgecolors="white",
                linewidth=0.7,
            )

        df_top = df_ve.loc[la_top]
        ax.scatter(
            df_top["so_chai_tren_1000_dan"],
            df_top["doanh_thu_tren_1000_dan_usd"],
            s=kich_thuoc[la_top],
            color=self.MAU_NHAN,
            alpha=0.9,
            edgecolors="#7E2F00",
            linewidth=1.0,
        )

        min_x = float(df_ve["so_chai_tren_1000_dan"].min())
        max_x = float(df_ve["so_chai_tren_1000_dan"].max())
        min_y = float(df_ve["doanh_thu_tren_1000_dan_usd"].min())
        max_y = float(df_ve["doanh_thu_tren_1000_dan_usd"].max())
        x_lim = self._tinh_gioi_han_truc(min_x, max_x, he_so_dem_tren=1.18, he_so_dem_duoi=1.15)
        y_lim = self._tinh_gioi_han_truc(min_y, max_y, he_so_dem_tren=1.15, he_so_dem_duoi=1.15)
        ax.set_xlim(left=x_lim[0], right=x_lim[1])
        ax.set_ylim(bottom=y_lim[0], top=y_lim[1])
        if x_lim[0] < 0.0:
            ax.axvline(0.0, color="#5D6D7E", linewidth=0.9)
        if y_lim[0] < 0.0:
            ax.axhline(0.0, color="#5D6D7E", linewidth=0.9)

        rong_x = max(x_lim[1] - x_lim[0], 1e-9)
        cao_y = max(y_lim[1] - y_lim[0], 1e-9)
        tat_ca_diem = [
            (
                (float(x_val) - x_lim[0]) / rong_x,
                (float(y_val) - y_lim[0]) / cao_y,
                float(np.sqrt(max(float(s_val), 1.0) / np.pi)),
            )
            for x_val, y_val, s_val in zip(
                df_ve["so_chai_tren_1000_dan"],
                df_ve["doanh_thu_tren_1000_dan_usd"],
                kich_thuoc,
            )
        ]

        cac_nhan_da_dat: list[tuple[float, float, float, float]] = []
        kich_thuoc_top = kich_thuoc[la_top]
        for stt, (_, dong) in enumerate(df_top.iterrows()):
            px = float(dong["so_chai_tren_1000_dan"])
            py = float(dong["doanh_thu_tren_1000_dan_usd"])
            ten_nhan = self._dinh_dang_ten_quan(dong["county_name"])
            dx, dy, can_le = self._tinh_vi_tri_nhan_phan_tan(
                x=px,
                y=py,
                ten_nhan=ten_nhan,
                kich_thuoc_diem=float(kich_thuoc_top[stt]),
                x_lim=x_lim,
                y_lim=y_lim,
                tat_ca_diem=tat_ca_diem,
                cac_nhan_da_dat=cac_nhan_da_dat,
            )
            ax.annotate(
                ten_nhan,
                xy=(px, py),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=can_le,
                fontsize=8.5,
                fontweight="bold",
                color="#7E2F00",
            )

        if len(df_ve) > top_n:
            dong_thap = df_ve.iloc[-1]
            px_thap = float(dong_thap["so_chai_tren_1000_dan"])
            py_thap = float(dong_thap["doanh_thu_tren_1000_dan_usd"])
            nhan_thap = f"{self._dinh_dang_ten_quan(dong_thap['county_name'])} (thấp nhất)"
            dx_thap, dy_thap, can_thap = self._tinh_vi_tri_nhan_phan_tan(
                x=px_thap,
                y=py_thap,
                ten_nhan=nhan_thap,
                kich_thuoc_diem=float(kich_thuoc[-1]),
                x_lim=x_lim,
                y_lim=y_lim,
                tat_ca_diem=tat_ca_diem,
                cac_nhan_da_dat=cac_nhan_da_dat,
            )
            ax.annotate(
                nhan_thap,
                xy=(px_thap, py_thap),
                xytext=(dx_thap, dy_thap),
                textcoords="offset points",
                ha=can_thap,
                fontsize=8.5,
                color=self.MAU_THAP,
            )

        tv_chai = float(df_ve["so_chai_tren_1000_dan"].median())
        tv_dt = float(df_ve["doanh_thu_tren_1000_dan_usd"].median())
        ax.axvline(tv_chai, color=self.MAU_XAM, linestyle="--", linewidth=1.0, alpha=0.8)
        ax.axhline(tv_dt, color=self.MAU_XAM, linestyle="--", linewidth=1.0, alpha=0.8)

        ax.set_title(
            f"Tương quan giữa số chai và doanh thu trên 1.000 dân theo quận ({self.nhan_ky})\n"
            "Kích thước điểm tăng theo căn bậc hai quy mô dân số; đường nét đứt là trung vị toàn "
            "bang",
            fontsize=11.5,
            fontweight="bold",
            color="#1B2631",
            pad=12,
        )
        ax.set_xlabel("Số chai bán ra trên 1.000 dân (chai)", fontsize=10, fontweight="bold")
        ax.set_ylabel("Doanh thu trên 1.000 dân (USD)", fontsize=10, fontweight="bold")
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.grid(True, linestyle=":", color=self.MAU_LUOI, alpha=0.85)
        ax.set_axisbelow(True)

        chu_thich = [
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor=self.MAU_NHAN,
                markeredgecolor="#7E2F00",
                markersize=9,
                label=f"Top {len(df_top)} quận dẫn đầu",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor=self.MAU_PHU,
                markersize=8,
                alpha=0.75,
                label="Các quận còn lại",
            ),
            Line2D(
                [0],
                [0],
                color=self.MAU_XAM,
                linestyle="--",
                lw=1.1,
                label="Trung vị toàn bang",
            ),
        ]
        ax.legend(
            handles=chu_thich,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.13),
            ncol=3,
            frameon=True,
            facecolor="white",
            framealpha=0.95,
        )
        self._dinh_dang_truc_chung(ax)

        tep_ra = thu_muc / f"h2_tuong_quan_doanh_thu_va_so_chai_1000_dan.{self.dinh_dang}"
        return self._luu_hinh(fig, tep_ra)

    def _ve_co_cau_nhom_san_pham(
        self,
        df: pd.DataFrame,
        bang_quan: pd.DataFrame,
        thu_muc: Path,
    ) -> Path:
        """Ve bieu do cot nhom so sanh ty trong doanh thu Top 5 quan va toan bang.

        Tham so:
            df: bang du lieu giao dich sach da hop nhat dan so.
            bang_quan: DataFrame chi so theo quan da sap xep giam dan.
            thu_muc: thu muc luu tep anh.

        Tra ve:
            Duong dan tep anh bieu do H3.

        Ngoai le:
            ThieuCotError: khi khong co ca 'nhom_san_pham' lan 'category_name'.
            LoiDuLieuError: khi cot nhom san pham khong co gia tri hop le.
        """
        if "nhom_san_pham" in df.columns:
            cot_nhom = "nhom_san_pham"
        elif "category_name" in df.columns:
            cot_nhom = "category_name"
        else:
            raise ThieuCotError(
                "Bang du lieu thieu cot 'nhom_san_pham' va 'category_name'."
            )

        top_n = int(self._cau_hinh.lay("phan_tich", "top_n_quan"))
        ds_fips_top = set(
            self._chuan_hoa_ma_fips(bang_quan.head(top_n)["county_fips_code"]).dropna()
        )

        df_toan_bang = df.copy()
        df_toan_bang["county_fips_code"] = self._chuan_hoa_ma_fips(
            df_toan_bang["county_fips_code"]
        )

        dt_toan_bang = df_toan_bang.groupby(cot_nhom)["sales_dollars"].sum()
        tong_toan_bang = float(dt_toan_bang.sum())
        ty_trong_bang = (
            (dt_toan_bang / tong_toan_bang * 100.0)
            if tong_toan_bang != 0
            else dt_toan_bang * 0.0
        )

        df_top = df_toan_bang[df_toan_bang["county_fips_code"].isin(ds_fips_top)]
        dt_top = df_top.groupby(cot_nhom)["sales_dollars"].sum()
        tong_top = float(dt_top.sum())
        ty_trong_top = (
            (dt_top / tong_top * 100.0) if tong_top != 0 else dt_top * 0.0
        )

        bang_ss = pd.DataFrame(
            {
                "toan_bang_pct": ty_trong_bang,
                "top5_pct": ty_trong_top,
            }
        ).fillna(0.0)
        if bang_ss.empty:
            raise LoiDuLieuError(
                f"Khong co gia tri hop le trong cot '{cot_nhom}' de ve bieu do co cau."
            )

        la_nhom_khac = bang_ss.index.astype(str).str.strip().str.lower().isin(
            {"khac", "khác", "other", "others"}
        )
        bang_chinh = bang_ss.loc[~la_nhom_khac].sort_values(
            by="toan_bang_pct",
            ascending=True,
        )
        bang_khac = bang_ss.loc[la_nhom_khac]

        co_nhom_khac = len(bang_khac) > 0
        if len(bang_chinh) + (1 if co_nhom_khac else 0) > 10:
            bang_duoi = bang_chinh.iloc[:-9]
            bang_chinh = bang_chinh.iloc[-9:]
            bang_gop = pd.concat([bang_khac, bang_duoi])
            bang_khac = pd.DataFrame(
                {
                    "toan_bang_pct": [float(bang_gop["toan_bang_pct"].sum())],
                    "top5_pct": [float(bang_gop["top5_pct"].sum())],
                },
                index=["Khác"],
            )
        elif len(bang_khac) > 1:
            bang_khac = pd.DataFrame(
                {
                    "toan_bang_pct": [float(bang_khac["toan_bang_pct"].sum())],
                    "top5_pct": [float(bang_khac["top5_pct"].sum())],
                },
                index=["Khác"],
            )

        # Dat nhom "Khac" o vi tri 0 (duoi cung cua bieu do cot ngang)
        bang_ss = pd.concat([bang_khac, bang_chinh])

        fig_cao = max(5.0, 0.62 * len(bang_ss) + 1.8)
        fig, ax = plt.subplots(figsize=(10.2, fig_cao))

        vi_tri = np.arange(len(bang_ss))
        do_rong = 0.36
        vals_top = bang_ss["top5_pct"].to_numpy(dtype=float)
        vals_bang = bang_ss["toan_bang_pct"].to_numpy(dtype=float)
        nhan_top = self._lam_tron_tong_100(vals_top, so_chu_so=1)
        nhan_bang = self._lam_tron_tong_100(vals_bang, so_chu_so=1)

        cot_top = ax.barh(
            vi_tri + do_rong / 2.0,
            vals_top,
            height=do_rong,
            color=self.MAU_NHAN,
            label=f"Top {min(top_n, len(bang_quan))} quận dẫn đầu",
        )
        cot_bang = ax.barh(
            vi_tri - do_rong / 2.0,
            vals_bang,
            height=do_rong,
            color=self.MAU_CHINH,
            label="Toàn bang Iowa",
        )

        ten_hien_thi = [
            "Khác" if str(ten).strip().lower() == "khac" else str(ten)
            for ten in bang_ss.index
        ]
        ax.set_yticks(vi_tri)
        ax.set_yticklabels(ten_hien_thi)
        gia_tri_min = min(float(vals_top.min()), float(vals_bang.min()))
        gia_tri_max = max(float(vals_top.max()), float(vals_bang.max()))
        can_trai, can_phai = self._tinh_gioi_han_truc(
            gia_tri_min,
            gia_tri_max,
            he_so_dem_tren=1.18,
            he_so_dem_duoi=1.22,
        )
        ax.set_xlim(can_trai, can_phai)
        if can_trai < 0.0:
            ax.axvline(0.0, color="#5D6D7E", linewidth=0.9)

        bien_do = max(abs(gia_tri_min), abs(gia_tri_max), 1.0)
        for cac_cot, mang_nhan in ((cot_top, nhan_top), (cot_bang, nhan_bang)):
            for cot, pct in zip(cac_cot, mang_nhan):
                w = cot.get_width()
                vi_tri_x = w - bien_do * 0.012 if w < 0.0 else w + bien_do * 0.012
                can_ngang = "right" if w < 0.0 else "left"
                ax.text(
                    vi_tri_x,
                    cot.get_y() + cot.get_height() / 2.0,
                    f"{pct:.1f}%",
                    va="center",
                    ha=can_ngang,
                    fontsize=8.5,
                    color="#1C2833",
                )

        ax.set_title(
            f"So sánh cơ cấu tỷ trọng doanh thu theo nhóm sản phẩm ({self.nhan_ky})\n"
            f"Top {min(top_n, len(bang_quan))} quận có doanh thu/1.000 dân cao nhất "
            "so với toàn bang Iowa",
            fontsize=11.5,
            fontweight="bold",
            color="#1B2631",
            pad=12,
        )
        ax.set_xlabel("Tỷ trọng doanh thu (%)", fontsize=10, fontweight="bold")
        ax.set_ylabel("Nhóm sản phẩm", fontsize=10, fontweight="bold")
        ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:.0f}%"))
        ax.grid(axis="x", linestyle=":", color=self.MAU_LUOI, alpha=0.9)
        ax.set_axisbelow(True)
        ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.92)
        self._dinh_dang_truc_chung(ax)

        tep_ra = thu_muc / f"h3_co_cau_nhom_san_pham_top5_vs_toan_bang.{self.dinh_dang}"
        return self._luu_hinh(fig, tep_ra)

    def _ve_xu_huong_doanh_thu_theo_tuan(
        self,
        df: pd.DataFrame,
        thu_muc: Path,
    ) -> Path:
        """Ve bieu do duong xu huong tong doanh thu theo tuan.

        Tham so:
            df: bang du lieu sach co cot 'ordered_on' va 'sales_dollars'.
            thu_muc: thu muc luu tep anh.

        Tra ve:
            Duong dan tep anh bieu do H4.

        Ngoai le:
            ThieuCotError: khi thieu cot 'ordered_on' hoac 'sales_dollars'.
            BangRongError: khi khong co moc thoi gian hop le.
        """
        theo_tuan, ghi_chu_bo_tuan = self._tong_hop_theo_tuan(df, "sales_dollars")

        don_vi_trieu = float(theo_tuan["sales_dollars"].abs().max()) >= 1_000_000.0
        he_so = 1_000_000.0 if don_vi_trieu else 1.0
        nhan_y = "Tổng doanh thu theo tuần (triệu USD)" if don_vi_trieu else "Tổng doanh thu (USD)"
        y_vals = theo_tuan["sales_dollars"].to_numpy(dtype=float) / he_so
        x_labels = theo_tuan["tuan"].dt.strftime("%d/%m").tolist()
        x_idx = np.arange(len(theo_tuan))

        fig, ax = plt.subplots(figsize=(11.5, 5.4))
        co_diem = 5.5 if len(theo_tuan) <= 20 else 3.8
        ax.plot(
            x_idx,
            y_vals,
            color=self.MAU_CHINH,
            marker="o",
            linewidth=2.2,
            markersize=co_diem,
            label="Doanh thu hàng tuần",
        )
        ax.fill_between(x_idx, y_vals, 0, color=self.MAU_PHU, alpha=0.14)

        trung_binh = float(np.mean(y_vals))
        dv_chu = "triệu USD" if don_vi_trieu else "USD"
        ax.axhline(
            trung_binh,
            color=self.MAU_XAM,
            linestyle="--",
            linewidth=1.2,
            label=f"Trung bình/tuần: {trung_binh:,.2f} {dv_chu}",
        )

        idx_dinh = int(np.argmax(y_vals))
        dinh_val = float(y_vals[idx_dinh])
        dinh_chu = f"{dinh_val:,.2f} triệu USD" if don_vi_trieu else f"{dinh_val:,.0f} USD"
        ax.scatter([idx_dinh], [dinh_val], color=self.MAU_NHAN, s=75, zorder=5)

        if idx_dinh >= len(x_idx) - 2 and len(x_idx) > 3:
            can_chu, lech_x = "right", -10
        elif idx_dinh <= 1 and len(x_idx) > 3:
            can_chu, lech_x = "left", 10
        else:
            can_chu, lech_x = "center", 0

        ax.annotate(
            f"Đỉnh: {dinh_chu}\n(tuần {x_labels[idx_dinh]})",
            xy=(idx_dinh, dinh_val),
            xytext=(lech_x, 14),
            textcoords="offset points",
            ha=can_chu,
            fontsize=8.8,
            fontweight="bold",
            color=self.MAU_NHAN,
            arrowprops={"arrowstyle": "->", "color": self.MAU_NHAN, "lw": 1.1},
        )

        buoc_nhay = max(1, int(np.ceil(len(x_idx) / 8)))
        vi_tri_nhan = list(x_idx[::buoc_nhay])
        if len(x_idx) > 1 and (x_idx[-1] - vi_tri_nhan[-1]) >= max(1, buoc_nhay // 2):
            vi_tri_nhan.append(int(x_idx[-1]))
        ax.set_xticks(vi_tri_nhan)
        ax.set_xticklabels([x_labels[i] for i in vi_tri_nhan], rotation=35, ha="right")

        can_duoi, can_tren = self._tinh_gioi_han_truc(
            float(y_vals.min()),
            dinh_val,
            he_so_dem_tren=1.25,
            he_so_dem_duoi=1.25,
        )
        ax.set_ylim(can_duoi, can_tren)
        if can_duoi < 0.0:
            ax.axhline(0.0, color="#5D6D7E", linewidth=0.9)
        fmt_y = "{x:,.1f}" if don_vi_trieu else "{x:,.0f}"
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter(fmt_y))
        tieu_de = f"Xu hướng tổng doanh thu đồ uống có cồn theo tuần tại Iowa ({self.nhan_ky})"
        if ghi_chu_bo_tuan is not None:
            tieu_de += f"\n{ghi_chu_bo_tuan}"
        ax.set_title(tieu_de, fontsize=11.8, fontweight="bold", color="#1B2631", pad=12)
        ax.set_xlabel("Tuần bắt đầu (ngày/tháng)", fontsize=10, fontweight="bold")
        ax.set_ylabel(nhan_y, fontsize=10, fontweight="bold")
        ax.grid(True, linestyle=":", color=self.MAU_LUOI, alpha=0.9)
        ax.set_axisbelow(True)
        ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92)
        self._dinh_dang_truc_chung(ax)

        tep_ra = thu_muc / f"h4_xu_huong_doanh_thu_theo_tuan_{self.ma_ky}.{self.dinh_dang}"
        return self._luu_hinh(fig, tep_ra)

    def _ve_so_chai_phan_phoi_theo_tuan(
        self,
        df: pd.DataFrame,
        thu_muc: Path,
    ) -> Path:
        """Ve bieu do duong xu huong so chai phan phoi theo tuan.

        Tham so:
            df: bang du lieu sach co cot 'ordered_on' va 'sales_bottles'.
            thu_muc: thu muc luu tep anh.

        Tra ve:
            Duong dan tep anh bieu do H5.

        Ngoai le:
            ThieuCotError: khi thieu cot 'ordered_on' hoac 'sales_bottles'.
            BangRongError: khi khong co moc thoi gian hop le.
        """
        theo_tuan, ghi_chu_bo_tuan = self._tong_hop_theo_tuan(df, "sales_bottles")

        don_vi_nghin = float(theo_tuan["sales_bottles"].abs().max()) >= 10_000.0
        he_so = 1_000.0 if don_vi_nghin else 1.0
        nhan_y = (
            "Tổng số chai phân phối theo tuần (nghìn chai)"
            if don_vi_nghin
            else "Tổng số chai phân phối (chai)"
        )
        y_vals = theo_tuan["sales_bottles"].to_numpy(dtype=float) / he_so
        x_labels = theo_tuan["tuan"].dt.strftime("%d/%m").tolist()
        x_idx = np.arange(len(theo_tuan))

        fig, ax = plt.subplots(figsize=(11.5, 5.4))
        co_diem = 5.5 if len(theo_tuan) <= 20 else 3.8
        ax.plot(
            x_idx,
            y_vals,
            color=self.MAU_XANH_NGOC,
            marker="o",
            linewidth=2.2,
            markersize=co_diem,
            label="Số chai phân phối hàng tuần",
        )
        ax.fill_between(x_idx, y_vals, 0, color=self.MAU_NEN_NGOC, alpha=0.16)

        trung_binh = float(np.mean(y_vals))
        dv_chu = "nghìn chai" if don_vi_nghin else "chai"
        ax.axhline(
            trung_binh,
            color=self.MAU_XAM,
            linestyle="--",
            linewidth=1.2,
            label=f"Trung bình/tuần: {trung_binh:,.1f} {dv_chu}",
        )

        idx_dinh = int(np.argmax(y_vals))
        dinh_val = float(y_vals[idx_dinh])
        dinh_chu = f"{dinh_val:,.1f} nghìn chai" if don_vi_nghin else f"{dinh_val:,.0f} chai"
        ax.scatter([idx_dinh], [dinh_val], color=self.MAU_NHAN, s=75, zorder=5)

        if idx_dinh >= len(x_idx) - 2 and len(x_idx) > 3:
            can_chu, lech_x = "right", -10
        elif idx_dinh <= 1 and len(x_idx) > 3:
            can_chu, lech_x = "left", 10
        else:
            can_chu, lech_x = "center", 0

        ax.annotate(
            f"Đỉnh: {dinh_chu}\n(tuần {x_labels[idx_dinh]})",
            xy=(idx_dinh, dinh_val),
            xytext=(lech_x, 14),
            textcoords="offset points",
            ha=can_chu,
            fontsize=8.8,
            fontweight="bold",
            color=self.MAU_NHAN,
            arrowprops={"arrowstyle": "->", "color": self.MAU_NHAN, "lw": 1.1},
        )

        buoc_nhay = max(1, int(np.ceil(len(x_idx) / 8)))
        vi_tri_nhan = list(x_idx[::buoc_nhay])
        if len(x_idx) > 1 and (x_idx[-1] - vi_tri_nhan[-1]) >= max(1, buoc_nhay // 2):
            vi_tri_nhan.append(int(x_idx[-1]))
        ax.set_xticks(vi_tri_nhan)
        ax.set_xticklabels([x_labels[i] for i in vi_tri_nhan], rotation=35, ha="right")

        can_duoi, can_tren = self._tinh_gioi_han_truc(
            float(y_vals.min()),
            dinh_val,
            he_so_dem_tren=1.25,
            he_so_dem_duoi=1.25,
        )
        ax.set_ylim(can_duoi, can_tren)
        if can_duoi < 0.0:
            ax.axhline(0.0, color="#5D6D7E", linewidth=0.9)
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        tieu_de = (
            f"Xu hướng tổng số chai đồ uống có cồn phân phối theo tuần tại Iowa ({self.nhan_ky})"
        )
        if ghi_chu_bo_tuan is not None:
            tieu_de += f"\n{ghi_chu_bo_tuan}"
        ax.set_title(tieu_de, fontsize=11.8, fontweight="bold", color="#1B2631", pad=12)
        ax.set_xlabel("Tuần bắt đầu (ngày/tháng)", fontsize=10, fontweight="bold")
        ax.set_ylabel(nhan_y, fontsize=10, fontweight="bold")
        ax.grid(True, linestyle=":", color=self.MAU_LUOI, alpha=0.9)
        ax.set_axisbelow(True)
        ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.92)
        self._dinh_dang_truc_chung(ax)

        tep_ra = thu_muc / f"h5_so_chai_phan_phoi_theo_tuan_{self.ma_ky}.{self.dinh_dang}"
        return self._luu_hinh(fig, tep_ra)

    def ve_tat_ca(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
    ) -> list[Path]:
        """Ve bo 5 bieu do tra loi cau hoi phan tich va luu vao thu_muc_ra.

        Tham so:
            df: bang du lieu da lam sach va hop nhat dan so.
            thu_muc_ra: thu muc luu cac tep anh PNG.

        Tra ve:
            Danh sach duong dan 5 tep bieu do da xuat.

        Ngoai le:
            BangRongError: khi df rong.
            ThieuCotError: khi df thieu cot bat buoc.
            LoiDuLieuError: khi khong co dong du lieu co dan so hop le.
        """
        if df.empty:
            raise BangRongError("Khong the ve bieu do tu bang du lieu rong.")

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        bo_phan_tich = BoPhanTich(df, cau_hinh=self._cau_hinh)
        bang_quan = bo_phan_tich.tinh_chi_so_tren_1000_dan()

        ds_hinh = [
            self._ve_top_va_bottom_quan(bang_quan, thu_muc),
            self._ve_tuong_quan_doanh_thu_va_so_chai(bang_quan, thu_muc),
            self._ve_co_cau_nhom_san_pham(df, bang_quan, thu_muc),
            self._ve_xu_huong_doanh_thu_theo_tuan(df, thu_muc),
            self._ve_so_chai_phan_phoi_theo_tuan(df, thu_muc),
        ]
        return ds_hinh

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo ve bieu do.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien ten lop va gia tri DPI.

        Ngoai le:
            Khong co.
        """
        return f"BoVeBieuDo(dpi={self.dpi})"


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ham cong khai ve bieu do theo muc 5.2.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.
        thu_muc_ra: thu muc xuat cac tep anh PNG.
        cau_hinh: doi tuong CauHinh tuy chon (mac dinh doc tu cau_hinh.yaml).

    Tra ve:
        Danh sach doi tuong Path cua cac tep anh da tao.

    Ngoai le:
        BangRongError: khi df rong.
        ThieuCotError: khi df thieu cot bat buoc.
        LoiDuLieuError: khi khong co dong du lieu co dan so hop le.
    """
    return BoVeBieuDo().ve_tat_ca(df, thu_muc_ra)