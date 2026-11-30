def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    df_sach, _ = BoLamSachDuLieu().xu_ly_ban_hang(df)
    return df_sach
