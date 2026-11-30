def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    return BoPhanTichTieuThu(df).tong_hop_theo_nhom(theo)
def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    _, ket_qua = BoPhanTichTieuThu(df).phan_tich_binh_quan_dau_nguoi()
    return ket_qua
