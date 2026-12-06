"""Module kiểm tra khóa liên bảng, xử lý cột trùng tên, ghép 3 bảng STATS19
và xuất báo cáo chất lượng dữ liệu.

Đặt tại: `src/tai_nan_giao_thong/ghep_bang.py`
"""

import json
from pathlib import Path

import pandas as pd

from .lam_sach_collisions import lam_sach_collisions, chon_thuoc_tinh_collisions
from .lam_sach_vehicles import lam_sach_vehicle, chon_thuoc_tinh_vehicle
from .lam_sach_casualties import lam_sach_casualties, chon_12_thuoc_tinh_casualty
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.tien_ich import kiem_tra_bang, kiem_tra_khoa


def kiem_tra_khoa_lien_bang(
    df_casualties: pd.DataFrame,
    df_vehicles: pd.DataFrame,
    df_collisions: pd.DataFrame,
    strict: bool = True,
) -> dict[str, int]:
    """Kiểm tra tính toàn vẹn khóa chính và khóa ngoại giữa 3 bảng đã làm sạch.

    Tham so:
        df_casualties: Bảng Casualties (đã làm sạch).
        df_vehicles: Bảng Vehicles (đã làm sạch).
        df_collisions: Bảng Collisions (đã làm sạch).
        strict: Nếu True, ném `DuLieuError` khi phát hiện khóa ngoại mồ côi.

    Tra ve:
        Từ điển thống kê số dòng mồ côi theo từng liên kết.
    """
    kiem_tra_khoa(df_collisions, ["collision_index"])
    kiem_tra_khoa(df_vehicles, ["collision_index", "vehicle_reference"])
    kiem_tra_khoa(df_casualties, ["collision_index", "casualty_reference"])
    kiem_tra_bang(df_casualties, ["collision_index", "vehicle_reference"])

    # 1. Vehicles -> Collisions (collision_index)
    khop_veh_col = df_vehicles["collision_index"].isin(df_collisions["collision_index"])
    so_mo_coi_veh_col = int((~khop_veh_col).sum())

    # 2. Casualties -> Collisions (collision_index)
    khop_cas_col = df_casualties["collision_index"].isin(df_collisions["collision_index"])
    so_mo_coi_cas_col = int((~khop_cas_col).sum())

    # 3. Casualties -> Vehicles (collision_index, vehicle_reference)
    khoa_veh = pd.MultiIndex.from_frame(
        df_vehicles[["collision_index", "vehicle_reference"]]
    )
    khoa_cas_veh = pd.MultiIndex.from_frame(
        df_casualties[["collision_index", "vehicle_reference"]]
    )
    khop_cas_veh = khoa_cas_veh.isin(khoa_veh)
    so_mo_coi_cas_veh = int((~khop_cas_veh).sum())

    thong_ke = {
        "so_mo_coi_vehicle_collision": so_mo_coi_veh_col,
        "so_mo_coi_casualty_collision": so_mo_coi_cas_col,
        "so_mo_coi_casualty_vehicle": so_mo_coi_cas_veh,
    }

    if strict and any(v > 0 for v in thong_ke.values()):
        raise DuLieuError(
            "Phát hiện khóa ngoại không khớp giữa các bảng: "
            f"Vehicle->Collision={so_mo_coi_veh_col}, "
            f"Casualty->Collision={so_mo_coi_cas_col}, "
            f"Casualty->Vehicle={so_mo_coi_cas_veh}."
        )

    return thong_ke


def tim_cot_trung_ten(
    df_trai: pd.DataFrame,
    df_phai: pd.DataFrame,
    khoa_ghep: list[str],
) -> list[str]:
    """Tìm các cột trùng tên (ngoài khóa ghép) giữa hai bảng."""
    tap_khoa = set(khoa_ghep)
    cot_phai = set(df_phai.columns)
    return [col for col in df_trai.columns if col in cot_phai and col not in tap_khoa]


