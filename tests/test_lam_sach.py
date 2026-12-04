import pandas as pd
import pytest

from src.tai_nan_giao_thong.lam_sach import (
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

import pandas as pd
import pytest

from src.tai_nan_giao_thong.lop_co_so import (
    BoLamSach,
    DuLieuError,
)

from src.tai_nan_giao_thong.lam_sach import (
    chuan_hoa_gioi_han_toc_do,
    kiem_tra_nam_collisions,
    lam_sach_collisions,
    chon_thuoc_tinh_collisions,
    BoLamSachCollisions,
)



# KIỂM THỬ COLLISIONS 

# 1. DỮ LIỆU KIỂM THỬ DÙNG CHUNG

@pytest.fixture
def collisions_mau():
    """Tạo bảng Collisions mẫu phục vụ kiểm thử."""

    return pd.DataFrame({
        "collision_index": [
            "202417H105824",
            "202517M115025",
            "202417S104724"
        ],
        "collision_ref_no": [
            "17H105824",
            "17M115025",
            "17S104724"
        ],
        "speed_limit": [30, -1, 60],
        "collision_year": [2024, 2025, 2024],
        "collision_injury_based": [1, 1, 1],
        "police_force": [17, 17, 17],
        "road_type": [6, 6, 3],
        "first_road_class": [6, 3, 3],
        "light_conditions": [1, 4, 1],
        "weather_conditions": [1, -1, 1],
        "road_surface_conditions": [1, 2, 1],
        "urban_or_rural_area": [1, 1, 2],
        "date": [
            "03/10/2024",
            "29/11/2025",
            "20/04/2024"
        ],
        "time": ["16:06", "16:34", "7:05"],
        "latitude": [54.6984, None, 53.1234],
    })


# 2. KIỂM THỬ CHUẨN HÓA GIỚI HẠN TỐC ĐỘ

def test_chuan_hoa_gioi_han_toc_do():
    s = pd.Series([30, -1, 60, "-1"])

    mong_doi = pd.Series(
        [30, pd.NA, 60, pd.NA],
        dtype="Int64"
    )

    ket_qua = chuan_hoa_gioi_han_toc_do(s)

    pd.testing.assert_series_equal(
        ket_qua,
        mong_doi
    )


@pytest.mark.parametrize(
    "gia_tri",
    ["abc", 30.5, "40.2"]
)
def test_chuan_hoa_toc_do_khong_hop_le(gia_tri):
    s = pd.Series([gia_tri])

    with pytest.raises(DuLieuError):
        chuan_hoa_gioi_han_toc_do(s)


# 3. KIỂM THỬ TÍNH NHẤT QUÁN CỦA NĂM

def test_kiem_tra_nam_hop_le():
    df = pd.DataFrame({
        "date": pd.to_datetime([
            "2024-10-03",
            "2025-11-29"
        ]),
        "collision_year": [2024, 2025]
    })

    assert kiem_tra_nam_collisions(df) is None


def test_kiem_tra_nam_khong_hop_le():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-10-03"]),
        "collision_year": [2023]
    })

    with pytest.raises(DuLieuError):
        kiem_tra_nam_collisions(df)


def test_kiem_tra_nam_bi_thieu():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-10-03"]),
        "collision_year": pd.Series(
            [pd.NA],
            dtype="Int64"
        )
    })

    with pytest.raises(DuLieuError):
        kiem_tra_nam_collisions(df)


def test_kiem_tra_ngay_bi_thieu():
    df = pd.DataFrame({
        "date": pd.to_datetime([None]),
        "collision_year": [2024]
    })

    assert kiem_tra_nam_collisions(df) is None


# 4. KIỂM THỬ QUY TRÌNH LÀM SẠCH COLLISIONS

def test_bao_toan_kich_thuoc(collisions_mau):
    ket_qua = lam_sach_collisions(collisions_mau)

    assert ket_qua.shape == collisions_mau.shape

    assert ket_qua.columns.equals(
        collisions_mau.columns
    )

    assert ket_qua.index.equals(
        collisions_mau.index
    )


def test_khong_thay_doi_du_lieu_goc(collisions_mau):
    ban_dau = collisions_mau.copy(deep=True)

    lam_sach_collisions(collisions_mau)

    pd.testing.assert_frame_equal(
        collisions_mau,
        ban_dau
    )


def test_kieu_du_lieu_sau_lam_sach(collisions_mau):
    ket_qua = lam_sach_collisions(collisions_mau)

    assert str(
        ket_qua["collision_index"].dtype
    ) == "string"

    assert str(
        ket_qua["collision_ref_no"].dtype
    ) == "string"

    assert str(
        ket_qua["speed_limit"].dtype
    ) == "Int64"

    assert str(
        ket_qua["collision_year"].dtype
    ) == "Int64"

    assert str(
        ket_qua["time"].dtype
    ) == "string"

    assert pd.api.types.is_datetime64_any_dtype(
        ket_qua["date"]
    )


