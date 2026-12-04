"""Kiểm thử pytest cho quy trình ghép 3 bảng trong `src/tai_nan_giao_thong/ghep_bang.py`.

Đặt tại: `tests/test_ghep_bang.py`
Chạy từ thư mục gốc đồ án: `pytest tests/test_ghep_bang.py`
"""

import json

import pandas as pd
import pytest

from src.tai_nan_giao_thong.ghep_bang import (
    chay_quy_trinh_ba_bang,
    ghep_ba_bang,
    kiem_tra_khoa_lien_bang,
    kiem_tra_va_loai_cot_trung,
    tao_bao_cao_chat_luong,
    tim_cot_trung_ten,
    xuat_bang_va_bao_cao,
)
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


def tao_ba_bang_sach_mau() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Tạo 3 bảng đã làm sạch mẫu (13 cột Collisions, 6 cột Vehicles, 12 cột Casualties)."""
    df_collisions = pd.DataFrame(
        {
            "collision_index": pd.Series(["2024010000001", "2024010000002"], dtype="string"),
            "speed_limit": pd.Series([30, 60], dtype="Int64"),
            "collision_year": pd.Series([2024, 2024], dtype="Int64"),
            "collision_injury_based": pd.Series([1, 1], dtype="Int64"),
            "police_force": pd.Series([1, 1], dtype="Int64"),
            "road_type": pd.Series([6, 3], dtype="Int64"),
            "first_road_class": pd.Series([3, 1], dtype="Int64"),
            "light_conditions": pd.Series([1, 4], dtype="Int64"),
            "weather_conditions": pd.Series([1, 2], dtype="Int64"),
            "road_surface_conditions": pd.Series([1, 2], dtype="Int64"),
            "urban_or_rural_area": pd.Series([1, 2], dtype="Int64"),
            "date": pd.to_datetime(["2024-02-29", "2024-05-10"]),
            "time": pd.Series(["07:05", "18:30"], dtype="string"),
        }
    )

    df_vehicles = pd.DataFrame(
        {
            "collision_index": pd.Series(
                ["2024010000001", "2024010000001", "2024010000002"], dtype="string"
            ),
            "vehicle_reference": pd.Series([1, 2, 1], dtype="Int64"),
            "age_of_vehicle": pd.Series([5, pd.NA, 10], dtype="Int64"),
            "vehicle_type": pd.Series([9, 9, 3], dtype="Int64"),
            "first_point_of_impact": pd.Series([1, 2, 1], dtype="Int64"),
            "age_of_driver": pd.Series([35, 28, pd.NA], dtype="Int64"),
        }
    )

    df_casualties = pd.DataFrame(
        {
            "collision_index": pd.Series(
                ["2024010000001", "2024010000001", "2024010000002"], dtype="string"
            ),
            "vehicle_reference": pd.Series([1, 2, 1], dtype="Int64"),
            "casualty_reference": pd.Series([1, 2, 1], dtype="Int64"),
            "casualty_severity": pd.Series([3, 2, 1], dtype="Int64"),
            "age_of_casualty": pd.Series([35, 19, 45], dtype="Int64"),
            "age_band_of_casualty": pd.Series([6, 4, 7], dtype="Int64"),
            "car_passenger": pd.Series([0, 1, 0], dtype="Int64"),
            "casualty_type": pd.Series([9, 9, 3], dtype="Int64"),
            "casualty_class": pd.Series([1, 2, 1], dtype="Int64"),
            "sex_of_casualty": pd.Series([1, 2, 1], dtype="Int64"),
            "collision_year": pd.Series([2024, 2024, 2024], dtype="Int64"),
            "casualty_injury_based": pd.Series([1, 1, 1], dtype="Int64"),
        }
    )

    return df_collisions, df_vehicles, df_casualties


def tao_ba_bang_tho_mau() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Tạo 3 bảng thô mẫu đầu vào cho quy trình tích hợp `chay_quy_trinh_ba_bang`."""
    df_col_raw = pd.DataFrame(
        {
            "collision_index": [" 2024010000001 ", "2024010000002"],
            "speed_limit": [-1, 60],
            "collision_year": [2024, 2024],
            "collision_injury_based": [1, 1],
            "police_force": [1, 1],
            "road_type": [6, 3],
            "first_road_class": [3, 1],
            "light_conditions": [1, 4],
            "weather_conditions": [1, 2],
            "road_surface_conditions": [1, 2],
            "urban_or_rural_area": [1, 2],
            "date": ["29/02/2024", "10/05/2024"],
            "time": ["7:05", "18:30"],
        }
    )

    df_veh_raw = pd.DataFrame(
        {
            "collision_index": ["2024010000001", "2024010000002"],
            "vehicle_reference": [1, 1],
            "age_of_vehicle": [2023, 10],
            "vehicle_type": [9, 3],
            "first_point_of_impact": [1, 1],
            "age_of_driver": [-1, 40],
            "collision_year": [2024, 2024],
        }
    )

    df_cas_raw = pd.DataFrame(
        {
            "collision_index": ["2024010000001", "2024010000002"],
            "vehicle_reference": [1, 1],
            "casualty_reference": [1, 1],
            "casualty_severity": [3, 2],
            "age_of_casualty": [35, -1],
            "age_band_of_casualty": [6, -1],
            "car_passenger": [0, 0],
            "casualty_type": [9, 3],
            "casualty_class": [1, 1],
            "sex_of_casualty": [1, 2],
            "collision_year": [2024, 2024],
            "casualty_injury_based": [1, 1],
        }
    )

    return df_col_raw, df_veh_raw, df_cas_raw


