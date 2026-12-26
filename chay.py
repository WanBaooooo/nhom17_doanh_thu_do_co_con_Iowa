import argparse
import json
import logging
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

THU_MUC_SRC = Path(__file__).resolve().parent / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from tieu_thu_iowa.bieu_do import BoVeBieuDo
from tieu_thu_iowa.cau_hinh import CauHinh
from tieu_thu_iowa.lam_sach import BoHopNhat, BoLamSach
from tieu_thu_iowa.lop_co_so import LoiDuAnError
from tieu_thu_iowa.nap import BoNapDuLieu
from tieu_thu_iowa.phan_tich import BoPhanTich


class LoiChayChuongTrinhError(LoiDuAnError):
    """Ngoai le phat ra khi thieu du lieu trung gian hoac loi dieu phoi CLI."""


def _giai_duong_dan(thu_muc_yaml: Path, gia_tri: str | Path) -> Path:
    duong_dan = Path(gia_tri)
    if duong_dan.is_absolute():
        return duong_dan
    return (thu_muc_yaml / duong_dan).resolve()


def _duong_dan_tuong_doi(thu_muc_yaml: Path, duong_dan: Path) -> str:
    """Chuyen duong dan sang dang tuong doi (posix) tinh tu thu muc goc kho.

    Tham so:
        thu_muc_yaml: thu muc goc chua tep cau_hinh.yaml.
        duong_dan: duong dan can chuan hoa.

    Tra ve:
        Chuoi duong dan tuong doi dung dau '/' (khong chua duong dan tuyet doi).

    Ngoai le:
        Khong co.
    """
    goc = thu_muc_yaml.resolve()
    dich = duong_dan.resolve()
    try:
        return dich.relative_to(goc).as_posix()
    except ValueError:
        return duong_dan.name


def thiet_lap_nhat_ky(tep_log: Path) -> logging.Logger:
    """Khoi tao logger ghi nhat ky chay vao tep cau hinh.

    Tham so:
        tep_log: duong dan tep nhat ky (ket_qua/nhat_ky.log).

    Tra ve:
        Doi tuong logging.Logger da gan FileHandler.

    Ngoai le:
        Khong co.
    """
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("tieu_thu_iowa")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    file_handler = logging.FileHandler(tep_log, mode="a", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger


def giai_doan_nap(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    thu_muc_yaml: Path,
) -> None:
    """Doc du lieu tho (CSV giao dich, JSON dan so) va luu vao thu muc trung gian.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        logger: logger ghi nhat ky thuc thi.
        thu_muc_yaml: thu muc chua tep cau_hinh.yaml.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiDuAnError: khi thieu tep nguon hoac sai dinh dang du lieu.
    """
    nguon_giao_dich = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_giao_dich_tho")
    )
    nguon_dan_so = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "tep_dan_so_tho")
    )
    thu_muc_trung_gian = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_trung_gian")
    )
    thu_muc_trung_gian.mkdir(parents=True, exist_ok=True)

    logger.info("Bat dau giai doan: nap")
    bo_nap = BoNapDuLieu(cau_hinh)
    df_giao_dich = bo_nap.nap(nguon_giao_dich)
    df_dan_so = bo_nap.nap(nguon_dan_so)

    tep_gd_tho = thu_muc_trung_gian / "giao_dich_tho.parquet"
    tep_ds_tho = thu_muc_trung_gian / "dan_so_tho.parquet"
    df_giao_dich.to_parquet(tep_gd_tho, index=False)
    df_dan_so.to_parquet(tep_ds_tho, index=False)

    logger.info(
        "Ket thuc nap | Vao: %d (giao_dich), %d (dan_so) | "
        "Ra: %d (giao_dich), %d (dan_so) | Bi loai: 0 | Ly do: khong loai dong",
        len(df_giao_dich),
        len(df_dan_so),
        len(df_giao_dich),
        len(df_dan_so),
    )
    print("[xong] nap")


