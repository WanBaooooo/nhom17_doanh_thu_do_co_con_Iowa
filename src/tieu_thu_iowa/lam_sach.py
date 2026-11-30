def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    df_sach, _ = BoLamSachDuLieu().xu_ly_ban_hang(df)
    return df_sach
def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    _, thong_ke = BoLamSachDuLieu().xu_ly_ban_hang(truoc)
    _ = len(sau)
    return {
        "gia_tri_thieu": int(thong_ke["gia_tri_thieu"]),
        "ban_ghi_trung": int(thong_ke["ban_ghi_trung"]),
        "kieu_sai": int(thong_ke["kieu_sai"]),
        "danh_muc_chuan_hoa": int(thong_ke["danh_muc_chuan_hoa"]),
    }


