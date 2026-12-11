"""Lop va ham ve bieu do truc quan hoa ket qua phan tich."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError
from .phan_tich import BoPhanTich


class BoVeBieuDo:
    """Tao va luu cac bieu do PNG do phan giai cao vao thu muc ket qua."""

    MAU_CHINH = "#1B4F72"
    MAU_PHU = "#2E86C1"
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
            LoiCauHinhError: khi thieu khoa bieu_do.dinh_dang.
        """
        return str(self._cau_hinh.lay("bieu_do", "dinh_dang")).lower()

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

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu bieu do ra tep anh va giai phong bo nho matplotlib.

        Tham so:
            fig: doi tuong Figure can luu.
            duong_dan: duong dan tep dich.

        Tra ve:
            Doi tuong Path cua tep anh da luu.

        Ngoai le:
            Khong co.
        """
        fig.tight_layout()
        fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight", facecolor="white")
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
        ten_quan = df_ve["county_name"].astype(str).str.title().tolist()

        cac_cot = ax.barh(vi_tri, gia_tri, color=mau_cot, height=0.68, edgecolor="none")
        ax.set_yticks(vi_tri)
        ax.set_yticklabels(ten_quan)
        ax.set_xlim(0, max(gia_tri.max() * 1.18, 1.0))

        trung_vi = float(bang_quan["doanh_thu_tren_1000_dan_usd"].median())
        ax.axvline(trung_vi, color=self.MAU_XAM, linestyle="--", linewidth=1.3)

        khoang_dem = max(gia_tri.max() * 0.015, 0.2)
        for cot, val in zip(cac_cot, gia_tri):
            ax.text(
                val + khoang_dem,
                cot.get_y() + cot.get_height() / 2.0,
                f"{val:,.1f}",
                va="center",
                ha="left",
                fontsize=8.8,
                color="#1C2833",
            )

        cao_nhat = float(bang_quan["doanh_thu_tren_1000_dan_usd"].iloc[0])
        thap_nhat = float(bang_quan["doanh_thu_tren_1000_dan_usd"].iloc[-1])
        ty_so = cao_nhat / thap_nhat if thap_nhat > 0 else 0.0

        tieu_de_phu = (
            f"Chênh lệch cao nhất / thấp nhất: {ty_so:.2f} lần "
            f"({bang_quan['county_name'].iloc[0].title()} vs "
            f"{bang_quan['county_name'].iloc[-1].title()})"
        )
        ax.set_title(
            "Doanh thu đồ uống có cồn trên 1.000 dân theo quận (Quý 4/2024)\n"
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
                label=f"Trung vị toàn bang: {trung_vi:,.1f} USD",
            ),
        ]
        if la_nhom_day_du:
            chu_thich.insert(1, Patch(facecolor=self.MAU_THAP, label="5 quận thấp nhất"))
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

        do_lech_nhan = [(8, 8), (8, -11), (10, 2), (-52, 8), (8, -14)]
        for stt, (_, dong) in enumerate(df_top.iterrows()):
            dx, dy = do_lech_nhan[stt % len(do_lech_nhan)]
            ax.annotate(
                str(dong["county_name"]).title(),
                xy=(
                    float(dong["so_chai_tren_1000_dan"]),
                    float(dong["doanh_thu_tren_1000_dan_usd"]),
                ),
                xytext=(dx, dy),
                textcoords="offset points",
                fontsize=8.5,
                fontweight="bold",
                color="#7E2F00",
            )

        if len(df_ve) > top_n:
            dong_thap = df_ve.iloc[-1]
            ax.annotate(
                f"{str(dong_thap['county_name']).title()} (thấp nhất)",
                xy=(
                    float(dong_thap["so_chai_tren_1000_dan"]),
                    float(dong_thap["doanh_thu_tren_1000_dan_usd"]),
                ),
                xytext=(8, -11),
                textcoords="offset points",
                fontsize=8.5,
                color=self.MAU_THAP,
            )

        tv_chai = float(df_ve["so_chai_tren_1000_dan"].median())
        tv_dt = float(df_ve["doanh_thu_tren_1000_dan_usd"].median())
        ax.axvline(tv_chai, color=self.MAU_XAM, linestyle="--", linewidth=1.0, alpha=0.8)
        ax.axhline(tv_dt, color=self.MAU_XAM, linestyle="--", linewidth=1.0, alpha=0.8)

        max_x = float(df_ve["so_chai_tren_1000_dan"].max())
        max_y = float(df_ve["doanh_thu_tren_1000_dan_usd"].max())
        ax.set_xlim(left=0, right=max(max_x * 1.12, 1.0))
        ax.set_ylim(bottom=0, top=max(max_y * 1.15, 1.0))

        ax.set_title(
            "Tương quan giữa số chai và doanh thu trên 1.000 dân theo quận (Quý 4/2024)\n"
            "Kích thước điểm tỷ lệ theo quy mô dân số; đường nét đứt là trung vị toàn bang",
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
        ds_fips_top = set(bang_quan.head(top_n)["county_fips_code"].astype(str))

        df_hop_le = df.dropna(subset=["population"]).copy()
        df_hop_le = df_hop_le[df_hop_le["population"] > 0]
        df_hop_le["county_fips_code"] = df_hop_le["county_fips_code"].astype(str)

        dt_toan_bang = df_hop_le.groupby(cot_nhom)["sales_dollars"].sum()
        tong_toan_bang = float(dt_toan_bang.sum())
        ty_trong_bang = (
            (dt_toan_bang / tong_toan_bang * 100.0)
            if tong_toan_bang != 0
            else dt_toan_bang * 0.0
        )

        df_top = df_hop_le[df_hop_le["county_fips_code"].isin(ds_fips_top)]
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
        bang_ss = bang_ss.sort_values(by="toan_bang_pct", ascending=True)
        if len(bang_ss) > 10:
            bang_ss = bang_ss.tail(10)

        fig_cao = max(5.0, 0.62 * len(bang_ss) + 1.8)
        fig, ax = plt.subplots(figsize=(10.2, fig_cao))

        vi_tri = np.arange(len(bang_ss))
        do_rong = 0.36
        vals_top = bang_ss["top5_pct"].to_numpy(dtype=float)
        vals_bang = bang_ss["toan_bang_pct"].to_numpy(dtype=float)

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

        ax.set_yticks(vi_tri)
        ax.set_yticklabels(bang_ss.index.astype(str).tolist())
        gia_tri_max = max(float(vals_top.max()), float(vals_bang.max()), 1.0)
        ax.set_xlim(0, gia_tri_max * 1.18)

        for cac_cot in (cot_top, cot_bang):
            for cot in cac_cot:
                w = cot.get_width()
                ax.text(
                    w + gia_tri_max * 0.012,
                    cot.get_y() + cot.get_height() / 2.0,
                    f"{w:.1f}%",
                    va="center",
                    ha="left",
                    fontsize=8.5,
                    color="#1C2833",
                )

        ax.set_title(
            "So sánh cơ cấu tỷ trọng doanh thu theo nhóm sản phẩm (Quý 4/2024)\n"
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
        """Ve bieu do duong xu huong tong doanh thu theo tuan trong Quy 4/2024.

        Tham so:
            df: bang du lieu sach co cot 'ordered_on' va 'sales_dollars'.
            thu_muc: thu muc luu tep anh.

        Tra ve:
            Duong dan tep anh bieu do H4.

        Ngoai le:
            ThieuCotError: khi thieu cot 'ordered_on' hoac 'sales_dollars'.
        """
        thieu = [c for c in ("ordered_on", "sales_dollars") if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang du lieu thieu cot de ve xu huong: {', '.join(thieu)}")

        df_tg = df[["ordered_on", "sales_dollars"]].copy()
        df_tg["ordered_on"] = pd.to_datetime(df_tg["ordered_on"], errors="coerce")
        df_tg = df_tg.dropna(subset=["ordered_on"])
        if df_tg.empty:
            raise BangRongError("Khong co moc thoi gian hop le trong cot 'ordered_on'.")

        df_tg["tuan"] = df_tg["ordered_on"].dt.to_period("W-SUN").apply(lambda p: p.start_time)
        theo_tuan = (
            df_tg.groupby("tuan", as_index=False)["sales_dollars"]
            .sum()
            .sort_values("tuan")
            .reset_index(drop=True)
        )

        don_vi_trieu = float(theo_tuan["sales_dollars"].max()) >= 1_000_000.0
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

        ax.set_ylim(0, max(dinh_val * 1.25, 1.0))
        fmt_y = "{x:,.1f}" if don_vi_trieu else "{x:,.0f}"
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter(fmt_y))
        ax.set_title(
            "Xu hướng tổng doanh thu đồ uống có cồn theo tuần tại Iowa (Quý 4/2024)",
            fontsize=12,
            fontweight="bold",
            color="#1B2631",
            pad=12,
        )
        ax.set_xlabel("Tuần bắt đầu (ngày/tháng)", fontsize=10, fontweight="bold")
        ax.set_ylabel(nhan_y, fontsize=10, fontweight="bold")
        ax.grid(True, linestyle=":", color=self.MAU_LUOI, alpha=0.9)
        ax.set_axisbelow(True)
        ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)
        self._dinh_dang_truc_chung(ax)

        tep_ra = thu_muc / f"h4_xu_huong_doanh_thu_theo_tuan_q4_2024.{self.dinh_dang}"
        return self._luu_hinh(fig, tep_ra)

    def ve_tat_ca(
        self,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
    ) -> list[Path]:
        """Ve bo bieu do tra loi cau hoi phan tich va luu vao thu_muc_ra.

        Tham so:
            df: bang du lieu da lam sach va hop nhat dan so.
            thu_muc_ra: thu muc luu cac tep anh PNG.

        Tra ve:
            Danh sach duong dan cac tep bieu do da xuat.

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


def ve_bieu_do(
    df: pd.DataFrame,
    thu_muc_ra: str | Path,
    cau_hinh: CauHinh | None = None,
) -> list[Path]:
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
    return BoVeBieuDo(cau_hinh=cau_hinh).ve_tat_ca(df, thu_muc_ra)