def giai_doan_lam_sach(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    thu_muc_yaml: Path,
) -> None:
    """Lam sach giao dich, hop nhat dan so va luu du_lieu_sach.parquet.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        logger: logger ghi nhat ky thuc thi.
        thu_muc_yaml: thu muc chua tep cau_hinh.yaml.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiChayChuongTrinhError: khi chua co du lieu trung gian tu giai doan nap.
    """
    thu_muc_trung_gian = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_trung_gian")
    )
    thu_muc_sach = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_sach")
    )
    thu_muc_sach.mkdir(parents=True, exist_ok=True)

    tep_gd_tho = thu_muc_trung_gian / "giao_dich_tho.parquet"
    tep_ds_tho = thu_muc_trung_gian / "dan_so_tho.parquet"
    if not tep_gd_tho.is_file() or not tep_ds_tho.is_file():
        raise LoiChayChuongTrinhError(
            "Chua co du lieu trung gian. Hay chay '--giai-doan nap' truoc."
        )

    logger.info("Bat dau giai doan: lam-sach")
    df_gd_tho = pd.read_parquet(tep_gd_tho)
    df_ds_tho = pd.read_parquet(tep_ds_tho)
    so_dong_vao = len(df_gd_tho)

    bo_lam_sach = BoLamSach(cau_hinh)
    df_gd_sach = bo_lam_sach.chay(df_gd_tho)
    thong_ke = bo_lam_sach.thong_ke(df_gd_tho, df_gd_sach)

    bo_hop_nhat = BoHopNhat(cau_hinh)
    df_sach = bo_hop_nhat.hop_nhat(df_gd_sach, df_ds_tho)

    tep_sach = thu_muc_sach / "du_lieu_sach.parquet"
    df_sach.to_parquet(tep_sach, index=False)

    tep_thong_ke = thu_muc_trung_gian / "thong_ke_lam_sach.json"
    with open(tep_thong_ke, "w", encoding="utf-8") as f:
        json.dump(
            {
                "so_dong_tho": so_dong_vao,
                "thong_ke_lam_sach": thong_ke,
                "so_dong_khong_khop_dan_so": bo_hop_nhat.so_dong_khong_khop,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    so_bi_loai = so_dong_vao - len(df_sach)
    so_trung_lap = int(thong_ke.get("ban_ghi_trung", 0))
    so_khong_khop = int(bo_hop_nhat.so_dong_khong_khop)
    giu_don_tra_hang = cau_hinh.lay("lam_sach", "giu_don_tra_hang")
    so_ngoai_ky = max(0, so_bi_loai - so_trung_lap - so_khong_khop)

    logger.info(
        "Ket thuc lam-sach | Vao: %d | Ra: %d | Bi loai: %d | "
        "Ly do: ngoai_ky_thoi_gian=%d, trung_lap=%d, khong_khop_dan_so=%d, "
        "giu_don_tra_hang=%s | Thong ke: %s",
        so_dong_vao,
        len(df_sach),
        so_bi_loai,
        so_ngoai_ky,
        so_trung_lap,
        so_khong_khop,
        giu_don_tra_hang,
        thong_ke,
    )
    print("[xong] lam-sach")


def giai_doan_phan_tich(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    thoi_gian_bat_dau: float,
    thu_muc_yaml: Path,
) -> None:
    """Chay giai doan phan tich, xuat 4 bang CSV va ghi ket_qua/tom_tat.json.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        logger: logger ghi nhat ky thuc thi.
        thoi_gian_bat_dau: moc thoi gian bat dau chay chuong trinh (giay).
        thu_muc_yaml: thu muc chua tep cau_hinh.yaml.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiChayChuongTrinhError: khi chua co tep du_lieu_sach.parquet.
    """
    thu_muc_trung_gian = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_trung_gian")
    )
    thu_muc_sach = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_sach")
    )
    thu_muc_bang = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_bang")
    )
    tep_tom_tat = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "tep_tom_tat")
    )
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)

    tep_sach = thu_muc_sach / "du_lieu_sach.parquet"
    tep_thong_ke = thu_muc_trung_gian / "thong_ke_lam_sach.json"
    if not tep_sach.is_file():
        raise LoiChayChuongTrinhError(
            "Chua co tep du_lieu_sach.parquet. Hay chay '--giai-doan lam-sach' truoc."
        )

    df_sach = pd.read_parquet(tep_sach)
    so_dong_vao = len(df_sach)
    logger.info("Bat dau giai doan: phan-tich | So dong vao: %d", so_dong_vao)

    bo_pt = BoPhanTich(df_sach, cau_hinh=cau_hinh)
    ds_bang = bo_pt.xuat_bang_csv(thu_muc_bang)
    ket_qua_chinh = bo_pt.tra_loi_cau_hoi()

    if tep_thong_ke.is_file():
        with open(tep_thong_ke, "r", encoding="utf-8") as f:
            du_lieu_tk = json.load(f)
    else:
        tep_tk_rel = _duong_dan_tuong_doi(thu_muc_yaml, tep_thong_ke)
        logger.warning(
            "Khong tim thay tep %s. Hay chay '--giai-doan lam-sach' "
            "de co so lieu thong ke chinh xac.",
            tep_tk_rel,
        )
        du_lieu_tk = {
            "so_dong_tho": so_dong_vao,
            "thong_ke_lam_sach": {
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            },
        }

    du_an = cau_hinh.du_lieu.get("du_an", {})
    bo_loc = cau_hinh.du_lieu.get("bo_loc_thoi_gian", {})
    nhan_ky = str(bo_loc.get("nhan_ky_phan_tich", "Quý 4/2024"))
    thu_muc_hinh = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_hinh")
    )
    ds_hinh_hien_co = (
        sorted(_duong_dan_tuong_doi(thu_muc_yaml, p) for p in thu_muc_hinh.glob("*.png"))
        if thu_muc_hinh.exists()
        else []
    )
    ds_bang_rel = [_duong_dan_tuong_doi(thu_muc_yaml, p) for p in ds_bang]

    ten_gd = str(cau_hinh.lay("du_an", "ten_nguon_giao_dich"))
    ten_ds = str(cau_hinh.lay("du_an", "ten_nguon_dan_so"))
    tom_tat = {
        "nhom": str(du_an.get("nhom", "17")),
        "thanh_vien": du_an.get("thanh_vien", []),
        "cau_hoi": du_an.get("cau_hoi", ""),
        "nguon_du_lieu": [
            {
                "ten": f"{ten_gd} ({nhan_ky})",
                "loai": "csv",
                "duong_dan": str(cau_hinh.lay("duong_dan", "thu_muc_giao_dich_tho")),
            },
            {
                "ten": ten_ds,
                "loai": "json",
                "duong_dan": str(cau_hinh.lay("duong_dan", "tep_dan_so_tho")),
            },
        ],
        "so_dong_tho": int(du_lieu_tk["so_dong_tho"]),
        "so_dong_sach": int(so_dong_vao),
        "thong_ke_lam_sach": du_lieu_tk["thong_ke_lam_sach"],
        "ket_qua": ket_qua_chinh,
        "hinh": ds_hinh_hien_co,
        "bang": ds_bang_rel,
        "seed": int(du_an.get("seed", 202617)),
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(time.perf_counter() - thoi_gian_bat_dau, 2),
    }

    with open(tep_tom_tat, "w", encoding="utf-8") as f:
        json.dump(tom_tat, f, ensure_ascii=False, indent=2)

    tep_tom_tat_rel = _duong_dan_tuong_doi(thu_muc_yaml, tep_tom_tat)
    logger.info(
        "Ket thuc phan-tich | Vao: %d | Ra: %d | Bi loai: 0 | "
        "Ly do: khong loai dong | Da xuat %d bang CSV va %s",
        so_dong_vao,
        so_dong_vao,
        len(ds_bang_rel),
        tep_tom_tat_rel,
    )
    print("[xong] phan-tich")


