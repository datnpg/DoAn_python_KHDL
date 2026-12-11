"""Kiểm thử bộ làm sạch Collisions, cấu hình và giao diện tương thích."""

import logging
from pathlib import Path

import pandas as pd
import pytest
import yaml

from src.tai_nan_giao_thong import lam_sach_collisions as module
from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import BoLamSach, DuLieuError
from src.tai_nan_giao_thong.thong_ke_lam_sach import ThongKeLamSach
from src.tai_nan_giao_thong.lam_sach_collisions import (
    BoLamSachCollisions,
    chon_thuoc_tinh_collisions,
    chuan_hoa_gioi_han_toc_do,
    kiem_tra_nam_collisions,
    lam_sach_collisions,
)


COT_BAT_BUOC_MONG_DOI = [
    "collision_index", "collision_ref_no", "speed_limit",
    "collision_year", "date", "time",
]
COT_PHAN_TICH_MONG_DOI = [
    "collision_index", "speed_limit", "collision_year",
    "collision_injury_based", "police_force", "road_type",
    "first_road_class", "light_conditions", "weather_conditions",
    "road_surface_conditions", "urban_or_rural_area", "date", "time",
]


# 1. Dữ liệu và đối tượng dùng chung.
@pytest.fixture
def collisions_mau():
    return pd.DataFrame({
        "collision_index": ["202417H105824", "202517M115025", "202417S104724"],
        "collision_ref_no": ["17H105824", "17M115025", "17S104724"],
        "speed_limit": [30, -1, 60],
        "collision_year": [2024, 2025, 2024],
        "collision_injury_based": [1, 1, 1],
        "police_force": [17, 17, 17],
        "road_type": [6, 6, 3],
        "first_road_class": [6, 3, 3],
        "light_conditions": [1, 4, 1],
        "weather_conditions": [1, -1, 1],
        "road_surface_conditions": [1, 2, 1],
        "urban_or_rural_area": [1, 1, 2],
        "date": ["03/10/2024", "29/11/2025", "20/04/2024"],
        "time": ["16:06", "16:34", "7:05"],
        "latitude": [54.6984, None, 53.1234],
    })


@pytest.fixture
def bo_lam_sach():
    return BoLamSachCollisions()


@pytest.fixture
def tao_cau_hinh(tmp_path):
    """Tạo YAML thử nghiệm độc lập, không sửa cấu hình của dự án."""
    tep_goc = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    with tep_goc.open(encoding="utf-8") as tep:
        du_lieu = yaml.safe_load(tep)

    def tao(**thay_doi):
        du_lieu["lam_sach"]["collisions"].update(thay_doi)
        tep_moi = tmp_path / "cau_hinh_collisions_test.yaml"
        with tep_moi.open("w", encoding="utf-8") as tep:
            yaml.safe_dump(du_lieu, tep, allow_unicode=True)
        return CauHinh(tep_moi)

    return tao


# 2. Kiểm thử các hàm hỗ trợ.
def test_chuan_hoa_gioi_han_toc_do():
    s = pd.Series([30, -1, 60, "-1", pd.NA, " -1.0 ", -1.0, "30.0", "99.0"])
    mong_doi = pd.Series([30, pd.NA, 60, pd.NA, pd.NA, pd.NA, pd.NA, 30, pd.NA], dtype="Int64")
    pd.testing.assert_series_equal(chuan_hoa_gioi_han_toc_do(s), mong_doi)


@pytest.mark.parametrize("gia_tri", ["abc", 30.5, "40.2"])
def test_chuan_hoa_toc_do_khong_hop_le(gia_tri):
    with pytest.raises(DuLieuError):
        chuan_hoa_gioi_han_toc_do(pd.Series([gia_tri]))


def test_kiem_tra_nam_hop_le():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-10-03", "2025-11-29"]),
        "collision_year": [2024, 2025],
    })
    assert kiem_tra_nam_collisions(df) is None


