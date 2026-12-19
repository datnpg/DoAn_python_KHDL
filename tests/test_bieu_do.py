"""Kiem thu ve va xuat bieu do."""

from copy import deepcopy

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from PIL import Image

from src.tai_nan_giao_thong.bieu_do import (
    ve_bieu_do_cot,
    ve_so_sanh_ty_le_ksi,
    luu_bieu_do,
    xuat_bieu_do,
)
from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


@pytest.fixture
def df_truc_quan():
    return pd.DataFrame({
        "nhom_tuoi": ["0–5", "6–10", "11+"],
        "ty_le_tho": [10.0, 15.0, 20.0],
        "ty_le_chuan_hoa": [12.0, 14.0, 17.0]
    })


@pytest.fixture(autouse=True)
def dong_bieu_do():
    """Dong cac bieu do sau moi test."""
    yield
    plt.close("all")


# ==================================================
# 1. KIEM TRA VE BIEU DO COT
# ==================================================

def test_ve_bieu_do_cot(df_truc_quan):
    ban_sao = df_truc_quan.copy(deep=True)
    fig, ax = ve_bieu_do_cot(
        df_truc_quan,
        cot_nhom="nhom_tuoi",
        cot_gia_tri="ty_le_tho",
        tieu_de="Test",
        nhan_y="%"
    )

    assert [cot.get_height() for cot in ax.patches] == [10, 15, 20]
    assert ax.get_title() == "Test"
    assert ax.get_ylabel() == "%"
    assert [nhan.get_text() for nhan in ax.get_xticklabels()] == ["0–5", "6–10", "11+"]
    assert isinstance(fig, plt.Figure)
    assert isinstance(ax, plt.Axes)
    assert fig is ax.figure
    pd.testing.assert_frame_equal(df_truc_quan, ban_sao)


def test_ve_bieu_do_cot_chuoi_so_va_nan(df_truc_quan):
    df = df_truc_quan.assign(gia_tri=["-2.5", np.nan, "105"])
    ban_sao = df.copy(deep=True)
    _, ax = ve_bieu_do_cot(
        df, cot_nhom="nhom_tuoi", cot_gia_tri="gia_tri",
        tieu_de="Giá trị theo nhóm", nhan_y="Giá trị", gioi_han_y=(-10, 120),
    )

    np.testing.assert_allclose([cot.get_height() for cot in ax.patches], [-2.5, np.nan, 105])
    assert ax.get_ylim() == (-10, 120)
    pd.testing.assert_frame_equal(df, ban_sao)


@pytest.mark.parametrize("gia_tri", ["abc", np.inf, -np.inf])
def test_ve_bieu_do_cot_gia_tri_khong_hop_le(df_truc_quan, gia_tri):
    df = df_truc_quan.assign(gia_tri=[10, gia_tri, 20])
    with pytest.raises(DuLieuError, match="gia_tri"):
        ve_bieu_do_cot(df, cot_nhom="nhom_tuoi", cot_gia_tri="gia_tri", tieu_de="Test", nhan_y="%")


@pytest.mark.parametrize("cot", ["nhom_tuoi", "ty_le_tho"])
def test_ve_bieu_do_cot_thieu_cot(df_truc_quan, cot):
    with pytest.raises(DuLieuError):
        ve_bieu_do_cot(
            df_truc_quan.drop(columns=cot), cot_nhom="nhom_tuoi",
            cot_gia_tri="ty_le_tho", tieu_de="Test", nhan_y="%",
        )


def test_ve_bieu_do_cot_bang_rong(df_truc_quan):
    with pytest.raises(DuLieuError):
        ve_bieu_do_cot(
            df_truc_quan.iloc[:0], cot_nhom="nhom_tuoi",
            cot_gia_tri="ty_le_tho", tieu_de="Test", nhan_y="%",
        )


# ==================================================
# 2. KIEM TRA BIEU DO SO SANH TY LE KSI
# ==================================================

def test_ve_so_sanh_ty_le_ksi(df_truc_quan):
    _, ax = ve_so_sanh_ty_le_ksi(df_truc_quan)

    tho, chuan_hoa = ax.containers
    assert [cot.get_height() for cot in tho] == [10, 15, 20]
    assert [cot.get_height() for cot in chuan_hoa] == [12, 14, 17]
    assert [nhan.get_text() for nhan in ax.get_xticklabels()] == ["0–5", "6–10", "11+"]
    assert [nhan.get_text() for nhan in ax.get_legend().get_texts()] == [
        "Thô (mẫu chung)", "Chuẩn hóa theo tầng",
    ]
    for cot_tho, cot_chuan, x in zip(tho, chuan_hoa, ax.get_xticks(), strict=True):
        assert cot_tho.get_x() + cot_tho.get_width() / 2 < x
        assert x < cot_chuan.get_x() + cot_chuan.get_width() / 2


