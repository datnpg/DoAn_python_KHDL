"""Phân tích tỷ lệ KSI theo nhóm tuổi nạn nhân."""
import numpy as np
import pandas as pd
from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang, kiem_tra_khoa

COT_KHOA = ["collision_index", "casualty_reference"]
COT_TUOI = ["age_of_casualty", "age_band_of_casualty", "casualty_severity"]
COT_BO_SUNG = [
    "casualty_type", "sex_of_casualty", "vehicle_type", "road_type",
    "first_road_class", "light_conditions", "weather_conditions",
    "road_surface_conditions", "urban_or_rural_area",
    "casualty_injury_based", "collision_injury_based", "police_force",
]
KHOA_TUOI = "phan_tich.tuoi_nan_nhan"
KHOA_CASUALTIES = "lam_sach.casualties"
MA_THUONG_TICH = [1, 2, 3]


def _cot_can_thiet(cot_boi_canh):
    return list(dict.fromkeys([*COT_KHOA, *COT_TUOI, *cot_boi_canh, "collision_year"]))


# Duy trì các tên hằng cũ mà notebook hoặc module khác có thể import.
_TEN_CAU_HINH = {
    "COT_BOI_CANH": "cot_boi_canh",
    "NHOM_TUOI": "nhom_tuoi",
    "NHOM_THAM_CHIEU": "nhom_tham_chieu",
    "NHAN_NHOM_TUOI": "nhan_nhom_tuoi",
    "GOP_NHOM_TUOI": "gop_nhom_tuoi",
    "NGUONG_NHAY_CAM": "nguong_do_nhay",
}


def __getattr__(ten):
    if ten == "COT_CAN_THIET":
        return _cot_can_thiet(CauHinh().lay(f"{KHOA_TUOI}.cot_boi_canh"))
    if ten == "KHOANG_TUOI":
        return {k: tuple(v) for k, v in CauHinh().lay(f"{KHOA_CASUALTIES}.nhom_tuoi").items()}
    if ten in _TEN_CAU_HINH:
        gia_tri = CauHinh().lay(f"{KHOA_TUOI}.{_TEN_CAU_HINH[ten]}")
        return tuple(gia_tri) if ten == "NGUONG_NHAY_CAM" else gia_tri
    raise AttributeError(ten)


def _ma_ksi(c):
    ma = c.lay("phan_tich.ma_ksi")
    if (not isinstance(ma, list) or not ma
            or any(type(x) is not int or x not in MA_THUONG_TICH for x in ma)
            or len(ma) != len(set(ma))):
        raise DuLieuError("phan_tich.ma_ksi không hợp lệ.")
    return ma


