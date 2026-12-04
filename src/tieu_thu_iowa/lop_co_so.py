"""Dinh nghia lop ngoai le rieng va lop truu tuong nap du lieu."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuAnError(Exception):
    """Lop ngoai le goc cho toan bo chuong trinh phan tich."""


class LoiCauHinhError(LoiDuAnError):
    """Ngoai le phat ra khi tep cau_hinh.yaml thieu hoac sai gia tri."""


class LoiDuLieuError(LoiDuAnError):
    """Ngoai le goc cho cac loi lien quan den du lieu dau vao."""


class ThieuCotError(LoiDuLieuError):
    """Ngoai le phat ra khi bang du lieu thieu cot bat buoc."""


class BangRongError(LoiDuLieuError):
    """Ngoai le phat ra khi bang du lieu rong hoac khong co ban ghi."""


class NapDuLieu(ABC):
    """Lop truu tuong quy dinh giao dien chung cho cac bo nap du lieu."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        """Khoi tao bo nap du lieu voi duong dan va danh sach cot bat buoc.

        Tham so:
            duong_dan: duong dan tuong doi den tep hoac thu muc du lieu tho.
            cot_bat_buoc: danh sach ten cot can co trong bang doc len.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieuError: khi duong dan khong ton tai.
        """
        path = Path(duong_dan)
        if not path.exists():
            raise LoiDuLieuError(f"Khong tim thay duong dan du lieu: {path}")
        self._duong_dan = path
        self._cot_bat_buoc = list(cot_bat_buoc) if cot_bat_buoc else []

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan du lieu o dang chi doc.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path tro den nguon du lieu.

        Ngoai le:
            Khong co.
        """
        return self._duong_dan

    def kiem_tra_bang(self, df: pd.DataFrame) -> None:
        """Kiem tra bang khong rong va du cac cot bat buoc sau khi doc.

        Tham so:
            df: bang du lieu vua doc tu nguon tho.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            BangRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu it nhat mot cot trong cot_bat_buoc.
        """
        if df.empty:
            raise BangRongError(f"Bang du lieu rong tai: {self._duong_dan}")
        thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Tep {self._duong_dan} thieu cot bat buoc: {', '.join(thieu)}"
            )

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu nguon tho va tra ve DataFrame.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu DataFrame doc tu nguon.

        Ngoai le:
            LoiDuLieuError: khi khong doc duoc tep hoac du lieu hong.
        """

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta ngan gon cua bo nap du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien ten lop va duong dan nguon.

        Ngoai le:
            Khong co.
        """
        return f"{self.__class__.__name__}(duong_dan='{self._duong_dan}')"