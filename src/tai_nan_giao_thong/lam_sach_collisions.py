
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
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


# Tương thích với các tên hằng cũ; YAML vẫn là nguồn cấu hình duy nhất.
_CAU_HINH_CU = {
    "COT_BAT_BUOC_COLLISIONS": "lam_sach.collisions.cot_bat_buoc",
    "COT_PHAN_TICH_COLLISIONS": "lam_sach.collisions.cot_phan_tich",
}


def __getattr__(ten: str) -> Any:
    """Đọc cấu hình mặc định khi mã cũ truy cập tên hằng."""
    if ten not in _CAU_HINH_CU:
        raise AttributeError(ten)
    return CauHinh().lay(_CAU_HINH_CU[ten])


def chuan_hoa_gioi_han_toc_do(
    s: pd.Series,
    *,
    cau_hinh: CauHinh | None = None,
) -> pd.Series:
    """Chuẩn hóa tốc độ về Int64; mã thiếu lấy từ cấu hình.

    Mặc định mã -1 được chuyển thành giá trị thiếu. DuLieuError được
    phát sinh khi gặp giá trị không phải số nguyên hợp lệ.
    """
    c = cau_hinh if cau_hinh is not None else CauHinh()
    ma_thieu = c.lay("lam_sach.collisions.ma_thieu_toc_do")
    return chuyen_so_nguyen(xu_ly_ma_thieu(s, ma_thieu))


def kiem_tra_nam_collisions(df: pd.DataFrame) -> None:
    """Kiểm tra năm tai nạn khớp với ngày đã chuẩn hóa.

    Nếu ngày có giá trị, năm phải tồn tại và khớp với năm của ngày.
    Ngày thiếu được chấp nhận theo quy tắc nghiệp vụ hiện hành.
    """
    kiem_tra_bang(df, ["date", "collision_year"])
    ngay = df["date"]
    nam = df["collision_year"]

    khong_hop_le = ngay.notna() & (
        nam.isna() | ngay.dt.year.ne(nam).fillna(False)
    )

    if khong_hop_le.any():
        raise DuLieuError(
            f"Có {khong_hop_le.sum()} bản ghi "
            "không nhất quán giữa ngày và năm"
        )


class BoLamSachCollisions(BoLamSach):
    """Bộ làm sạch bảng Collisions, triển khai hợp đồng BoLamSach."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Dùng cấu hình được truyền vào hoặc cấu hình YAML mặc định."""
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh()

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Trả về bảng đã làm sạch, không thay đổi dữ liệu đầu vào.

        Bảo toàn số dòng, thứ tự dòng, index và các cột hiện có.
        Phát sinh DuLieuError khi dữ liệu vi phạm quy tắc làm sạch.
        """
        c = self._cau_hinh

        # 1. Kiểm tra cấu trúc bảng.
        kiem_tra_bang(df, c.lay("lam_sach.collisions.cot_bat_buoc"))

        # 2. Sao chép dữ liệu để bảo toàn bảng gốc.
        ket_qua = df.copy()

        # 3. Chuẩn hóa mã định danh.
        ma_thieu = c.lay("lam_sach.collisions.ma_thieu_dinh_danh")
        for cot in ["collision_index", "collision_ref_no"]:
            ket_qua[cot] = chuan_hoa_ma_dinh_danh(
                ket_qua[cot], ma_thieu
            )

        # 4. Kiểm tra tính toàn vẹn của khóa chính.
        kiem_tra_khoa(ket_qua, c.lay("lam_sach.collisions.khoa"))

        # 5. Chuẩn hóa giới hạn tốc độ.
        ket_qua["speed_limit"] = chuan_hoa_gioi_han_toc_do(
            ket_qua["speed_limit"], cau_hinh=c
        )

        # 6. Chuẩn hóa ngày.
        ket_qua["date"] = chuan_hoa_ngay(
            ket_qua["date"], c.lay("lam_sach.collisions.dinh_dang_ngay")
        )

        # 7. Chuẩn hóa giờ.
        ket_qua["time"] = chuan_hoa_gio(
            ket_qua["time"], c.lay("lam_sach.collisions.dinh_dang_gio")
        )

        # 8. Chuẩn hóa năm và kiểm tra tính nhất quán với ngày.
        ket_qua["collision_year"] = chuyen_so_nguyen(
            ket_qua["collision_year"]
        )
        kiem_tra_nam_collisions(ket_qua)

        # 9. Trả về bảng đầy đủ đã làm sạch.
        return ket_qua


def lam_sach_collisions(
    df: pd.DataFrame,
    *,
    cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Giao diện tương thích với notebook và module ghép bảng cũ.

    Quy trình xử lý chỉ được triển khai trong BoLamSachCollisions.
    """
    return BoLamSachCollisions(cau_hinh=cau_hinh).lam_sach(df)


def chon_thuoc_tinh_collisions(
    df: pd.DataFrame,
    *,
    cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Trả về bản sao các cột nghiên cứu theo thứ tự trong YAML.

    Cấu hình mặc định chọn 13 thuộc tính. Phát sinh DuLieuError khi
    bảng rỗng hoặc thiếu cột nghiên cứu.
    """
    c = cau_hinh if cau_hinh is not None else CauHinh()
    cac_cot = c.lay("lam_sach.collisions.cot_phan_tich")
    kiem_tra_bang(df, cac_cot)
    return df[cac_cot].copy()
