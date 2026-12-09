"""Kiểm thử phân tích tỷ lệ KSI theo nhóm tuổi nạn nhân."""

from pathlib import Path

import pandas as pd
import pytest
import yaml

from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.phan_tich_do_tuoi import (
    chuan_bi_mau_do_tuoi, phan_tich_do_tuoi,
)


# 1. DU LIEU KIEM THU

@pytest.fixture
def df_mau():
    """Tạo dữ liệu gồm 4 cụm, 2 tầng và 5 nhóm tuổi."""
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
                so_ksi = max(0, min(n, ksi_tong[tang][j] - cum * n))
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


@pytest.fixture
def cau_hinh_mau(tmp_path):
    root = Path(__file__).resolve().parents[1]
    du_lieu = yaml.safe_load(
        (root / "cau_hinh.yaml").read_text(encoding="utf-8")
    )
    du_lieu["phan_tich"]["tuoi_nan_nhan"].update(
        nguong_chinh=2,
        nguong_do_nhay=[1, 5, 10],
        so_lan_bootstrap=20,
        random_state=42,
        nhom_tham_chieu="16–25",
    )
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(du_lieu, allow_unicode=True), encoding="utf-8")
    return CauHinh(tep)


# 2. KIEM THU CHUAN BI MAU

def test_chuan_bi_mau_va_tao_ksi(df_mau):
    mau = chuan_bi_mau_do_tuoi(df_mau)

    assert len(mau) == len(df_mau)
    assert mau["is_ksi"].eq(df_mau["casualty_severity"].isin([1, 2])).all()
    assert mau["nhom_tuoi"].notna().all()
    assert mau["casualty_injury_based"].equals(df_mau["casualty_injury_based"])
    assert mau["nhom_tuoi"].cat.categories.tolist() == [
        "0–15", "16–25", "26–45", "46–65", "66+"
    ]


@pytest.mark.parametrize("cot, gia_tri", [
    ("age_of_casualty", 130),
    ("age_of_casualty", -1),
    ("age_of_casualty", pd.NA),
    ("age_of_casualty", 8.5),
    ("age_band_of_casualty", 11),
    ("age_band_of_casualty", 99),
    ("casualty_severity", 9),
    ("collision_year", 2020),
    ("collision_year", 2026),
])
def test_loai_du_lieu_khong_hop_le(df_mau, cot, gia_tri):
    them = df_mau.iloc[[0]].copy()
    them["collision_index"] = "INVALID"
    them[cot] = gia_tri

    mau = chuan_bi_mau_do_tuoi(
        pd.concat([df_mau, them], ignore_index=True)
    )

    assert len(mau) == len(df_mau)
    assert "INVALID" not in mau["collision_index"].values


def test_thieu_cot_va_khoa_khong_hop_le(df_mau):
    with pytest.raises(DuLieuError):
        chuan_bi_mau_do_tuoi(df_mau.drop(columns="speed_limit"))

    trung = pd.concat([df_mau, df_mau.iloc[[0]]], ignore_index=True)
    with pytest.raises(DuLieuError):
        chuan_bi_mau_do_tuoi(trung)

    thieu = df_mau.copy()
    thieu.loc[0, "collision_index"] = pd.NA
    with pytest.raises(DuLieuError):
        chuan_bi_mau_do_tuoi(thieu)


def test_khong_sua_du_lieu_goc(df_mau):
    goc = df_mau.copy(deep=True)
    phan_tich_do_tuoi(df_mau, nguong_chinh=2, so_lan_bootstrap=10)
    pd.testing.assert_frame_equal(df_mau, goc)


# 3. KIEM THU THONG KE VA CHUAN HOA

def test_bang_thong_ke_va_chuan_hoa(df_mau):
    kq = phan_tich_do_tuoi(
        df_mau, nguong_chinh=2, nguong_nhay_cam=(1, 2, 5, 10),
        so_lan_bootstrap=20, random_state=42,
    )

    for ten in ["bang_11_nhom", "bang_5_nhom"]:
        assert kq[ten]["so_nan_nhan"].sum() == len(df_mau)
        assert kq[ten]["so_ksi"].sum() == df_mau["casualty_severity"].isin([1, 2]).sum()

    assert kq["so_tang_giu"] == 2
    assert kq["so_nan_nhan_giu"] == len(df_mau)
    assert kq["so_nan_nhan_giu"] == len(kq["df_chuan_hoa"])
    assert kq["bang_trong_so_chinh"]["trong_so"].sum() == pytest.approx(1)

    bang = kq["bang_ket_qua_chinh"]
    assert bang.loc["0–15", "ty_le_ksi_chuan_hoa_pct"] == pytest.approx(56.521739)
    assert bang.loc["66+", "ty_le_ksi_chuan_hoa_pct"] == pytest.approx(43.478261)
    assert bang.loc["26–45", "delta_chuan_hoa_pp"] == pytest.approx(0)
    assert bang["ty_le_ksi_chuan_hoa_pct"].between(0, 100).all()


