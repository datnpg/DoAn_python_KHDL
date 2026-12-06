import pandas as pd

from .lop_co_so import BoLamSach, DuLieuError

from .tien_ich import (
    kiem_tra_bang,
    xu_ly_ma_thieu,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_khoa,
)

COT_BAT_BUOC_VEHICLE = [
    "collision_index",
    "vehicle_reference",
    "age_of_vehicle",
    "vehicle_type",
    "first_point_of_impact",
    "age_of_driver",
    "collision_year"
]

KHOA_VEHICLE = [
    "collision_index",
    "vehicle_reference"
]

MA_THIEU_VEHICLE = [
    -1, "-1.0", "", "NONE", "NA", "NAN", "NULL"
]

def chuan_hoa_khoa_vehicle(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Chuẩn hóa và kiểm tra khóa chính bảng Vehicle."""

    kiem_tra_bang(df, KHOA_VEHICLE)

    ket_qua = df.copy()

    ket_qua["collision_index"] = chuan_hoa_ma_dinh_danh(
        ket_qua["collision_index"],
        MA_THIEU_VEHICLE
    )

    ket_qua["vehicle_reference"] = chuyen_so_nguyen(
        xu_ly_ma_thieu(
            ket_qua["vehicle_reference"],
            MA_THIEU_VEHICLE
        )
    )

    kiem_tra_khoa(ket_qua, KHOA_VEHICLE)

    if (ket_qua["vehicle_reference"] <= 0).any():
        raise DuLieuError(
            "vehicle_reference phải lớn hơn 0"
        )

    return ket_qua

def chuan_hoa_tuoi_vehicle(
    s: pd.Series
) -> pd.Series:
    """Chuẩn hóa tuổi phương tiện hoặc người lái."""

    ket_qua = xu_ly_ma_thieu(
        s,
        MA_THIEU_VEHICLE
    )

    ket_qua = chuyen_so_nguyen(ket_qua)

    if (ket_qua < 0).any():
        raise DuLieuError(
            f"Cột {s.name}: tồn tại tuổi âm"
        )

    return ket_qua

def chuan_hoa_phan_loai_vehicle(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Chuẩn hóa mã phân loại phương tiện."""

    cac_cot = [
        "vehicle_type",
        "first_point_of_impact"
    ]

    kiem_tra_bang(df, cac_cot)

    ket_qua = df.copy()

    for cot in cac_cot:
        ket_qua[cot] = chuyen_so_nguyen(
            xu_ly_ma_thieu(
                ket_qua[cot],
                MA_THIEU_VEHICLE
            )
        )

    return ket_qua

def kiem_tra_nam_vehicle(
    df: pd.DataFrame
) -> None:
    """Kiểm tra năm tai nạn trong bảng Vehicle."""

    kiem_tra_bang(
        df,
        ["collision_index", "collision_year"]
    )

    nam = df["collision_year"]

    nam_tu_ma = pd.to_numeric(
        df["collision_index"].str[:4],
        errors="coerce"
    )

    khong_hop_le = (
        nam.isna()
        | nam_tu_ma.isna()
        | nam_tu_ma.ne(nam).fillna(False)
    )

    if khong_hop_le.any():
        raise DuLieuError(
            f"Có {khong_hop_le.sum()} bản ghi "
            "không nhất quán giữa mã tai nạn và năm"
        )

def lam_sach_vehicle(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Làm sạch và chuẩn hóa bảng Vehicle.

    Tham so:
        df: Bảng Vehicle chưa làm sạch.

    Tra ve:
        DataFrame đã làm sạch, bảo toàn
        số lượng bản ghi và thuộc tính.

    Ngoai le:
        DuLieuError: Khi dữ liệu không hợp lệ.
    """

    # 1. Kiểm tra cấu trúc bảng
    kiem_tra_bang(
        df,
        COT_BAT_BUOC_VEHICLE
    )

    # 2. Chuẩn hóa và kiểm tra khóa chính
    ket_qua = chuan_hoa_khoa_vehicle(df)

    # 3. Chuẩn hóa tuổi phương tiện
    """Trong dữ liệu Vehicle, có 26 bản ghi có age_of_vehicle = 2023"""
    ket_qua["age_of_vehicle"] = chuan_hoa_tuoi_vehicle(
        ket_qua["age_of_vehicle"]
    )

    # Xử lý giá trị tuổi phương tiện bất hợp lý
    ket_qua["age_of_vehicle"] = xu_ly_ma_thieu(
        ket_qua["age_of_vehicle"],
        [2023]
    )

    # 4. Chuẩn hóa tuổi người lái
    ket_qua["age_of_driver"] = chuan_hoa_tuoi_vehicle(
        ket_qua["age_of_driver"]
    )

    # 5. Chuẩn hóa mã phân loại
    ket_qua = chuan_hoa_phan_loai_vehicle(
        ket_qua
    )

    # 6. Chuẩn hóa năm tai nạn
    ket_qua["collision_year"] = chuyen_so_nguyen(
        xu_ly_ma_thieu(
            ket_qua["collision_year"],
            MA_THIEU_VEHICLE
        )
    )

    # 7. Kiểm tra tính nhất quán của năm
    kiem_tra_nam_vehicle(ket_qua)

    # 8. Trả về bảng đã làm sạch
    return ket_qua

def chon_thuoc_tinh_vehicle(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Lựa chọn 7 thuộc tính phục vụ nghiên cứu."""

    kiem_tra_bang(
        df,
        COT_BAT_BUOC_VEHICLE
    )

    return df[COT_BAT_BUOC_VEHICLE].copy()

class BoLamSachVehicle(BoLamSach):
    """Bộ làm sạch dữ liệu Vehicle."""

    def lam_sach(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        return lam_sach_vehicle(df)

