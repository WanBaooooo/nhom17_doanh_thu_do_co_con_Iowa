"""Lop va ham ve bieu do truc quan hoa ket qua phan tich."""

from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError


class BoVeBieuDo:
    """Tao va luu cac bieu do PNG do phan giai cao vao thu muc ket qua."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo ve bieu do voi tham so tu cau_hinh.yaml.

        Tham so:
            cau_hinh: doi tuong CauHinh chua dpi va dinh dang anh.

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
        """
        if df.empty:
            raise BangRongError("Khong the ve bieu do tu bang du lieu rong.")
        raise NotImplementedError("Bao hoan thien ve_tat_ca trong Tuan 2.")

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

    Tra ve:
        Danh sach doi tuong Path cua cac tep anh da tao.

    Ngoai le:
        BangRongError: khi df rong.
    """
    return BoVeBieuDo().ve_tat_ca(df, thu_muc_ra)