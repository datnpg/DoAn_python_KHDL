import pandas as pd

from .lop_co_so import BoLamSach, DuLieuError
from .cau_hinh import CauHinh
from .lam_sach_collisions import BoLamSachCollisions
from .lam_sach_vehicles import BoLamSachVehicle
from .lam_sach_casualties import BoLamSachCasualty
from .thong_ke_lam_sach import ThongKeLamSach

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

class BoLamSachTuDong(BoLamSach):
    """Chọn bộ làm sạch theo các cột đặc trưng của bảng.

    Tham so:
        cau_hinh: Quy tắc dùng chung cho các bảng.
    Tra ve:
        Bộ điều phối tái sử dụng được với cùng cấu hình.
    Ngoai le:
        DuLieuError: Khi phương thức lam_sach gặp bảng không hợp lệ.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self._cau_hinh = cau_hinh

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Nhận diện và làm sạch một bảng STATS19.

        Tham so:
            df: Bảng nguồn.
        Tra ve:
            Bản sao đã làm sạch theo cấu hình.
        Ngoai le:
            DuLieuError: Khi bảng không xác định hoặc vi phạm quy tắc làm sạch.
        """
        cac_lop = {
            "collisions": BoLamSachCollisions,
            "vehicles": BoLamSachVehicle,
            "casualties": BoLamSachCasualty,
        }
        return cac_lop[nhan_dien_bang(df)](self._cau_hinh).lam_sach(df)


    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Dem bon loai thay doi sau khi lam sach tu dong.

        Tham so:
            truoc: DataFrame truoc lam sach.
            sau: DataFrame sau lam sach, con giu khoa.

        Tra ve:
            Tu dien bon so dem nguyen.

        Ngoai le:
            DuLieuError: Khi bang khong hop le hoac khong doi chieu duoc.
        """
        ten = nhan_dien_bang(truoc)
        return ThongKeLamSach(self._cau_hinh, ten).dem(truoc, sau)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Tu dong nhan dien va lam sach bang du lieu.

    Tham so:
        df: Bang du lieu can lam sach.

    Tra ve:
        DataFrame da duoc lam sach.

    Ngoai le:
        DuLieuError: Khi du lieu khong hop le.
    """
    return BoLamSachTuDong(CauHinh()).lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Đếm các thao tác quan sát được trên cùng một bảng STATS19.

    Tham so:
        truoc: Bảng nguồn trước làm sạch.
        sau: Bảng đã làm sạch hoặc bảng chọn cột còn giữ khóa.
    Tra ve:
        Bốn số đếm về ô thiếu, dòng trùng, định dạng và danh mục.
    Ngoai le:
        DuLieuError: Khi không thể ghép khóa hoặc giải thích thay đổi.
    """
    return BoLamSachTuDong(CauHinh()).thong_ke(truoc, sau)
