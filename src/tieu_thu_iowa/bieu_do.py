def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    return BoVeBieuDo(thu_muc_ra).ve_tat_ca(df)
