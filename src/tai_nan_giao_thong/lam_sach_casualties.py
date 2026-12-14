from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BoLamSach, DuLieuError
from .tien_ich import (
    chuan_hoa_danh_muc,
    chuan_hoa_ma_dinh_danh,
    chuyen_so_nguyen,
    kiem_tra_bang,
    loai_ban_ghi_trung,
    kiem_tra_mien_danh_muc,
    doi_nhan_sang_ma,
    kiem_tra_khoa,
    xu_ly_ma_thieu,
)


_CAU_HINH_CU = {
    "COT_BAT_BUOC_CASUALTY": "lam_sach.casualties.cot_bat_buoc",
    "KHOA_CASUALTY": "lam_sach.casualties.khoa",
    "MA_THIEU_CASUALTY": "lam_sach.ma_thieu_chung",
    "COT_PHAN_TICH_CASUALTY": "lam_sach.casualties.cot_phan_tich",
    "COT_MA_THIEU_CASUALTY": "lam_sach.casualties.cot_ma_thieu",
    "COT_MA_PHAN_LOAI_INT": "lam_sach.casualties.cot_ma_phan_loai",
    "BANG_MA_THUONG_TICH": "lam_sach.casualties.ma_thuong_tich",
    "NHOM_TUOI_CASUALTY": "lam_sach.casualties.nhom_tuoi",
    "CASUALTY_12_COLS": "lam_sach.casualties.cot_phan_tich",
    "AGE_BANDS": "lam_sach.casualties.nhom_tuoi",
}

def __getattr__(ten: str) -> Any:
    """Giữ tương thích với các hằng cũ, lấy giá trị từ YAML."""
    if ten not in _CAU_HINH_CU:
        raise AttributeError(ten)
    gia_tri = CauHinh().lay(_CAU_HINH_CU[ten])
    if ten in ("AGE_BANDS", "NHOM_TUOI_CASUALTY"):
        return {ma: tuple(khoang) for ma, khoang in gia_tri.items()}
    return gia_tri


