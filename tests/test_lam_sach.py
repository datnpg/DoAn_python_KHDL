
import pandas as pd
import pytest

from unittest.mock import patch

from src.tai_nan_giao_thong.lam_sach import lam_sach
from src.tai_nan_giao_thong.cau_hinh import CauHinh

from src.tai_nan_giao_thong.lam_sach import nhan_dien_bang
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


def test_nhan_dien_collisions():
    """Kiem tra nhan dien bang Collisions."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "collision_severity": [2],
        "speed_limit": [30],
    })

    assert nhan_dien_bang(df) == "collisions"


def test_nhan_dien_vehicles():
    """Kiem tra nhan dien bang Vehicles."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "vehicle_reference": [1],
        "vehicle_type": [9],
        "age_of_vehicle": [5],
    })

    assert nhan_dien_bang(df) == "vehicles"


def test_nhan_dien_casualties():
    """Kiem tra nhan dien bang Casualties."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "vehicle_reference": [1],
        "casualty_reference": [1],
        "casualty_severity": [2],
    })

    assert nhan_dien_bang(df) == "casualties"


def test_nhan_dien_bang_rong():
    """Kiem tra ngoai le khi bang rong."""
    df = pd.DataFrame()

    with pytest.raises(DuLieuError):
        nhan_dien_bang(df)


def test_nhan_dien_bang_khong_hop_le():
    """Kiem tra bang khong co du cot dac trung."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "cot_khong_hop_le": [1],
    })

    with pytest.raises(DuLieuError):
        nhan_dien_bang(df)


@pytest.mark.parametrize("du_lieu", [
    None,
    [],
    {},
    "collisions",
    123,
])
def test_nhan_dien_sai_kieu_du_lieu(du_lieu):
    """Kiem tra dau vao khong phai DataFrame."""
    with pytest.raises(DuLieuError):
        nhan_dien_bang(du_lieu)


def test_nhan_dien_trung_nhieu_bang():
    """Kiem tra bang chua cot dac trung cua nhieu loai."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "collision_severity": [2],
        "speed_limit": [30],
        "vehicle_reference": [1],
        "vehicle_type": [9],
        "age_of_vehicle": [5],
        "casualty_reference": [1],
        "casualty_severity": [2],
    })

    with pytest.raises(DuLieuError):
        nhan_dien_bang(df)


def test_nhan_dien_khong_thay_doi_du_lieu():
    """Dam bao ham khong thay doi DataFrame dau vao."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "vehicle_reference": [1],
        "vehicle_type": [9],
        "age_of_vehicle": [5],
    })

    df_goc = df.copy(deep=True)

    nhan_dien_bang(df)

    pd.testing.assert_frame_equal(df, df_goc)

@pytest.mark.parametrize("ten_lop, du_lieu", [
    (
        "BoLamSachCollisions",
        {
            "collision_index": ["2021010288881"],
            "collision_severity": [2],
            "speed_limit": [30],
        },
    ),
    (
        "BoLamSachVehicle",
        {
            "collision_index": ["2021010288881"],
            "vehicle_reference": [1],
            "vehicle_type": [9],
            "age_of_vehicle": [5],
        },
    ),
    (
        "BoLamSachCasualty",
        {
            "collision_index": ["2021010288881"],
            "vehicle_reference": [1],
            "casualty_reference": [1],
            "casualty_severity": [2],
        },
    ),
])
def test_lam_sach_goi_dung_lop(ten_lop, du_lieu):
    """Kiem tra ham lam sach tu dong goi dung lop OOP."""
    df = pd.DataFrame(du_lieu)
    df_goc = df.copy(deep=True)
    df_clean = df.copy(deep=True)
    cau_hinh = CauHinh()

    duong_dan = (
        "src.tai_nan_giao_thong.lam_sach." + ten_lop
    )

    with (
        patch(duong_dan) as lop_lam_sach,
        patch("src.tai_nan_giao_thong.lam_sach.CauHinh", return_value=cau_hinh),
    ):
        doi_tuong = lop_lam_sach.return_value
        doi_tuong.lam_sach.return_value = df_clean

        ket_qua = lam_sach(df)

        lop_lam_sach.assert_called_once_with(cau_hinh)
        doi_tuong.lam_sach.assert_called_once()
        assert doi_tuong.lam_sach.call_args.args[0] is df
        assert ket_qua is df_clean

    pd.testing.assert_frame_equal(df, df_goc)


def test_lam_sach_bang_rong():
    """Kiem tra lam sach bang rong."""
    with pytest.raises(DuLieuError):
        lam_sach(pd.DataFrame())


def test_lam_sach_bang_khong_nhan_dien():
    """Kiem tra lam sach bang khong nhan dien duoc."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
    })

    with pytest.raises(DuLieuError):
        lam_sach(df)


def test_lam_sach_sai_kieu_du_lieu():
    """Kiem tra dau vao khong phai DataFrame."""
    with pytest.raises(DuLieuError):
        lam_sach(None)


def test_lam_sach_truyen_ngoai_le():
    """Kiem tra ngoai le tu lop lam sach duoc truyen ra."""
    df = pd.DataFrame({
        "collision_index": ["2021010288881"],
        "collision_severity": [2],
        "speed_limit": [30],
    })

    with patch(
        "src.tai_nan_giao_thong.lam_sach.BoLamSachCollisions"
    ) as lop_lam_sach:
        lop_lam_sach.return_value.lam_sach.side_effect = (
            DuLieuError("Du lieu khong hop le")
        )

        with pytest.raises(DuLieuError):
            lam_sach(df)
