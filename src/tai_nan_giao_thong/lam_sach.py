"""Module làm sạch và chuẩn hóa dữ liệu bảng Casualties (STATS19).

Đặt tại: `src/tai_nan_giao_thong/lam_sach.py`
Tuân theo quy chuẩn xử lý lỗi (`DuLieuError`) và các hàm tiện ích dùng chung
từ `src.tai_nan_giao_thong.tien_ich`.

Bao gồm các đầu mục Tiến độ TV3:
- Mục 1: Hoàn thiện các hàm làm sạch Casualty.
- Mục 2: Chuẩn hóa khóa tham chiếu và mã phân loại.
- Mục 3: Kiểm tra miền giá trị mức độ thương tích.
- Mục 4: Xây dựng hàm lựa chọn 12 thuộc tính Casualty.
"""

import pandas as pd

from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.tien_ich import (
    chuan_hoa_danh_muc,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_bang,
    kiem_tra_khoa,
    xu_ly_ma_thieu,
)

# Danh sách 12 thuộc tính Casualty phục vụ câu hỏi nghiên cứu (Mục 4)
CASUALTY_12_COLS: list[str] = [
    "collision_index",
    "vehicle_reference",
    "casualty_reference",
    "casualty_severity",
    "age_of_casualty",
    "age_band_of_casualty",
    "car_passenger",
    "casualty_type",
    "casualty_class",
    "sex_of_casualty",
    "collision_year",
    "casualty_injury_based",
]

# Các cột tối thiểu bắt buộc phải có khi làm sạch bảng Casualties
COT_BAT_BUOC_CASUALTY: list[str] = [
    "collision_index",
    "vehicle_reference",
    "casualty_reference",
    "collision_year",
    "casualty_severity",
    "age_of_casualty",
    "age_band_of_casualty",
    "sex_of_casualty",
    "car_passenger",
]

# Các cột có mã -1 là giá trị thiếu thật sự
COT_MA_THIEU_CASUALTY: list[str] = [
    "age_of_casualty",
    "age_band_of_casualty",
    "sex_of_casualty",
    "car_passenger",
]

# Các cột mã phân loại dạng số nguyên trong bảng Casualties
COT_MA_PHAN_LOAI_INT: list[str] = [
    "casualty_class",
    "casualty_severity",
    "pedestrian_location",
    "pedestrian_movement",
    "bus_or_coach_passenger",
    "pedestrian_road_maintenance_worker",
    "casualty_type",
    "casualty_imd_decile",
    "enhanced_casualty_severity",
    "casualty_injury_based",
    "casualty_distance_banding",
    "escooter_flag",
    "collision_year",
]

# Bảng mã mức độ thương tích hợp lệ theo STATS19 (Mục 3)
BANG_MA_THUONG_TICH: dict[int, str] = {
    1: "Fatal",
    2: "Serious",
    3: "Slight",
}

# Bảng khoảng tuổi hợp lệ tương ứng với age_band_of_casualty (STATS19)
AGE_BANDS: dict[int, tuple[int, int]] = {
    1: (0, 5),
    2: (6, 10),
    3: (11, 15),
    4: (16, 20),
    5: (21, 25),
    6: (26, 35),
    7: (36, 45),
    8: (46, 55),
    9: (56, 65),
    10: (66, 75),
    11: (76, 120),
}


# ==============================================================================
# MỤC 1 & MỤC 2: CHUẨN HÓA KHÓA THAM CHIẾU, MÃ THIẾU VÀ MÃ PHÂN LOẠI
# ==============================================================================


