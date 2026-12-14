"""Làm sạch bảng vụ tai nạn và chọn các cột phục vụ ghép bảng."""

import logging
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BoLamSach, DuLieuError
from .tien_ich import (
    kiem_tra_bang,
    loai_ban_ghi_trung,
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
_COT_CHUAN_HOA = {
    "collision_index", "collision_ref_no", "speed_limit", "date", "time", "collision_year",
}
_LOGGER = logging.getLogger(__name__)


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
    """Đọc giới hạn tốc độ và nhận diện các cách viết của cùng một mã thiếu.

    Tham so:
        s: Cột tốc độ (mph) ở dạng số hoặc chuỗi.
        cau_hinh: Cấu hình mã thiếu của tốc độ. Giá trị None dùng YAML mặc định.

    Tra ve:
        Series Int64 giữ nguyên index, các mã thiếu đã cấu hình được thay bằng pd.NA.

    Ngoai le:
        DuLieuError: Khi giá trị còn lại không phải số nguyên hoặc cấu hình không đọc được.
    """
    c = cau_hinh if cau_hinh is not None else CauHinh()
    ma_thieu = c.lay("lam_sach.collisions.ma_thieu_toc_do")
    if not isinstance(ma_thieu, list) or any(type(x) not in (str, int, float) for x in ma_thieu):
        raise DuLieuError("ma_thieu_toc_do phải là danh sách các mã số hoặc chuỗi.")
    toc_do = xu_ly_ma_thieu(s, ma_thieu)
    ma_dang_so = pd.to_numeric(pd.Series(ma_thieu), errors="coerce").dropna()
    dang_so = pd.to_numeric(toc_do, errors="coerce")
    return chuyen_so_nguyen(toc_do.mask(dang_so.isin(ma_dang_so)))


def kiem_tra_nam_collisions(df: pd.DataFrame) -> None:
    """Đối chiếu năm ghi nhận với năm của ngày tai nạn.

    Tham so:
        df: Bảng đã chuẩn hóa date sang datetime và collision_year sang số nguyên.

    Tra ve:
        None. Các dòng thiếu ngày được giữ để phân tích các thuộc tính khác.

    Ngoai le:
        DuLieuError: Khi bảng rỗng, thiếu cột, hoặc có ngày nhưng năm thiếu hay sai.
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
    """Chuẩn hóa từng vụ tai nạn trước khi ghép với phương tiện và nạn nhân.

    Tham so:
        cau_hinh: Quy tắc nhận diện mã thiếu, khóa và định dạng của bảng collisions.

    Tra ve:
        Đối tượng dùng để làm sạch các bảng vụ tai nạn cùng lược đồ.

    Ngoai le:
        DuLieuError: Khi cấu hình không cung cấp đủ cột cho quy trình.
    """

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Kiểm tra cấu hình đầu vào của bộ làm sạch.

        Tham so:
            cau_hinh: Đối tượng CauHinh. Giá trị None dùng cấu hình mặc định.

        Tra ve:
            None.

        Ngoai le:
            DuLieuError: Khi YAML không hợp lệ hoặc loại bỏ cột cần chuẩn hóa.
        """
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh()
        self._cot_bat_buoc = self._cau_hinh.lay("lam_sach.collisions.cot_bat_buoc")
        thieu = _COT_CHUAN_HOA.difference(self._cot_bat_buoc)
        if thieu:
            raise DuLieuError(
                "lam_sach.collisions.cot_bat_buoc thiếu cột cần chuẩn hóa: "
                + ", ".join(sorted(thieu))
            )

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuẩn hóa mã định danh, tốc độ, ngày, giờ và năm trên bản sao.

        Tham so:
            df: Bảng vụ tai nạn có các cột bắt buộc và khóa theo YAML.

        Tra ve:
            Bảng mới giữ thứ tự, index và cột; loại bản sao trùng hoàn toàn.

        Ngoai le:
            DuLieuError: Khi bảng rỗng, thiếu cột, khóa thiếu hoặc trùng, giá trị
                không chuyển được sang kiểu yêu cầu, hoặc năm mâu thuẫn với ngày.
        """
        c = self._cau_hinh

        # 1. Kiểm tra cấu trúc bảng.
        if not isinstance(df, pd.DataFrame) or not df.columns.is_unique:
            raise DuLieuError("Cần một DataFrame có tên cột duy nhất cho bảng collisions.")
        _LOGGER.info("Bắt đầu làm sạch collisions: so_dong_vao=%d", len(df))
        kiem_tra_bang(df, self._cot_bat_buoc)

        # 2. Sao chép dữ liệu để bảo toàn bảng gốc.
        nguon = loai_ban_ghi_trung(df)
        ket_qua = nguon.copy()

        # 3. Chuẩn hóa mã định danh.
        ma_thieu = c.lay("lam_sach.collisions.ma_thieu_dinh_danh")
        for cot in ["collision_index", "collision_ref_no"]:
            ket_qua[cot] = chuan_hoa_ma_dinh_danh(
                ket_qua[cot], ma_thieu
            )

        # 4. Chuẩn hóa giới hạn tốc độ.
        ket_qua["speed_limit"] = chuan_hoa_gioi_han_toc_do(
            ket_qua["speed_limit"], cau_hinh=c
        )

        # 5. Chuẩn hóa ngày.
        ket_qua["date"] = chuan_hoa_ngay(
            ket_qua["date"], c.lay("lam_sach.collisions.dinh_dang_ngay")
        )

        # 6. Chuẩn hóa giờ.
        ket_qua["time"] = chuan_hoa_gio(
            ket_qua["time"], c.lay("lam_sach.collisions.dinh_dang_gio")
        )

        # 7. Chuẩn hóa năm và kiểm tra tính nhất quán với ngày.
        ket_qua["collision_year"] = chuyen_so_nguyen(
            ket_qua["collision_year"]
        )
        kiem_tra_nam_collisions(ket_qua)

        # Khóa tùy chỉnh có thể chứa cột vừa đổi kiểu hoặc vừa xử lý mã thiếu.
        kiem_tra_khoa(ket_qua, c.lay("lam_sach.collisions.khoa"))

        so_ma_thieu = (nguon["speed_limit"].notna() & ket_qua["speed_limit"].isna()).sum()
        _LOGGER.info(
            "Đã làm sạch collisions: so_dong_ra=%d so_dong_bi_loai=%d "
            "so_ma_toc_do_chuyen_thieu=%d (mã thiếu theo cấu hình)",
            len(ket_qua), len(df) - len(ket_qua), so_ma_thieu,
        )
        return ket_qua


def lam_sach_collisions(
    df: pd.DataFrame,
    *,
    cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Làm sạch các vụ tai nạn qua BoLamSachCollisions.

    Tham so:
        df: Bảng vụ tai nạn cần chuẩn hóa.
        cau_hinh: Cấu hình tùy chọn cho bộ làm sạch.

    Tra ve:
        Bản sao đã chuẩn hóa, giữ thứ tự các dòng không trùng.

    Ngoai le:
        DuLieuError: Khi dữ liệu hoặc cấu hình vi phạm quy tắc của bộ làm sạch.
    """
    return BoLamSachCollisions(cau_hinh=cau_hinh).lam_sach(df)


def chon_thuoc_tinh_collisions(
    df: pd.DataFrame,
    *,
    cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Chọn các cột vụ tai nạn phục vụ phân tích và ghép bảng.

    Tham so:
        df: Bảng vụ tai nạn đã làm sạch.
        cau_hinh: Cấu hình chứa danh sách cột phân tích theo thứ tự cần xuất.

    Tra ve:
        Bản sao của các cột đã chọn, giữ nguyên index.

    Ngoai le:
        DuLieuError: Khi bảng rỗng, thiếu cột nghiên cứu hoặc cấu hình không đọc được.
    """
    c = cau_hinh if cau_hinh is not None else CauHinh()
    cac_cot = c.lay("lam_sach.collisions.cot_phan_tich")
    if not isinstance(df, pd.DataFrame) or not df.columns.is_unique:
        raise DuLieuError("Cần một DataFrame có tên cột duy nhất cho bảng collisions.")
    if len(set(cac_cot)) != len(cac_cot):
        raise DuLieuError("cot_phan_tich của bảng collisions có tên cột trùng.")
    kiem_tra_bang(df, cac_cot)
    return df[cac_cot].copy()