# Kiểm thử khóa liên bảng


def test_kiem_tra_khoa_lien_bang_hop_le():
    """Kiểm tra khóa liên bảng hợp lệ trả về số lượng mồ côi bằng 0 ở cả 3 liên kết."""
    df_col, df_veh, df_cas = tao_ba_bang_sach_mau()

    thong_ke = kiem_tra_khoa_lien_bang(df_cas, df_veh, df_col, strict=True)

    assert thong_ke == {
        "so_mo_coi_vehicle_collision": 0,
        "so_mo_coi_casualty_collision": 0,
        "so_mo_coi_casualty_vehicle": 0,
    }


def test_kiem_tra_khoa_lien_bang_mo_coi_vehicle():
    """Kiểm tra ném `DuLieuError` khi Casualty tham chiếu `vehicle_reference` không tồn tại."""
    df_col, df_veh, df_cas = tao_ba_bang_sach_mau()
    df_cas.loc[0, "vehicle_reference"] = 99

    with pytest.raises(DuLieuError):
        kiem_tra_khoa_lien_bang(df_cas, df_veh, df_col, strict=True)


# Kiểm thử xử lý cột trùng tên


def test_tim_va_loai_cot_trung_ten_hop_le():
    """Kiểm tra phát hiện và loại bỏ cột trùng `collision_year` khi giá trị khớp nhau."""
    df_col, _, df_cas = tao_ba_bang_sach_mau()

    cot_trung = tim_cot_trung_ten(df_cas, df_col, ["collision_index"])
    assert cot_trung == ["collision_year"]

    df_col_sach, da_xu_ly = kiem_tra_va_loai_cot_trung(
        df_cas, df_col, ["collision_index"], kiem_tra_gia_tri=True
    )
    assert da_xu_ly == ["collision_year"]
    assert "collision_year" not in df_col_sach.columns


def test_loai_cot_trung_ten_lech_gia_tri():
    """Kiểm tra ném `DuLieuError` khi cột trùng `collision_year` có giá trị lệch giữa hai bảng."""
    df_col, _, df_cas = tao_ba_bang_sach_mau()
    df_col.loc[0, "collision_year"] = 2023

    with pytest.raises(DuLieuError):
        kiem_tra_va_loai_cot_trung(
            df_cas, df_col, ["collision_index"], kiem_tra_gia_tri=True
        )


