import pandas as pd
import pytest

from src.tai_nan_giao_thong.lam_sach_casualties import (
    CASUALTY_12_COLS,
    COT_MA_THIEU_CASUALTY,
    chon_12_thuoc_tinh_casualty,
    chuan_hoa_khoa_casualty,
    chuan_hoa_phan_loai_casualty,
    kiem_tra_mien_thuong_tich_casualty,
    kiem_tra_nhat_quan_casualty,
    lam_sach_casualties,
    xu_ly_thieu_casualty,
)
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


def tao_du_lieu_mau() -> pd.DataFrame:
    """Tạo DataFrame mẫu mô phỏng đúng 24 cột của STATS19 Casualties."""
    return pd.DataFrame(
        {
            "collision_index": ["2021010288881", "2022522205219", "2024547604624"],
            "collision_year": [2021, 2022, 2024],
            "collision_ref_no": ["010288881", "522205219", "547604624"],
            "vehicle_reference": [1, 2, 2],
            "casualty_reference": [1, 1, 1],
            "casualty_class": [3, 1, 1],
            "sex_of_casualty": [2, 1, -1],
            "age_of_casualty": [7, 20, -1],
            "age_band_of_casualty": [2, 4, -1],
            "casualty_severity": [2, 2, 3],
            "pedestrian_location": [5, 0, 0],
            "pedestrian_movement": [1, 0, 0],
            "car_passenger": [0, -1, 1],
            "bus_or_coach_passenger": [0, 0, 0],
            "pedestrian_road_maintenance_worker": [0, 0, -1],
            "casualty_type": [0, -1, 3],
            "casualty_imd_decile": [1, 4, -1],
            "lsoa_of_casualty": ["E01004340", "E01033362", "-1"],
            "enhanced_casualty_severity": [-1, -1, 3],
            "casualty_injury_based": [0, 0, 1],
            "casualty_adjusted_severity_serious": [1.0, 1.0, 0.11642],
            "casualty_adjusted_severity_slight": [0.0, 0.0, 0.88358],
            "casualty_distance_banding": [-1, -1, 4],
            "escooter_flag": [0, 0, 0],
        }
    )


# Kiểm thử chuẩn hóa khóa tham chiếu


def test_chuan_hoa_khoa_casualty_hop_le():
    df = tao_du_lieu_mau()
    df["collision_index"] = [" 2021010288881 ", "2022522205219", "2024547604624"]

    ket_qua = chuan_hoa_khoa_casualty(df)

    assert str(ket_qua["collision_index"].dtype) == "string"
    assert ket_qua["collision_index"].iloc[0] == "2021010288881"
    assert ket_qua["collision_ref_no"].iloc[0] == "010288881"
    assert str(ket_qua["vehicle_reference"].dtype) == "Int64"
    assert str(ket_qua["casualty_reference"].dtype) == "Int64"


def test_chuan_hoa_khoa_casualty_trung_khoa():
    df = tao_du_lieu_mau()
    df.loc[1, "collision_index"] = df.loc[0, "collision_index"]
    df.loc[1, "casualty_reference"] = df.loc[0, "casualty_reference"]

    with pytest.raises(DuLieuError):
        chuan_hoa_khoa_casualty(df)


# Kiểm thử xử lý mã thiếu và mã phân loại


def test_xu_ly_thieu_casualty():
    df_raw = tao_du_lieu_mau()
    ket_qua = xu_ly_thieu_casualty(df_raw)

    for col in COT_MA_THIEU_CASUALTY:
        assert str(ket_qua[col].dtype) == "Int64"
        assert ket_qua[col].isna().equals(df_raw[col].eq(-1))

    assert ket_qua["casualty_distance_banding"].iloc[0] == -1


def test_chuan_hoa_phan_loai_casualty():
    df = tao_du_lieu_mau()
    ket_qua = chuan_hoa_phan_loai_casualty(df)

    assert str(ket_qua["casualty_severity"].dtype) == "Int64"
    assert str(ket_qua["casualty_type"].dtype) == "Int64"
    assert str(ket_qua["lsoa_of_casualty"].dtype) == "string"