def test_ty_le_giu_mau(df_mau):
    them = df_mau.iloc[[0]].copy()
    them["collision_index"] = "MISSING_CONTEXT"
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


def test_khong_co_tang_du_mau(df_mau):
    with pytest.raises(DuLieuError):
        phan_tich_do_tuoi(df_mau, nguong_chinh=100)


# 4. KIEM THU CLUSTER BOOTSTRAP

def test_cluster_bootstrap(df_mau):
    kwargs = dict(nguong_chinh=2, so_lan_bootstrap=100, random_state=2026)
    a = phan_tich_do_tuoi(df_mau, **kwargs)
    b = phan_tich_do_tuoi(df_mau, **kwargs)

    pd.testing.assert_frame_equal(a["bang_bootstrap"], b["bang_bootstrap"])

    ci = a["bang_bootstrap"]
    for duoi, tren in [
        ("ci_95_duoi_pct", "ci_95_tren_pct"),
        ("ci_delta_duoi_pp", "ci_delta_tren_pp"),
        ("ci_thay_doi_duoi_pp", "ci_thay_doi_tren_pp"),
    ]:
        assert ci[duoi].le(ci[tren]).all()

    assert ci["ci_95_duoi_pct"].between(0, 100).all()
    assert ci["ci_95_tren_pct"].between(0, 100).all()
    assert a["so_lan_bootstrap_hop_le"] == 100


# 5. KIEM THU TICH HOP YAML

def test_phan_tich_doc_yaml(df_mau, cau_hinh_mau):
    kq = phan_tich_do_tuoi(df_mau, cau_hinh=cau_hinh_mau)
    bang = kq["bang_ket_qua_chinh"]

    assert kq["so_tang_giu"] == 2
    assert kq["so_lan_bootstrap_hop_le"] == 20
    assert kq["bang_nhay_cam_tong_quan"]["nguong_n"].tolist() == [1, 5, 10, 2]
    assert bang.loc["16–25", "delta_tho_pp"] == pytest.approx(0)
    assert bang.loc["16–25", "delta_chuan_hoa_pp"] == pytest.approx(0)


def test_uu_tien_tham_so_truc_tiep(df_mau, cau_hinh_mau):
    kq = phan_tich_do_tuoi(
        df_mau, nguong_chinh=5, so_lan_bootstrap=10,
        cau_hinh=cau_hinh_mau,
    )
    assert kq["so_tang_giu"] == 1
    assert kq["so_lan_bootstrap_hop_le"] == 10


def test_yaml_nhat_quan_tham_so_truc_tiep(df_mau, cau_hinh_mau):
    a = phan_tich_do_tuoi(df_mau, cau_hinh=cau_hinh_mau)
    b = phan_tich_do_tuoi(
        df_mau, nguong_chinh=2, nguong_nhay_cam=(1, 5, 10),
        so_lan_bootstrap=20, random_state=42, cau_hinh=cau_hinh_mau,
    )

    assert a.keys() == b.keys()

    for khoa in a:
        if isinstance(a[khoa], pd.DataFrame):
            pd.testing.assert_frame_equal(a[khoa], b[khoa])
        else:
            assert a[khoa] == b[khoa]


# 6. KIEM THU THAM SO

@pytest.mark.parametrize("kwargs", [
    {"nguong_chinh": 0},
    {"nguong_chinh": True},
    {"so_lan_bootstrap": 0},
    {"so_lan_bootstrap": 1.5},
    {"nguong_nhay_cam": (1, 0, 5)},
    {"nguong_nhay_cam": []},
    {"random_state": -1},
    {"random_state": True},
])
def test_tham_so_khong_hop_le(df_mau, kwargs):
    with pytest.raises(ValueError):
        phan_tich_do_tuoi(df_mau, **kwargs)