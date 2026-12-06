"""========= Phan tich theo vi tri ngoi ============"""

import pandas as pd

from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang

COT_BOI_CANH = ["vehicle_type", "age_band_of_casualty", "speed_limit", "collision_year"]
NHOM_GHE = {1: "Ngồi trước", 2: "Ngồi sau"}
COT_CAN_THIET = ["casualty_class", "car_passenger", "casualty_severity", *COT_BOI_CANH]


def chuan_bi_mau_vi_tri_ngoi(df: pd.DataFrame) -> pd.DataFrame:
    """Chọn hành khách ô tô/taxi có vị trí ngồi và mức thương tích hợp lệ."""
    kiem_tra_bang(df, COT_CAN_THIET)
    mau = df.loc[
        df["casualty_class"].eq(2)
        & df["vehicle_type"].isin([8, 9])
        & df["car_passenger"].isin(NHOM_GHE)
        & df["casualty_severity"].isin([1, 2, 3]),
        COT_CAN_THIET,
    ].copy()
    if mau.empty:
        raise DuLieuError("Khong co hanh khach co du thong tin de phan tich vi tri ngoi")
    mau["is_ksi"] = mau["casualty_severity"].isin([1, 2]).astype(int)
    return mau


def _tinh_ty_le(mau: pd.DataFrame) -> pd.DataFrame:
    return (
        mau.groupby("car_passenger", observed=True)["is_ksi"]
        .agg(so_nan_nhan="size", so_ksi="sum")
        .assign(ty_le_ksi=lambda x: x["so_ksi"] / x["so_nan_nhan"] * 100)
        .reindex([1, 2])
    )


def phan_tich_vi_tri_ngoi(
    df: pd.DataFrame, so_mau_toi_thieu: int = 30
) -> dict[str, object]:
    """Tinh ty le theo tang, chenh lech sau-truoc va chuan hoa theo trong so chung.

    chi giu tang co it nhat so_mau_toi_thieu nan nhan o tung vi tri.
    so sanh tho va chuan hoa tren cung tap nan nhan thuoc cac tang duoc giu.
    """
    if type(so_mau_toi_thieu) is not int or so_mau_toi_thieu < 1:
        raise ValueError("so_mau_toi_thieu phai la so nguyen duong")

    mau = chuan_bi_mau_vi_tri_ngoi(df)
    tong_the = _tinh_ty_le(mau)
    # Cac ma thieu/khong hop le cua bien kiem soat khong tao thanh tang.
    du_boi_canh = mau.loc[
        mau["age_band_of_casualty"].isin(range(1, 12))
        & mau["speed_limit"].gt(0)
        & mau["collision_year"].isin(range(2021, 2026))
    ].copy()

    thong_ke = (
        du_boi_canh.groupby([*COT_BOI_CANH, "car_passenger"], observed=True)["is_ksi"]
        .agg(so_nan_nhan="size", so_ksi="sum")
        .unstack("car_passenger", fill_value=0)
        .reindex(columns=pd.MultiIndex.from_product(
            [["so_nan_nhan", "so_ksi"], [1, 2]],
            names=[None, "car_passenger"],
        ), fill_value=0)
    )
    thong_ke.columns = [
        "n_truoc", "n_sau", "ksi_truoc", "ksi_sau"
    ]
    bang_tang = thong_ke.loc[
        (thong_ke["n_truoc"] >= so_mau_toi_thieu)
        & (thong_ke["n_sau"] >= so_mau_toi_thieu)
    ].copy()

    if bang_tang.empty:
        raise DuLieuError("Khong co tang du so mau o ca hai vi tri ngoi")

    bang_tang["ty_le_truoc"] = 100 * bang_tang["ksi_truoc"] / bang_tang["n_truoc"]
    bang_tang["ty_le_sau"] = 100 * bang_tang["ksi_sau"] / bang_tang["n_sau"]
    bang_tang["chenh_lech_diem_phan_tram"] = bang_tang["ty_le_sau"] - bang_tang["ty_le_truoc"]
    tong_tang = bang_tang["n_truoc"] + bang_tang["n_sau"]
    bang_tang["trong_so"] = tong_tang / tong_tang.sum()

    # Ty le tho tinh lai tren dung mau dung de chuan hoa.
    tho_truoc = 100 * bang_tang["ksi_truoc"].sum() / bang_tang["n_truoc"].sum()
    tho_sau = 100 * bang_tang["ksi_sau"].sum() / bang_tang["n_sau"].sum()
    chuan_truoc = (bang_tang["ty_le_truoc"] * bang_tang["trong_so"]).sum()
    chuan_sau = (bang_tang["ty_le_sau"] * bang_tang["trong_so"]).sum()
    so_sanh = pd.DataFrame({
        "phuong_phap": ["Tong the (mau chung)", "Chuan hoa theo tang"],
        "ty_le_truoc": [tho_truoc, chuan_truoc],
        "ty_le_sau": [tho_sau, chuan_sau],
    })
    so_sanh["chenh_lech_diem_phan_tram"] = so_sanh["ty_le_sau"] - so_sanh["ty_le_truoc"]

    return {
        "tong_the": tong_the.rename(index=NHOM_GHE),
        "phan_tang": bang_tang.reset_index(),
        "so_sanh": so_sanh,
        "so_nan_nhan_eligible": len(mau),
        "so_nan_nhan_du_boi_canh": len(du_boi_canh),
        "so_nan_nhan_mau_chung": int(tong_tang.sum()),
        "so_tang_du_mau": len(bang_tang),
    }

"""==============================================================="""