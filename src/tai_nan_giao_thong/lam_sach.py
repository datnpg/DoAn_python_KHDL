import pandas as pd

from .lop_co_so import BoLamSach, DuLieuError
from .cau_hinh import CauHinh
from .lam_sach_collisions import BoLamSachCollisions
from .lam_sach_vehicles import BoLamSachVehicle
from .lam_sach_casualties import BoLamSachCasualty

def nhan_dien_bang(df: pd.DataFrame) -> str:
    """Nhan dien loai bang dua tren cac cot dac trung.

    Tham so:
        df: Bang du lieu can nhan dien.

    Tra ve:
        Ten bang: collisions, vehicles hoac casualties.

    Ngoai le:
        DuLieuError: Khi du lieu khong hop le,
        khong nhan dien duoc hoac trung nhieu loai bang.
    """
    if not isinstance(df, pd.DataFrame):
        raise DuLieuError("Dữ liệu phải là DataFrame")

    if df.empty:
        raise DuLieuError("Bảng dữ liệu không được rỗng")

    cot_hien_co = set(df.columns)

    cot_dac_trung = {
        "collisions": {
            "collision_index",
            "collision_severity",
            "speed_limit",
        },
        "vehicles": {
            "collision_index",
            "vehicle_reference",
            "vehicle_type",
            "age_of_vehicle",
        },
        "casualties": {
            "collision_index",
            "casualty_reference",
            "casualty_severity",
        },
    }

    bang_phu_hop = [
        ten_bang
        for ten_bang, cac_cot in cot_dac_trung.items()
        if cac_cot.issubset(cot_hien_co)
    ]

    if not bang_phu_hop:
        raise DuLieuError("Không nhận diện được loại bảng")

    if len(bang_phu_hop) > 1:
        raise DuLieuError("Không xác định được duy nhất một loại bảng")

    return bang_phu_hop[0]

def lam_sach(
    df: pd.DataFrame,
    *,
    cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Tu dong nhan dien va lam sach bang du lieu.

    Tham so:
        df: Bang du lieu can lam sach.
        cau_hinh: Cau hinh tuy chinh, neu co.

    Tra ve:
        DataFrame da duoc lam sach.

    Ngoai le:
        DuLieuError: Khi du lieu khong hop le.
    """
    ten_bang = nhan_dien_bang(df)

    cau_hinh = cau_hinh if cau_hinh is not None else CauHinh()

    cac_lop_lam_sach: dict[str, type[BoLamSach]] = {
        "collisions": BoLamSachCollisions,
        "vehicles": BoLamSachVehicle,
        "casualties": BoLamSachCasualty,
    }

    bo_lam_sach = cac_lop_lam_sach[ten_bang](cau_hinh)

    return bo_lam_sach.lam_sach(df)