def test_gia_tri_sau_lam_sach(collisions_mau):
    ket_qua = lam_sach_collisions(collisions_mau)

    toc_do_mong_doi = pd.Series(
        [30, pd.NA, 60],
        dtype="Int64",
        name="speed_limit"
    )

    pd.testing.assert_series_equal(
        ket_qua["speed_limit"],
        toc_do_mong_doi
    )

    assert ket_qua["date"].tolist() == [
        pd.Timestamp("2024-10-03"),
        pd.Timestamp("2025-11-29"),
        pd.Timestamp("2024-04-20")
    ]

    assert ket_qua["time"].tolist() == [
        "16:06",
        "16:34",
        "07:05"
    ]

    assert ket_qua["collision_year"].tolist() == [
        2024, 2025, 2024
    ]


def test_bao_toan_cac_cot_khac(collisions_mau):
    ket_qua = lam_sach_collisions(collisions_mau)

    cot_thay_doi = [
        "collision_index",
        "collision_ref_no",
        "speed_limit",
        "collision_year",
        "date",
        "time"
    ]

    cot_giu_nguyen = collisions_mau.columns.difference(
        cot_thay_doi
    )

    pd.testing.assert_frame_equal(
        ket_qua[cot_giu_nguyen],
        collisions_mau[cot_giu_nguyen]
    )


# 5. KIỂM THỬ KHẢ NĂNG PHÁT HIỆN DỮ LIỆU LỖI

def test_lam_sach_bang_rong():
    with pytest.raises(DuLieuError):
        lam_sach_collisions(pd.DataFrame())


def test_lam_sach_thieu_cot(collisions_mau):
    df = collisions_mau.drop(columns=["date"])

    with pytest.raises(DuLieuError):
        lam_sach_collisions(df)


def test_lam_sach_khoa_trung(collisions_mau):
    collisions_mau.loc[1, "collision_index"] = (
        collisions_mau.loc[0, "collision_index"]
    )

    with pytest.raises(DuLieuError):
        lam_sach_collisions(collisions_mau)


@pytest.mark.parametrize(
    "gia_tri",
    [pd.NA, "", "   ", "-1"]
)
def test_lam_sach_khoa_khong_hop_le(
    collisions_mau,
    gia_tri
):
    collisions_mau.loc[0, "collision_index"] = gia_tri

    with pytest.raises(DuLieuError):
        lam_sach_collisions(collisions_mau)


def test_chuan_hoa_khoa(collisions_mau):
    collisions_mau.loc[0, "collision_index"] = "  00123  "

    ket_qua = lam_sach_collisions(collisions_mau)

    assert ket_qua.loc[0, "collision_index"] == "00123"


@pytest.mark.parametrize(
    "cot, gia_tri",
    [
        ("date", "31/02/2024"),
        ("time", "25:30"),
        ("collision_year", 2023),
        ("speed_limit", 30.5),
    ]
)
def test_lam_sach_du_lieu_khong_hop_le(
    collisions_mau,
    cot,
    gia_tri
):
    collisions_mau[cot] = collisions_mau[cot].astype(
        "object"
    )

    collisions_mau.loc[0, cot] = gia_tri

    with pytest.raises(DuLieuError):
        lam_sach_collisions(collisions_mau)


# 6. KIỂM THỬ LỰA CHỌN THUỘC TÍNH

def test_chon_thuoc_tinh_collisions(collisions_mau):
    df_clean = lam_sach_collisions(collisions_mau)

    ket_qua = chon_thuoc_tinh_collisions(df_clean)

    cot_mong_doi = [
        "collision_index",
        "speed_limit",
        "collision_year",
        "collision_injury_based",
        "police_force",
        "road_type",
        "first_road_class",
        "light_conditions",
        "weather_conditions",
        "road_surface_conditions",
        "urban_or_rural_area",
        "date",
        "time"
    ]

    assert ket_qua.shape[1] == 13

    assert len(ket_qua) == len(df_clean)

    assert list(ket_qua.columns) == cot_mong_doi

    pd.testing.assert_frame_equal(
        ket_qua,
        df_clean[cot_mong_doi]
    )


def test_chon_thuoc_tinh_thieu_cot(collisions_mau):
    df = collisions_mau.drop(
        columns=["weather_conditions"]
    )

    with pytest.raises(DuLieuError):
        chon_thuoc_tinh_collisions(df)


# 7. KIỂM THỬ LỚP BỘ LÀM SẠCH

def test_ke_thua_bo_lam_sach():
    bo_lam_sach = BoLamSachCollisions()

    assert isinstance(bo_lam_sach, BoLamSach)


def test_bo_lam_sach_collisions(collisions_mau):
    bo_lam_sach = BoLamSachCollisions()

    ket_qua = bo_lam_sach.lam_sach(collisions_mau)

    mong_doi = lam_sach_collisions(collisions_mau)

    pd.testing.assert_frame_equal(
        ket_qua,
        mong_doi
    )
