"""doc nguon giao dich CSV va dan so JSON"""

import json
from pathlib import Path


import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiDuLieuError, NapDuLieu


class NapCsv(NapDuLieu):
    """Bo nap du lieu giao dich tu tep CSV hoac thu muc chua nhieu tep CSV."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        ngay_bat_dau: str | None = None,
        ngay_ket_thuc: str | None = None,
    ) -> None:
        """Khoi tao bo nap CSV kem khoang ngay loc giao dich.

        Tham so:
            duong_dan: duong dan den tep CSV hoac thu muc chua cac tep CSV.
            cot_bat_buoc: danh sach ten cot bat buoc phai co.
            ngay_bat_dau: moc ngay bat dau loc (dinh dang YYYY-MM-DD).
            ngay_ket_thuc: moc ngay ket thuc loc (dinh dang YYYY-MM-DD).

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieuError: khi duong dan khong ton tai.
        """
        super().__init__(duong_dan=duong_dan, cot_bat_buoc=cot_bat_buoc)
        self._ngay_bat_dau = ngay_bat_dau
        self._ngay_ket_thuc = ngay_ket_thuc

    def _doc_mot_tep(self, tep: Path) -> pd.DataFrame:
        """Doc mot tep CSV don le va kiem tra cau truc cot.

        Tham so:
            tep: duong dan den tep CSV can doc.

        Tra ve:
            DataFrame doc tu tep CSV.

        Ngoai le:
            LoiDuLieuError: khi tep loi dinh dang hoac khong doc duoc.
            BangRongError: khi tep CSV khong co dong du lieu nao.
            ThieuCotError: khi tep thieu cot bat buoc.
        """
        try:
            df = pd.read_csv(tep, encoding="utf-8-sig", low_memory=False)
        except Exception as err:
            raise LoiDuLieuError(f"Khong doc duoc tep CSV {tep}: {err}") from err
        self.kiem_tra_bang(df)
        return df

    def _loc_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loc cac ban ghi giao dich nam trong khoang ngay quy dinh.

        Tham so:
            df: bang du lieu giao dich da gop.

        Tra ve:
            DataFrame chi gom cac giao dich trong khoang thoi gian loc.

        Ngoai le:
            BangRongError: khi khong con ban ghi nao sau khi loc thoi gian.
        """
        if self._ngay_bat_dau is None and self._ngay_ket_thuc is None:
            return df

        ngay = pd.to_datetime(
            df["ordered_on"].astype(str).str.strip(),
            format="mixed",
            errors="coerce",
        )
        dieu_kien = ngay.notna()
        if self._ngay_bat_dau is not None:
            dieu_kien &= ngay >= pd.to_datetime(self._ngay_bat_dau)
        if self._ngay_ket_thuc is not None:
            dieu_kien &= ngay <= pd.to_datetime(self._ngay_ket_thuc)

        df_loc = df.loc[dieu_kien].reset_index(drop=True)
        if df_loc.empty:
            raise BangRongError(
                f"Khong co giao dich nao trong khoang thoi gian loc tai: {self._duong_dan}"
            )
        return df_loc

    def doc(self) -> pd.DataFrame:
        """Doc toan bo tep CSV va tra ve bang giao dich da loc thoi gian.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame chua cac giao dich hop le trong khoang thoi gian loc.

        Ngoai le:
            LoiDuLieuError: khi thu muc khong co tep CSV hoac loi doc tep.
            BangRongError: khi du lieu rong truoc hoac sau khi loc.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if self._duong_dan.is_file():
            df_gop = self._doc_mot_tep(self._duong_dan)
        else:
            cac_tep = sorted(self._duong_dan.glob("*.csv"))
            if not cac_tep:
                raise LoiDuLieuError(
                    f"Khong tim thay tep CSV nao trong thu muc: {self._duong_dan}"
                )
            cac_bang = [self._doc_mot_tep(tep) for tep in cac_tep]
            df_gop = pd.concat(cac_bang, ignore_index=True)

        return self._loc_thoi_gian(df_gop)


class NapJson(NapDuLieu):
    """Bo nap du lieu dan so theo quan tu tep JSON."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        nam_dan_so: int | None = None,
    ) -> None:
        """Khoi tao bo nap JSON kem nam dan so can loc (neu co).

        Tham so:
            duong_dan: duong dan den tep JSON dan so.
            cot_bat_buoc: danh sach ten cot bat buoc phai co.
            nam_dan_so: nam thong ke dan so can giu lai (vi du 2024).

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieuError: khi duong dan khong ton tai.
        """
        super().__init__(duong_dan=duong_dan, cot_bat_buoc=cot_bat_buoc)
        self._nam_dan_so = nam_dan_so

    def doc(self) -> pd.DataFrame:
        """Doc tep JSON dan so, kiem tra cot va loc theo nam.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame chua du lieu dan so cac quan.

        Ngoai le:
            LoiDuLieuError: khi tep JSON hong cu phap hoac sai cau truc.
            BangRongError: khi bang dan so rong.
            ThieuCotError: khi thieu cot bat buoc.
        """
        try:
            with self._duong_dan.open("r", encoding="utf-8") as f:
                du_lieu_tho = json.load(f)
        except Exception as err:
            raise LoiDuLieuError(
                f"Khong doc duoc tep JSON {self._duong_dan}: {err}"
            ) from err

        if isinstance(du_lieu_tho, list):
            df = pd.DataFrame(du_lieu_tho)
        elif (
            isinstance(du_lieu_tho, dict)
            and "data" in du_lieu_tho
            and "meta" in du_lieu_tho
        ):
            cot_meta = [
                c.get("fieldName", "")
                for c in du_lieu_tho["meta"].get("view", {}).get("columns", [])
            ]
            df = pd.DataFrame(du_lieu_tho["data"], columns=cot_meta)
        elif isinstance(du_lieu_tho, dict):
            df = pd.DataFrame(du_lieu_tho)
        else:
            raise LoiDuLieuError(f"Cau truc JSON khong hop le tai: {self._duong_dan}")

        self.kiem_tra_bang(df)

        if self._nam_dan_so is not None and "calendar_year" in df.columns:
            nam_so = pd.to_numeric(df["calendar_year"], errors="coerce")
            if nam_so.isna().all():
                nam_so = pd.to_datetime(
                    df["calendar_year"].astype(str), errors="coerce"
                ).dt.year
            df = df.loc[nam_so == self._nam_dan_so].reset_index(drop=True)
            if df.empty:
                raise BangRongError(
                    f"Khong co du lieu dan so cho nam {self._nam_dan_so} tai: {self._duong_dan}"
                )

        return df