# Kiểm thử ghép 3 bảng


def test_ghep_ba_bang_thanh_cong():
    """Kiểm tra ghép 3 bảng giữ nguyên số dòng Casualty, đủ 27 cột và không sinh hậu tố `_x`/`_y`."""
    df_col, df_veh, df_cas = tao_ba_bang_sach_mau()

    df_hop_nhat = ghep_ba_bang(df_cas, df_veh, df_col, how="left", strict_keys=True)

    assert len(df_hop_nhat) == len(df_cas)
    assert df_hop_nhat.shape == (3, 27)
    assert not any(c.endswith(("_x", "_y")) for c in df_hop_nhat.columns)
    assert "collision_year" in df_hop_nhat.columns
    assert "speed_limit" in df_hop_nhat.columns
    assert "vehicle_type" in df_hop_nhat.columns


def test_ghep_ba_bang_khong_strict_khi_mo_coi():
    """Kiểm tra chế độ `strict_keys=False` vẫn ghép được khi có dòng mồ côi và điền `pd.NA`."""
    df_col, df_veh, df_cas = tao_ba_bang_sach_mau()
    df_cas.loc[2, "vehicle_reference"] = 99

    df_hop_nhat = ghep_ba_bang(df_cas, df_veh, df_col, how="left", strict_keys=False)

    assert len(df_hop_nhat) == 3
    assert pd.isna(df_hop_nhat.loc[2, "vehicle_type"])


# Kiểm thử báo cáo chất lượng, xuất file và quy trình tích hợp


def test_tao_bao_cao_va_xuat_file(tmp_path):
    """Kiểm tra cấu trúc báo cáo chất lượng và xuất đúng tệp CSV, JSON."""
    df_col, df_veh, df_cas = tao_ba_bang_sach_mau()
    df_hop_nhat = ghep_ba_bang(df_cas, df_veh, df_col)
    bao_cao = tao_bao_cao_chat_luong(df_cas, df_veh, df_col, df_hop_nhat)

    assert bao_cao["so_dong_sau_ghep"] == 3
    assert bao_cao["so_cot_sau_ghep"] == 27
    assert bao_cao["ty_le_khop_vehicle"] == 1.0
    assert bao_cao["ty_le_khop_collision"] == 1.0
    assert bao_cao["cot_trung_ten_da_xu_ly"] == ["collision_year"]

    duong_dan_csv = tmp_path / "bang_hop_nhat.csv"
    duong_dan_json = tmp_path / "tom_tat.json"
    xuat_bang_va_bao_cao(df_hop_nhat, bao_cao, duong_dan_csv, duong_dan_json)

    assert duong_dan_csv.exists()
    assert duong_dan_json.exists()
    doc_json = json.loads(duong_dan_json.read_text(encoding="utf-8"))
    assert doc_json["so_dong_sau_ghep"] == 3


def test_chay_quy_trinh_ba_bang_tich_hop(tmp_path):
    """Kiểm tra chạy trọn vẹn quy trình từ 3 bảng thô đến bảng hợp nhất và báo cáo."""
    df_col_raw, df_veh_raw, df_cas_raw = tao_ba_bang_tho_mau()
    duong_dan_csv = tmp_path / "processed" / "bang_hop_nhat.csv"
    duong_dan_json = tmp_path / "ket_qua" / "tom_tat.json"

    df_hop_nhat, bao_cao = chay_quy_trinh_ba_bang(
        df_col_raw,
        df_veh_raw,
        df_cas_raw,
        duong_dan_csv=duong_dan_csv,
        duong_dan_json=duong_dan_json,
    )

    assert df_hop_nhat.shape == (2, 27)
    assert pd.isna(df_hop_nhat.loc[0, "speed_limit"])
    assert pd.isna(df_hop_nhat.loc[0, "age_of_vehicle"])
    assert bao_cao["ty_le_khop_vehicle"] == 1.0
    assert duong_dan_csv.exists()
    assert duong_dan_json.exists()