# Kiểm thử miền giá trị mức độ thương tích


def test_kiem_tra_mien_thuong_tich_hop_le():
    df = tao_du_lieu_mau()
    ket_qua = kiem_tra_mien_thuong_tich_casualty(df, chuyen_category=True)

    assert str(ket_qua["casualty_severity"].dtype) == "category"
    assert ket_qua["casualty_severity"].tolist() == ["Serious", "Serious", "Slight"]


@pytest.mark.parametrize("gia_tri_sai", [-1, 0, 4, pd.NA])
def test_kiem_tra_mien_thuong_tich_khong_hop_le(gia_tri_sai):
    df = tao_du_lieu_mau()
    df["casualty_severity"] = df["casualty_severity"].astype("Int64")
    df.loc[0, "casualty_severity"] = gia_tri_sai

    with pytest.raises(DuLieuError):
        kiem_tra_mien_thuong_tich_casualty(df)


# Kiểm thử tính nhất quán


def test_kiem_tra_nhat_quan_nam_sai():
    df = lam_sach_casualties(tao_du_lieu_mau())
    df.loc[0, "collision_year"] = 2025

    with pytest.raises(DuLieuError):
        kiem_tra_nhat_quan_casualty(df)


def test_kiem_tra_nhat_quan_tuoi_sai():
    df = lam_sach_casualties(tao_du_lieu_mau())
    df.loc[0, "age_of_casualty"] = 50

    with pytest.raises(DuLieuError):
        kiem_tra_nhat_quan_casualty(df)


# Kiểm thử lựa chọn 12 thuộc tính và quy trình tổng hợp


def test_chon_12_thuoc_tinh_casualty():
    df_selected = chon_12_thuoc_tinh_casualty(tao_du_lieu_mau())
    assert list(df_selected.columns) == CASUALTY_12_COLS
    assert df_selected.shape == (3, 12)


def test_chon_12_thuoc_tinh_thieu_cot():
    df_thieu = tao_du_lieu_mau().drop(columns=["car_passenger"])
    with pytest.raises(DuLieuError):
        chon_12_thuoc_tinh_casualty(df_thieu)


def test_lam_sach_casualties_tong_hop():
    df_raw = tao_du_lieu_mau()
    df_raw_copy = df_raw.copy()

    df_clean, df_12 = lam_sach_casualties(df_raw, return_selected=True)

    pd.testing.assert_frame_equal(df_raw, df_raw_copy)
    assert df_clean.shape == df_raw.shape
    pd.testing.assert_frame_equal(df_12, df_clean[CASUALTY_12_COLS])




def test_oop_casualties_tuong_thich():
    from src.tai_nan_giao_thong.lam_sach_casualties import BoLamSachCasualty
    from src.tai_nan_giao_thong.lop_co_so import BoLamSach

    df = tao_du_lieu_mau()
    bo = BoLamSachCasualty()
    assert isinstance(bo, BoLamSach)
    pd.testing.assert_frame_equal(bo.lam_sach(df), lam_sach_casualties(df))
    a, b = bo.lam_sach_day_du(df, True, True)
    c, d = lam_sach_casualties(df, True, True)
    pd.testing.assert_frame_equal(a, c)
    pd.testing.assert_frame_equal(b, d)


def test_oop_casualties_cau_hinh(tmp_path):
    import yaml
    from pathlib import Path
    from src.tai_nan_giao_thong.cau_hinh import CauHinh
    from src.tai_nan_giao_thong.lam_sach_casualties import BoLamSachCasualty

    config = yaml.safe_load((Path(__file__).resolve().parents[1] / "cau_hinh.yaml").read_text(encoding="utf-8"))
    config["lam_sach"]["casualties"]["ma_thuong_tich"][2] = "Test Serious"
    path = tmp_path / "cau_hinh.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    bo = BoLamSachCasualty(CauHinh(path))
    result = bo.lam_sach_day_du(tao_du_lieu_mau(), chuyen_category_severity=True)
    assert result["casualty_severity"].iloc[0] == "Test Serious"
