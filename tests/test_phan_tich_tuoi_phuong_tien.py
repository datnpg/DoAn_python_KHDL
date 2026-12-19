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


def test_bootstrap_theo_cum_va_tinh_tay():
    """Hai vu co du ba nhom; tat ca nan nhan trong vu duoc lay cung nhau."""
    import numpy as np
    from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
        bootstrap_tuoi_phuong_tien,
    )

    rows = []
    for vu, severity in [("A", 1), ("B", 3)]:
        for i, tuoi in enumerate([5, 10, 11]):
            # Vu A co 3 KSI, vu B chi nhom xe cu co KSI.
            rows.append(dict(collision_index=vu, casualty_reference=i + 1,
                             age_of_vehicle=tuoi, casualty_severity=1 if i == 2 else severity,
                             vehicle_type=9, age_band_of_casualty=6, speed_limit=30,
                             collision_year=2023, casualty_class=1))
    df = pd.DataFrame(rows)
    goc = df.copy(deep=True)
    kq = phan_tich_tuoi_phuong_tien(df, 1)
    k = bootstrap_tuoi_phuong_tien(df, kq, 100, 42)
    # Moi lan rut dung hai vu; tinh bang tay theo so lan rut vu A.
    rng = np.random.default_rng(42)
    ty_le_a = np.array([(rng.integers(2, size=2) == 0).mean() * 100
                        for _ in range(100)])
    mau_ky_vong = np.column_stack((ty_le_a, ty_le_a, np.full(100, 100.0)))
    duoi, tren = np.quantile(mau_ky_vong, [.025, .975], axis=0)
    np.testing.assert_allclose(k["ci_95_duoi_pct"], duoi)
    np.testing.assert_allclose(k["ci_95_tren_pct"], tren)
    np.testing.assert_allclose(k["ty_le_ksi_chuan_hoa_pct"], [50, 50, 100])
    delta = mau_ky_vong - mau_ky_vong[:, [0]]
    duoi, tren = np.quantile(delta, [.025, .975], axis=0)
    np.testing.assert_allclose(k["ci_delta_95_duoi_pp"], duoi)
    np.testing.assert_allclose(k["ci_delta_95_tren_pp"], tren)
    assert k["so_vu"].eq(2).all()
    assert k["so_lan_hop_le"].eq(100).all()
    pd.testing.assert_frame_equal(k, bootstrap_tuoi_phuong_tien(df, kq, 100, 42))
    pd.testing.assert_frame_equal(df, goc)


def test_bootstrap_giu_mau_chung(df_phan_tich):
    """Khong lay nhom thieu tuoi hoac tang khong du mau."""
    from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
        bootstrap_tuoi_phuong_tien,
    )

    bo_sung = df_phan_tich.iloc[[0, 1]].copy()
    bo_sung["collision_index"] = ["X", "Y"]
    bo_sung["age_of_vehicle"] = [-1, 5]
    bo_sung["speed_limit"] = [30, 80]
    df = pd.concat([df_phan_tich, bo_sung], ignore_index=True)
    kq = phan_tich_tuoi_phuong_tien(df, 2)
    bang = bootstrap_tuoi_phuong_tien(df, kq, 200, 42)
    assert bang["so_vu"].eq(32).all()
    assert bang["so_lan_hop_le"].between(2, 200).all()
    assert bang["so_lan_hop_le"].lt(200).all()
    assert bang["ty_le_ksi_chuan_hoa_pct"].tolist() == kq["so_sanh"]["ty_le_chuan_hoa"].tolist()


@pytest.mark.parametrize("so_lan,seed", [(1, 42), (0, 42), (True, 42), (10, -1), (10, True)])
def test_bootstrap_tham_so_sai(df_phan_tich, so_lan, seed):
    from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
        bootstrap_tuoi_phuong_tien,
    )

    kq = phan_tich_tuoi_phuong_tien(df_phan_tich, 2)
    with pytest.raises(DuLieuError):
        bootstrap_tuoi_phuong_tien(df_phan_tich, kq, so_lan, seed)


def test_bootstrap_sai_ket_qua(df_phan_tich):
    from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
        bootstrap_tuoi_phuong_tien,
    )

    kq = phan_tich_tuoi_phuong_tien(df_phan_tich, 2)
    kq["phan_tang"].loc[0, "ksi_nhom_1"] += 1
    with pytest.raises(DuLieuError, match="khong khop"):
        bootstrap_tuoi_phuong_tien(df_phan_tich, kq, 10, 42)


def test_bootstrap_mot_vu(df_phan_tich):
    from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
        bootstrap_tuoi_phuong_tien,
    )

    df = df_phan_tich.assign(collision_index="A", casualty_reference=range(1, 33))
    kq = phan_tich_tuoi_phuong_tien(df, 2)
    with pytest.raises(DuLieuError, match="hai vu"):
        bootstrap_tuoi_phuong_tien(df, kq, 10, 42)


def test_bootstrap_tuoi_xe_doi_cot_yaml(tmp_path, df_phan_tich):
    """Bỏ tốc độ phải gộp hai tầng cả khi lấy mẫu lại."""
    from pathlib import Path
    import yaml
    from src.tai_nan_giao_thong.cau_hinh import CauHinh
    from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import bootstrap_tuoi_phuong_tien

    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "cau_hinh.yaml").read_text(encoding="utf-8"))
    cfg["phan_tich"]["tuoi_phuong_tien"]["cot_boi_canh"] = ["collision_year"]
    p = tmp_path / "xe.yaml"
    p.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    c = CauHinh(p)
    df = df_phan_tich.drop(columns="speed_limit")
    kq = phan_tich_tuoi_phuong_tien(df, 2, cau_hinh=c)
    assert kq["so_tang_du_mau"] == 1
    assert "speed_limit" not in kq["phan_tang"]
    b = bootstrap_tuoi_phuong_tien(df, kq, 50, 42, cau_hinh=c)
    assert b["so_lan_hop_le"].min() >= 2
    assert b["ty_le_ksi_chuan_hoa_pct"].tolist() == pytest.approx(kq["so_sanh"]["ty_le_tho"].tolist())
