"""========= Phan tich theo vi tri ngoi ============"""

import pandas as pd
import numpy as np

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang

COT_BOI_CANH = ["vehicle_type", "age_band_of_casualty", "speed_limit", "collision_year"]
COT_CAN_THIET = ["casualty_class", "car_passenger", "casualty_severity", *COT_BOI_CANH]


def _cot_doc(c: CauHinh) -> list[str]:
    """Giữ cột chọn mẫu và các biến phân tầng đang dùng."""
    boi_canh = c.lay("phan_tich.vi_tri_ngoi.cot_boi_canh")
    bat_buoc = ["casualty_class", "car_passenger", "casualty_severity", "vehicle_type", "collision_year"]
    return list(dict.fromkeys([*bat_buoc, *boi_canh]))


def chuan_bi_mau_vi_tri_ngoi(
    df: pd.DataFrame, *, cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Chọn hành khách ô tô/taxi có vị trí ngồi và mức thương tích hợp lệ."""
    c = CauHinh() if cau_hinh is None else cau_hinh
    cot_doc = _cot_doc(c)
    kiem_tra_bang(df, cot_doc)
    mau = df.loc[
        df["casualty_class"].eq(c.lay("phan_tich.ma_hanh_khach"))
        & df["vehicle_type"].isin(c.lay("phan_tich.ma_xe_o_to_taxi"))
        & df["car_passenger"].isin(c.lay("phan_tich.vi_tri_ngoi.ma_vi_tri"))
        & df["casualty_severity"].isin(c.lay("lam_sach.casualties.ma_thuong_tich")),
        cot_doc,
    ].copy()
    if mau.empty:
        raise DuLieuError("Khong co hanh khach co du thong tin de phan tich vi tri ngoi")
    mau["is_ksi"] = mau["casualty_severity"].isin(c.lay("phan_tich.ma_ksi")).astype(int)
    return mau


def _tinh_ty_le(mau: pd.DataFrame) -> pd.DataFrame:
    return (
        mau.groupby("car_passenger", observed=True)["is_ksi"]
        .agg(so_nan_nhan="size", so_ksi="sum")
        .assign(ty_le_ksi=lambda x: x["so_ksi"] / x["so_nan_nhan"] * 100)
        .reindex([1, 2])
    )


def phan_tich_vi_tri_ngoi(
    df: pd.DataFrame, so_mau_toi_thieu: int | None = None,
    *, cau_hinh: CauHinh | None = None,
) -> dict[str, object]:
    """Tinh ty le theo tang, chenh lech sau-truoc va chuan hoa theo trong so chung.

    chi giu tang co it nhat so_mau_toi_thieu nan nhan o tung vi tri.
    so sanh tho va chuan hoa tren cung tap nan nhan thuoc cac tang duoc giu.

    Tham so:
        df: Bang ghep muc nan nhan.
        so_mau_toi_thieu: So nguoi toi thieu moi vi tri trong tang, mac dinh theo YAML.
        cau_hinh: Cau hinh phan tich.
    Tra ve:
        Cac bang tong the, phan tang, so sanh va so dem mau.
    Ngoai le:
        DuLieuError: Khi du lieu, nguong mau hoac mau giu lai khong hop le.
    """
    c = CauHinh() if cau_hinh is None else cau_hinh
    if so_mau_toi_thieu is None:
        so_mau_toi_thieu = c.lay("phan_tich.so_mau_toi_thieu")
    nam_dau = c.lay("phan_tich.nam_bat_dau")
    nam_cuoi = c.lay("phan_tich.nam_ket_thuc")
    if type(so_mau_toi_thieu) is not int or so_mau_toi_thieu < 1:
        raise DuLieuError("so_mau_toi_thieu phai la so nguyen duong")

    boi_canh = c.lay("phan_tich.vi_tri_ngoi.cot_boi_canh")
    mau = chuan_bi_mau_vi_tri_ngoi(df, cau_hinh=c)
    tong_the = _tinh_ty_le(mau)
    # Cac ma thieu/khong hop le cua bien kiem soat khong tao thanh tang.
    # Năm vẫn giới hạn kỳ nghiên cứu khi không phân tầng theo năm.
    giu = mau["collision_year"].isin(range(nam_dau, nam_cuoi + 1))
    if "age_band_of_casualty" in boi_canh:
        giu &= mau["age_band_of_casualty"].isin(c.lay("lam_sach.casualties.nhom_tuoi"))
    if "speed_limit" in boi_canh:
        toc_do = mau["speed_limit"]
        giu &= toc_do.gt(c.lay("phan_tich.toc_do_lon_hon")) & toc_do.lt(float("inf"))
    du_boi_canh = mau.loc[giu].copy()

    thong_ke = (
        du_boi_canh.groupby([*boi_canh, "car_passenger"], observed=True)["is_ksi"]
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
        "tong_the": tong_the.rename(index=c.lay("phan_tich.vi_tri_ngoi.ma_vi_tri")),
        "phan_tang": bang_tang.reset_index(),
        "so_sanh": so_sanh,
        "so_nan_nhan_eligible": len(mau),
        "so_nan_nhan_du_boi_canh": len(du_boi_canh),
        "so_nan_nhan_mau_chung": int(tong_tang.sum()),
        "so_tang_du_mau": len(bang_tang),
    }

"""==============================================================="""

""" 
Tích hợp Cluster Bootstrap dùng để đánh giá độ tin cậy của 
kết quả phân tích thống kê, thay vì chỉ đưa ra một con số duy nhất.
"""
def bootstrap_vi_tri_ngoi(
    df: pd.DataFrame,
    ket_qua: dict[str, object],
    so_lan: int,
    random_state: int,
    *, cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Tinh khoang tin cay 95% bang Cluster Bootstrap theo vu tai nan."""

    if type(so_lan) is not int or so_lan < 1:
        raise DuLieuError("So lan Bootstrap phai la so nguyen duong")

    if type(random_state) is not int or random_state < 0:
        raise DuLieuError("Random state phai la so nguyen khong am")

    c = CauHinh() if cau_hinh is None else cau_hinh
    boi_canh = c.lay("phan_tich.vi_tri_ngoi.cot_boi_canh")
    cot_doc = _cot_doc(c)
    kiem_tra_bang(df, ["collision_index", *cot_doc])

    nguon = df[
        ["collision_index", *cot_doc]
    ].reset_index(drop=True)

    mau = chuan_bi_mau_vi_tri_ngoi(nguon, cau_hinh=c)

    mau["collision_index"] = nguon.loc[
        mau.index, "collision_index"
    ]

    tang = ket_qua["phan_tang"]
    if list(tang.columns[:len(boi_canh)]) != boi_canh or set(tang.columns) & set(COT_BOI_CANH) != set(boi_canh):
        raise DuLieuError("Cau hinh phan tang khong khop ket qua")

    mau = mau.merge(
        tang[boi_canh].assign(
            ma_tang=np.arange(len(tang))
        ),
        on=boi_canh,
        how="inner",
        validate="many_to_one"
    )

    if len(mau) != ket_qua["so_nan_nhan_mau_chung"]:
        raise DuLieuError("Mau Bootstrap khong khop mau chung")

    if mau["collision_index"].isna().any():
        raise DuLieuError("Mau chung thieu ma vu tai nan")

    vu, danh_sach_vu = pd.factorize(
        mau["collision_index"]
    )

    so_vu = len(danh_sach_vu)

    o = (
        2 * mau["ma_tang"] + mau["car_passenger"] - 1
    ).to_numpy(dtype=int)

    ksi = mau["is_ksi"].to_numpy(dtype=int)

    trong_so = tang["trong_so"].to_numpy(dtype=float)

    rng = np.random.default_rng(random_state)

    chenh = []

    for _ in range(so_lan):
        lap = np.bincount(
            rng.integers(so_vu, size=so_vu),
            minlength=so_vu
        )[vu]

        dem = np.bincount(
            o,
            weights=lap,
            minlength=2 * len(tang)
        )

        if (dem == 0).any():
            continue

        nang = np.bincount(
            o,
            weights=lap * ksi,
            minlength=len(dem)
        )

        ty_le = (100 * nang / dem).reshape(-1, 2)

        chenh.append(
            trong_so @ (ty_le[:, 1] - ty_le[:, 0])
        )

    can = (
        np.percentile(chenh, [2.5, 97.5])
        if len(chenh) >= 2 and so_vu >= 2
        else [np.nan, np.nan]
    )

    return pd.DataFrame([{
        "chenh_chuan_hoa":
            ket_qua["so_sanh"].iloc[1]["chenh_lech_diem_phan_tram"],
        "can_duoi_95": can[0],
        "can_tren_95": can[1],
        "so_vu": so_vu,
        "so_lan_hop_le": len(chenh),
        "so_lan_thu": so_lan
    }])
