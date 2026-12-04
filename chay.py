import argparse
import json
import logging
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.tieu_thu_iowa import (
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
    tong_hop,
    tra_loi_cau_hoi,
    ve_bieu_do,
)
from src.tieu_thu_iowa.phan_tich import BoPhanTich


class LoiChayChuongTrinhError(Exception):
    pass


def doc_cau_hinh(duong_dan: Path) -> dict:
    if not duong_dan.is_file():
        raise LoiChayChuongTrinhError(f"Khong tim thay tep cau hinh: {duong_dan}")
    with open(duong_dan, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def thiet_lap_nhat_ky(tep_log: Path) -> logging.Logger:
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("tieu_thu_iowa")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    file_handler = logging.FileHandler(tep_log, mode="a", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger


def giai_doan_nap(cau_hinh: dict, logger: logging.Logger) -> None:
    dd = cau_hinh.get("duong_dan", {})
    nguon_ban_hang = Path(dd.get("du_lieu_ban_hang", "data/raw"))
    nguon_dan_so = Path(dd.get("du_lieu_dan_so", "data/raw/county_population_in_iowa_by_year_707_rows.json"))
    thu_muc_interim = Path(dd.get("thu_muc_interim", "data/interim"))
    thu_muc_interim.mkdir(parents=True, exist_ok=True)

    logger.info("Bat dau giai doan: nap")
    df_ban_hang = nap_du_lieu(nguon_ban_hang)
    df_dan_so = nap_du_lieu(nguon_dan_so)

    df_ban_hang.to_parquet(thu_muc_interim / "ban_hang_tho.parquet", index=False)
    df_dan_so.to_parquet(thu_muc_interim / "dan_so_tho.parquet", index=False)

    logger.info(
        "Ket thuc nap | ban_hang: %d dong | dan_so: %d dong",
        len(df_ban_hang),
        len(df_dan_so),
    )
    print("[xong] nap")


def giai_doan_lam_sach(cau_hinh: dict, logger: logging.Logger) -> None:
    dd = cau_hinh.get("duong_dan", {})
    thu_muc_interim = Path(dd.get("thu_muc_interim", "data/interim"))
    thu_muc_processed = Path(dd.get("thu_muc_processed", "data/processed"))
    thu_muc_processed.mkdir(parents=True, exist_ok=True)

    tep_bh_tho = thu_muc_interim / "ban_hang_tho.parquet"
    tep_ds_tho = thu_muc_interim / "dan_so_tho.parquet"
    if not tep_bh_tho.is_file() or not tep_ds_tho.is_file():
        raise LoiChayChuongTrinhError(
            "Chua co du lieu trung gian trong data/interim/. Hay chay '--giai-doan nap' truoc."
        )

    logger.info("Bat dau giai doan: lam-sach")
    df_bh_tho = pd.read_parquet(tep_bh_tho)
    df_ds_tho = pd.read_parquet(tep_ds_tho)
    so_dong_vao = len(df_bh_tho)

    df_bh_sach = lam_sach(df_bh_tho)
    thong_ke = thong_ke_lam_sach(df_bh_tho, df_bh_sach)

    if "population" not in df_bh_sach.columns:
        ds = df_ds_tho.copy()
        ds["county_fips_code"] = pd.to_numeric(ds["county_fips_code"], errors="coerce")
        ds["nam"] = pd.to_datetime(ds["calendar_year"], errors="coerce").dt.year
        ds_gon = ds[["county_fips_code", "nam", "population"]].drop_duplicates(
            subset=["county_fips_code", "nam"]
        )
        if "nam" not in df_bh_sach.columns and "ordered_on" in df_bh_sach.columns:
            df_bh_sach["nam"] = pd.to_datetime(df_bh_sach["ordered_on"], errors="coerce").dt.year
        df_sach = df_bh_sach.merge(ds_gon, on=["county_fips_code", "nam"], how="left")
    else:
        df_sach = df_bh_sach

    tep_sach = thu_muc_processed / "du_lieu_sach.parquet"
    df_sach.to_parquet(tep_sach, index=False)

    tep_thong_ke = thu_muc_interim / "thong_ke_lam_sach.json"
    with open(tep_thong_ke, "w", encoding="utf-8") as f:
        json.dump(
            {"so_dong_tho": so_dong_vao, "thong_ke_lam_sach": thong_ke},
            f,
            ensure_ascii=False,
            indent=2,
        )

    so_dong_loai = so_dong_vao - len(df_sach)
    logger.info(
        "Ket thuc lam-sach | Vao: %d | Ra: %d | Bi loai: %d | Thong ke: %s",
        so_dong_vao,
        len(df_sach),
        so_dong_loai,
        thong_ke,
    )
    print("[xong] lam-sach")


def giai_doan_phan_tich(cau_hinh: dict, logger: logging.Logger, thoi_gian_bat_dau: float) -> None:
    dd = cau_hinh.get("duong_dan", {})
    tt = cau_hinh.get("thong_tin_nhom", {})
    thu_muc_interim = Path(dd.get("thu_muc_interim", "data/interim"))
    thu_muc_processed = Path(dd.get("thu_muc_processed", "data/processed"))
    thu_muc_bang = Path(dd.get("thu_muc_bang", "ket_qua/bang"))
    tep_tom_tat = Path(dd.get("tep_tom_tat", "ket_qua/tom_tat.json"))
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)

    tep_sach = thu_muc_processed / "du_lieu_sach.parquet"
    tep_thong_ke = thu_muc_interim / "thong_ke_lam_sach.json"
    if not tep_sach.is_file():
        raise LoiChayChuongTrinhError(
            "Chua co tep du_lieu_sach.parquet trong data/processed/. Hay chay '--giai-doan lam-sach' truoc."
        )

    df_sach = pd.read_parquet(tep_sach)
    logger.info("Bat dau giai doan: phan-tich | So dong vao: %d", len(df_sach))

    bo_pt = BoPhanTich(df_sach)
    bang_quan = bo_pt.tinh_chi_so_tren_1000_dan()
    bang_danh_muc = tong_hop(df_sach, ["category_name"])
    ket_qua_chinh = tra_loi_cau_hoi(df_sach)

    tep_b1 = thu_muc_bang / "b1_tieu_thu_theo_quan.csv"
    tep_b2 = thu_muc_bang / "b2_tong_hop_theo_danh_muc.csv"
    bang_quan.to_csv(tep_b1, index=False, encoding="utf-8")
    bang_danh_muc.to_csv(tep_b2, index=False, encoding="utf-8")

    if tep_thong_ke.is_file():
        with open(tep_thong_ke, "r", encoding="utf-8") as f:
            du_lieu_tk = json.load(f)
    else:
        du_lieu_tk = {
            "so_dong_tho": len(df_sach),
            "thong_ke_lam_sach": {
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            },
        }

    seed = int(tt.get("seed", cau_hinh.get("seed", 20262)))
    tom_tat = {
        "nhom": str(tt.get("nhom", "17")),
        "thanh_vien": tt.get("thanh_vien", []),
        "cau_hoi": tt.get(
            "cau_hoi",
            "Muc tieu thu va co cau doanh thu do uong co con tai bang Iowa Quy 4 nam 2024 chenh lech nhu the nao giua cac quan?",
        ),
        "nguon_du_lieu": tt.get(
            "nguon_du_lieu",
            [
                {"ten": "Iowa Liquor Sales Q4 2024", "loai": "csv", "duong_dan": "data/raw/"},
                {
                    "ten": "County Population in Iowa",
                    "loai": "json",
                    "duong_dan": "data/raw/county_population_in_iowa_by_year_707_rows.json",
                },
            ],
        ),
        "so_dong_tho": du_lieu_tk["so_dong_tho"],
        "so_dong_sach": len(df_sach),
        "thong_ke_lam_sach": du_lieu_tk["thong_ke_lam_sach"],
        "ket_qua": ket_qua_chinh,
        "hinh": [
            "ket_qua/hinh/h1_top15_doanh_thu_1000_dan.png",
            "ket_qua/hinh/h2_co_cau_doanh_thu_danh_muc.png",
            "ket_qua/hinh/h3_phan_bo_tieu_thu_quan.png",
        ],
        "bang": [
            tep_b1.as_posix(),
            tep_b2.as_posix(),
        ],
        "seed": seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(time.perf_counter() - thoi_gian_bat_dau, 2),
    }

    with open(tep_tom_tat, "w", encoding="utf-8") as f:
        json.dump(tom_tat, f, ensure_ascii=False, indent=2)

    logger.info("Ket thuc phan-tich | Da xuat %s va %s", tep_b1.as_posix(), tep_tom_tat.as_posix())
    print("[xong] phan-tich")


def giai_doan_bieu_do(cau_hinh: dict, logger: logging.Logger) -> None:
    dd = cau_hinh.get("duong_dan", {})
    thu_muc_processed = Path(dd.get("thu_muc_processed", "data/processed"))
    thu_muc_hinh = Path(dd.get("thu_muc_hinh", "ket_qua/hinh"))
    thu_muc_hinh.mkdir(parents=True, exist_ok=True)

    tep_sach = thu_muc_processed / "du_lieu_sach.parquet"
    if not tep_sach.is_file():
        raise LoiChayChuongTrinhError(
            "Chua co tep du_lieu_sach.parquet trong data/processed/. Hay chay '--giai-doan lam-sach' truoc."
        )

    df_sach = pd.read_parquet(tep_sach)
    logger.info("Bat dau giai doan: bieu-do | So dong vao: %d", len(df_sach))
    ds_hinh = ve_bieu_do(df_sach, thu_muc_hinh)
    logger.info("Ket thuc bieu-do | Da tao %d tep hinh", len(ds_hinh))
    print("[xong] bieu-do")


def main() -> int:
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
    try:
        cau_hinh = doc_cau_hinh(Path(args.cau_hinh))
        seed = int(cau_hinh.get("thong_tin_nhom", {}).get("seed", cau_hinh.get("seed", 20262)))
        np.random.seed(seed)

        tep_log = Path(cau_hinh.get("duong_dan", {}).get("tep_nhat_ky", "ket_qua/nhat_ky.log"))
        logger = thiet_lap_nhat_ky(tep_log)

        if args.giai_doan == "nap":
            giai_doan_nap(cau_hinh, logger)
        elif args.giai_doan == "lam-sach":
            giai_doan_lam_sach(cau_hinh, logger)
        elif args.giai_doan == "phan-tich":
            giai_doan_phan_tich(cau_hinh, logger, bat_dau)
        elif args.giai_doan == "bieu-do":
            giai_doan_bieu_do(cau_hinh, logger)
        elif args.giai_doan == "tat-ca":
            giai_doan_nap(cau_hinh, logger)
            giai_doan_lam_sach(cau_hinh, logger)
            giai_doan_phan_tich(cau_hinh, logger, bat_dau)
            giai_doan_bieu_do(cau_hinh, logger)

        return 0
    except Exception as err:
        print(f"[LOI] Giai doan '{args.giai_doan}' that bai: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())