"""Giao dien phan tich cong khai cho bang gop STATS19."""

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .phan_tich_do_tuoi_nan_nhan import PhanTichDoTuoi
from .phan_tich_tuoi_phuong_tien import phan_tich_tuoi_phuong_tien
from .phan_tich_vi_tri_ngoi import phan_tich_vi_tri_ngoi
from .tien_ich import kiem_tra_bang


class BoPhanTich:
    """Tong hop va dieu phoi ba huong phan tich KSI theo cau hinh."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Nhan cau hinh dung chung cho cac phep phan tich.

        Tham so:
            cau_hinh: Cau hinh cua do an.

        Tra ve:
            None.

        Ngoai le:
            Khong chu dong phat sinh ngoai le.
        """
        self._cau_hinh = cau_hinh

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tinh so nan nhan, so KSI va ty le KSI theo cac cot duoc chon.

        Tham so:
            df: Bang nan nhan hoac bang gop da lam sach.
            theo: Danh sach cot phan nhom khong rong, khong trung.

        Tra ve:
            Bang moi, moi dong la mot nhom; ty_le_ksi tinh bang phan tram
            tren cac nan nhan co ma thuong tich hop le. Giu nhom thieu.

        Ngoai le:
            DuLieuError: Khi bang rong, thieu cot, tham so nhom sai
                hoac khong co ma thuong tich hop le.
        """
        cot_ket_qua = {"so_nan_nhan", "so_ksi", "ty_le_ksi"}
        if (not isinstance(theo, list) or not theo
                or any(not isinstance(cot, str) or not cot for cot in theo)
                or len(set(theo)) != len(theo) or set(theo) & cot_ket_qua):
            raise DuLieuError("Danh sach cot phan nhom khong hop le.")
        cot = "casualty_severity"
        kiem_tra_bang(df, list(dict.fromkeys([*theo, cot])))
        ma = pd.to_numeric(df[cot], errors="coerce")
        ma_hop_le = self._cau_hinh.lay("lam_sach.casualties.ma_thuong_tich")
        mat_na = ma.isin(ma_hop_le)
        if not mat_na.any():
            raise DuLieuError("Cot casualty_severity khong co ma thuong tich hop le.")
        chi_bao = ma.loc[mat_na].isin(self._cau_hinh.lay("phan_tich.ma_ksi"))
        bang = df.loc[mat_na, theo].copy()
        # Dung ten cot tam khong trung voi ten cot nguoi goi chon.
        ten_tam = "_is_ksi"
        while ten_tam in bang.columns:
            ten_tam += "_"
        bang[ten_tam] = chi_bao.to_numpy(dtype=int)
        kq = (bang.groupby(theo, dropna=False, observed=True)[ten_tam]
              .agg(so_nan_nhan="size", so_ksi="sum").reset_index())
        kq["ty_le_ksi"] = 100 * kq["so_ksi"] / kq["so_nan_nhan"]
        return kq

    def phan_tich_ba_huong(self, df: pd.DataFrame) -> tuple[dict, dict, dict]:
        """Tinh ket qua tuoi xe, vi tri ngoi va tuoi nan nhan.

        Tham so:
            df: Bang gop da lam sach, moi dong la mot nan nhan.

        Tra ve:
            Ba tu dien ket qua theo thu tu tuoi xe, vi tri ngoi, tuoi nan nhan.

        Ngoai le:
            DuLieuError: Khi bang khong hop le hoac khong co tang du mau.
        """
        c = self._cau_hinh
        n = c.lay("phan_tich.so_mau_toi_thieu")
        return (
            phan_tich_tuoi_phuong_tien(df, n, cau_hinh=c),
            phan_tich_vi_tri_ngoi(df, n, cau_hinh=c),
            PhanTichDoTuoi(c).phan_tich(df),
        )

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Rut ra ba so sanh KSI chuan hoa tu ba huong nghien cuu.

        Tham so:
            df: Bang gop da lam sach.

        Tra ve:
            Tu dien gom chenh lech theo tuoi xe, ghe ngoi, nhom tuoi
            nan nhan cao tuoi nhat so voi nhom tham chieu (diem phan tram).

        Ngoai le:
            DuLieuError: Khi bang sai cau truc hoac khong co tang du mau.
        """
        return self.tom_tat_ket_qua(*self.phan_tich_ba_huong(df))

    def tom_tat_ket_qua(self, xe: dict, ghe: dict, tuoi: dict) -> dict[str, object]:
        """Rut ra chi so tong hop tu ket qua da tinh, dung chung voi chay.py.

        Tham so:
            xe: Ket qua phan tich tuoi phuong tien.
            ghe: Ket qua phan tich vi tri ngoi.
            tuoi: Ket qua phan tich tuoi nan nhan.

        Tra ve:
            Tu dien chi so KSI chuan hoa, don vi diem phan tram.

        Ngoai le:
            KeyError: Khi tu dien ket qua khong co cac bang hoac nhom can thiet.
        """
        xe_ss = xe["so_sanh"]
        ghe_ss = ghe["so_sanh"]
        tuoi_ss = tuoi["bang_ket_qua_chinh"]
        nhom_cao = self._cau_hinh.lay("phan_tich.tuoi_nan_nhan.nhom_tuoi")[-1]
        tham_chieu = self._cau_hinh.lay("phan_tich.tuoi_nan_nhan.nhom_tham_chieu")
        return {
            "chenh_lech_ksi_xe_11_cong_so_voi_0_5_chuan_hoa_pp": round(
                float(xe_ss["chenh_lech_ty_le_chuan_hoa"].iloc[-1]), 2),
            "chenh_lech_ksi_ghe_sau_so_voi_ghe_truoc_chuan_hoa_pp": round(
                float(ghe_ss["chenh_lech_diem_phan_tram"].iloc[1]), 2),
            "nhom_tuoi_nan_nhan_so_sanh": f"{nhom_cao} so voi {tham_chieu}",
            "chenh_lech_ksi_nhom_tuoi_cao_nhat_so_voi_tham_chieu_chuan_hoa_pp": round(
                float(tuoi_ss.loc[nhom_cao, "delta_chuan_hoa_pp"]), 2),
        }


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so nan nhan, so KSI va ty le KSI theo nhom.

    Tham so:
        df: Bang nan nhan hoac bang gop da lam sach.
        theo: Danh sach ten cot de nhom.

    Tra ve:
        Bang thong ke theo nhom; ty le KSI tinh bang phan tram.

    Ngoai le:
        DuLieuError: Khi bang, cot phan nhom hoac ma thuong tich khong hop le.
    """
    return BoPhanTich(CauHinh()).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi nghien cuu tu bang gop.

    Tham so:
        df: Bang gop da lam sach, moi dong la mot nan nhan.

    Tra ve:
        Tu dien cac chi so so sanh KSI chuan hoa theo ba huong nghien cuu.

    Ngoai le:
        DuLieuError: Khi bang khong hop le hoac khong co tang du mau.
    """
    return BoPhanTich(CauHinh()).tra_loi_cau_hoi(df)