def giai_doan_bieu_do(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    thoi_gian_bat_dau: float,
    thu_muc_yaml: Path,
) -> None:
    """Chay giai doan ve bieu do PNG va cap nhat danh sach hinh trong tom_tat.json.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        logger: logger ghi nhat ky thuc thi.
        thoi_gian_bat_dau: moc thoi gian bat dau chay chuong trinh (giay).
        thu_muc_yaml: thu muc chua tep cau_hinh.yaml.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        LoiChayChuongTrinhError: khi chua co tep du_lieu_sach.parquet.
    """
    thu_muc_sach = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_sach")
    )
    thu_muc_hinh = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "thu_muc_hinh")
    )
    tep_tom_tat = _giai_duong_dan(
        thu_muc_yaml, cau_hinh.lay("duong_dan", "tep_tom_tat")
    )
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)

    tep_sach = thu_muc_sach / "du_lieu_sach.parquet"
    if not tep_sach.is_file():
        raise LoiChayChuongTrinhError(
            "Chua co tep du_lieu_sach.parquet. Hay chay '--giai-doan lam-sach' truoc."
        )

    df_sach = pd.read_parquet(tep_sach)
    so_dong_vao = len(df_sach)
    logger.info("Bat dau giai doan: bieu-do | So dong vao: %d", so_dong_vao)
    ds_hinh = BoVeBieuDo(cau_hinh).ve_tat_ca(df_sach, thu_muc_hinh)
    ds_hinh_rel = [_duong_dan_tuong_doi(thu_muc_yaml, Path(p)) for p in ds_hinh]

    if tep_tom_tat.is_file():
        with open(tep_tom_tat, "r", encoding="utf-8") as f:
            tom_tat = json.load(f)
        tom_tat["hinh"] = ds_hinh_rel
        tom_tat["thoi_gian_chay_giay"] = round(
            time.perf_counter() - thoi_gian_bat_dau, 2
        )
        with open(tep_tom_tat, "w", encoding="utf-8") as f:
            json.dump(tom_tat, f, ensure_ascii=False, indent=2)

    logger.info(
        "Ket thuc bieu-do | Vao: %d | Ra: %d | Bi loai: 0 | "
        "Ly do: khong loai dong | Da tao %d tep hinh",
        so_dong_vao,
        so_dong_vao,
        len(ds_hinh_rel),
    )
    print("[xong] bieu-do")


