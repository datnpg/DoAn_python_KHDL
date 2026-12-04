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
import pandas as pd

from .lop_co_so import BoLamSach, DuLieuError

from .tien_ich import (
    kiem_tra_bang,
    xu_ly_ma_thieu,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_khoa,
    chuan_hoa_ngay,
    chuan_hoa_gio,
)
# COLLISIONS -
# Các cột bắt buộc để làm sạch
COT_BAT_BUOC_COLLISIONS = [
    "collision_index",
    "collision_ref_no",
    "speed_limit",
    "collision_year",
    "date",
    "time"
]

# Các cột phục vụ nghiên cứu
COT_PHAN_TICH_COLLISIONS = [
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

def chuan_hoa_gioi_han_toc_do(
    s: pd.Series
) -> pd.Series:
    """Chuẩn hóa giới hạn tốc độ của bảng Collisions.

    Tham so:
        s: Cột speed_limit cần chuẩn hóa.

    Tra ve:
        Series kiểu Int64, trong đó mã -1
        được chuyển thành giá trị thiếu.

    Ngoai le:
        DuLieuError: Khi có giá trị không
        phải số nguyên hợp lệ.
    """

    ket_qua = xu_ly_ma_thieu(s, [-1])

    return chuyen_so_nguyen(ket_qua)

def kiem_tra_nam_collisions(
    df: pd.DataFrame
) -> None:
    """Kiểm tra tính nhất quán giữa ngày và năm.

    Tham so:
        df: Bảng Collisions đã chuẩn hóa date.

    Tra ve:
        None nếu dữ liệu nhất quán.

    Ngoai le:
        DuLieuError: Khi ngày và năm
        tai nạn không nhất quán.
    """

    kiem_tra_bang(
        df,
        ["date", "collision_year"]
    )

    ngay = df["date"]
    nam = df["collision_year"]

    khong_hop_le = ngay.notna() & (
        nam.isna()
        | ngay.dt.year.ne(nam).fillna(False)
    )

    if khong_hop_le.any():
        raise DuLieuError(
            f"Có {khong_hop_le.sum()} bản ghi "
            "không nhất quán giữa ngày và năm"
        )

def lam_sach_collisions(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Làm sạch và chuẩn hóa bảng Collisions.

    Tham so:
        df: Bảng Collisions chưa làm sạch.

    Tra ve:
        DataFrame đã làm sạch, bảo toàn
        số lượng bản ghi và thuộc tính.

    Ngoai le:
        DuLieuError: Khi dữ liệu không hợp lệ.
    """

    # 1. Kiểm tra cấu trúc bảng
    kiem_tra_bang(df, COT_BAT_BUOC_COLLISIONS)

    # 2. Tạo bản sao dữ liệu
    ket_qua = df.copy()

    # 3. Chuẩn hóa mã định danh
    for cot in [
        "collision_index",
        "collision_ref_no"
    ]:
        ket_qua[cot] = chuan_hoa_ma_dinh_danh(
            ket_qua[cot],
            ["", -1]
        )

    # 4. Kiểm tra khóa chính
    kiem_tra_khoa(
        ket_qua,
        ["collision_index"]
    )

    # 5. Chuẩn hóa giới hạn tốc độ
    ket_qua["speed_limit"] = (
        chuan_hoa_gioi_han_toc_do(
            ket_qua["speed_limit"]
        )
    )

    # 6. Chuẩn hóa ngày
    ket_qua["date"] = chuan_hoa_ngay(
        ket_qua["date"],
        "%d/%m/%Y"
    )

    # 7. Chuẩn hóa giờ
    ket_qua["time"] = chuan_hoa_gio(
        ket_qua["time"],
        "%H:%M"
    )

    # 8. Kiểm tra tính nhất quán của năm
    ket_qua["collision_year"] = chuyen_so_nguyen(
        ket_qua["collision_year"]
    )

    kiem_tra_nam_collisions(ket_qua)

    # 9. Trả về bảng đã làm sạch
    return ket_qua

def chon_thuoc_tinh_collisions(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Lựa chọn thuộc tính phục vụ nghiên cứu.

    Tham so:
        df: Bảng Collisions đã làm sạch.

    Tra ve:
        DataFrame chứa 13 thuộc tính nghiên cứu.

    Ngoai le:
        DuLieuError: Khi thiếu thuộc tính
        cần thiết.
    """

    kiem_tra_bang(
        df,
        COT_PHAN_TICH_COLLISIONS
    )

    return df[COT_PHAN_TICH_COLLISIONS].copy()

class BoLamSachCollisions(BoLamSach):
    """Bộ làm sạch dữ liệu Collisions."""

    def lam_sach(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        return lam_sach_collisions(df)
