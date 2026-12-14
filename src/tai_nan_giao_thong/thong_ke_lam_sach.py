"""Đối chiếu hai phiên bản của một bảng STATS19 theo khóa nghiệp vụ."""

import pandas as pd

from .cau_hinh import CauHinh
from .lam_sach_collisions import chuan_hoa_gioi_han_toc_do
from .lop_co_so import DuLieuError
from .tien_ich import (
    chuan_hoa_gio, chuan_hoa_ma_dinh_danh, chuan_hoa_ngay, chuyen_so_nguyen, kiem_tra_bang,
    xu_ly_ma_thieu,
)


class ThongKeLamSach:
    """Đếm những thay đổi có thể đối chiếu theo quy tắc của bộ làm sạch.

    Tham so:
        cau_hinh: Cấu hình đã dùng để làm sạch.
        ten_bang: Tên bảng nguồn trong YAML.
    Tra ve:
        Đối tượng so sánh các lần làm sạch cùng loại bảng.
    Ngoai le:
        DuLieuError: Khi thiếu quy tắc của bảng được chọn.
    """

    def __init__(self, cau_hinh: CauHinh, ten_bang: str) -> None:
        self._cau_hinh = cau_hinh
        self._ten_bang = ten_bang
        self._quy_tac = cau_hinh.lay(f"lam_sach.{ten_bang}")
        self._khoa = self._quy_tac["khoa"]
        self._ma_thieu = self._quy_tac.get(
            "ma_thieu_dinh_danh", cau_hinh.lay("lam_sach.ma_thieu_chung")
        )

    def _gan_khoa(self, df: pd.DataFrame, *, bang_nguon: bool) -> pd.DataFrame:
        khoa = df[self._khoa].copy()
        for cot in self._khoa:
            if cot in ("vehicle_reference", "casualty_reference"):
                khoa[cot] = chuyen_so_nguyen(khoa[cot])
                if khoa[cot].le(0).any():
                    raise DuLieuError(f"Khóa {cot} phải dương.")
            elif cot in ("collision_index", "collision_ref_no"):
                khoa[cot] = chuan_hoa_ma_dinh_danh(khoa[cot], self._ma_thieu)
            elif bang_nguon and cot == "speed_limit":
                khoa[cot] = chuan_hoa_gioi_han_toc_do(khoa[cot], cau_hinh=self._cau_hinh)
            elif bang_nguon and cot == "date":
                khoa[cot] = chuan_hoa_ngay(khoa[cot], self._quy_tac["dinh_dang_ngay"])
            elif bang_nguon and cot == "time":
                khoa[cot] = chuan_hoa_gio(khoa[cot], self._quy_tac["dinh_dang_gio"])
            elif bang_nguon and cot == "collision_year":
                khoa[cot] = chuyen_so_nguyen(khoa[cot])
        if khoa.isna().any().any():
            raise DuLieuError("Thiếu giá trị khóa khi đối chiếu bảng.")
        return df.set_axis(pd.MultiIndex.from_frame(khoa))

    def _ma_thieu_hop_le(self, s: pd.Series) -> pd.Series:
        """Chi chap nhan ma thieu theo quy tac cua tung cot, khong suy dien du lieu."""
        cot = s.name
        chung = self._cau_hinh.lay("lam_sach.ma_thieu_chung")
        if self._ten_bang == "collisions":
            if cot == "speed_limit":
                return chuan_hoa_gioi_han_toc_do(s, cau_hinh=self._cau_hinh).isna()
            if cot in ("collision_index", "collision_ref_no"):
                return chuan_hoa_ma_dinh_danh(s, self._ma_thieu).isna()
        elif self._ten_bang == "vehicles":
            if cot == "age_of_vehicle":
                so = pd.to_numeric(xu_ly_ma_thieu(s, chung), errors="coerce")
                return xu_ly_ma_thieu(s, chung).isna() | so.isin(
                    self._quy_tac["tuoi_xe_bat_thuong"]
                )
            if cot in ("age_of_driver", "vehicle_reference", "collision_year",
                       *self._quy_tac["cot_ma_phan_loai"]):
                return xu_ly_ma_thieu(s, chung).isna()
            if cot == "collision_index":
                return chuan_hoa_ma_dinh_danh(s, chung).isna()
        elif self._ten_bang == "casualties":
            if cot in ("collision_index", "collision_ref_no"):
                return chuan_hoa_ma_dinh_danh(s, chung).isna()
            if cot == "lsoa_of_casualty":
                return chuan_hoa_ma_dinh_danh(s, [""]).isna()
            if cot in ("collision_year", "vehicle_reference", "casualty_reference",
                       *self._quy_tac["cot_ma_thieu"]):
                return xu_ly_ma_thieu(s, chung).isna()
        return pd.Series(False, index=s.index)

    def _dem_o(self, a: pd.Series, b: pd.Series, dem: dict[str, int]) -> None:
        if a.equals(b):
            return
        thieu_a, thieu_b = a.isna(), b.isna()
        # Khong co quy tac dien gia tri thieu bang gia tri moi trong du an.
        if (thieu_a & ~thieu_b).any():
            raise DuLieuError(f"Cột {a.name}: phát sinh giá trị từ ô thiếu")
        moi_thieu = ~thieu_a & thieu_b
        if moi_thieu.any():
            if not self._ma_thieu_hop_le(a.loc[moi_thieu]).all():
                raise DuLieuError(f"Cột {a.name}: chuyển NA không đúng quy tắc")
            dem["gia_tri_thieu"] += int(moi_thieu.sum())
        du = ~(thieu_a | thieu_b)
        cu, moi = a[du].astype(object), b[du].astype(object)
        doi = cu.ne(moi)
        if not doi.any():
            return
        cu, moi = cu[doi], moi[doi]
        cot = a.name
        if cot == "casualty_severity" and "ma_thuong_tich" in self._quy_tac:
            bang_ma = self._quy_tac["ma_thuong_tich"]
            ma_cu = pd.to_numeric(cu, errors="coerce")
            ma_moi = pd.to_numeric(moi, errors="coerce")
            nguoc = {nhan.strip().casefold(): ma for ma, nhan in bang_ma.items()}
            nhan_cu = cu.astype("string").str.strip().str.casefold().map(nguoc)
            # Ma -> nhan (giao dien tuy chon) hoac nhan -> ma (giao dien chinh).
            doi_nhan = ma_cu.map(bang_ma).eq(moi).fillna(False)
            doi_ma = ma_cu.isna() & nhan_cu.notna() & nhan_cu.eq(ma_moi).fillna(False)
            chuan_nhan = ma_cu.isna() & nhan_cu.map(bang_ma).eq(moi).fillna(False)
            doi = doi_nhan | doi_ma | chuan_nhan
            dem["danh_muc_chuan_hoa"] += int(doi.sum())
            cu, moi = cu[~doi], moi[~doi]
        if cu.empty:
            return
        if cot == "date" and "dinh_dang_ngay" in self._quy_tac:
            dinh_dang = self._quy_tac["dinh_dang_ngay"]
            chuan = pd.to_datetime(cu, format=dinh_dang, errors="coerce")
            # Ngày CSV đúng định dạng nguồn chỉ đổi kiểu lưu trữ.
            dung_san = cu.eq(chuan.dt.strftime(dinh_dang)) & chuan.eq(moi)
            chuan, cu, moi = chuan[~dung_san], cu[~dung_san], moi[~dung_san]
        elif cot == "time" and "dinh_dang_gio" in self._quy_tac:
            gio = pd.to_datetime(cu, format=self._quy_tac["dinh_dang_gio"], errors="coerce")
            chuan = gio.dt.strftime("%H:%M")
        elif pd.api.types.is_numeric_dtype(b):
            chuan = pd.to_numeric(cu, errors="coerce")
        else:
            chuan = cu.astype("string").str.strip()
        if not chuan.eq(moi).fillna(False).all():
            raise DuLieuError(f"Không xác định được quy tắc cho giá trị thay đổi ở cột {cot}.")
        dem["kieu_sai"] += len(cu)

    def dem(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Ghép theo khóa, đếm dòng lặp đã bỏ và so sánh các ô tương ứng.

        Tham so:
            truoc: Bảng trước xử lý với các cột bắt buộc.
            sau: Bảng kết quả có khóa duy nhất, có thể đã lọc dòng hoặc chọn cột.
        Tra ve:
            Các số đếm nguyên. Dòng chỉ bị lọc và cột chỉ bị chiếu ra ngoài không tính.
        Ngoai le:
            DuLieuError: Khi bảng rỗng, khóa mâu thuẫn, xuất hiện khóa mới,
                hoặc thay đổi không khớp quy tắc đã biết.
        """
        for df, cot in [(truoc, self._quy_tac["cot_bat_buoc"]), (sau, [])]:
            if not isinstance(df, pd.DataFrame) or not df.columns.is_unique:
                raise DuLieuError("Cần bảng với tên cột duy nhất để đối chiếu.")
            kiem_tra_bang(df, list(dict.fromkeys([*self._khoa, *cot])))
        a = self._gan_khoa(truoc, bang_nguon=True)
        b = self._gan_khoa(sau, bang_nguon=False)
        if not b.index.is_unique:
            raise DuLieuError("Khóa trùng trong bảng sau làm sạch.")
        so_trung = 0
        if not a.index.is_unique:
            lap = a.duplicated()
            so_trung = int(a.index[lap].isin(b.index).sum())
            a = a.loc[~lap]
            if not a.index.is_unique:
                raise DuLieuError("Khóa trùng nhưng nội dung khác nhau trong bảng gốc.")
        if not b.index.isin(a.index).all():
            raise DuLieuError("Bảng sau có khóa mới, không thể đối chiếu.")
        a = a.reindex(b.index)
        dem = {"gia_tri_thieu": 0, "ban_ghi_trung": so_trung,
               "kieu_sai": 0, "danh_muc_chuan_hoa": 0}
        for cot in a.columns.intersection(b.columns):
            self._dem_o(a[cot], b[cot], dem)
        return dem
