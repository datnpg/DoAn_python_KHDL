import pandas as pd

from .lop_co_so import BoLamSach, DuLieuError
from .tien_ich import (
    chuan_hoa_danh_muc,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_bang,
    kiem_tra_khoa,
    xu_ly_ma_thieu,
)

COT_BAT_BUOC_CASUALTY = [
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

KHOA_CASUALTY = [
    "collision_index",
    "casualty_reference",
]

MA_THIEU_CASUALTY = [
    -1, "-1.0", "", "NONE", "NA", "NAN", "NULL"
]

COT_PHAN_TICH_CASUALTY = [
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

COT_MA_THIEU_CASUALTY = [
    "age_of_casualty",
    "age_band_of_casualty",
    "sex_of_casualty",
    "car_passenger",
]

# Các cột mã phân loại dạng số nguyên trong bảng Casualties
COT_MA_PHAN_LOAI_INT = [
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
]

# Bảng mã mức độ thương tích hợp lệ theo STATS19 (Mục 3)
BANG_MA_THUONG_TICH: dict[int, str] = {
    1: "Fatal",
    2: "Serious",
    3: "Slight",
}

# Bảng khoảng tuổi hợp lệ tương ứng với age_band_of_casualty (STATS19)
NHOM_TUOI_CASUALTY: dict[int, tuple[int, int]] = {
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

def chuan_hoa_khoa_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Chuan hoa ma vu tai nan va kiem tra khoa nan nhan, ma phuong tien."""
    kiem_tra_bang(df, [*KHOA_CASUALTY, "vehicle_reference"])
    ket_qua = df.copy()

    for cot in ["collision_index", "collision_ref_no"]:
        if cot in ket_qua.columns:
            ket_qua[cot] = chuan_hoa_ma_dinh_danh(
                ket_qua[cot], MA_THIEU_CASUALTY
            )

    for cot in ["vehicle_reference", "casualty_reference"]:
        gia_tri = xu_ly_ma_thieu(ket_qua[cot], MA_THIEU_CASUALTY)
        ket_qua[cot] = chuyen_so_nguyen(gia_tri)
        if ket_qua[cot].isna().any() or ket_qua[cot].le(0).any():
            raise DuLieuError(f"{cot} phải là số nguyên dương và không được thiếu")

    kiem_tra_khoa(ket_qua, KHOA_CASUALTY)
    return ket_qua

def chuan_hoa_tuoi_casualty(
    s: pd.Series
) -> pd.Series:
    """Chuan hoa tuoi nan nhan va kiem tra khoang tu 0 den 120."""

    tuoi = chuyen_so_nguyen(xu_ly_ma_thieu(s, MA_THIEU_CASUALTY))
    if (tuoi.notna() & ~tuoi.between(0, 120)).any():
        raise DuLieuError("Tuổi nạn nhân phải nằm trong khoảng 0 đến 120")
    return tuoi


def chuan_hoa_phan_loai_casualty(
    df: pd.DataFrame,
    bang_ma_bo_sung: dict[str, dict[int, str]] | None = None,
) -> pd.DataFrame:
    """Chuan hoa ma phan loai va gan nhan theo bang ma neu duoc cung cap."""
    ket_qua = df.copy()
    for cot in ["age_band_of_casualty", "sex_of_casualty", "car_passenger"]:
        if cot in ket_qua.columns:
            ket_qua[cot] = chuyen_so_nguyen(
                xu_ly_ma_thieu(ket_qua[cot], MA_THIEU_CASUALTY)
            )

    for cot in COT_MA_PHAN_LOAI_INT:
        if cot in ket_qua.columns:
            ket_qua[cot] = chuyen_so_nguyen(ket_qua[cot])

    if "lsoa_of_casualty" in ket_qua.columns:
        ket_qua["lsoa_of_casualty"] = chuan_hoa_ma_dinh_danh(
            ket_qua["lsoa_of_casualty"], [""]
        )

    if bang_ma_bo_sung:
        for cot, bang_ma in bang_ma_bo_sung.items():
            if cot in ket_qua.columns:
                ket_qua[cot] = chuan_hoa_danh_muc(ket_qua[cot], bang_ma)
    return ket_qua


def kiem_tra_nam_casualty(
    df: pd.DataFrame
) -> None:
    """Kiem tra nam tai nan co du va khop voi bon ky tu dau cua ma vu."""
    kiem_tra_bang(df, ["collision_index", "collision_year"])
    nam = df["collision_year"]
    nam_tu_ma = pd.to_numeric(df["collision_index"].str[:4], errors="coerce")
    sai_nam = nam.isna() | nam_tu_ma.isna() | nam_tu_ma.ne(nam)
    if sai_nam.any():
        raise DuLieuError(f"Có {sai_nam.sum()} dòng thiếu năm hoặc năm không khớp mã vụ")


def kiem_tra_nhom_tuoi_casualty(
    df: pd.DataFrame
) -> None:
    """Kiem tra tuoi va nhom tuoi co khop nhau va cung thieu hay khong."""
    kiem_tra_bang(df, ["age_of_casualty", "age_band_of_casualty"])
    tuoi = df["age_of_casualty"]
    nhom = df["age_band_of_casualty"]

    if not tuoi.isna().equals(nhom.isna()):
        raise DuLieuError("Thiếu tuổi hoặc nhóm tuổi")
    if (nhom.notna() & ~nhom.isin(NHOM_TUOI_CASUALTY.keys())).any():
        raise DuLieuError("Mã nhóm tuổi không hợp lệ")

    can_duoi = nhom.map({ma: khoang[0] for ma, khoang in NHOM_TUOI_CASUALTY.items()})
    can_tren = nhom.map({ma: khoang[1] for ma, khoang in NHOM_TUOI_CASUALTY.items()})
    sai_tuoi = tuoi.notna() & ~tuoi.between(can_duoi, can_tren)
    if sai_tuoi.any():
        raise DuLieuError(f"Có {sai_tuoi.sum()} dòng có tuổi không khớp nhóm tuổi")


def kiem_tra_mien_thuong_tich_casualty(
    df: pd.DataFrame,
    chuyen_category: bool = False,
) -> pd.DataFrame:
    """Kiem tra ma thuong tich 1, 2, 3 va tuy chon chuyen ma thanh nhan."""
    kiem_tra_bang(df, ["casualty_severity"])
    ket_qua = df.copy()
    ma = chuyen_so_nguyen(ket_qua["casualty_severity"])
    if ma.isna().any():
        raise DuLieuError("Mức độ thương tích không được thiếu")
    nhan = chuan_hoa_danh_muc(ma, BANG_MA_THUONG_TICH)
    ket_qua["casualty_severity"] = nhan if chuyen_category else ma
    return ket_qua


def lam_sach_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Lam sach bang nan nhan va giu nguyen cac cot dau vao."""

    # 1. Kiểm tra các cột bắt buộc
    kiem_tra_bang(df, COT_BAT_BUOC_CASUALTY)

    # 2. Chuẩn hóa và kiểm tra khóa
    ket_qua = chuan_hoa_khoa_casualty(df)

    # 3. Chuẩn hóa tuổi nạn nhân
    ket_qua["age_of_casualty"] = chuan_hoa_tuoi_casualty(
        ket_qua["age_of_casualty"]
    )

    # 4. Chuẩn hóa mã phân loại và kiểm tra nhóm tuổi
    ket_qua = chuan_hoa_phan_loai_casualty(ket_qua)
    kiem_tra_nhom_tuoi_casualty(ket_qua)

    # 5. Kiểm tra mức độ thương tích
    ket_qua = kiem_tra_mien_thuong_tich_casualty(ket_qua)

    # 6. Chuẩn hóa và kiểm tra năm tai nạn
    ket_qua["collision_year"] = chuyen_so_nguyen(
        xu_ly_ma_thieu(ket_qua["collision_year"], MA_THIEU_CASUALTY)
    )
    kiem_tra_nam_casualty(ket_qua)

    return ket_qua


def chon_thuoc_tinh_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Chon 12 thuoc tinh phuc vu nghien cuu."""

    kiem_tra_bang(df, COT_PHAN_TICH_CASUALTY)
    return df[COT_PHAN_TICH_CASUALTY].copy()


class BoLamSachCasualty(BoLamSach):
    """Bo lam sach du lieu nan nhan."""

    def lam_sach(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tra ve bang nan nhan da lam sach."""

        return lam_sach_casualty(df)


# Giữ tương thích với notebook, ghep_bang.py và các test hiện tại.
CASUALTY_12_COLS = COT_PHAN_TICH_CASUALTY
AGE_BANDS = NHOM_TUOI_CASUALTY
chon_12_thuoc_tinh_casualty = chon_thuoc_tinh_casualty
chon_thuoc_tinh_casualties = chon_thuoc_tinh_casualty
BoLamSachCasualties = BoLamSachCasualty


def kiem_tra_nhat_quan_casualty(
    df: pd.DataFrame
) -> None:
    """Kiem tra nam tai nan va nhom tuoi nan nhan."""

    kiem_tra_nam_casualty(df)
    kiem_tra_nhom_tuoi_casualty(df)


def xu_ly_thieu_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Chuyen ma thieu thanh pd.NA va chuan hoa bon cot ve kieu Int64."""
    kiem_tra_bang(df, COT_MA_THIEU_CASUALTY)
    ket_qua = df.copy()
    for cot in COT_MA_THIEU_CASUALTY:
        gia_tri = xu_ly_ma_thieu(ket_qua[cot], MA_THIEU_CASUALTY)
        ket_qua[cot] = chuyen_so_nguyen(gia_tri)
    return ket_qua

def lam_sach_casualties(
    df_raw: pd.DataFrame,
    return_selected: bool = False,
    chuyen_category_severity: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, pd.DataFrame]:
    """Lam sach va chuan hoa bang Casualties.

    Tham so:
        df_raw: Bang nan nhan dau vao.
        return_selected: Tra them bang gom 12 cot phuc vu nghien cuu.
        chuyen_category_severity: Chuyen ma thuong tich thanh nhan phan loai.

    Tra ve:
        Bang da lam sach hoac cap bang day du va bang nghien cuu.

    Ngoai le:
        DuLieuError: Khi bang rong, thieu cot hoac du lieu khong hop le.
    """

    ket_qua = lam_sach_casualty(df_raw)
    if chuyen_category_severity:
        ket_qua = kiem_tra_mien_thuong_tich_casualty(ket_qua, chuyen_category=True)
    if return_selected:
        return ket_qua, chon_thuoc_tinh_casualty(ket_qua)
    return ket_qua