@pytest.mark.parametrize("nam", [2023, pd.NA])
def test_kiem_tra_nam_khong_hop_le(nam):
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-10-03"]),
        "collision_year": pd.Series([nam], dtype="Int64"),
    })
    with pytest.raises(DuLieuError, match="không nhất quán"):
        kiem_tra_nam_collisions(df)


def test_kiem_tra_ngay_bi_thieu():
    df = pd.DataFrame({"date": pd.to_datetime([None]), "collision_year": [2024]})
    assert kiem_tra_nam_collisions(df) is None


# 3. Kiểm thử trực tiếp quy trình trong lớp.
def test_ke_thua_bo_lam_sach(bo_lam_sach):
    assert isinstance(bo_lam_sach, BoLamSach)


def test_bao_toan_kich_thuoc(collisions_mau, bo_lam_sach):
    collisions_mau.index = [10, 2, 7]
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    assert ket_qua.shape == collisions_mau.shape
    assert ket_qua.columns.equals(collisions_mau.columns)
    assert ket_qua.index.equals(collisions_mau.index)


def test_khong_thay_doi_du_lieu_goc(collisions_mau, bo_lam_sach):
    ban_dau = collisions_mau.copy(deep=True)
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    assert ket_qua is not collisions_mau
    ket_qua.loc[0, "road_type"] = 999
    pd.testing.assert_frame_equal(collisions_mau, ban_dau)


def test_kieu_du_lieu_sau_lam_sach(collisions_mau, bo_lam_sach):
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    for cot in ["collision_index", "collision_ref_no", "time"]:
        assert str(ket_qua[cot].dtype) == "string"
    for cot in ["speed_limit", "collision_year"]:
        assert str(ket_qua[cot].dtype) == "Int64"
    assert pd.api.types.is_datetime64_any_dtype(ket_qua["date"])


def test_gia_tri_sau_lam_sach(collisions_mau, bo_lam_sach):
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    pd.testing.assert_series_equal(
        ket_qua["speed_limit"],
        pd.Series([30, pd.NA, 60], dtype="Int64", name="speed_limit"),
    )
    assert ket_qua["date"].tolist() == [
        pd.Timestamp("2024-10-03"), pd.Timestamp("2025-11-29"),
        pd.Timestamp("2024-04-20"),
    ]
    assert ket_qua["time"].tolist() == ["16:06", "16:34", "07:05"]
    assert ket_qua["collision_year"].tolist() == [2024, 2025, 2024]


def test_bao_toan_cac_cot_khac(collisions_mau, bo_lam_sach):
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    cot_giu_nguyen = collisions_mau.columns.difference(COT_BAT_BUOC_MONG_DOI)
    pd.testing.assert_frame_equal(
        ket_qua[cot_giu_nguyen], collisions_mau[cot_giu_nguyen]
    )


def test_chuan_hoa_khoa(collisions_mau, bo_lam_sach):
    collisions_mau.loc[0, "collision_index"] = "  00123  "
    collisions_mau.loc[0, "collision_ref_no"] = "  00045  "
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    assert ket_qua.loc[0, "collision_index"] == "00123"
    assert ket_qua.loc[0, "collision_ref_no"] == "00045"


def test_gia_tri_thieu_duoc_phep(collisions_mau, bo_lam_sach):
    for cot in ["collision_ref_no", "speed_limit", "date", "time"]:
        collisions_mau.loc[0, cot] = None
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    for cot in ["collision_ref_no", "speed_limit", "date", "time"]:
        assert pd.isna(ket_qua.loc[0, cot])


# 4. Dữ liệu lỗi phải phát sinh ngoại lệ qua phương thức của lớp.
def test_lam_sach_bang_rong(bo_lam_sach):
    with pytest.raises(DuLieuError):
        bo_lam_sach.lam_sach(pd.DataFrame())