def test_ve_so_sanh_ty_le_ksi_ten_cot_va_gia_tri_bien():
    df = pd.DataFrame({"nhom": ["A", "B"], "tho": [0, 100], "chuan": [100, 0]})
    _, ax = ve_so_sanh_ty_le_ksi(df, cot_nhom="nhom", cot_tho="tho", cot_chuan_hoa="chuan")

    assert [nhan.get_text() for nhan in ax.get_xticklabels()] == ["A", "B"]
    assert [cot.get_height() for cot in ax.patches] == [0, 100, 100, 0]


def test_khong_thay_doi_du_lieu_goc(df_truc_quan):
    ban_sao = df_truc_quan.copy(deep=True)

    ve_so_sanh_ty_le_ksi(df_truc_quan)

    pd.testing.assert_frame_equal(df_truc_quan, ban_sao)


@pytest.mark.parametrize("cot", ["nhom_tuoi", "ty_le_tho", "ty_le_chuan_hoa"])
def test_thieu_cot(df_truc_quan, cot):
    df_thieu = df_truc_quan.drop(columns=cot)

    with pytest.raises(DuLieuError):
        ve_so_sanh_ty_le_ksi(df_thieu)


def test_bang_rong(df_truc_quan):
    df_rong = df_truc_quan.iloc[0:0]

    with pytest.raises(DuLieuError):
        ve_so_sanh_ty_le_ksi(df_rong)


@pytest.mark.parametrize("cot", ["ty_le_tho", "ty_le_chuan_hoa"])
@pytest.mark.parametrize("gia_tri", [None, -1, 101, np.inf, -np.inf, np.nan, "abc"])
def test_ty_le_khong_hop_le(df_truc_quan, cot, gia_tri):
    df_truc_quan[cot] = [gia_tri, 15, 20]

    with pytest.raises(DuLieuError, match=cot):
        ve_so_sanh_ty_le_ksi(df_truc_quan)


# ==================================================
# 3. KIEM TRA LUU BIEU DO
# ==================================================

def kiem_tra_anh_png(duong_dan):
    assert duong_dan.is_file()
    assert duong_dan.stat().st_size > 0
    with duong_dan.open("rb") as tep:
        assert tep.read(8) == b"\x89PNG\r\n\x1a\n"
    assert plt.imread(duong_dan).size > 0


def test_luu_bieu_do(df_truc_quan, tmp_path):
    fig, _ = ve_so_sanh_ty_le_ksi(df_truc_quan)

    duong_dan = tmp_path / "figures" / "test.png"

    ket_qua = luu_bieu_do(fig, duong_dan)

    assert ket_qua == duong_dan
    kiem_tra_anh_png(duong_dan)


@pytest.mark.parametrize(("duoi", "dau_hieu"), [("pdf", b"%PDF-"), ("svg", b"<svg")])
def test_luu_bieu_do_dinh_dang_khac(tmp_path, duoi, dau_hieu):
    fig, _ = plt.subplots()
    duong_dan = tmp_path / f"test.{duoi}"
    assert luu_bieu_do(fig, duong_dan) == duong_dan
    assert dau_hieu in duong_dan.read_bytes()[:512]


def test_luu_bieu_do_dpi_tuy_chinh(tmp_path):
    fig, _ = plt.subplots()
    duong_dan = luu_bieu_do(fig, tmp_path / "dpi.png", dpi=96)
    with Image.open(duong_dan) as anh:
        assert anh.info["dpi"] == pytest.approx((96, 96), abs=0.02)


def test_luu_bieu_do_sai_dinh_dang(df_truc_quan, tmp_path):
    fig, _ = ve_so_sanh_ty_le_ksi(df_truc_quan)

    duong_dan = tmp_path / "test.csv"

    with pytest.raises(DuLieuError, match="test.csv"):
        luu_bieu_do(fig, duong_dan)


def test_luu_bieu_do_duong_dan_bi_chan(tmp_path):
    fig, _ = plt.subplots()
    tep = tmp_path / "da_ton_tai"
    tep.touch()
    with pytest.raises(DuLieuError, match="anh.png") as loi:
        luu_bieu_do(fig, tep / "anh.png")
    assert isinstance(loi.value.__cause__, OSError)


def test_gioi_han_y_khong_hop_le(df_truc_quan):
    with pytest.raises(DuLieuError, match="gioi_han_y") as loi:
        ve_bieu_do_cot(df_truc_quan, cot_nhom="nhom_tuoi", cot_gia_tri="ty_le_tho",
                       tieu_de="Test", nhan_y="%", gioi_han_y=(0, np.inf))
    assert isinstance(loi.value.__cause__, ValueError)


