"""Kiem thu phan tich tuoi phuong tien va chuan hoa ty le KSI."""

import pandas as pd
import pytest

from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
    phan_tich_tuoi_phuong_tien
)


# ==================================================
# DU LIEU MAU
# ==================================================

@pytest.fixture
def df_phan_tich():
    """Tao 32 ban ghi nan nhan thuoc 2 tang va 3 nhom tuoi."""
    du_lieu = []

    # Moi cap gom (so nan nhan, so nan nhan KSI).
    for toc_do, danh_sach in [
        (30, [(10, 1), (4, 1), (2, 1)]),
        (60, [(2, 1), (4, 2), (10, 8)])
    ]:
        for tuoi, (so_nan_nhan, so_ksi) in zip(
            [5, 10, 11],
            danh_sach
        ):
            for i in range(so_nan_nhan):
                du_lieu.append({
                    "collision_index": str(len(du_lieu)),
                    "casualty_reference": 1,
                    "age_of_vehicle": tuoi,
                    "casualty_severity": 1 if i < so_ksi else 3,
                    "vehicle_type": 9,
                    "age_band_of_casualty": 6,
                    "speed_limit": toc_do,
                    "collision_year": 2023,
                    "casualty_class": 1
                })

    return pd.DataFrame(du_lieu)


# ==================================================
# 1. KIEM TRA TINH TOAN VA CHUAN HOA TY LE KSI
# ==================================================

def test_chuan_hoa_ty_le_ksi(df_phan_tich):
    ket_qua = phan_tich_tuoi_phuong_tien(
        df_phan_tich,
        so_mau_toi_thieu=2
    )

    assert ket_qua["so_tang_du_mau"] == 2
    assert ket_qua["so_nan_nhan_mau_chung"] == 32
    assert ket_qua["phan_tang"]["trong_so"].sum() == pytest.approx(1.0)

    so_sanh = ket_qua["so_sanh"]

    assert so_sanh["ty_le_tho"].iloc[0] == pytest.approx(100 * 2 / 12)
    assert so_sanh["ty_le_chuan_hoa"].iloc[0] == pytest.approx(30)
    assert so_sanh["ty_le_chuan_hoa"].iloc[2] == pytest.approx(65)


# ==================================================
# 2. KIEM TRA LOC MAU PHAN TICH
# ==================================================

def test_loc_mau_phan_tich(df_phan_tich):
    df_bo_sung = df_phan_tich.iloc[:3].copy()

    df_bo_sung["collision_index"] = ["a", "b", "c"]
    df_bo_sung["age_of_vehicle"] = [-1, 2023, None]

    df = pd.concat(
        [df_phan_tich, df_bo_sung],
        ignore_index=True
    )

    ket_qua = phan_tich_tuoi_phuong_tien(
        df,
        so_mau_toi_thieu=2
    )

    assert ket_qua["so_nan_nhan_du_tuoi"] == 32
    assert ket_qua["chat_luong"]["so_nan_nhan"].iloc[1] == 3


def test_khong_du_tang(df_phan_tich):
    with pytest.raises(DuLieuError):
        phan_tich_tuoi_phuong_tien(
            df_phan_tich,
            so_mau_toi_thieu=100
        )


def test_trung_khoa_nan_nhan(df_phan_tich):
    df_trung = pd.concat(
        [df_phan_tich, df_phan_tich],
        ignore_index=True
    )

    with pytest.raises(DuLieuError):
        phan_tich_tuoi_phuong_tien(
            df_trung,
            so_mau_toi_thieu=2
        )


# ==================================================
# 3. KIEM TRA BAO TOAN DU LIEU GOC
# ==================================================

def test_khong_thay_doi_du_lieu_goc(df_phan_tich):
    ban_sao = df_phan_tich.copy(deep=True)

    phan_tich_tuoi_phuong_tien(
        df_phan_tich,
        so_mau_toi_thieu=2
    )

    pd.testing.assert_frame_equal(df_phan_tich, ban_sao)


# ==================================================
# 4. KIEM TRA THAM SO DAU VAO
# ==================================================

@pytest.mark.parametrize("so_mau", [
    0,
    -1,
    True,
    1.5
])
def test_so_mau_toi_thieu_khong_hop_le(df_phan_tich, so_mau):
    with pytest.raises(DuLieuError, match="so_mau_toi_thieu"):
        phan_tich_tuoi_phuong_tien(
            df_phan_tich,
            so_mau_toi_thieu=so_mau
        )