def test_ten_cot_trung(collisions_mau, bo_lam_sach):
    df = pd.concat([collisions_mau, collisions_mau[["speed_limit"]]], axis=1)
    with pytest.raises(DuLieuError, match="duy nhất"):
        bo_lam_sach.lam_sach(df)
    with pytest.raises(DuLieuError, match="duy nhất"):
        chon_thuoc_tinh_collisions(df)


def test_cau_hinh_cot_xuat_trung(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(cot_phan_tich=["collision_index", "collision_index"])
    with pytest.raises(DuLieuError, match="trùng"):
        chon_thuoc_tinh_collisions(collisions_mau, cau_hinh=c)


@pytest.mark.parametrize("ma_thieu", ["99", None, [True], [{}]])
def test_cau_hinh_ma_thieu_sai_kieu(tao_cau_hinh, ma_thieu):
    c = tao_cau_hinh(ma_thieu_toc_do=ma_thieu)
    with pytest.raises(DuLieuError, match="ma_thieu_toc_do"):
        chuan_hoa_gioi_han_toc_do(pd.Series([30]), cau_hinh=c)


def test_lam_sach_cot_khoa_toan_thieu(collisions_mau, bo_lam_sach):
    df = collisions_mau.assign(collision_index=pd.NA)
    with pytest.raises(DuLieuError, match="thiếu"):
        bo_lam_sach.lam_sach(df)


def test_lam_sach_nhat_ky_dem_ma_moi_chuyen(collisions_mau, bo_lam_sach, caplog):
    df = collisions_mau.assign(speed_limit=["-1.0", pd.NA, "30"])
    with caplog.at_level(logging.INFO, logger=module.__name__):
        bo_lam_sach.lam_sach(df)
    assert "so_dong_vao=3" in caplog.text
    assert "so_dong_ra=3" in caplog.text
    assert "so_dong_bi_loai=0" in caplog.text
    assert "so_ma_toc_do_chuyen_thieu=1" in caplog.text


@pytest.mark.parametrize("cot", COT_BAT_BUOC_MONG_DOI)
def test_lam_sach_thieu_cot(collisions_mau, bo_lam_sach, cot):
    with pytest.raises(DuLieuError):
        bo_lam_sach.lam_sach(collisions_mau.drop(columns=[cot]))


@pytest.mark.parametrize("khoang_trang", [False, True])
def test_lam_sach_khoa_trung(collisions_mau, bo_lam_sach, khoang_trang):
    khoa = collisions_mau.loc[0, "collision_index"]
    collisions_mau.loc[1, "collision_index"] = f" {khoa} " if khoang_trang else khoa
    with pytest.raises(DuLieuError):
        bo_lam_sach.lam_sach(collisions_mau)


@pytest.mark.parametrize("gia_tri", [pd.NA, "", "   ", "-1"])
def test_lam_sach_khoa_khong_hop_le(collisions_mau, bo_lam_sach, gia_tri):
    collisions_mau.loc[0, "collision_index"] = gia_tri
    with pytest.raises(DuLieuError):
        bo_lam_sach.lam_sach(collisions_mau)


@pytest.mark.parametrize("cot, gia_tri", [
    ("date", "31/02/2024"), ("time", "25:30"),
    ("collision_year", 2023), ("collision_year", pd.NA),
    ("collision_year", "2024.5"), ("speed_limit", 30.5),
])
def test_lam_sach_du_lieu_khong_hop_le(collisions_mau, bo_lam_sach, cot, gia_tri):
    collisions_mau[cot] = collisions_mau[cot].astype("object")
    collisions_mau.loc[0, cot] = gia_tri
    ban_dau = collisions_mau.copy(deep=True)
    with pytest.raises(DuLieuError):
        bo_lam_sach.lam_sach(collisions_mau)
    pd.testing.assert_frame_equal(collisions_mau, ban_dau)


# 5. Lựa chọn thuộc tính nghiên cứu.
def test_chon_thuoc_tinh_collisions(collisions_mau, bo_lam_sach):
    df_clean = bo_lam_sach.lam_sach(collisions_mau)
    ket_qua = chon_thuoc_tinh_collisions(df_clean)
    assert list(ket_qua.columns) == COT_PHAN_TICH_MONG_DOI
    pd.testing.assert_frame_equal(ket_qua, df_clean[COT_PHAN_TICH_MONG_DOI])
    ket_qua.loc[0, "road_type"] = 999
    assert df_clean.loc[0, "road_type"] == 6


def test_chon_thuoc_tinh_thieu_cot(collisions_mau):
    with pytest.raises(DuLieuError):
        chon_thuoc_tinh_collisions(collisions_mau.drop(columns=["weather_conditions"]))


# 6. Kiểm thử YAML và khả năng tái sử dụng đối tượng.
def test_cau_hinh_toc_do_tuy_chinh(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(ma_thieu_toc_do=[-1, 999])
    collisions_mau.loc[0, "speed_limit"] = 999
    ket_qua = BoLamSachCollisions(c).lam_sach(collisions_mau)
    assert pd.isna(ket_qua.loc[0, "speed_limit"])
    assert BoLamSachCollisions().lam_sach(collisions_mau).loc[0, "speed_limit"] == 999


def test_chuan_hoa_toc_do_ma_thieu_van_ban_va_so(tao_cau_hinh):
    c = tao_cau_hinh(ma_thieu_toc_do=["999", "UNKNOWN", -9.5])
    toc_do = pd.Series(["999.0", "unknown", 99, 60, "-9.50"])
    pd.testing.assert_series_equal(
        chuan_hoa_gioi_han_toc_do(toc_do, cau_hinh=c),
        pd.Series([pd.NA, pd.NA, 99, 60, pd.NA], dtype="Int64"),
    )


def test_cau_hinh_dinh_dang_tuy_chinh(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(dinh_dang_ngay="%Y-%m-%d", dinh_dang_gio="%H.%M")
    collisions_mau["date"] = ["2024-10-03", "2025-11-29", "2024-04-20"]
    collisions_mau["time"] = ["16.06", "16.34", "7.05"]
    ket_qua = BoLamSachCollisions(c).lam_sach(collisions_mau)
    assert ket_qua["date"].tolist() == [
        pd.Timestamp("2024-10-03"), pd.Timestamp("2025-11-29"),
        pd.Timestamp("2024-04-20"),
    ]
    assert ket_qua["time"].tolist() == ["16:06", "16:34", "07:05"]


def test_cau_hinh_ma_thieu_dinh_danh(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(ma_thieu_dinh_danh=["", -1, "UNKNOWN"])
    collisions_mau.loc[0, "collision_index"] = "UNKNOWN"
    with pytest.raises(DuLieuError):
        BoLamSachCollisions(c).lam_sach(collisions_mau)


def test_cau_hinh_khoa_chinh(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(khoa=["collision_index", "collision_ref_no"])
    collisions_mau.loc[1, "collision_index"] = collisions_mau.loc[0, "collision_index"]
    ket_qua = BoLamSachCollisions(c).lam_sach(collisions_mau)
    assert len(ket_qua) == len(collisions_mau)
    assert not ket_qua[["collision_index", "collision_ref_no"]].duplicated().any()
    with pytest.raises(DuLieuError):
        BoLamSachCollisions().lam_sach(collisions_mau)


@pytest.mark.parametrize("toc_do, loi", [("30.0", "trùng"), ("99.0", "thiếu")])
def test_kiem_tra_khoa_sau_chuan_hoa(collisions_mau, tao_cau_hinh, toc_do, loi):
    c = tao_cau_hinh(khoa=["collision_index", "speed_limit"])
    df = collisions_mau.assign(speed_limit=[30, toc_do, 60])
    df.loc[1, "collision_index"] = df.loc[0, "collision_index"]
    with pytest.raises(DuLieuError, match=loi):
        BoLamSachCollisions(c).lam_sach(df)


def test_cau_hinh_cot_bat_buoc(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(cot_bat_buoc=COT_BAT_BUOC_MONG_DOI + ["road_type"])
    df = collisions_mau.drop(columns=["road_type"])
    with pytest.raises(DuLieuError):
        BoLamSachCollisions(c).lam_sach(df)
    assert len(BoLamSachCollisions().lam_sach(df)) == len(df)


def test_doi_chieu_khoa_tuy_chinh_da_doi_dinh_dang(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(khoa=["collision_index", "speed_limit", "time", "date", "collision_year"])
    df = collisions_mau.assign(speed_limit=["30", 40, 60])
    sau = BoLamSachCollisions(c).lam_sach(df).iloc[::-1]
    assert ThongKeLamSach(c, "collisions").dem(df, sau) == {
        "gia_tri_thieu": 0, "ban_ghi_trung": 0, "kieu_sai": 2, "danh_muc_chuan_hoa": 0,
    }


@pytest.mark.parametrize("cot", COT_BAT_BUOC_MONG_DOI)
def test_cau_hinh_thieu_cot_thuat_toan_can(tao_cau_hinh, cot):
    c = tao_cau_hinh(cot_bat_buoc=[ten for ten in COT_BAT_BUOC_MONG_DOI if ten != cot])
    with pytest.raises(DuLieuError, match=cot):
        BoLamSachCollisions(c)


def test_cau_hinh_cot_phan_tich(collisions_mau, tao_cau_hinh):
    cac_cot = ["speed_limit", "collision_index"]
    c = tao_cau_hinh(cot_phan_tich=cac_cot)
    ket_qua = chon_thuoc_tinh_collisions(collisions_mau, cau_hinh=c)
    pd.testing.assert_frame_equal(ket_qua, collisions_mau[cac_cot])


def test_tai_su_dung_doi_tuong(collisions_mau, bo_lam_sach):
    lan_1 = bo_lam_sach.lam_sach(collisions_mau)
    df_khac = collisions_mau.copy()
    df_khac.loc[0, "speed_limit"] = 40
    lan_2 = bo_lam_sach.lam_sach(df_khac)
    assert lan_1.loc[0, "speed_limit"] == 30
    assert lan_2.loc[0, "speed_limit"] == 40


# 7. Tương thích ngược và hướng gọi đúng của kiến trúc OOP.
def test_ham_cu_tuong_thich(collisions_mau, bo_lam_sach):
    pd.testing.assert_frame_equal(
        lam_sach_collisions(collisions_mau),
        bo_lam_sach.lam_sach(collisions_mau),
    )


def test_ham_cu_truyen_cau_hinh(collisions_mau, tao_cau_hinh):
    c = tao_cau_hinh(ma_thieu_toc_do=[-1, 30])
    ket_qua = lam_sach_collisions(collisions_mau, cau_hinh=c)
    assert pd.isna(ket_qua.loc[0, "speed_limit"])


def test_lop_khong_goi_ham_cu(collisions_mau, bo_lam_sach, monkeypatch):
    def khong_duoc_goi(*args, **kwargs):
        pytest.fail("Lớp không được gọi ngược lại wrapper lam_sach_collisions")

    monkeypatch.setattr(module, "lam_sach_collisions", khong_duoc_goi)
    ket_qua = bo_lam_sach.lam_sach(collisions_mau)
    assert ket_qua.loc[0, "speed_limit"] == 30
    assert ket_qua.loc[2, "time"] == "07:05"


def test_ten_hang_cu():
    from src.tai_nan_giao_thong.lam_sach_collisions import (
        COT_BAT_BUOC_COLLISIONS,
        COT_PHAN_TICH_COLLISIONS,
    )
    assert COT_BAT_BUOC_COLLISIONS == COT_BAT_BUOC_MONG_DOI
    assert COT_PHAN_TICH_COLLISIONS == COT_PHAN_TICH_MONG_DOI
    with pytest.raises(AttributeError):
        getattr(module, "TEN_KHONG_TON_TAI")
