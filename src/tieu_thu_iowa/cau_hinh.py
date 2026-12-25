"""Doc va kiem tra cac tham so tu tep cau_hinh.yaml."""

import copy
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinhError


class CauHinh:
    """Quan ly toan bo duong dan, nguong va quy tac tu cau_hinh.yaml."""

    KHOA_BAT_BUOC: tuple[str, ...] = (
        "du_an",
        "duong_dan",
        "bo_loc_thoi_gian",
        "cot_du_lieu",
        "lam_sach",
        "phan_tich",
        "bieu_do",
    )

    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan_tep: str | Path = "cau_hinh.yaml",
    ) -> None:
        """Khoi tao doi tuong cau hinh va kiem tra tinh hop le.

        Tham so:
            du_lieu: tu dien cau hinh da doc tu YAML.
            duong_dan_tep: duong dan tep cau hinh nguon.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiCauHinhError: khi cau hinh thieu khoa bat buoc hoac sai kieu.
        """
        self._du_lieu = copy.deepcopy(self.kiem_tra_cau_truc(du_lieu))
        self._duong_dan_tep = Path(duong_dan_tep)

    @staticmethod
    def _ep_so_nguyen(gia_tri: Any, ten_tham_so: str) -> int:
        """Ep gia tri cau hinh sang so nguyen va tu choi kieu bool hoac sai kieu."""
        if isinstance(gia_tri, bool) or not isinstance(gia_tri, (int, str)):
            raise LoiCauHinhError(
                f"Tham so '{ten_tham_so}' trong cau hinh phai la so nguyen hop le."
            )
        if isinstance(gia_tri, str) and not gia_tri.strip():
            raise LoiCauHinhError(
                f"Tham so '{ten_tham_so}' trong cau hinh phai la so nguyen hop le."
            )
        try:
            return int(gia_tri)
        except (TypeError, ValueError) as err:
            raise LoiCauHinhError(
                f"Tham so '{ten_tham_so}' trong cau hinh phai la so nguyen hop le."
            ) from err

    @staticmethod
    def kiem_tra_cau_truc(du_lieu: object) -> dict[str, Any]:
        """Kiem tra du lieu cau hinh la tu dien va du cac nhom khoa chinh.

        Tham so:
            du_lieu: doi tuong doc len tu tep YAML.

        Tra ve:
            Tu dien cau hinh hop le.

        Ngoai le:
            LoiCauHinhError: khi du lieu khong phai dict hoac thieu nhom khoa.
        """
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Noi dung cau_hinh.yaml phai la anh xa khoa-gia tri.")
        thieu = [k for k in CauHinh.KHOA_BAT_BUOC if k not in du_lieu]
        if thieu:
            raise LoiCauHinhError(f"cau_hinh.yaml thieu muc bat buoc: {', '.join(thieu)}")
        sai_kieu = [k for k in CauHinh.KHOA_BAT_BUOC if not isinstance(du_lieu[k], dict)]
        if sai_kieu:
            raise LoiCauHinhError(
                f"Cac muc sau trong cau_hinh.yaml phai la anh xa khoa-gia tri: "
                f"{', '.join(sai_kieu)}"
            )
        return du_lieu

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinh":
        """Tao doi tuong CauHinh bang cach doc truc tiep tu tep YAML.

        Tham so:
            duong_dan: duong dan tuong doi toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh da duoc kiem tra.

        Ngoai le:
            LoiCauHinhError: khi khong tim thay tep hoac loi cu phap YAML.
        """
        path = Path(duong_dan)
        if not path.is_file():
            raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except yaml.YAMLError as err:
            raise LoiCauHinhError(f"Loi cu phap trong {path}: {err}") from err
        return cls(du_lieu=du_lieu, duong_dan_tep=path)

    def lay(self, nhom: str, khoa: str) -> Any:
        """Lay gia tri cua mot tham so theo ten nhom va ten khoa.

        Tham so:
            nhom: ten muc cap mot trong cau_hinh.yaml.
            khoa: ten tham so con ben trong muc do.

        Tra ve:
            Gia tri tham so tuong ung.

        Ngoai le:
            LoiCauHinhError: khi nhom hoac khoa khong ton tai.
        """
        nhom_du_lieu = self._du_lieu.get(nhom)
        if not isinstance(nhom_du_lieu, dict) or khoa not in nhom_du_lieu:
            raise LoiCauHinhError(f"Khong tim thay tham so '{nhom}.{khoa}' trong cau hinh.")
        return nhom_du_lieu[khoa]

    @property
    def du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao sau (deep copy) tu dien cau hinh goc.

        Tham so:
            Khong co.

        Tra ve:
            Ban sao doc lap cua dict chua toan bo tham so cau hinh.

        Ngoai le:
            Khong co.
        """
        return copy.deepcopy(self._du_lieu)

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai DPI dung de xuat bieu do.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen DPI (toi thieu 150).

        Ngoai le:
            LoiCauHinhError: khi bieu_do.dpi thieu, khong phai so nguyen hoac nho hon 150.
        """
        gia_tri = self._ep_so_nguyen(self.lay("bieu_do", "dpi"), "bieu_do.dpi")
        if gia_tri < 150:
            raise LoiCauHinhError("Gia tri bieu_do.dpi phai tu 150 tro len.")
        return gia_tri

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh cho tinh tai lap.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen seed.

        Ngoai le:
            LoiCauHinhError: khi du_an.seed thieu hoac khong phai so nguyen hop le.
        """
        return self._ep_so_nguyen(self.lay("du_an", "seed"), "du_an.seed")

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien tep cau hinh va seed.

        Ngoai le:
            Khong co.
        """
        seed_hien_thi = self._du_lieu.get("du_an", {}).get("seed")
        return f"CauHinh(tep='{self._duong_dan_tep}', seed={seed_hien_thi})"

    def __eq__(self, other: object) -> bool:
        """So sanh hai doi tuong CauHinh dua tren noi dung tham so.

        Tham so:
            other: doi tuong can so sanh.

        Tra ve:
            True neu cung noi dung cau hinh, nguoc lai False.

        Ngoai le:
            Khong co.
        """
        if not isinstance(other, CauHinh):
            return NotImplemented
        return self._du_lieu == other._du_lieu