def kiem_tra_va_loai_cot_trung(
    df_trai: pd.DataFrame,
    df_phai: pd.DataFrame,
    khoa_ghep: list[str],
    kiem_tra_gia_tri: bool = True,
) -> tuple[pd.DataFrame, list[str]]:
    """Kiểm tra tính nhất quán và loại bỏ cột trùng tên ở bảng bên phải trước khi ghép.

    Tham so:
        df_trai: Bảng gốc bên trái.
        df_phai: Bảng tra cứu bên phải.
        khoa_ghep: Danh sách cột khóa dùng để ghép.
        kiem_tra_gia_tri: Nếu True, kiểm tra giá trị cột trùng phải khớp nhau trên các dòng ghép được.

    Tra ve:
        Tuple gồm (bảng bên phải đã bỏ cột trùng, danh sách tên cột trùng đã xử lý).
    """
    cot_trung = tim_cot_trung_ten(df_trai, df_phai, khoa_ghep)
    if not cot_trung:
        return df_phai, []

    if kiem_tra_gia_tri:
        df_check = df_trai[khoa_ghep + cot_trung].merge(
            df_phai[khoa_ghep + cot_trung],
            on=khoa_ghep,
            how="inner",
            suffixes=("_trai", "_phai"),
        )
        for col in cot_trung:
            trai = df_check[f"{col}_trai"]
            phai = df_check[f"{col}_phai"]
            ca_hai_co = trai.notna() & phai.notna()
            lech = ca_hai_co & (trai != phai)
            if lech.any():
                raise DuLieuError(
                    f"Cột trùng tên `{col}` có {int(lech.sum())} dòng không khớp giá trị giữa hai bảng."
                )

    df_phai_sach = df_phai.drop(columns=cot_trung)
    return df_phai_sach, cot_trung


def ghep_ba_bang(
    df_casualties: pd.DataFrame,
    df_vehicles: pd.DataFrame,
    df_collisions: pd.DataFrame,
    how: str = "left",
    strict_keys: bool = True,
) -> pd.DataFrame:
    """Ghép 3 bảng Casualties, Vehicles và Collisions theo mức dòng nạn nhân.

    Thứ tự ghép:
        1. Casualties + Vehicles theo `['collision_index', 'vehicle_reference']` (`many_to_one`).
        2. Kết quả + Collisions theo `['collision_index']` (`many_to_one`).

    Tham so:
        df_casualties: Bảng Casualties đã làm sạch.
        df_vehicles: Bảng Vehicles đã làm sạch.
        df_collisions: Bảng Collisions đã làm sạch.
        how: Kiểu ghép (`'left'` hoặc `'inner'`).
        strict_keys: Nếu True, ném `DuLieuError` nếu có khóa ngoại mồ côi.

    Tra ve:
        DataFrame hợp nhất ở mức dòng nạn nhân, không phát sinh cột `_x`/`_y`.
    """
    if how not in ("left", "inner"):
        raise DuLieuError("Tham số `how` chỉ hỗ trợ `'left'` hoặc `'inner'`.")

    kiem_tra_khoa_lien_bang(
        df_casualties,
        df_vehicles,
        df_collisions,
        strict=strict_keys,
    )

    # Bước 1: Ghép Casualties với Vehicles
    khoa_veh = ["collision_index", "vehicle_reference"]
    df_veh_sach, _ = kiem_tra_va_loai_cot_trung(
        df_casualties,
        df_vehicles,
        khoa_ghep=khoa_veh,
        kiem_tra_gia_tri=True,
    )
    df_cas_veh = df_casualties.merge(
        df_veh_sach,
        on=khoa_veh,
        how=how,
        validate="many_to_one",
    )

    # Bước 2: Ghép tiếp với Collisions
    khoa_col = ["collision_index"]
    df_col_sach, _ = kiem_tra_va_loai_cot_trung(
        df_cas_veh,
        df_collisions,
        khoa_ghep=khoa_col,
        kiem_tra_gia_tri=True,
    )
    df_hop_nhat = df_cas_veh.merge(
        df_col_sach,
        on=khoa_col,
        how=how,
        validate="many_to_one",
    )

    if how == "left" and len(df_hop_nhat) != len(df_casualties):
        raise DuLieuError(
            "Số dòng sau ghép không khớp với bảng Casualties ban đầu."
        )

    kiem_tra_khoa(df_hop_nhat, ["collision_index", "casualty_reference"])
    return df_hop_nhat