def main() -> int:
    """Phan tich doi so dong lenh va dieu phoi cac giai doan xu ly.

    Tham so:
        Khong co.

    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu co ngoai le.

    Ngoai le:
        Khong co (bat va ghi thong bao loi ra stderr).
    """
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich tieu thu do uong co con bang Iowa."
    )
    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        help="Chon giai doan chay: nap, lam-sach, phan-tich, bieu-do, hoac tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    args = parser.parse_args()

    bat_dau = time.perf_counter()
    logger: logging.Logger | None = None
    try:
        duong_dan_yaml = Path(args.cau_hinh).resolve()
        thu_muc_yaml = duong_dan_yaml.parent
        cau_hinh = CauHinh.tu_tep(duong_dan_yaml)
        seed = int(cau_hinh.lay("du_an", "seed"))
        np.random.seed(seed)

        tep_log = _giai_duong_dan(
            thu_muc_yaml, cau_hinh.lay("duong_dan", "tep_nhat_ky")
        )
        logger = thiet_lap_nhat_ky(tep_log)

        if args.giai_doan == "nap":
            giai_doan_nap(cau_hinh, logger, thu_muc_yaml)
        elif args.giai_doan == "lam-sach":
            giai_doan_lam_sach(cau_hinh, logger, thu_muc_yaml)
        elif args.giai_doan == "phan-tich":
            giai_doan_phan_tich(cau_hinh, logger, bat_dau, thu_muc_yaml)
        elif args.giai_doan == "bieu-do":
            giai_doan_bieu_do(cau_hinh, logger, bat_dau, thu_muc_yaml)
        elif args.giai_doan == "tat-ca":
            giai_doan_nap(cau_hinh, logger, thu_muc_yaml)
            giai_doan_lam_sach(cau_hinh, logger, thu_muc_yaml)
            giai_doan_phan_tich(cau_hinh, logger, bat_dau, thu_muc_yaml)
            giai_doan_bieu_do(cau_hinh, logger, bat_dau, thu_muc_yaml)

        return 0
    except Exception as err:
        if logger is not None:
            logger.exception("Giai doan '%s' that bai: %s", args.giai_doan, err)
        print(f"[LOI] Giai doan '{args.giai_doan}' that bai: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())