class BoNapDuLieu:
    """Dieu phoi tai cau hinh va chon bo nap phu hop theo dinh dang du lieu."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo dieu phoi nap du lieu kem cau hinh du an.

        Tham so:
            cau_hinh: doi tuong CauHinh; neu bo trong se tu tai cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiCauHinhError: khi khong tim thay hoac loi cu phap cau_hinh.yaml.
        """
        self._cau_hinh = (
            cau_hinh if cau_hinh is not None else self._tai_cau_hinh_mac_dinh()
        )

    @staticmethod
    def _tai_cau_hinh_mac_dinh() -> CauHinh:
        """Tai cau_hinh.yaml tu thu muc hien tai hoac thu muc goc du an.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh mac dinh cua du an.

        Ngoai le:
            LoiCauHinhError: khi khong tim thay hoac loi cu phap cau_hinh.yaml.
        """
        tep_cau_hinh = Path("cau_hinh.yaml")
        if not tep_cau_hinh.is_file():
            tep_cau_hinh = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
        return CauHinh.tu_tep(tep_cau_hinh)

    def _tao_bo_nap(self, duong_dan: str | Path) -> NapDuLieu:
        """Chon va khoi tao bo nap CSV hoac JSON dua tren duong dan dau vao.

        Tham so:
            duong_dan: duong dan den tep CSV, thu muc CSV hoac tep JSON.

        Tra ve:
            Doi tuong ke thua NapDuLieu da gan du tham so tu cau hinh.

        Ngoai le:
            LoiCauHinhError: khi thieu tham so trong cau_hinh.yaml.
            LoiDuLieuError: khi duong dan khong ton tai hoac sai dinh dang.
        """
        path = Path(duong_dan)
        duoi = path.suffix.lower()

        if duoi == ".json":
            return NapJson(
                duong_dan=path,
                cot_bat_buoc=self._cau_hinh.lay("cot_du_lieu", "dan_so_bat_buoc"),
                nam_dan_so=int(self._cau_hinh.lay("bo_loc_thoi_gian", "nam_dan_so")),
            )

        if path.is_dir() or duoi == ".csv":
            return NapCsv(
                duong_dan=path,
                cot_bat_buoc=self._cau_hinh.lay("cot_du_lieu", "giao_dich_bat_buoc"),
                ngay_bat_dau=self._cau_hinh.lay("bo_loc_thoi_gian", "ngay_bat_dau"),
                ngay_ket_thuc=self._cau_hinh.lay("bo_loc_thoi_gian", "ngay_ket_thuc"),
            )

        raise LoiDuLieuError(
            f"Chi ho tro tep CSV, thu muc CSV hoac tep JSON, khong ho tro: {path}"
        )

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu tu duong dan bang bo nap tuong ung.

        Tham so:
            duong_dan: duong dan den tep CSV, thu muc CSV hoac tep JSON.

        Tra ve:
            DataFrame da kiem tra cot bat buoc va loc theo cau_hinh.yaml.

        Ngoai le:
            LoiCauHinhError: khi thieu tham so trong cau_hinh.yaml.
            LoiDuLieuError: khi duong dan khong ton tai hoac sai dinh dang.
            BangRongError: khi du lieu rong truoc hoac sau khi loc.
            ThieuCotError: khi tep du lieu thieu cot bat buoc.
        """
        return self._tao_bo_nap(duong_dan).doc()


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Lop vo mong goi BoNapDuLieu de nap tep CSV, thu muc CSV hoac tep JSON.

    Tham so:
        duong_dan: duong dan den tep CSV, thu muc chua tep CSV hoac tep JSON.

    Tra ve:
        DataFrame da kiem tra cot bat buoc va loc theo cau_hinh.yaml.

    Ngoai le:
        LoiCauHinhError: khi thieu tham so trong cau_hinh.yaml.
        LoiDuLieuError: khi duong dan khong ton tai hoac sai dinh dang.
        BangRongError: khi du lieu rong truoc hoac sau khi loc.
        ThieuCotError: khi tep du lieu thieu cot bat buoc.
    """
    return BoNapDuLieu().nap(duong_dan)
