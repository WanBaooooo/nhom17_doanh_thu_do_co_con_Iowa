def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    p = Path(duong_dan)
    if p.suffix.lower() == ".json":
        return BoNapJsonDanSo(p).nap()
    return BoNapCsvPhanManh(p).nap()
