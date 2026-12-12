"""Phân tích tỷ lệ tử vong hoặc thương tích nghiêm trọng (KSI) theo tuổi nạn nhân."""

from typing import Any, TypedDict

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang, kiem_tra_khoa

KHOA_TUOI = "phan_tich.tuoi_nan_nhan"
KHOA_CASUALTIES = "lam_sach.casualties"
COT_TUOI = ["age_of_casualty", "age_band_of_casualty", "casualty_severity"]
COT_BO_SUNG = [
    "casualty_type", "sex_of_casualty", "vehicle_type", "road_type",
    "first_road_class", "light_conditions", "weather_conditions",
    "road_surface_conditions", "urban_or_rural_area",
    "casualty_injury_based", "collision_injury_based", "police_force",
]
_COT_THEO_THUONG_TICH = {
    "Fatal": "so_tu_vong",
    "Serious": "so_thuong_tich_nghiem_trong",
    "Slight": "so_thuong_tich_nhe",
}
_TEN_CAU_HINH = {
    "COT_BOI_CANH": "cot_boi_canh",
    "NHOM_TUOI": "nhom_tuoi",
    "NHOM_THAM_CHIEU": "nhom_tham_chieu",
    "NHAN_NHOM_TUOI": "nhan_nhom_tuoi",
    "GOP_NHOM_TUOI": "gop_nhom_tuoi",
    "NGUONG_NHAY_CAM": "nguong_do_nhay",
}


def _cot_can_thiet(khoa: list[str], boi_canh: list[str]) -> list[str]:
    """Liệt kê các cột đầu vào theo thứ tự, mỗi cột chỉ xuất hiện một lần."""
    return list(dict.fromkeys([*khoa, *COT_TUOI, *boi_canh, "collision_year"]))


def __getattr__(ten: str) -> Any:
    """Đọc các hằng cấu hình mà notebook cũ nhập từ mô-đun."""
    if ten in _TEN_CAU_HINH:
        gia_tri = CauHinh().lay(f"{KHOA_TUOI}.{_TEN_CAU_HINH[ten]}")
        return tuple(gia_tri) if ten == "NGUONG_NHAY_CAM" else gia_tri
    if ten == "COT_KHOA":
        return CauHinh().lay(f"{KHOA_CASUALTIES}.khoa")
    if ten == "MA_THUONG_TICH":
        return sorted(CauHinh().lay(f"{KHOA_CASUALTIES}.ma_thuong_tich"))
    if ten == "COT_CAN_THIET":
        c = CauHinh()
        return _cot_can_thiet(c.lay(f"{KHOA_CASUALTIES}.khoa"), c.lay(f"{KHOA_TUOI}.cot_boi_canh"))
    if ten == "KHOANG_TUOI":
        return {k: tuple(v) for k, v in CauHinh().lay(f"{KHOA_CASUALTIES}.nhom_tuoi").items()}
    raise AttributeError(ten)


class KetQuaDoTuoi(TypedDict):
    """Mô tả kết quả trả về của PhanTichDoTuoi.phan_tich.

    Tham so:
        Các trường bên dưới lưu mẫu nạn nhân, các bảng thống kê và chỉ số giữ mẫu.

    Tra ve:
        Từ điển có các bảng theo nhóm tuổi, theo bối cảnh và theo ngưỡng cỡ mẫu.

    Ngoai le:
        Kiểu từ điển này chỉ khai báo cấu trúc dữ liệu.
    """

    df_mau: pd.DataFrame
    bang_11_nhom: pd.DataFrame
    bang_5_nhom: pd.DataFrame
    bang_n: pd.DataFrame
    bang_ksi: pd.DataFrame
    bang_ty_le_ksi_boi_canh: pd.DataFrame
    bang_nhay_cam_tong_quan: pd.DataFrame
    bang_nhay_cam_theo_tuoi: pd.DataFrame
    bang_ket_qua_chinh: pd.DataFrame
    bang_trong_so_chinh: pd.DataFrame
    df_chuan_hoa: pd.DataFrame
    so_tang_giu: int
    so_nan_nhan_giu: int
    ty_le_giu_mau_pct: float