def chuan_bi_mau_do_tuoi(
    df: pd.DataFrame, *, cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Lọc mẫu hợp lệ, tạo biến KSI và gộp nhóm tuổi theo YAML."""
    c = CauHinh() if cau_hinh is None else cau_hinh
    cfg = c.lay(KHOA_TUOI)
    tuoi_cfg = c.lay(KHOA_CASUALTIES)
    khoang_tuoi = tuoi_cfg["nhom_tuoi"]
    nam_dau, nam_cuoi = (c.lay(f"phan_tich.{k}") for k in ("nam_bat_dau", "nam_ket_thuc"))
    ma_ksi = _ma_ksi(c)
    if set(cfg["cot_boi_canh"]) & {*COT_KHOA, "is_ksi", "nhom_tuoi"}:
        raise DuLieuError("Biến bối cảnh không được là khóa hoặc biến kết quả.")

    cot_can = _cot_can_thiet(cfg["cot_boi_canh"])
    kiem_tra_bang(df, cot_can)
    kiem_tra_khoa(df, COT_KHOA)
    cot_giu = cot_can + [x for x in COT_BO_SUNG if x in df and x not in cot_can]
    mau = df[cot_giu].copy()
    cot_so = [x for x in cot_can if x not in COT_KHOA]
    mau[cot_so] = mau[cot_so].apply(pd.to_numeric, errors="coerce")

    tuoi, ma_nhom = mau["age_of_casualty"], mau["age_band_of_casualty"]
    duoi = ma_nhom.map({k: v[0] for k, v in khoang_tuoi.items()})
    tren = ma_nhom.map({k: v[1] for k, v in khoang_tuoi.items()})
    hop_le = (
        tuoi.between(tuoi_cfg["tuoi_toi_thieu"], tuoi_cfg["tuoi_toi_da"]) & tuoi.mod(1).eq(0)
        & ma_nhom.isin(khoang_tuoi) & tuoi.ge(duoi) & tuoi.le(tren)
        & mau["casualty_severity"].isin(MA_THUONG_TICH)
        & mau["collision_year"].isin(range(nam_dau, nam_cuoi + 1))
    ).fillna(False)
    mau = mau.loc[hop_le].copy()
    if mau.empty:
        raise DuLieuError("Không có nạn nhân thỏa mãn tiêu chí nghiên cứu.")

    mau["is_ksi"] = mau["casualty_severity"].isin(ma_ksi).astype("int8")
    mau["nhom_tuoi"] = pd.Categorical(
        mau["age_band_of_casualty"].map(cfg["gop_nhom_tuoi"]),
        categories=cfg["nhom_tuoi"], ordered=True,
    )
    return mau


def _lap_bang_n(df, cot_boi_canh, nhom_tuoi):
    """Đếm nạn nhân và KSI theo tổ hợp bối cảnh × nhóm tuổi."""
    mau = df.dropna(subset=cot_boi_canh)
    if mau.empty:
        raise DuLieuError("Không có quan sát đủ thông tin bối cảnh để phân tầng.")
    nhom = mau.groupby(cot_boi_canh + ["nhom_tuoi"], observed=True)["is_ksi"]
    dem = nhom.agg(so_nan_nhan="size", so_ksi="sum").reset_index()
    bang = dem.pivot(index=cot_boi_canh, columns="nhom_tuoi")
    bang_n, bang_ksi = (bang[k].reindex(columns=nhom_tuoi).fillna(0).astype(int)
                       for k in ("so_nan_nhan", "so_ksi"))
    return mau, bang_n, bang_ksi


def _chuan_hoa(
    df_mau, df_boi_canh, bang_n, bang_ksi, nguong, cfg,
) -> dict:
    """Tính tỷ lệ KSI thô và chuẩn hóa trên cùng các tầng đủ mẫu."""
    cot_boi_canh, nhom_tuoi, nhom_tham_chieu = (
        cfg[k] for k in ("cot_boi_canh", "nhom_tuoi", "nhom_tham_chieu")
    )
    giu = bang_n.ge(nguong).all(axis=1)
    if not giu.any():
        raise DuLieuError(f"Không có tầng đạt ngưỡng n={nguong} ở cả {len(nhom_tuoi)} nhóm tuổi.")

    n, ksi = bang_n.loc[giu].astype(float), bang_ksi.loc[giu].astype(float)
    chi_so = pd.MultiIndex.from_frame(df_boi_canh[cot_boi_canh])
    mau_giu = df_boi_canh.loc[chi_so.isin(n.index)].copy()
    trong_so = n.sum(axis=1) / n.to_numpy().sum()
    p_chuan = ((ksi / n).mul(trong_so, axis=0)).sum(axis=0)
    nhom_giu = mau_giu.groupby("nhom_tuoi", observed=True)["is_ksi"]
    p_tho = nhom_giu.mean().reindex(nhom_tuoi)
    p_tho_goc = df_mau.groupby("nhom_tuoi", observed=True)["is_ksi"].mean().reindex(nhom_tuoi)
    delta_tho = 100 * (p_tho - p_tho.loc[nhom_tham_chieu])
    delta_chuan = 100 * (p_chuan - p_chuan.loc[nhom_tham_chieu])

    ket_qua = pd.DataFrame({
        "so_nan_nhan": nhom_giu.size().reindex(nhom_tuoi),
        "so_ksi": nhom_giu.sum().reindex(nhom_tuoi),
        "ty_le_ksi_tho_toan_mau_pct": 100 * p_tho_goc,
        "ty_le_ksi_tho_cung_mau_pct": 100 * p_tho,
        "ty_le_ksi_chuan_hoa_pct": 100 * p_chuan,
        "delta_tho_pp": delta_tho,
        "delta_chuan_hoa_pp": delta_chuan,
        "thay_doi_do_lon_pp": delta_chuan.abs() - delta_tho.abs(),
    })
    bang_trong_so = pd.DataFrame(
        {"tong_n_nhan": n.sum(axis=1), "trong_so": trong_so}
    ).sort_values("trong_so", ascending=False)
    return {
        "df": mau_giu, "bang_n": n, "bang_ksi": ksi,
        "bang_ket_qua": ket_qua, "bang_trong_so": bang_trong_so,
        "so_tang": len(n), "so_quan_sat": len(mau_giu),
        "ty_le_giu_mau_pct": 100 * len(mau_giu) / len(df_mau),
        "so_tang_hieu_dung": 1 / trong_so.pow(2).sum(),
    }


def _cluster_bootstrap(df, ket_qua, so_lan, random_state, cfg):
    """Bootstrap theo collision_index, giữ cấu trúc tầng × nhóm tuổi."""
    cot_boi_canh, nhom_tuoi, nhom_tham_chieu = (
        cfg[k] for k in ("cot_boi_canh", "nhom_tuoi", "nhom_tham_chieu")
    )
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


def phan_tich_do_tuoi(
    df: pd.DataFrame, nguong_chinh: int | None = None,
    nguong_nhay_cam: tuple[int, ...] | list[int] | None = None,
    so_lan_bootstrap: int | None = None, random_state: int | None = None,
    *, cau_hinh: CauHinh | None = None,
) -> dict:
    """Thống kê, chuẩn hóa và Bootstrap; tham số truyền trực tiếp ưu tiên hơn YAML."""
    c = CauHinh() if cau_hinh is None else cau_hinh
    cfg = c.lay(KHOA_TUOI)
    nguong_chinh = cfg["nguong_chinh"] if nguong_chinh is None else nguong_chinh
    nguong_nhay_cam = cfg["nguong_do_nhay"] if nguong_nhay_cam is None else nguong_nhay_cam
    so_lan_bootstrap = cfg["so_lan_bootstrap"] if so_lan_bootstrap is None else so_lan_bootstrap
    random_state = cfg["random_state"] if random_state is None else random_state
    for ten, gia_tri in [("nguong_chinh", nguong_chinh), ("so_lan_bootstrap", so_lan_bootstrap)]:
        if type(gia_tri) is not int or gia_tri < 1:
            raise ValueError(f"{ten} phải là số nguyên dương.")
    if (not isinstance(nguong_nhay_cam, (tuple, list)) or not nguong_nhay_cam
            or any(type(x) is not int or x < 1 for x in nguong_nhay_cam)):
        raise ValueError("nguong_nhay_cam phải chứa các số nguyên dương.")
    if type(random_state) is not int or random_state < 0:
        raise ValueError("random_state phải là số nguyên không âm.")

    mau = chuan_bi_mau_do_tuoi(df, cau_hinh=c)
    bang_11 = pd.crosstab(mau["age_band_of_casualty"], mau["casualty_severity"])
    bang_11 = bang_11.reindex(index=range(1, 12), columns=MA_THUONG_TICH, fill_value=0)
    so_ksi = bang_11[_ma_ksi(c)].sum(axis=1)
    bang_11.columns = ["so_tu_vong", "so_thuong_tich_nghiem_trong", "so_thuong_tich_nhe"]
    bang_11["so_nan_nhan"] = bang_11.sum(axis=1)
    bang_11["so_ksi"] = so_ksi
    bang_11["ty_le_ksi_pct"] = 100 * bang_11["so_ksi"] / bang_11["so_nan_nhan"].replace(0, np.nan)
    bang_11["ty_trong_pct"] = 100 * bang_11["so_nan_nhan"] / len(mau)
    bang_11.index = bang_11.index.map(cfg["nhan_nhom_tuoi"])
    bang_11.index.name = "nhom_tuoi"

    bang_5 = mau.groupby("nhom_tuoi", observed=False)["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum", ty_le_ksi_pct="mean"
    )
    bang_5["ty_le_ksi_pct"] *= 100
    bang_5["ty_trong_pct"] = 100 * bang_5["so_nan_nhan"] / len(mau)

    mau_boi_canh, bang_n, bang_ksi = _lap_bang_n(mau, cfg["cot_boi_canh"], cfg["nhom_tuoi"])
    cac_nguong = list(dict.fromkeys([*nguong_nhay_cam, nguong_chinh]))
    tong_quan, theo_tuoi = [], []
    cot_nhay_cam = [
        "ty_le_ksi_tho_cung_mau_pct", "ty_le_ksi_chuan_hoa_pct",
        "delta_tho_pp", "delta_chuan_hoa_pp", "thay_doi_do_lon_pp",
    ]
    chinh = None
    for nguong in cac_nguong:
        dong_tq = {"nguong_n": nguong, "so_tang_giu": 0, "so_quan_sat_giu": 0,
                   "ty_le_giu_mau_pct": 0, "so_tang_hieu_dung": np.nan}
        if bang_n.ge(nguong).all(axis=1).any():
            kq = _chuan_hoa(mau, mau_boi_canh, bang_n, bang_ksi, nguong, cfg)
            if nguong == nguong_chinh:
                chinh = kq
            dong_tq.update(so_tang_giu=kq["so_tang"], so_quan_sat_giu=kq["so_quan_sat"],
                           ty_le_giu_mau_pct=kq["ty_le_giu_mau_pct"],
                           so_tang_hieu_dung=kq["so_tang_hieu_dung"])
            theo_tuoi.extend(
                {"nguong_n": nguong, "nhom_tuoi": nhom, **dong.to_dict()}
                for nhom, dong in kq["bang_ket_qua"][cot_nhay_cam].iterrows()
            )
        tong_quan.append(dong_tq)

    if chinh is None:
        raise DuLieuError(f"Không có tầng đạt ngưỡng n={nguong_chinh} ở tất cả nhóm tuổi.")
    bootstrap, so_lan_hop_le = _cluster_bootstrap(
        chinh["df"], chinh["bang_ket_qua"], so_lan_bootstrap, random_state, cfg,
    )
    return {
        "df_mau": mau, "bang_11_nhom": bang_11, "bang_5_nhom": bang_5,
        "bang_n": bang_n, "bang_ksi": bang_ksi,
        "bang_nhay_cam_tong_quan": pd.DataFrame(tong_quan),
        "bang_nhay_cam_theo_tuoi": pd.DataFrame(theo_tuoi),
        "bang_ket_qua_chinh": chinh["bang_ket_qua"],
        "bang_trong_so_chinh": chinh["bang_trong_so"],
        "bang_bootstrap": bootstrap, "df_chuan_hoa": chinh["df"],
        "so_tang_giu": chinh["so_tang"],
        "so_nan_nhan_giu": chinh["so_quan_sat"],
        "ty_le_giu_mau_pct": chinh["ty_le_giu_mau_pct"],
        "so_lan_bootstrap_hop_le": so_lan_hop_le,
    }