class BoLamSachCasualty(BoLamSach):
    """Bộ làm sạch Casualties, quản lý quy tắc qua cấu hình chung."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        self._cau_hinh = cau_hinh if cau_hinh is not None else CauHinh()
        self._quy_tac = self._cau_hinh.lay("lam_sach.casualties")
        self._ma_thieu = self._cau_hinh.lay("lam_sach.ma_thieu_chung")

    def chuan_hoa_khoa(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa ma vu tai nan va kiem tra khoa nan nhan, ma phuong tien."""
        kiem_tra_bang(df, [*self._quy_tac["khoa"], "vehicle_reference"])
        ket_qua = df.copy()

        for cot in ["collision_index", "collision_ref_no"]:
            if cot in ket_qua.columns:
                ket_qua[cot] = chuan_hoa_ma_dinh_danh(
                    ket_qua[cot], self._ma_thieu
                )

        for cot in ["vehicle_reference", "casualty_reference"]:
            gia_tri = xu_ly_ma_thieu(ket_qua[cot], self._ma_thieu)
            ket_qua[cot] = chuyen_so_nguyen(gia_tri)
            if ket_qua[cot].isna().any() or ket_qua[cot].le(0).any():
                raise DuLieuError(f"{cot} phải là số nguyên dương và không được thiếu")

        kiem_tra_khoa(ket_qua, self._quy_tac["khoa"])
        return ket_qua

    def chuan_hoa_tuoi(
        self,
        s: pd.Series
    ) -> pd.Series:
        """Chuan hoa tuoi nan nhan va kiem tra khoang tu 0 den 120."""

        tuoi = chuyen_so_nguyen(xu_ly_ma_thieu(s, self._ma_thieu))
        if (tuoi.notna() & ~tuoi.between(self._quy_tac["tuoi_toi_thieu"], self._quy_tac["tuoi_toi_da"])).any():
            raise DuLieuError(
                f"Tuổi nạn nhân phải nằm trong khoảng {self._quy_tac['tuoi_toi_thieu']} "
                f"đến {self._quy_tac['tuoi_toi_da']}"
            )
        return tuoi

    def chuan_hoa_phan_loai(
        self,
        df: pd.DataFrame,
        bang_ma_bo_sung: dict[str, dict[int, str]] | None = None,
    ) -> pd.DataFrame:
        """Chuan hoa ma phan loai va gan nhan theo bang ma neu duoc cung cap."""
        ket_qua = df.copy()
        for cot in self._quy_tac["cot_ma_thieu"]:
            if cot == "age_of_casualty":
                continue
            if cot in ket_qua.columns:
                ket_qua[cot] = chuyen_so_nguyen(
                    xu_ly_ma_thieu(ket_qua[cot], self._ma_thieu)
                )

        for cot in self._quy_tac["cot_ma_phan_loai"]:
            if cot in ket_qua.columns:
                if cot == "casualty_severity":
                    ket_qua[cot] = doi_nhan_sang_ma(
                        ket_qua[cot], self._quy_tac["ma_thuong_tich"]
                    )
                else:
                    ket_qua[cot] = chuyen_so_nguyen(ket_qua[cot])

        for cot, mien in self._quy_tac["mien_danh_muc"].items():
            if cot in ket_qua.columns:
                kiem_tra_mien_danh_muc(ket_qua[cot], mien)

        if "lsoa_of_casualty" in ket_qua.columns:
            ket_qua["lsoa_of_casualty"] = chuan_hoa_ma_dinh_danh(
                ket_qua["lsoa_of_casualty"], [""]
            )

        if bang_ma_bo_sung:
            for cot, bang_ma in bang_ma_bo_sung.items():
                if cot in ket_qua.columns:
                    ket_qua[cot] = chuan_hoa_danh_muc(ket_qua[cot], bang_ma)
        return ket_qua

    def kiem_tra_nam(
        self,
        df: pd.DataFrame
    ) -> None:
        """Kiem tra nam tai nan co du va khop voi bon ky tu dau cua ma vu."""
        kiem_tra_bang(df, ["collision_index", "collision_year"])
        nam = df["collision_year"]
        nam_tu_ma = pd.to_numeric(df["collision_index"].str[:4], errors="coerce")
        sai_nam = nam.isna() | nam_tu_ma.isna() | nam_tu_ma.ne(nam)
        if sai_nam.any():
            raise DuLieuError(f"Có {sai_nam.sum()} dòng thiếu năm hoặc năm không khớp mã vụ")

    def kiem_tra_nhom_tuoi(
        self,
        df: pd.DataFrame
    ) -> None:
        """Kiem tra tuoi va nhom tuoi co khop nhau va cung thieu hay khong."""
        kiem_tra_bang(df, ["age_of_casualty", "age_band_of_casualty"])
        tuoi = df["age_of_casualty"]
        nhom = df["age_band_of_casualty"]

        if not tuoi.isna().equals(nhom.isna()):
            raise DuLieuError("Thiếu tuổi hoặc nhóm tuổi")
        if (nhom.notna() & ~nhom.isin(self._quy_tac["nhom_tuoi"].keys())).any():
            raise DuLieuError("Mã nhóm tuổi không hợp lệ")

        can_duoi = nhom.map({ma: khoang[0] for ma, khoang in self._quy_tac["nhom_tuoi"].items()})
        can_tren = nhom.map({ma: khoang[1] for ma, khoang in self._quy_tac["nhom_tuoi"].items()})
        sai_tuoi = tuoi.notna() & ~tuoi.between(can_duoi, can_tren)
        if sai_tuoi.any():
            raise DuLieuError(f"Có {sai_tuoi.sum()} dòng có tuổi không khớp nhóm tuổi")

    def kiem_tra_mien_thuong_tich(
        self,
        df: pd.DataFrame,
        chuyen_category: bool = False,
    ) -> pd.DataFrame:
        """Kiem tra ma thuong tich 1, 2, 3 va tuy chon chuyen ma thanh nhan."""
        kiem_tra_bang(df, ["casualty_severity"])
        ket_qua = df.copy()
        ma = doi_nhan_sang_ma(ket_qua["casualty_severity"], self._quy_tac["ma_thuong_tich"])
        if ma.isna().any():
            raise DuLieuError("Mức độ thương tích không được thiếu")
        nhan = chuan_hoa_danh_muc(ma, self._quy_tac["ma_thuong_tich"])
        ket_qua["casualty_severity"] = nhan if chuyen_category else ma
        return ket_qua

    def lam_sach(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Lam sach bang nan nhan, loai ban sao trung va giu cac cot dau vao."""

        # 1. Kiểm tra các cột bắt buộc
        kiem_tra_bang(df, self._quy_tac["cot_bat_buoc"])

        # 2. Chuẩn hóa và kiểm tra khóa
        ket_qua = self.chuan_hoa_khoa(loai_ban_ghi_trung(df))

        # 3. Chuẩn hóa tuổi nạn nhân
        ket_qua["age_of_casualty"] = self.chuan_hoa_tuoi(
            ket_qua["age_of_casualty"]
        )

        # 4. Chuẩn hóa mã phân loại và kiểm tra nhóm tuổi
        ket_qua = self.chuan_hoa_phan_loai(ket_qua)
        self.kiem_tra_nhom_tuoi(ket_qua)

        # 5. Kiểm tra mức độ thương tích
        ket_qua = self.kiem_tra_mien_thuong_tich(ket_qua)

        # 6. Chuẩn hóa và kiểm tra năm tai nạn
        ket_qua["collision_year"] = chuyen_so_nguyen(
            xu_ly_ma_thieu(ket_qua["collision_year"], self._ma_thieu)
        )
        self.kiem_tra_nam(ket_qua)

        return ket_qua

    def chon_thuoc_tinh(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chon 12 thuoc tinh phuc vu nghien cuu."""

        kiem_tra_bang(df, self._quy_tac["cot_phan_tich"])
        return df[self._quy_tac["cot_phan_tich"]].copy()

    def kiem_tra_nhat_quan(
        self,
        df: pd.DataFrame
    ) -> None:
        """Kiem tra nam tai nan va nhom tuoi nan nhan."""

        self.kiem_tra_nam(df)
        self.kiem_tra_nhom_tuoi(df)

    def xu_ly_thieu(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuyen ma thieu thanh pd.NA va chuan hoa bon cot ve kieu Int64."""
        kiem_tra_bang(df, self._quy_tac["cot_ma_thieu"])
        ket_qua = df.copy()
        for cot in self._quy_tac["cot_ma_thieu"]:
            gia_tri = xu_ly_ma_thieu(ket_qua[cot], self._ma_thieu)
            ket_qua[cot] = chuyen_so_nguyen(gia_tri)
        return ket_qua

    def lam_sach_day_du(
        self,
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

        ket_qua = self.lam_sach(df_raw)
        if chuyen_category_severity:
            ket_qua = self.kiem_tra_mien_thuong_tich(ket_qua, chuyen_category=True)
        if return_selected:
            return ket_qua, self.chon_thuoc_tinh(ket_qua)
        return ket_qua


def chuan_hoa_khoa_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().chuan_hoa_khoa(df)


def chuan_hoa_tuoi_casualty(
    s: pd.Series
) -> pd.Series:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().chuan_hoa_tuoi(s)


def chuan_hoa_phan_loai_casualty(
    df: pd.DataFrame,
    bang_ma_bo_sung: dict[str, dict[int, str]] | None = None,
) -> pd.DataFrame:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().chuan_hoa_phan_loai(df, bang_ma_bo_sung)


def kiem_tra_nam_casualty(
    df: pd.DataFrame
) -> None:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().kiem_tra_nam(df)


def kiem_tra_nhom_tuoi_casualty(
    df: pd.DataFrame
) -> None:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().kiem_tra_nhom_tuoi(df)


def kiem_tra_mien_thuong_tich_casualty(
    df: pd.DataFrame,
    chuyen_category: bool = False,
) -> pd.DataFrame:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().kiem_tra_mien_thuong_tich(df, chuyen_category)


def lam_sach_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().lam_sach(df)


def chon_thuoc_tinh_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().chon_thuoc_tinh(df)


def kiem_tra_nhat_quan_casualty(
    df: pd.DataFrame
) -> None:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().kiem_tra_nhat_quan(df)


def xu_ly_thieu_casualty(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().xu_ly_thieu(df)


def lam_sach_casualties(
    df_raw: pd.DataFrame,
    return_selected: bool = False,
    chuyen_category_severity: bool = False,
) -> pd.DataFrame | tuple[pd.DataFrame, pd.DataFrame]:
    """Hàm tương thích với mã gọi trước CV38."""
    return BoLamSachCasualty().lam_sach_day_du(df_raw, return_selected, chuyen_category_severity)


BoLamSachCasualties = BoLamSachCasualty
chon_12_thuoc_tinh_casualty = chon_thuoc_tinh_casualty
chon_thuoc_tinh_casualties = chon_thuoc_tinh_casualty