class PhanTichDoTuoi:
    """Tính tỷ lệ KSI theo tuổi nạn nhân và so sánh các nhóm trong cùng bối cảnh.

    Tham so:
        cau_hinh: Cấu hình nhóm tuổi, mã thương tích, năm và quy tắc phân tầng.
            Khi bỏ qua, lớp đọc cấu hình mặc định của dự án.

    Tra ve:
        Đối tượng dùng để phân tích các bảng ghép theo cùng một cấu hình.

    Ngoai le:
        DuLieuError: Khi không đọc được cấu hình hoặc các quy tắc mâu thuẫn.
    """

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Đọc và kiểm tra quy tắc trước khi nhận bảng nạn nhân.

        Tham so:
            cau_hinh: Đối tượng CauHinh đã nạp. Giá trị None dùng cấu hình mặc định.

        Tra ve:
            None.

        Ngoai le:
            DuLieuError: Khi mã tuổi, mã KSI, giới hạn tuổi hoặc cột bối cảnh sai.
        """
        c = CauHinh() if cau_hinh is None else cau_hinh
        self._cfg = c.lay(KHOA_TUOI)
        self._khoa = c.lay(f"{KHOA_CASUALTIES}.khoa")
        self._khoang_tuoi = c.lay(f"{KHOA_CASUALTIES}.nhom_tuoi")
        self._tuoi_min = c.lay(f"{KHOA_CASUALTIES}.tuoi_toi_thieu")
        self._tuoi_max = c.lay(f"{KHOA_CASUALTIES}.tuoi_toi_da")
        self._thuong_tich = c.lay(f"{KHOA_CASUALTIES}.ma_thuong_tich")
        self._ma_ksi = c.lay("phan_tich.ma_ksi")
        self._nam_dau = c.lay("phan_tich.nam_bat_dau")
        self._nam_cuoi = c.lay("phan_tich.nam_ket_thuc")
        self._boi_canh = self._cfg["cot_boi_canh"]
        self._nhom = self._cfg["nhom_tuoi"]
        self._tham_chieu = self._cfg["nhom_tham_chieu"]

        cot_trung = set(self._boi_canh) & {*self._khoa, "nhom_tuoi", "is_ksi", "casualty_severity"}
        if cot_trung:
            raise DuLieuError(
                "Cột bối cảnh trùng khóa, nhóm tuổi hoặc biến xác định KSI: "
                + ", ".join(sorted(cot_trung))
            )
        mien = self._cfg.get("mien_boi_canh")
        if "mien_boi_canh" not in self._cfg:
            # Tệp cấu hình trước khi bổ sung miền vẫn dùng được cho các cột STATS19.
            mien = CauHinh().lay(f"{KHOA_TUOI}.mien_boi_canh")
        self._mien_boi_canh = {}
        for cot in self._boi_canh:
            if cot == "collision_year":
                continue
            ma = mien.get(cot) if isinstance(mien, dict) else None
            if not isinstance(ma, list) or not ma or not all(type(x) is int for x in ma):
                raise DuLieuError(f"Thiếu hoặc sai miền mã bối cảnh của {cot}.")
            self._mien_boi_canh[cot] = ma
        if (not isinstance(self._thuong_tich, dict)
                or not all(type(ma) is int and isinstance(nhan, str)
                           for ma, nhan in self._thuong_tich.items())
                or sorted(self._thuong_tich.values()) != sorted(_COT_THEO_THUONG_TICH)):
            raise DuLieuError("Bảng mã thương tích phải xác định đủ Fatal, Serious và Slight.")
        if (not isinstance(self._ma_ksi, list) or not self._ma_ksi
                or any(type(ma) is not int or ma not in self._thuong_tich for ma in self._ma_ksi)
                or len(set(self._ma_ksi)) != len(self._ma_ksi)):
            raise DuLieuError("phan_tich.ma_ksi không hợp lệ.")
        if not isinstance(self._khoang_tuoi, dict):
            raise DuLieuError("lam_sach.casualties.nhom_tuoi phải là bảng mã khoảng tuổi.")
        # CauHinh đã đối chiếu các mã của bảng nhãn với bảng gộp nhóm.
        ma_nhom_goc = self._cfg["nhan_nhom_tuoi"].keys()
        ma_khoang = self._khoang_tuoi.keys()
        if ma_khoang != ma_nhom_goc:
            raise DuLieuError(
                f"lam_sach.casualties.nhom_tuoi có mã thiếu {sorted(ma_nhom_goc - ma_khoang)} "
                f"và mã thừa {sorted(ma_khoang - ma_nhom_goc, key=str)}."
            )
        if any(not isinstance(v, list) or len(v) != 2
               or not all(type(x) is int for x in v) or v[0] > v[1]
               for v in self._khoang_tuoi.values()):
            raise DuLieuError("Khoảng tuổi phải có hai cận hợp lệ cho từng mã nhóm tuổi.")
        if (type(self._tuoi_min) is not int or type(self._tuoi_max) is not int
                or self._tuoi_min > self._tuoi_max):
            raise DuLieuError("Giới hạn tuổi nạn nhân không hợp lệ.")

    def chuan_bi_du_lieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lọc nạn nhân theo tuổi, mã nhóm tuổi, mức thương tích và năm nghiên cứu.

        Tham so:
            df: Bảng ghép có khóa nạn nhân, năm, tuổi, mã nhóm tuổi, thương tích và bối cảnh.

        Tra ve:
            Bảng mới có một dòng cho mỗi nạn nhân đủ điều kiện, thêm is_ksi và nhom_tuoi.
            Dòng thiếu bối cảnh vẫn được tính vào thống kê toàn mẫu.

        Ngoai le:
            DuLieuError: Khi bảng rỗng, sai cấu trúc, khóa thiếu hoặc trùng,
                hoặc không còn nạn nhân nào đủ điều kiện.
        """
        if not isinstance(df, pd.DataFrame) or not df.columns.is_unique:
            raise DuLieuError("Cần một DataFrame có tên cột duy nhất.")
        cot_can = _cot_can_thiet(self._khoa, self._boi_canh)
        kiem_tra_bang(df, cot_can)
        kiem_tra_khoa(df, self._khoa)
        cot_giu = cot_can + [x for x in COT_BO_SUNG if x in df and x not in cot_can]
        mau = df[cot_giu].copy()
        cot_so = [x for x in cot_can if x not in self._khoa]
        mau[cot_so] = mau[cot_so].apply(pd.to_numeric, errors="coerce")

        tuoi, ma_nhom = mau["age_of_casualty"], mau["age_band_of_casualty"]
        duoi = ma_nhom.map({k: v[0] for k, v in self._khoang_tuoi.items()})
        tren = ma_nhom.map({k: v[1] for k, v in self._khoang_tuoi.items()})
        hop_le = (
            tuoi.between(self._tuoi_min, self._tuoi_max) & tuoi.mod(1).eq(0)
            & tuoi.between(duoi, tren)
            & mau["casualty_severity"].isin(self._thuong_tich)
            & mau["collision_year"].isin(range(self._nam_dau, self._nam_cuoi + 1))
        )
        mau = mau.loc[hop_le].copy()
        if mau.empty:
            raise DuLieuError("Không có nạn nhân thỏa mãn tiêu chí nghiên cứu.")

        for cot, mien in self._mien_boi_canh.items():
            mau[cot] = mau[cot].where(mau[cot].isin(mien))

        mau["is_ksi"] = mau["casualty_severity"].isin(self._ma_ksi).astype("int8")
        mau["nhom_tuoi"] = pd.Categorical(
            ma_nhom.loc[hop_le].map(self._cfg["gop_nhom_tuoi"]),
            categories=self._nhom, ordered=True,
        )
        return mau

    def tinh_ksi_theo_nhom_tuoi(self, mau: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Thống kê nạn nhân và KSI theo nhóm tuổi gốc và nhóm gộp.

        Tham so:
            mau: Bảng nạn nhân do chuan_bi_du_lieu trả về.

        Tra ve:
            Hai bảng theo thứ tự nhóm gốc, nhóm gộp. Tỷ lệ KSI (%) dùng số nạn nhân
            trong nhóm làm mẫu số. Tỷ trọng (%) dùng toàn mẫu. Nhóm vắng có tỷ lệ KSI NaN.

        Ngoai le:
            DuLieuError: Khi bảng rỗng hoặc thiếu cột tuổi, thương tích hay cờ KSI.
        """
        kiem_tra_bang(mau, ["age_band_of_casualty", "casualty_severity", "nhom_tuoi", "is_ksi"])
        nhan = self._cfg["nhan_nhom_tuoi"]
        chi_tiet = pd.crosstab(mau["age_band_of_casualty"], mau["casualty_severity"])
        ma_theo_nhan = {ten: ma for ma, ten in self._thuong_tich.items()}
        ma_theo_thu_tu = [ma_theo_nhan[ten] for ten in _COT_THEO_THUONG_TICH]
        chi_tiet = chi_tiet.reindex(index=sorted(nhan), columns=ma_theo_thu_tu, fill_value=0)
        so_ksi = chi_tiet[self._ma_ksi].sum(axis=1)
        chi_tiet.columns = list(_COT_THEO_THUONG_TICH.values())
        chi_tiet["so_nan_nhan"] = chi_tiet.sum(axis=1)
        chi_tiet["so_ksi"] = so_ksi
        chi_tiet["ty_le_ksi_pct"] = 100 * so_ksi / chi_tiet["so_nan_nhan"].replace(0, np.nan)
        chi_tiet["ty_trong_pct"] = 100 * chi_tiet["so_nan_nhan"] / len(mau)
        chi_tiet = chi_tiet.rename(index=nhan).rename_axis("nhom_tuoi")

        gop = mau.groupby("nhom_tuoi", observed=False)["is_ksi"].agg(
            so_nan_nhan="size", so_ksi="sum", ty_le_ksi_pct="mean",
        )
        gop["ty_le_ksi_pct"] *= 100
        gop["ty_trong_pct"] = 100 * gop["so_nan_nhan"] / len(mau)
        return chi_tiet, gop

    def tinh_ksi_cung_boi_canh(self, mau: pd.DataFrame) -> pd.DataFrame:
        """Tính tỷ lệ KSI của từng nhóm tuổi trong từng tổ hợp bối cảnh.

        Tham so:
            mau: Bảng nạn nhân do chuan_bi_du_lieu trả về.

        Tra ve:
            Bảng có một dòng mỗi tầng đủ thông tin bối cảnh. Mỗi nhóm tuổi có số nạn nhân,
            số KSI và tỷ lệ KSI (%) trong tầng. Ô có mẫu số bằng 0 có tỷ lệ NaN.

        Ngoai le:
            DuLieuError: Khi bảng rỗng, thiếu cột hoặc mọi dòng đều thiếu thông tin bối cảnh.
        """
        kiem_tra_bang(mau, [*self._boi_canh, "nhom_tuoi", "is_ksi"])
        nhom = mau.groupby([*self._boi_canh, "nhom_tuoi"], observed=True)["is_ksi"]
        dem = nhom.agg(so_nan_nhan="size", so_ksi="sum")
        if dem.empty:
            raise DuLieuError("Không có quan sát đủ thông tin bối cảnh để phân tầng.")
        n = dem["so_nan_nhan"].unstack(fill_value=0).reindex(columns=self._nhom, fill_value=0)
        ksi = dem["so_ksi"].unstack(fill_value=0).reindex(columns=self._nhom, fill_value=0)
        ty_le = 100 * ksi.astype(float) / n.where(n > 0)
        return pd.concat({"so_nan_nhan": n, "so_ksi": ksi, "ty_le_ksi_pct": ty_le}, axis=1)

    def so_sanh_truoc_sau_chuan_hoa(
        self, tang_du_mau: pd.DataFrame, bang_nhom_tuoi: pd.DataFrame,
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        """So sánh tỷ lệ KSI thô và chuẩn hóa trên cùng mẫu nạn nhân thuộc các tầng được giữ.

        Tham so:
            tang_du_mau: Các dòng đạt ngưỡng từ bảng tinh_ksi_cung_boi_canh.
            bang_nhom_tuoi: Bảng nhóm gộp toàn mẫu do tinh_ksi_theo_nhom_tuoi trả về.

        Tra ve:
            Bảng tỷ lệ (%) và chênh lệch với nhóm tham chiếu (điểm phần trăm), cùng bảng
            trọng số. Tỷ lệ thô dùng số nạn nhân của nhóm trên các tầng được giữ làm mẫu số.
            Tỷ lệ chuẩn hóa là trung bình tỷ lệ theo tầng, với trọng số bằng tỷ trọng nạn nhân
            của mỗi tầng trong mẫu được giữ, dùng chung cho mọi nhóm tuổi.

        Ngoai le:
            DuLieuError: Khi bảng rỗng, thiếu cột thống kê hoặc có ô tầng × tuổi với số đếm 0.
        """
        kiem_tra_bang(tang_du_mau, ["so_nan_nhan", "so_ksi", "ty_le_ksi_pct"])
        kiem_tra_bang(bang_nhom_tuoi, ["ty_le_ksi_pct"])
        n, ksi = tang_du_mau["so_nan_nhan"], tang_du_mau["so_ksi"]
        if not n.gt(0).all().all():
            raise DuLieuError("Mỗi tầng chuẩn hóa phải có nạn nhân ở tất cả nhóm tuổi.")
        tong_tang = n.sum(axis=1)
        trong_so = tong_tang / tong_tang.sum()
        tho = 100 * ksi.sum() / n.sum()
        chuan = tang_du_mau["ty_le_ksi_pct"].mul(trong_so, axis=0).sum()
        delta_tho = tho - tho.loc[self._tham_chieu]
        delta_chuan = chuan - chuan.loc[self._tham_chieu]
        ket_qua = pd.DataFrame({
            "so_nan_nhan": n.sum(), "so_ksi": ksi.sum(),
            "ty_le_ksi_tho_toan_mau_pct": bang_nhom_tuoi["ty_le_ksi_pct"],
            "ty_le_ksi_tho_cung_mau_pct": tho, "ty_le_ksi_chuan_hoa_pct": chuan,
            "delta_tho_pp": delta_tho, "delta_chuan_hoa_pp": delta_chuan,
            "thay_doi_do_lon_pp": delta_chuan.abs() - delta_tho.abs(),
        }).reindex(self._nhom)
        bang_trong_so = pd.DataFrame({"tong_n_nhan": tong_tang, "trong_so": trong_so})
        return ket_qua, bang_trong_so.sort_values("trong_so", ascending=False)

    def phan_tich(
        self, df: pd.DataFrame, nguong_chinh: int | None = None,
        nguong_nhay_cam: tuple[int, ...] | list[int] | None = None,
    ) -> KetQuaDoTuoi:
        """Phân tích bảng ghép theo tuổi và đánh giá độ nhạy khi thay đổi ngưỡng cỡ mẫu.

        Tham so:
            df: Bảng ghép nạn nhân đầu vào của chuan_bi_du_lieu.
            nguong_chinh: Số nạn nhân tối thiểu của từng nhóm tuổi trong mỗi tầng.
            nguong_nhay_cam: Các ngưỡng dùng để đánh giá độ nhạy. Hai tham số ngưỡng
                dùng giá trị trong YAML khi bỏ qua.

        Tra ve:
            KetQuaDoTuoi gồm mẫu phân tích, các bảng tỷ lệ KSI, chênh lệch với nhóm tham chiếu,
            trọng số và thống kê số tầng, số nạn nhân được giữ. Có thể truyền kết quả cho
            bootstrap để tính khoảng tin cậy riêng.

        Ngoai le:
            DuLieuError: Khi dữ liệu hoặc ngưỡng sai, hoặc không có tầng đạt ngưỡng chính.
        """
        if nguong_chinh is None:
            nguong_chinh = self._cfg["nguong_chinh"]
        if nguong_nhay_cam is None:
            nguong_nhay_cam = self._cfg["nguong_do_nhay"]
        if type(nguong_chinh) is not int or nguong_chinh < 1:
            raise DuLieuError("nguong_chinh phải là số nguyên dương.")
        if (not isinstance(nguong_nhay_cam, (tuple, list)) or not nguong_nhay_cam
                or any(type(x) is not int or x < 1 for x in nguong_nhay_cam)):
            raise DuLieuError("nguong_nhay_cam phải chứa các số nguyên dương.")

        mau = self.chuan_bi_du_lieu(df)
        chi_tiet, gop = self.tinh_ksi_theo_nhom_tuoi(mau)
        boi_canh = self.tinh_ksi_cung_boi_canh(mau)
        n = boi_canh["so_nan_nhan"]
        n_nho_nhat = n.min(axis=1)
        chinh: tuple[pd.DataFrame, pd.DataFrame] | None = None
        tong_quan, theo_tuoi = [], []
        cot_so_sanh = [
            "ty_le_ksi_tho_cung_mau_pct", "ty_le_ksi_chuan_hoa_pct",
            "delta_tho_pp", "delta_chuan_hoa_pp", "thay_doi_do_lon_pp",
        ]
        for nguong in dict.fromkeys([*nguong_nhay_cam, nguong_chinh]):
            tang = boi_canh.loc[n_nho_nhat.ge(nguong)]
            so_nan_nhan = int(tang["so_nan_nhan"].to_numpy().sum())
            so_tang_hieu_dung = np.nan
            if not tang.empty:
                so_sanh, trong_so = self.so_sanh_truoc_sau_chuan_hoa(tang, gop)
                so_tang_hieu_dung = 1 / trong_so["trong_so"].pow(2).sum()
                bang_nguong = so_sanh[cot_so_sanh].reset_index()
                bang_nguong.insert(0, "nguong_n", nguong)
                theo_tuoi.append(bang_nguong)
                if nguong == nguong_chinh:
                    chinh = so_sanh, trong_so
            tong_quan.append({
                "nguong_n": nguong, "so_tang_giu": len(tang),
                "so_quan_sat_giu": so_nan_nhan, "ty_le_giu_mau_pct": 100 * so_nan_nhan / len(mau),
                "so_tang_hieu_dung": so_tang_hieu_dung,
            })

        if chinh is None:
            raise DuLieuError(f"Không có tầng đạt ngưỡng n={nguong_chinh} ở tất cả nhóm tuổi.")
        bang_chinh, trong_so_chinh = chinh
        chi_so = pd.MultiIndex.from_frame(mau[self._boi_canh])
        mau_giu = mau.loc[chi_so.isin(trong_so_chinh.index)].copy()
        return {
            "df_mau": mau, "bang_11_nhom": chi_tiet, "bang_5_nhom": gop,
            "bang_n": n, "bang_ksi": boi_canh["so_ksi"],
            "bang_ty_le_ksi_boi_canh": boi_canh["ty_le_ksi_pct"],
            "bang_nhay_cam_tong_quan": pd.DataFrame(tong_quan),
            "bang_nhay_cam_theo_tuoi": pd.concat(theo_tuoi, ignore_index=True),
            "bang_ket_qua_chinh": bang_chinh, "bang_trong_so_chinh": trong_so_chinh,
            "df_chuan_hoa": mau_giu, "so_tang_giu": len(trong_so_chinh),
            "so_nan_nhan_giu": len(mau_giu), "ty_le_giu_mau_pct": 100 * len(mau_giu) / len(mau),
        }

    def bootstrap(
        self, ket_qua_chinh: KetQuaDoTuoi, so_lan_bootstrap: int | None = None,
        random_state: int | None = None,
    ) -> tuple[pd.DataFrame, int]:
        """Ước lượng khoảng tin cậy 95% bằng cách lấy mẫu lại theo vụ tai nạn.

        Tham so:
            ket_qua_chinh: Kết quả phan_tich của cùng cấu hình.
            so_lan_bootstrap: Số lần lấy mẫu lại. Mặc định lấy từ YAML.
            random_state: Hạt giống ngẫu nhiên. Mặc định lấy từ YAML.

        Tra ve:
            Bảng khoảng tin cậy cho tỷ lệ KSI chuẩn hóa (%), chênh lệch và thay đổi độ lớn
            chênh lệch (điểm phần trăm), cùng số lần lặp đủ tất cả các ô tầng × tuổi.

        Ngoai le:
            DuLieuError: Khi số lần lặp hoặc hạt giống sai, hoặc mọi lần lặp đều thiếu ô.
        """
        so_lan = self._cfg["so_lan_bootstrap"] if so_lan_bootstrap is None else so_lan_bootstrap
        if random_state is None:
            random_state = self._cfg["random_state"]
        if type(so_lan) is not int or so_lan < 1:
            raise DuLieuError("so_lan_bootstrap phải là số nguyên dương.")
        if type(random_state) is not int or random_state < 0:
            raise DuLieuError("random_state phải là số nguyên không âm.")
        df = ket_qua_chinh["df_chuan_hoa"]
        ket_qua = ket_qua_chinh["bang_ket_qua_chinh"]
        cot_boi_canh, nhom_tuoi, nhom_tham_chieu = self._boi_canh, self._nhom, self._tham_chieu
        cot_nhom = ["collision_index", *cot_boi_canh, "nhom_tuoi"]
        agg = df.groupby(cot_nhom, observed=True)["is_ksi"].agg(n="size", ksi="sum").reset_index()
        ma_cum, cum = pd.factorize(agg["collision_index"])
        ma_tang, tang = pd.factorize(pd.MultiIndex.from_frame(agg[cot_boi_canh]), sort=True)
        ma_nhom = pd.Categorical(agg["nhom_tuoi"], categories=nhom_tuoi).codes.astype(np.intp)
        mang_n, mang_ksi = agg["n"].to_numpy(float), agg["ksi"].to_numpy(float)
        rng = np.random.default_rng(random_state)
        mau_boot = []
        ref = nhom_tuoi.index(nhom_tham_chieu)

        for _ in range(so_lan):
            chon = rng.integers(0, len(cum), size=len(cum))
            tan_so = np.bincount(chon, minlength=len(cum))[ma_cum]
            boot_n = np.zeros((len(tang), len(nhom_tuoi)))
            boot_ksi = np.zeros_like(boot_n)
            np.add.at(boot_n, (ma_tang, ma_nhom), mang_n * tan_so)
            np.add.at(boot_ksi, (ma_tang, ma_nhom), mang_ksi * tan_so)
            if (boot_n == 0).any():
                continue
            trong_so = boot_n.sum(axis=1) / boot_n.sum()
            p_chuan = ((boot_ksi / boot_n) * trong_so[:, None]).sum(axis=0)
            p_tho = boot_ksi.sum(axis=0) / boot_n.sum(axis=0)
            delta = 100 * (p_chuan - p_chuan[ref])
            thay_doi = np.abs(delta) - np.abs(100 * (p_tho - p_tho[ref]))
            mau_boot.append([100 * p_chuan, delta, thay_doi])

        if not mau_boot:
            raise DuLieuError("Không có lần Cluster Bootstrap hợp lệ.")
        duoi, tren = np.quantile(mau_boot, [0.025, 0.975], axis=0)
        bang = pd.DataFrame(index=pd.Index(nhom_tuoi, name="nhom_tuoi"))
        for i, (cot, ci) in enumerate([
            ("ty_le_ksi_chuan_hoa_pct", "ci_95"),
            ("delta_chuan_hoa_pp", "ci_delta"),
            ("thay_doi_do_lon_pp", "ci_thay_doi"),
        ]):
            don_vi = "pct" if i == 0 else "pp"
            bang[cot] = ket_qua.loc[nhom_tuoi, cot].to_numpy()
            bang[f"{ci}_duoi_{don_vi}"] = duoi[i]
            bang[f"{ci}_tren_{don_vi}"] = tren[i]
        return bang, len(mau_boot)


def chuan_bi_mau_do_tuoi(
    df: pd.DataFrame, *, cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Chuẩn bị mẫu nạn nhân qua giao diện hàm.

    Tham so:
        df: Bảng ghép đầu vào của PhanTichDoTuoi.chuan_bi_du_lieu.
        cau_hinh: Cấu hình phân tích. Giá trị None dùng cấu hình mặc định.

    Tra ve:
        Bảng nạn nhân đủ điều kiện với cờ KSI và nhóm tuổi gộp.

    Ngoai le:
        DuLieuError: Khi bảng hoặc cấu hình sai, hoặc không còn nạn nhân đủ điều kiện.
    """
    return PhanTichDoTuoi(cau_hinh).chuan_bi_du_lieu(df)


def phan_tich_do_tuoi(
    df: pd.DataFrame, nguong_chinh: int | None = None,
    nguong_nhay_cam: tuple[int, ...] | list[int] | None = None,
    so_lan_bootstrap: int | None = None, random_state: int | None = None,
    *, cau_hinh: CauHinh | None = None,
) -> dict[str, pd.DataFrame | int | float]:
    """Tính phân tích mô tả và khoảng tin cậy cho notebook dùng giao diện cũ.

    Tham so:
        df: Bảng ghép nạn nhân đầu vào.
        nguong_chinh: Cỡ mẫu tối thiểu của từng nhóm tuổi trong mỗi tầng.
        nguong_nhay_cam: Các ngưỡng cỡ mẫu để so sánh.
        so_lan_bootstrap: Số lần lấy mẫu lại theo vụ tai nạn.
        random_state: Hạt giống ngẫu nhiên cho bootstrap.
        cau_hinh: Cấu hình cung cấp các giá trị mặc định cho tham số bỏ qua.

    Tra ve:
        Kết quả PhanTichDoTuoi.phan_tich kèm bảng khoảng tin cậy và số lần lặp hợp lệ.

    Ngoai le:
        DuLieuError: Khi dữ liệu, cấu hình hoặc tham số sai, thiếu tầng đạt ngưỡng chính
            hoặc không có lần bootstrap hợp lệ.
    """
    phan_tich = PhanTichDoTuoi(cau_hinh)
    ket_qua = phan_tich.phan_tich(df, nguong_chinh, nguong_nhay_cam)
    bootstrap, so_lan = phan_tich.bootstrap(ket_qua, so_lan_bootstrap, random_state)
    return {**ket_qua, "bang_bootstrap": bootstrap, "so_lan_bootstrap_hop_le": so_lan}
