import pandas as pd
import pytest
# Import các hàm cần kiểm tra từ module tai_nan_giao_thong.tien_ich 
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.tien_ich import (
    kiem_tra_bang,
    xu_ly_ma_thieu,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_khoa,
    chuan_hoa_ngay,
    chuan_hoa_gio,
    chuan_hoa_danh_muc,
)
# Kiểm thử cấu trúc Bảng 
def test_kiem_tra_bang_hop_le():
    df = pd.DataFrame({
        "id": [1, 2]
    })

    assert kiem_tra_bang(df, ["id"]) is None


def test_kiem_tra_bang_rong():
    df = pd.DataFrame()

    with pytest.raises(DuLieuError):
        kiem_tra_bang(df, ["id"])


def test_kiem_tra_bang_thieu_cot():
    df = pd.DataFrame({
        "id": [1]
    })

    with pytest.raises(DuLieuError):
        kiem_tra_bang(df, ["id", "date"])

# kiểm thử mã xử lý thiếu

def test_xu_ly_ma_thieu():
    s = pd.Series([
        30, -1, "-1", " -1 ", 50
    ])

    ket_qua = xu_ly_ma_thieu(s, [-1])

    assert ket_qua.isna().tolist() == [
        False, True, True, True, False
    ]

    assert ket_qua.iloc[0] == 30
    assert ket_qua.iloc[4] == 50

# kiểm thử mã định danh 

def test_chuan_hoa_ma_dinh_danh():
    s = pd.Series([
        " 00123 ",
        "",
        "202417H105824"
    ])

    ket_qua = chuan_hoa_ma_dinh_danh(
        s,
        [""]
    )

    mong_doi = pd.Series(
        ["00123", pd.NA, "202417H105824"],
        dtype="string"
    )

    pd.testing.assert_series_equal(
        ket_qua,
        mong_doi
    )

# kiểm thử chuyển số nguyên

def test_chuyen_so_nguyen_hop_le():
    s = pd.Series(["30", 40.0, pd.NA])

    mong_doi = pd.Series(
        [30, 40, pd.NA],
        dtype="Int64"
    )

    pd.testing.assert_series_equal(
        chuyen_so_nguyen(s),
        mong_doi
    )


@pytest.mark.parametrize(
    "gia_tri",
    ["abc", 2.5, "30.2"]
)
def test_chuyen_so_nguyen_khong_hop_le(gia_tri):
    s = pd.Series([gia_tri])

    with pytest.raises(DuLieuError):
        chuyen_so_nguyen(s)

# kiểm thử khóa 

def test_kiem_tra_khoa_hop_le():
    df = pd.DataFrame({
        "id": ["A", "B"]
    })

    assert kiem_tra_khoa(df, ["id"]) is None


def test_kiem_tra_khoa_ghep():
    df = pd.DataFrame({
        "id": ["A", "A"],
        "vehicle": [1, 2]
    })

    kiem_tra_khoa(df, ["id", "vehicle"])


@pytest.mark.parametrize(
    "du_lieu",
    [
        ["A", "A"],
        ["A", pd.NA]
    ]
)
def test_kiem_tra_khoa_khong_hop_le(du_lieu):
    df = pd.DataFrame({"id": du_lieu})

    with pytest.raises(DuLieuError):
        kiem_tra_khoa(df, ["id"])

# kiểm thử ngày giờ 

def test_chuan_hoa_ngay():
    s = pd.Series(["29/02/2024"])

    ket_qua = chuan_hoa_ngay(
        s,
        "%d/%m/%Y"
    )

    assert ket_qua.iloc[0] == pd.Timestamp(
        "2024-02-29"
    )


def test_chuan_hoa_ngay_sai():
    s = pd.Series(["29/02/2023"])

    with pytest.raises(DuLieuError):
        chuan_hoa_ngay(s, "%d/%m/%Y")


def test_chuan_hoa_gio():
    s = pd.Series(["7:05", "23:59"])

    ket_qua = chuan_hoa_gio(s, "%H:%M")

    assert ket_qua.tolist() == [
        "07:05",
        "23:59"
    ]


@pytest.mark.parametrize(
    "gio",
    ["25:00", "12:75"]
)
def test_chuan_hoa_gio_sai(gio):
    with pytest.raises(DuLieuError):
        chuan_hoa_gio(
            pd.Series([gio]),
            "%H:%M"
        )

# kiểm thử danh mục 

def test_chuan_hoa_danh_muc():
    s = pd.Series([1, 2])
    bang_ma = {1: "A", 2: "B"}

    ket_qua = chuan_hoa_danh_muc(
        s,
        bang_ma
    )

    assert ket_qua.tolist() == ["A", "B"]
    assert str(ket_qua.dtype) == "category"


def test_chuan_hoa_danh_muc_sai():
    s = pd.Series([1, 99])

    with pytest.raises(DuLieuError):
        chuan_hoa_danh_muc(
            s,
            {1: "A"}
        )


