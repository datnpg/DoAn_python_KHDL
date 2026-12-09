"""Kiểm thử phân tích tỷ lệ KSI theo nhóm tuổi nạn nhân."""

import pandas as pd
import pytest

from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.phan_tich_do_tuoi import (
    chuan_bi_mau_do_tuoi, phan_tich_do_tuoi,
)


@pytest.fixture
def df_mau():
    """Tạo dữ liệu có 4 cụm, 2 tầng bối cảnh và đủ 5 nhóm tuổi."""
    rows = []
    nhom_ma = [2, 4, 6, 8, 10]
    tuoi = [8, 18, 30, 50, 70]
    n_moi_cum = [[2, 2, 2, 2, 2], [4, 2, 1, 2, 4]]
    ksi_tong = [[0, 2, 4, 6, 8], [16, 6, 2, 2, 0]]

    for cum in range(4):
        ref = 0
        for tang, (lop, toc_do, nam) in enumerate([(1, 30, 2023), (2, 60, 2024)]):
            for j, (ma, tuoi_that) in enumerate(zip(nhom_ma, tuoi)):
                n = n_moi_cum[tang][j]
                tong_ksi = ksi_tong[tang][j]
                bat_dau = cum * n
                so_ksi = max(0, min(n, tong_ksi - bat_dau))
                for i in range(n):
                    ref += 1
                    rows.append({
                        "collision_index": f"C{cum}",
                        "casualty_reference": ref,
                        "age_of_casualty": tuoi_that,
                        "age_band_of_casualty": ma,
                        "casualty_severity": 1 if i < so_ksi else 3,
                        "casualty_class": lop,
                        "speed_limit": toc_do,
                        "collision_year": nam,
                        "casualty_injury_based": int(i % 2 == 0),
                        "collision_injury_based": 0,
                        "police_force": 1,
                    })
    return pd.DataFrame(rows)


def test_chuan_bi_mau_va_tao_ksi(df_mau):
    mau = chuan_bi_mau_do_tuoi(df_mau)
    assert len(mau) == len(df_mau)
    assert mau["is_ksi"].isin([0, 1]).all()
    assert mau["nhom_tuoi"].notna().all()
    assert mau["casualty_injury_based"].equals(df_mau["casualty_injury_based"])
    assert mau["nhom_tuoi"].cat.categories.tolist() == ["0–15", "16–25", "26–45", "46–65", "66+"]


def test_loai_tuoi_khong_hop_le_severity_va_nam(df_mau):
    them = df_mau.iloc[:3].copy()
    them["collision_index"] = ["X", "Y", "Z"]
    them["casualty_reference"] = 1
    them.loc[them.index[0], "age_of_casualty"] = 130
    them.loc[them.index[1], "casualty_severity"] = 9
    them.loc[them.index[2], "collision_year"] = 2020
    mau = chuan_bi_mau_do_tuoi(pd.concat([df_mau, them], ignore_index=True))
    assert len(mau) == len(df_mau)


def test_thieu_cot_va_khoa_khong_hop_le(df_mau):
    with pytest.raises(DuLieuError):
        chuan_bi_mau_do_tuoi(df_mau.drop(columns="speed_limit"))
    trung = pd.concat([df_mau, df_mau.iloc[[0]]], ignore_index=True)
    with pytest.raises(DuLieuError):
        chuan_bi_mau_do_tuoi(trung)


def test_loai_tuoi_thieu(df_mau):
    them = df_mau.iloc[[0]].copy()
    them["collision_index"] = "MISSING_AGE"
    them["casualty_reference"] = 1
    them["age_of_casualty"] = -1
    mau = chuan_bi_mau_do_tuoi(pd.concat([df_mau, them], ignore_index=True))
    assert len(mau) == len(df_mau)


def test_khong_sua_du_lieu_goc(df_mau):
    goc = df_mau.copy(deep=True)
    chuan_bi_mau_do_tuoi(df_mau)
    pd.testing.assert_frame_equal(df_mau, goc)


def test_bang_thong_ke_va_chuan_hoa(df_mau):
    kq = phan_tich_do_tuoi(
        df_mau, nguong_chinh=2, nguong_nhay_cam=(1, 2, 5, 10),
        so_lan_bootstrap=100, random_state=42,
    )
    assert kq["bang_11_nhom"]["so_nan_nhan"].sum() == len(df_mau)
    assert kq["bang_5_nhom"]["so_nan_nhan"].sum() == len(df_mau)
    assert kq["so_tang_giu"] == 2
    assert kq["so_nan_nhan_giu"] == kq["df_chuan_hoa"].shape[0]
    assert kq["bang_trong_so_chinh"]["trong_so"].sum() == pytest.approx(1)
    bang = kq["bang_ket_qua_chinh"]
    assert bang.loc["0–15", "ty_le_ksi_chuan_hoa_pct"] == pytest.approx(56.521739)
    assert bang.loc["66+", "ty_le_ksi_chuan_hoa_pct"] == pytest.approx(43.478261)
    assert bang.loc["26–45", "delta_chuan_hoa_pp"] == pytest.approx(0)


def test_ty_le_giu_mau_tinh_tren_mau_ban_dau(df_mau):
    them = df_mau.iloc[[0]].copy()
    them["collision_index"] = "MISSING_CONTEXT"
    them["casualty_reference"] = 1
    them["speed_limit"] = pd.NA
    df = pd.concat([df_mau, them], ignore_index=True)
    kq = phan_tich_do_tuoi(
        df, nguong_chinh=2, so_lan_bootstrap=20, random_state=3
    )
    assert len(kq["df_mau"]) == len(df)
    assert kq["so_nan_nhan_giu"] == len(df_mau)
    assert kq["ty_le_giu_mau_pct"] == pytest.approx(100 * len(df_mau) / len(df))


def test_do_nhay_nguong(df_mau):
    kq = phan_tich_do_tuoi(
        df_mau, nguong_chinh=2, nguong_nhay_cam=(1, 5, 10),
        so_lan_bootstrap=20, random_state=1,
    )
    bang = kq["bang_nhay_cam_tong_quan"].set_index("nguong_n")
    assert bang.loc[1, "so_tang_giu"] == 2
    assert bang.loc[5, "so_tang_giu"] == 1
    assert bang.loc[10, "so_tang_giu"] == 0


def test_cluster_bootstrap_tai_lap_va_khoang_tin_cay(df_mau):
    a = phan_tich_do_tuoi(
        df_mau, nguong_chinh=2, so_lan_bootstrap=100, random_state=2026
    )
    b = phan_tich_do_tuoi(
        df_mau, nguong_chinh=2, so_lan_bootstrap=100, random_state=2026
    )
    pd.testing.assert_frame_equal(a["bang_bootstrap"], b["bang_bootstrap"])
    ci = a["bang_bootstrap"]
    assert (ci["ci_95_duoi_pct"] <= ci["ci_95_tren_pct"]).all()
    assert (ci["ci_delta_duoi_pp"] <= ci["ci_delta_tren_pp"]).all()
    assert a["so_lan_bootstrap_hop_le"] == 100


@pytest.mark.parametrize("kwargs", [
    {"nguong_chinh": 0}, {"nguong_chinh": True},
    {"so_lan_bootstrap": 0}, {"so_lan_bootstrap": 1.5},
    {"nguong_nhay_cam": (1, 0, 5)},
])
def test_tham_so_khong_hop_le(df_mau, kwargs):
    with pytest.raises(ValueError):
        phan_tich_do_tuoi(df_mau, **kwargs)
