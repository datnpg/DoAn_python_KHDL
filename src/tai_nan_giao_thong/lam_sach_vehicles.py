from typing import Any

import pandas as pd

from .cau_hinh import CauHinh

from .lop_co_so import BoLamSach, DuLieuError

from .tien_ich import (
    kiem_tra_bang,
    loai_ban_ghi_trung,
    kiem_tra_mien_danh_muc,
    xu_ly_ma_thieu,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_khoa,
)

# Cac ten hang cu van duoc ho tro cho notebook va test.
_CAU_HINH_CU = {
    "COT_BAT_BUOC_VEHICLE": "lam_sach.vehicles.cot_bat_buoc",
    "KHOA_VEHICLE": "lam_sach.vehicles.khoa",
    "MA_THIEU_VEHICLE": "lam_sach.ma_thieu_chung"
}


def __getattr__(ten: str) -> Any:
    """Doc gia tri tu YAML khi ma cu truy cap ten hang."""
    if ten not in _CAU_HINH_CU:
        raise AttributeError(ten)
    gia_tri = CauHinh().lay(_CAU_HINH_CU[ten])
    return gia_tri


def chuan_hoa_khoa_vehicle(
    df: pd.DataFrame,
    *, cau_hinh: CauHinh | None = None
) -> pd.DataFrame:
    """Chuẩn hóa và kiểm tra khóa chính bảng Vehicle."""
    c = cau_hinh if cau_hinh is not None else CauHinh()

    kiem_tra_bang(df, c.lay("lam_sach.vehicles.khoa"))

    ket_qua = df.copy()

    ket_qua["collision_index"] = chuan_hoa_ma_dinh_danh(
        ket_qua["collision_index"],
        c.lay("lam_sach.ma_thieu_chung")
    )

    ket_qua["vehicle_reference"] = chuyen_so_nguyen(
        xu_ly_ma_thieu(
            ket_qua["vehicle_reference"],
            c.lay("lam_sach.ma_thieu_chung")
        )
    )

    kiem_tra_khoa(ket_qua, c.lay("lam_sach.vehicles.khoa"))

    if (ket_qua["vehicle_reference"] <= 0).any():
        raise DuLieuError(
            "vehicle_reference phải lớn hơn 0"
        )

    return ket_qua

def chuan_hoa_tuoi_vehicle(
    s: pd.Series,
    *, cau_hinh: CauHinh | None = None
) -> pd.Series:
    """Chuẩn hóa tuổi phương tiện hoặc người lái."""
    c = cau_hinh if cau_hinh is not None else CauHinh()

    ket_qua = xu_ly_ma_thieu(
        s,
        c.lay("lam_sach.ma_thieu_chung")
    )

    ket_qua = chuyen_so_nguyen(ket_qua)

    if (ket_qua < c.lay("lam_sach.vehicles.tuoi_toi_thieu")).any():
        raise DuLieuError(
            f"Cột {s.name}: tồn tại tuổi âm"
        )

    return ket_qua

def chuan_hoa_phan_loai_vehicle(
    df: pd.DataFrame,
    *, cau_hinh: CauHinh | None = None
) -> pd.DataFrame:
    """Chuẩn hóa mã phân loại phương tiện."""
    c = cau_hinh if cau_hinh is not None else CauHinh()

    cac_cot = c.lay("lam_sach.vehicles.cot_ma_phan_loai")

    kiem_tra_bang(df, cac_cot)

    ket_qua = df.copy()

    for cot in cac_cot:
        ket_qua[cot] = chuyen_so_nguyen(
            xu_ly_ma_thieu(
                ket_qua[cot],
                c.lay("lam_sach.ma_thieu_chung")
            )
        )

    for cot, mien in c.lay("lam_sach.vehicles.mien_danh_muc").items():
        if cot in ket_qua.columns:
            kiem_tra_mien_danh_muc(ket_qua[cot], mien)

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


class BoLamSachVehicle(BoLamSach):
    """Bo lam sach bang Vehicle, trien khai hop dong BoLamSach."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Su dung cau hinh duoc truyen vao hoac YAML mac dinh."""
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh()

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach Vehicle, loai ban sao trung hoan toan, bao toan bang goc.

        Tra ve DataFrame moi; phat sinh DuLieuError neu du lieu
        vi pham quy tac lam sach.
        """
        c = self._cau_hinh

        # 1. Kiểm tra cấu trúc bảng
        kiem_tra_bang(
            df,
            c.lay("lam_sach.vehicles.cot_bat_buoc")
        )

        # 2. Chuẩn hóa và kiểm tra khóa chính
        ket_qua = chuan_hoa_khoa_vehicle(loai_ban_ghi_trung(df), cau_hinh=c)

        # 3. Chuẩn hóa tuổi phương tiện
        ket_qua["age_of_vehicle"] = chuan_hoa_tuoi_vehicle(
            ket_qua["age_of_vehicle"], cau_hinh=c
        )

        # Xử lý giá trị tuổi phương tiện bất hợp lý
        ket_qua["age_of_vehicle"] = xu_ly_ma_thieu(
            ket_qua["age_of_vehicle"],
            c.lay("lam_sach.vehicles.tuoi_xe_bat_thuong")
        )

        # 4. Chuẩn hóa tuổi người lái
        ket_qua["age_of_driver"] = chuan_hoa_tuoi_vehicle(
            ket_qua["age_of_driver"], cau_hinh=c
        )

        # 5. Chuẩn hóa mã phân loại
        ket_qua = chuan_hoa_phan_loai_vehicle(ket_qua, cau_hinh=c)

        # 6. Chuẩn hóa năm tai nạn
        ket_qua["collision_year"] = chuyen_so_nguyen(
            xu_ly_ma_thieu(
                ket_qua["collision_year"],
                c.lay("lam_sach.ma_thieu_chung")
            )
        )

        # 7. Kiểm tra tính nhất quán của năm
        kiem_tra_nam_vehicle(ket_qua)

        # 8. Trả về bảng đã làm sạch
        return ket_qua


def lam_sach_vehicle(
    df: pd.DataFrame,
    *,
    cau_hinh: CauHinh | None = None
) -> pd.DataFrame:
    """Giao dien tuong thich voi notebook va module ghep bang.

    Quy trinh lam sach chi duoc trien khai trong BoLamSachVehicle.
    """
    return BoLamSachVehicle(cau_hinh=cau_hinh).lam_sach(df)


def chon_thuoc_tinh_vehicle(
    df: pd.DataFrame,
    *, cau_hinh: CauHinh | None = None
) -> pd.DataFrame:
    """Lựa chọn 7 thuộc tính phục vụ nghiên cứu."""
    c = cau_hinh if cau_hinh is not None else CauHinh()

    kiem_tra_bang(
        df,
        c.lay("lam_sach.vehicles.cot_phan_tich")
    )

    return df[c.lay("lam_sach.vehicles.cot_phan_tich")].copy()