@pytest.fixture
def ket_qua_phan_tich_mau(df_truc_quan):
    tuoi_xe = {
        "tong_the": pd.DataFrame({"nhom_tuoi": ["0–5", "6–10", "11+"], "ty_le_ksi": [11, 16, 21]}),
        "so_sanh": df_truc_quan,
        "chat_luong": pd.DataFrame({
            "trang_thai_tuoi": ["Có tuổi", "Thiếu tuổi"], "ty_le_ksi": [12, 19],
        }),
    }
    tuoi_xe["bootstrap"] = pd.DataFrame({
        "nhom_tuoi": ["0–5", "6–10", "11+"],
        "ty_le_ksi_chuan_hoa_pct": df_truc_quan["ty_le_chuan_hoa"],
        "ci_95_duoi_pct": [8, 12, 16],
        "ci_95_tren_pct": [14, 19, 25],
    })
    vi_tri = {
        "tong_the": pd.DataFrame({"ty_le_ksi": [18, 16]}, index=["Ngồi trước", "Ngồi sau"]),
        "so_sanh": pd.DataFrame({
            "ty_le_truoc": [17, 16], "ty_le_sau": [15, 14],
        }, index=["Thô", "Chuẩn hóa"]),
    }
    nhom_tuoi = ["0–15", "16–25", "26–45", "46–65", "66+"]
    tuoi_nan_nhan = {
        "bang_5_nhom": pd.DataFrame({"ty_le_ksi_pct": [10, 18, 14, 20, 26]}, index=nhom_tuoi),
        "bang_ket_qua_chinh": pd.DataFrame({
            "ty_le_ksi_tho_cung_mau_pct": [9, 17, 13, 19, 25],
            "ty_le_ksi_chuan_hoa_pct": [10, 16, 14, 18, 24],
        }, index=nhom_tuoi),
        "bang_nhay_cam_tong_quan": pd.DataFrame({"nguong_n": [5, 20], "ty_le_giu_mau_pct": [95, 80]}),
    }
    bootstrap = pd.DataFrame({
        "ty_le_ksi_chuan_hoa_pct": [10, 16, 14, 18, 24],
        "ci_95_duoi_pct": [8, 14, 12, 16, 22],
        "ci_95_tren_pct": [12, 18, 16, 20, 26],
    }, index=nhom_tuoi)
    return tuoi_xe, vi_tri, tuoi_nan_nhan, bootstrap


def test_xuat_bieu_do(ket_qua_phan_tich_mau, tmp_path, monkeypatch):
    cau_hinh = CauHinh()
    monkeypatch.setattr(cau_hinh, "duong_dan", {"hinh": tmp_path}.__getitem__)
    tuoi_xe, vi_tri, tuoi_nan_nhan, bootstrap = ket_qua_phan_tich_mau
    cac_ket_qua = (tuoi_xe, vi_tri, tuoi_nan_nhan)
    ban_sao = deepcopy(cac_ket_qua)
    bootstrap_goc = bootstrap.copy(deep=True)
    figure_truoc = plt.get_fignums()

    xuat_bieu_do(cau_hinh, tuoi_xe, vi_tri, tuoi_nan_nhan, bootstrap)

    assert plt.get_fignums() == figure_truoc
    mong_doi = {
        "tuoi_phuong_tien/tuoi_phuong_tien_01_ksi_tong_the.png",
        "tuoi_phuong_tien/tuoi_phuong_tien_02_ksi_tho_chuan_hoa.png",
        "tuoi_phuong_tien/tuoi_phuong_tien_03_ksi_theo_tinh_trang_tuoi.png",
        "tuoi_phuong_tien/tuoi_phuong_tien_04_khoang_tin_cay_bootstrap.png",
        "vi_tri_ngoi/vi_tri_ngoi_ty_le_ksi.png",
        "tuoi_nan_nhan/tuoi_nan_nhan_01_ksi_theo_5_nhom_tuoi.png",
        "tuoi_nan_nhan/tuoi_nan_nhan_02_ksi_tho_va_chuan_hoa.png",
        "tuoi_nan_nhan/tuoi_nan_nhan_03_do_nhay_theo_nguong.png",
        "tuoi_nan_nhan/tuoi_nan_nhan_04_khoang_tin_cay_bootstrap.png",
    }
    thuc_te = {tep.relative_to(tmp_path).as_posix() for tep in tmp_path.rglob("*") if tep.is_file()}
    assert thuc_te == mong_doi
    for ten in mong_doi:
        kiem_tra_anh_png(tmp_path / ten)

    for ket_qua, goc in zip(cac_ket_qua, ban_sao, strict=True):
        assert ket_qua.keys() == goc.keys()
        for ten, bang_goc in goc.items():
            pd.testing.assert_frame_equal(ket_qua[ten], bang_goc)
    pd.testing.assert_frame_equal(bootstrap, bootstrap_goc)
