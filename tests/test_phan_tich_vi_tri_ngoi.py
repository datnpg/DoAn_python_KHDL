
import pandas as pd
import pytest



"""========== Test phan tich ty le tu vong hoac thuong tich nghiem trong (KSI) theo vi tri ngoi =========="""
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import phan_tich_vi_tri_ngoi


def tao_mau():
    """Tao du lieu mau gom 10 hanh khach o hai muc gioi han toc do 30 va 60 mph."""
    # Tầng 30 mph: trước 1/2 KSI, sau 0/2.
    # Tầng 60 mph: trước 1/4 KSI, sau 2/2.
    return pd.DataFrame({
        "casualty_class": [2] * 10,
        "vehicle_type": [9] * 10,
        "car_passenger": [1, 1, 2, 2, 1, 1, 1, 1, 2, 2],
        "casualty_severity": [1, 3, 3, 3, 2, 3, 3, 3, 1, 2],
        "age_band_of_casualty": [6] * 10,
        "speed_limit": [30] * 4 + [60] * 6,
        "collision_year": [2024] * 10,
    })


def test_phan_tang():
    """Kiem tra so hanh khach, ty le KSI va chenh lech giua hai vi tri trong tung tang."""
    kq = phan_tich_vi_tri_ngoi(tao_mau(), 2)
    bang = kq["phan_tang"].sort_values("speed_limit")
    assert bang["n_truoc"].tolist() == [2, 4]
    assert bang["n_sau"].tolist() == [2, 2]
    assert bang["ty_le_truoc"].tolist() == [50, 25]
    assert bang["ty_le_sau"].tolist() == [0, 100]
    assert bang["chenh_lech_diem_phan_tram"].tolist() == [-50, 75]


def test_so_sanh_va_chuan_hoa():
    """Kiem tra ty le KSI tho, ty le chuan hoa, chenh lech sau chuan hoa va tong trong so."""
    kq = phan_tich_vi_tri_ngoi(tao_mau(), 2)
    bang = kq["so_sanh"]
    assert abs(bang.loc[0, "ty_le_truoc"] - 100 * 2 / 6) < 1e-9
    assert bang.loc[0, "ty_le_sau"] == 50
    assert bang.loc[1, "ty_le_truoc"] == 35
    assert bang.loc[1, "ty_le_sau"] == 60
    assert bang.loc[1, "chenh_lech_diem_phan_tram"] == 25
    assert abs(kq["phan_tang"]["trong_so"].sum() - 1) < 1e-9


def test_loai_nhom_khong_hop_le():
    """Kiem tra viec loai cac ban ghi co vi tri ngoi, vai tro hoac loai xe ngoai pham vi nghien cuu."""
    df = tao_mau()
    extra = pd.concat([df.iloc[[0]]] * 4, ignore_index=True)
    extra.loc[0, "car_passenger"] = 0
    extra.loc[1, "car_passenger"] = 9
    extra.loc[2, "casualty_class"] = 1
    extra.loc[3, "vehicle_type"] = 11
    kq = phan_tich_vi_tri_ngoi(pd.concat([df, extra]), 2)
    assert kq["so_nan_nhan_eligible"] == 10


def test_loai_tang_thieu_mau_va_dung_cung_mau():
    """Kiem tra mau chung con 10 hanh khach thuoc hai tang sau khi loai tang 70 mph thieu mau."""
    df = tao_mau()
    extra = df.iloc[[0]].copy()
    extra["speed_limit"] = 70
    kq = phan_tich_vi_tri_ngoi(pd.concat([df, extra]), 2)
    assert kq["so_nan_nhan_eligible"] == 11
    assert kq["so_nan_nhan_mau_chung"] == 10
    assert kq["so_tang_du_mau"] == 2


def test_bo_qua_boi_canh_thieu():
    """Kiem tra hanh khach thieu gioi han toc do van thuoc mau tong the nhung duoc loai khi phan tang."""
    df = tao_mau()
    extra = df.iloc[[0]].copy()
    extra["speed_limit"] = pd.NA
    kq = phan_tich_vi_tri_ngoi(pd.concat([df, extra]), 2)
    assert kq["so_nan_nhan_eligible"] == 11
    assert kq["so_nan_nhan_du_boi_canh"] == 10


def test_khong_sua_df_goc():
    """Xac nhan du lieu dau vao duoc giu nguyen sau khi phan tich."""
    df = tao_mau()
    ban_sao = df.copy(deep=True)
    phan_tich_vi_tri_ngoi(df, 2)
    pd.testing.assert_frame_equal(df, ban_sao)


def test_thieu_cot():
    """Kieu tra ham phat sinh DuLieuError khi thieu cot speed_limit."""
    with pytest.raises(DuLieuError):
        phan_tich_vi_tri_ngoi(tao_mau().drop(columns="speed_limit"), 2)


def test_khong_co_tang_du_mau():
    """Kiem tra ham phat sinh DuLieuError khi moi tang deu thieu mau o it nhat mot vi tri."""
    with pytest.raises(DuLieuError):
        phan_tich_vi_tri_ngoi(tao_mau(), 3)


def test_nguong_khong_hop_le():
    """Kiem tra ham phat sinh ValueError khi nguong so mau toi thieu bang 0."""
    with pytest.raises(ValueError):
        phan_tich_vi_tri_ngoi(tao_mau(), 0)