def chuan_hoa_khoa_casualty(df: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa và kiểm tra tính hợp lệ của các khóa tham chiếu bảng Casualty."""
    kiem_tra_bang(df, ["collision_index", "vehicle_reference", "casualty_reference"])
    df_out = df.copy()

    df_out["collision_index"] = chuan_hoa_ma_dinh_danh(df_out["collision_index"], [""])
    if "collision_ref_no" in df_out.columns:
        df_out["collision_ref_no"] = chuan_hoa_ma_dinh_danh(
            df_out["collision_ref_no"], [""]
        )

    df_out["vehicle_reference"] = chuyen_so_nguyen(df_out["vehicle_reference"])
    df_out["casualty_reference"] = chuyen_so_nguyen(df_out["casualty_reference"])

    # Kiểm tra khóa chính tổ hợp không null và không trùng lặp
    kiem_tra_khoa(df_out, ["collision_index", "casualty_reference"])
    return df_out


def xu_ly_thieu_casualty(df: pd.DataFrame) -> pd.DataFrame:
    """Chuyển mã `-1` thành `pd.NA` (kiểu `Int64`) cho các cột thiếu thật sự."""
    kiem_tra_bang(df, COT_MA_THIEU_CASUALTY)
    df_out = df.copy()

    for col in COT_MA_THIEU_CASUALTY:
        s_na = xu_ly_ma_thieu(df_out[col], [-1])
        df_out[col] = chuyen_so_nguyen(s_na)

    return df_out


def chuan_hoa_phan_loai_casualty(
    df: pd.DataFrame,
    bang_ma_bo_sung: dict[str, dict[int, str]] | None = None,
) -> pd.DataFrame:
    """Chuẩn hóa kiểu số nguyên cho mã phân loại và ánh xạ danh mục (nếu truyền bảng mã)."""
    df_out = df.copy()

    for col in COT_MA_PHAN_LOAI_INT:
        if col in df_out.columns:
            df_out[col] = chuyen_so_nguyen(df_out[col])

    if "lsoa_of_casualty" in df_out.columns:
        df_out["lsoa_of_casualty"] = chuan_hoa_ma_dinh_danh(
            df_out["lsoa_of_casualty"], [""]
        )

    if bang_ma_bo_sung:
        for col, bang_ma in bang_ma_bo_sung.items():
            if col in df_out.columns:
                df_out[col] = chuan_hoa_danh_muc(df_out[col], bang_ma)

    return df_out


def kiem_tra_nhat_quan_casualty(df: pd.DataFrame) -> None:
    """Kiểm tra tính nhất quán nội bộ của năm và độ tuổi, ném `DuLieuError` nếu sai."""
    kiem_tra_bang(
        df,
        ["collision_index", "collision_year", "age_of_casualty", "age_band_of_casualty"],
    )

    # 1. Năm trong collision_index phải khớp collision_year
    nam_tu_ma = pd.to_numeric(df["collision_index"].str[:4], errors="coerce")
    if (nam_tu_ma.isna() | (nam_tu_ma != df["collision_year"])).any():
        raise DuLieuError("Phát hiện `collision_year` không khớp 4 ký tự đầu của `collision_index`.")

    # 2. Tuổi và nhóm tuổi phải thiếu đồng bộ
    age = df["age_of_casualty"]
    band = df["age_band_of_casualty"]
    if not age.isna().equals(band.isna()):
        raise DuLieuError("`age_of_casualty` và `age_band_of_casualty` không thiếu đồng bộ.")

    # 3. Giá trị tuổi phải nằm đúng khoảng của age_band_of_casualty
    lower = band.map({k: v[0] for k, v in AGE_BANDS.items()})
    upper = band.map({k: v[1] for k, v in AGE_BANDS.items()})
    has_age = age.notna() & band.notna()
    invalid_age = has_age & ~((age >= lower) & (age <= upper))
    if invalid_age.any():
        raise DuLieuError(
            f"Phát hiện {int(invalid_age.sum())} dòng có `age_of_casualty` không khớp `age_band_of_casualty`."
        )


# ==============================================================================
# MỤC 3: KIỂM TRA MIỀN GIÁ TRỊ MỨC ĐỘ THƯƠNG TÍCH
# ==============================================================================


def kiem_tra_mien_thuong_tich_casualty(
    df: pd.DataFrame,
    chuyen_category: bool = False,
) -> pd.DataFrame:
    """Kiểm tra miền giá trị `casualty_severity` chỉ nhận `{1, 2, 3}` và không thiếu.

    Sử dụng `chuan_hoa_danh_muc` từ `tien_ich` để xác thực miền giá trị;
    ném `DuLieuError` nếu có giá trị thiếu hoặc nằm ngoài `{1, 2, 3}`.
    """
    kiem_tra_bang(df, ["casualty_severity"])
    df_out = df.copy()

    if df_out["casualty_severity"].isna().any():
        raise DuLieuError("Cột `casualty_severity` không được chứa giá trị thiếu.")

    severity_int = chuyen_so_nguyen(df_out["casualty_severity"])
    # Dùng chuan_hoa_danh_muc để kiểm tra chặt chẽ mọi giá trị đều nằm trong {1, 2, 3}
    severity_cat = chuan_hoa_danh_muc(severity_int, BANG_MA_THUONG_TICH)

    if chuyen_category:
        df_out["casualty_severity"] = severity_cat
    else:
        df_out["casualty_severity"] = severity_int

    return df_out


# ==============================================================================
# MỤC 4: LỰA CHỌN 12 THUỘC TÍNH CASUALTY
# ==============================================================================


def chon_12_thuoc_tinh_casualty(df: pd.DataFrame) -> pd.DataFrame:
    """Lựa chọn đúng 12 thuộc tính Casualty phục vụ câu hỏi nghiên cứu."""
    kiem_tra_bang(df, CASUALTY_12_COLS)
    return df[CASUALTY_12_COLS].copy()


# ==============================================================================
# HÀM TỔNG HỢP QUY TRÌNH LÀM SẠCH CASUALTY
# ==============================================================================


def lam_sach_casualties(
    df_raw: pd.DataFrame,
    return_selected: bool = False,
    chuyen_category_severity: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, pd.DataFrame]:
    """Chạy toàn bộ quy trình làm sạch và chuẩn hóa bảng Casualties."""
    kiem_tra_bang(df_raw, COT_BAT_BUOC_CASUALTY)

    df_clean = chuan_hoa_khoa_casualty(df_raw)
    df_clean = xu_ly_thieu_casualty(df_clean)
    df_clean = chuan_hoa_phan_loai_casualty(df_clean)
    df_clean = kiem_tra_mien_thuong_tich_casualty(
        df_clean, chuyen_category=chuyen_category_severity
    )
    kiem_tra_nhat_quan_casualty(df_clean)

    if return_selected:
        return df_clean, chon_12_thuoc_tinh_casualty(df_clean)

    return df_clean