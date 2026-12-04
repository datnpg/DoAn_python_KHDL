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