def tao_bao_cao_chat_luong(
    df_casualties: pd.DataFrame,
    df_vehicles: pd.DataFrame,
    df_collisions: pd.DataFrame,
    df_hop_nhat: pd.DataFrame,
) -> dict[str, object]:
    """Tạo báo cáo chất lượng dữ liệu cho quá trình ghép 3 bảng."""
    thong_ke_khoa = kiem_tra_khoa_lien_bang(
        df_casualties,
        df_vehicles,
        df_collisions,
        strict=False,
    )
    cot_trung_veh = tim_cot_trung_ten(
        df_casualties,
        df_vehicles,
        ["collision_index", "vehicle_reference"],
    )
    cot_trung_col = tim_cot_trung_ten(
        df_casualties,
        df_collisions,
        ["collision_index"],
    )

    so_dong_cas = len(df_casualties)
    ty_le_khop_veh = (
        round((so_dong_cas - thong_ke_khoa["so_mo_coi_casualty_vehicle"]) / so_dong_cas, 6)
        if so_dong_cas > 0
        else 0.0
    )
    ty_le_khop_col = (
        round((so_dong_cas - thong_ke_khoa["so_mo_coi_casualty_collision"]) / so_dong_cas, 6)
        if so_dong_cas > 0
        else 0.0
    )

    ty_le_thieu = {
        col: round(float(df_hop_nhat[col].isna().mean()), 6)
        for col in df_hop_nhat.columns
    }

    return {
        "so_dong_collisions": int(len(df_collisions)),
        "so_dong_vehicles": int(len(df_vehicles)),
        "so_dong_casualties": int(so_dong_cas),
        "so_dong_sau_ghep": int(len(df_hop_nhat)),
        "so_cot_sau_ghep": int(df_hop_nhat.shape[1]),
        "ty_le_khop_vehicle": ty_le_khop_veh,
        "ty_le_khop_collision": ty_le_khop_col,
        "khoa_mo_coi": thong_ke_khoa,
        "cot_trung_ten_da_xu_ly": sorted(set(cot_trung_veh + cot_trung_col)),
        "ty_le_thieu_theo_cot": ty_le_thieu,
    }


def xuat_bang_va_bao_cao(
    df_hop_nhat: pd.DataFrame,
    bao_cao: dict[str, object],
    duong_dan_csv: str | Path,
    duong_dan_json: str | Path,
) -> tuple[Path, Path]:
    """Xuất bảng hợp nhất ra CSV và báo cáo chất lượng ra JSON."""
    p_csv = Path(duong_dan_csv)
    p_json = Path(duong_dan_json)

    p_csv.parent.mkdir(parents=True, exist_ok=True)
    p_json.parent.mkdir(parents=True, exist_ok=True)

    df_hop_nhat.to_csv(p_csv, index=False, encoding="utf-8")
    p_json.write_text(
        json.dumps(bao_cao, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return p_csv, p_json


def chay_quy_trinh_ba_bang(
    df_collisions_raw: pd.DataFrame,
    df_vehicles_raw: pd.DataFrame,
    df_casualties_raw: pd.DataFrame,
    how: str = "left",
    strict_keys: bool = True,
    duong_dan_csv: str | Path | None = None,
    duong_dan_json: str | Path | None = None,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Tích hợp trọn vẹn quy trình: làm sạch 3 bảng -> ghép bảng -> lập báo cáo chất lượng."""
    df_col = chon_thuoc_tinh_collisions(lam_sach_collisions(df_collisions_raw))
    df_veh = chon_thuoc_tinh_vehicle(lam_sach_vehicle(df_vehicles_raw))
    df_cas = chon_12_thuoc_tinh_casualty(lam_sach_casualties(df_casualties_raw))

    df_hop_nhat = ghep_ba_bang(
        df_casualties=df_cas,
        df_vehicles=df_veh,
        df_collisions=df_col,
        how=how,
        strict_keys=strict_keys,
    )
    bao_cao = tao_bao_cao_chat_luong(df_cas, df_veh, df_col, df_hop_nhat)

    if duong_dan_csv is not None and duong_dan_json is not None:
        xuat_bang_va_bao_cao(df_hop_nhat, bao_cao, duong_dan_csv, duong_dan_json)

    return df_hop_nhat, bao_cao
