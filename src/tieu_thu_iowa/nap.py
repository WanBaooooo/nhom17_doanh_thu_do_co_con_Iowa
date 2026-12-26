"""doc nguon giao dich CSV va dan so JSON"""

"""doc nguon giao dich CSV va dan so JSON"""

import json
import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiDuLieuError, NapDuLieu, ThieuCotError

logger = logging.getLogger(__name__)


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
        """Loc du lieu giao dich theo khoang ngay_bat_dau va ngay_ket_thuc.

        Tham so:
            df: DataFrame giao dich da gop tu cac tep CSV.

        Tra ve:
            DataFrame da loc trong khoang thoi gian yeu cau.

        Ngoai le:
            ThieuCotError: khi thieu cot ordered_on luc co moc loc thoi gian.
            LoiDuLieuError: khi moc ngay_bat_dau hoac ngay_ket_thuc khong hop le.
            BangRongError: khi khong con dong nao sau khi loc.
        """
        if self._ngay_bat_dau is None and self._ngay_ket_thuc is None:
            return df

        if "ordered_on" not in df.columns:
            raise ThieuCotError(
                f"Thieu cot bat buoc 'ordered_on' de loc thoi gian tai: {self._duong_dan}"
            )

        ngay = pd.to_datetime(
            df["ordered_on"].astype("string").str.strip(),
            format="mixed",
            errors="coerce",
        )
        dieu_kien = ngay.notna()

        try:
            if self._ngay_bat_dau is not None:
                ngay_dau = pd.Timestamp(self._ngay_bat_dau)
                dieu_kien &= ngay >= ngay_dau

            if self._ngay_ket_thuc is not None:
                ngay_cuoi = pd.Timestamp(self._ngay_ket_thuc)
                if ngay_cuoi == ngay_cuoi.normalize():
                    dieu_kien &= ngay < (ngay_cuoi + pd.Timedelta(days=1))
                else:
                    dieu_kien &= ngay <= ngay_cuoi
        except ValueError as err:
            raise LoiDuLieuError(
                f"Moc loc thoi gian khong hop le tai {self._duong_dan}: {err}"
            ) from err

        ket_qua = df.loc[dieu_kien].reset_index(drop=True)
        if ket_qua.empty:
            raise BangRongError(
                f"Khong con dong nao sau khi loc khoang thoi gian tai: {self._duong_dan}"
            )
        return ket_qua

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
            danh_sach_tep = sorted(
                tep
                for tep in self._duong_dan.iterdir()
                if tep.is_file() and tep.suffix.lower() == ".csv"
            )
            if not danh_sach_tep:
                raise LoiDuLieuError(
                    f"Khong tim thay tep CSV nao trong thu muc: {self._duong_dan}"
                )
            cac_bang = [self._doc_mot_tep(tep) for tep in danh_sach_tep]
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
            with self._duong_dan.open("r", encoding="utf-8-sig") as tep:
                du_lieu = json.load(tep)
        except Exception as err:
            raise LoiDuLieuError(
                f"Khong doc duoc tep JSON {self._duong_dan}: {err}"
            ) from err

        try:
            if isinstance(du_lieu, dict) and "data" in du_lieu and "meta" in du_lieu:
                cot_meta = du_lieu["meta"]["view"]["columns"]
                ten_cot = [cot["fieldName"] for cot in cot_meta]
                bang_data = du_lieu["data"]
                if not isinstance(bang_data, list):
                    raise LoiDuLieuError(
                        "Truong 'data' trong JSON Socrata phai la danh sach."
                    )
                df = pd.DataFrame(bang_data, columns=ten_cot)
            elif isinstance(du_lieu, list):
                if not du_lieu:
                    raise BangRongError(
                        f"Tep JSON khong co ban ghi nao tai: {self._duong_dan}"
                    )
                if not all(isinstance(dong, dict) for dong in du_lieu):
                    raise LoiDuLieuError(
                        "Danh sach JSON phai gom cac ban ghi dang doi tuong (dict)."
                    )
                df = pd.DataFrame(du_lieu)
            elif isinstance(du_lieu, dict):
                df = pd.DataFrame(du_lieu)
            else:
                raise LoiDuLieuError(
                    f"Cau truc JSON khong hop le tai: {self._duong_dan}"
                )
        except (LoiDuLieuError, BangRongError):
            raise
        except (KeyError, TypeError, ValueError) as err:
            raise LoiDuLieuError(
                f"Khong the chuyen doi du lieu JSON thanh bang tai {self._duong_dan}: {err}"
            ) from err

        self.kiem_tra_bang(df)

        so_dong_vao = len(df)
        if self._nam_dan_so is not None:
            if "calendar_year" not in df.columns:
                raise ThieuCotError(
                    "Thieu cot bat buoc 'calendar_year' de loc nam dan so "
                    f"tai: {self._duong_dan}"
                )
            goc = df["calendar_year"]
            nam_so = pd.to_numeric(goc, errors="coerce")
            can_parse_ngay = nam_so.isna() & goc.notna()
            if can_parse_ngay.any():
                nam_ngay = pd.to_datetime(
                    goc.loc[can_parse_ngay].astype("string").str.strip(),
                    format="mixed",
                    errors="coerce",
                ).dt.year
                nam_so = nam_so.combine_first(nam_ngay)

            df = df.loc[nam_so == self._nam_dan_so].reset_index(drop=True)
            so_dong_ra = len(df)
            so_bi_loai = so_dong_vao - so_dong_ra
            logger.info(
                "Vao: %d | Ra: %d | Bi loai: %d | Ly do: ngoai nam_dan_so=%s",
                so_dong_vao,
                so_dong_ra,
                so_bi_loai,
                self._nam_dan_so,
            )
            if df.empty:
                raise BangRongError(
                    f"Khong co du lieu dan so cho nam {self._nam_dan_so} "
                    f"tai: {self._duong_dan}"
                )
        else:
            logger.info(
                "Vao: %d | Ra: %d | Bi loai: 0 | Ly do: khong loc nam_dan_so",
                so_dong_vao,
                len(df),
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
