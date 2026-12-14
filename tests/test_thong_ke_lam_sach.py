"""Đối chiếu đáp số tính tay với các bộ làm sạch thực tế."""

from inspect import signature
from pathlib import Path

import pandas as pd
import pytest

from src.tai_nan_giao_thong.lam_sach import lam_sach, thong_ke_lam_sach
from src.tai_nan_giao_thong.lam_sach_casualties import BoLamSachCasualty
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


@pytest.fixture
def nan_nhan() -> pd.DataFrame:
    tep = Path(__file__).parent / "du_lieu_mau" / "nan_nhan_lap.csv"
    return pd.read_csv(tep, dtype={"casualty_reference": "string"})


def test_dap_so_tinh_tay(nan_nhan: pd.DataFrame) -> None:
    # Dòng 2 lặp dòng 1. Hai dòng còn lại có một mã -1, một ID cần bỏ
    # khoảng trắng, hai số thứ tự dạng chuỗi và hai mã thương tích đổi sang nhãn.
    sau = BoLamSachCasualty().lam_sach_day_du(
        nan_nhan.drop_duplicates(), chuyen_category_severity=True
    ).iloc[::-1].reset_index(drop=True)
    goc, ban_sao = nan_nhan.copy(), sau.copy()
    dem = thong_ke_lam_sach(nan_nhan, sau)
    assert dem == {"gia_tri_thieu": 1, "ban_ghi_trung": 1, "kieu_sai": 3,
                   "danh_muc_chuan_hoa": 2}
    assert all(type(n) is int for n in dem.values())
    pd.testing.assert_frame_equal(nan_nhan, goc)
    pd.testing.assert_frame_equal(sau, ban_sao)


def test_bo_loc_va_chon_cot_khong_phai_loi(nan_nhan: pd.DataFrame) -> None:
    sau = nan_nhan.iloc[[-1]][["collision_index", "casualty_reference"]]
    dem = thong_ke_lam_sach(nan_nhan, sau)
    assert all(v == 0 for v in dem.values())


def test_doi_dtype_so_tuong_duong(nan_nhan: pd.DataFrame) -> None:
    goc = nan_nhan.drop_duplicates()
    sau = goc.assign(collision_year=goc.collision_year.astype("Int64"))
    assert not any(thong_ke_lam_sach(goc, sau).values())


def test_chu_ky_va_tinh_xac_dinh(nan_nhan: pd.DataFrame) -> None:
    assert list(signature(lam_sach).parameters) == ["df"]
    assert list(signature(thong_ke_lam_sach).parameters) == ["truoc", "sau"]
    goc = nan_nhan.drop_duplicates()
    ban_sao = goc.copy()
    pd.testing.assert_frame_equal(lam_sach(goc), lam_sach(goc))
    pd.testing.assert_frame_equal(goc, ban_sao)


@pytest.mark.parametrize("loi", [
    "rong_truoc", "rong_sau", "thieu_cot", "thieu_khoa", "khoa_moi",
    "trung_mau_thuan", "trung_sau", "doi_gia_tri",
])
def test_bang_khong_doi_chieu_duoc(nan_nhan: pd.DataFrame, loi: str) -> None:
    goc = nan_nhan.copy()
    sau = lam_sach(goc.drop_duplicates())
    if loi == "rong_truoc":
        goc = goc.iloc[:0]
    elif loi == "rong_sau":
        sau = sau.iloc[:0]
    elif loi == "thieu_cot":
        goc = goc.drop(columns="age_of_casualty")
    elif loi == "thieu_khoa":
        sau = sau.drop(columns="casualty_reference")
    elif loi == "khoa_moi":
        sau["collision_index"] = "2024NEW"
    elif loi == "trung_mau_thuan":
        goc.loc[1, "age_of_casualty"] = 31
    elif loi == "trung_sau":
        sau = pd.concat([sau, sau.iloc[:1]])
    else:
        sau.loc[0, "age_of_casualty"] = 32
    with pytest.raises(DuLieuError):
        thong_ke_lam_sach(goc, sau)


def test_dem_dinh_dang_ngay_gio_collisions() -> None:
    goc = pd.DataFrame({
        "collision_index": ["001"], "collision_ref_no": ["01"], "collision_year": [2024],
        "collision_severity": [1], "speed_limit": ["99.0"], "date": ["03/01/2024"],
        "time": ["7:05"],
    })
    assert thong_ke_lam_sach(goc, lam_sach(goc)) == {
        "gia_tri_thieu": 1, "ban_ghi_trung": 0, "kieu_sai": 1, "danh_muc_chuan_hoa": 0,
    }
    goc["date"] = "3/1/2024"
    assert thong_ke_lam_sach(goc, lam_sach(goc))["kieu_sai"] == 2


def test_hai_xe_cung_vu(nan_nhan: pd.DataFrame) -> None:
    xe = nan_nhan.drop_duplicates()[["collision_index", "vehicle_reference", "collision_year"]]
    xe = xe.assign(age_of_vehicle=[2023, 10], age_of_driver=40, vehicle_type=9,
                   first_point_of_impact=1)
    assert thong_ke_lam_sach(xe, lam_sach(xe).iloc[::-1]) == {
        "gia_tri_thieu": 1, "ban_ghi_trung": 0, "kieu_sai": 1, "danh_muc_chuan_hoa": 0,
    }


def test_lam_sach_bon_khuyet_tat_tu_dong() -> None:
    """Kiem thu bon thao tac qua dung hai ham cong khai, khong lam sach tay."""
    tep = Path(__file__).parent / "du_lieu_mau" / "nan_nhan_4_loi.csv"
    goc = pd.read_csv(tep, dtype={"casualty_reference": "string"})
    ban_sao = goc.copy(deep=True)
    sau = lam_sach(goc)
    assert len(sau) == 2
    assert sau["collision_index"].tolist() == ["2024A", "2024A"]
    assert sau["casualty_reference"].tolist() == [1, 2]
    assert sau["casualty_severity"].tolist() == [2, 3]
    assert str(sau["casualty_severity"].dtype) == "Int64"
    assert pd.isna(sau["sex_of_casualty"].iloc[0])
    assert thong_ke_lam_sach(goc, sau) == {
        "gia_tri_thieu": 1, "ban_ghi_trung": 1,
        "kieu_sai": 3, "danh_muc_chuan_hoa": 2,
    }
    pd.testing.assert_frame_equal(goc, ban_sao)
    pd.testing.assert_frame_equal(sau, lam_sach(goc))
    pd.testing.assert_frame_equal(sau, lam_sach(sau))
    assert all(v == 0 for v in thong_ke_lam_sach(sau, sau).values())


@pytest.mark.parametrize("bang", ["collisions", "vehicles", "casualties"])
def test_lam_sach_loai_trung_hoan_toan_va_giu_khoa_mau_thuan(bang, nan_nhan) -> None:
    """Ban sao giong het duoc loai; khong tu chon dong khi khoa mau thuan."""
    if bang == "collisions":
        goc = pd.DataFrame({
            "collision_index": ["2024A"], "collision_ref_no": ["A"],
            "collision_year": [2024], "collision_severity": [2],
            "speed_limit": [30], "date": ["03/01/2024"], "time": ["07:05"],
        })
        cot_mau_thuan = "speed_limit"
    elif bang == "vehicles":
        goc = pd.DataFrame({
            "collision_index": ["2024A"], "vehicle_reference": [1],
            "collision_year": [2024], "vehicle_type": [9],
            "age_of_vehicle": [4], "age_of_driver": [30], "first_point_of_impact": [1],
        })
        cot_mau_thuan = "age_of_vehicle"
    else:
        goc = nan_nhan.drop_duplicates().iloc[:1].copy()
        cot_mau_thuan = "age_of_casualty"
    lap = pd.concat([goc, goc], ignore_index=True)
    ban_sao = lap.copy(deep=True)
    sau = lam_sach(lap)
    assert len(sau) == 1
    assert thong_ke_lam_sach(lap, sau)["ban_ghi_trung"] == 1
    pd.testing.assert_frame_equal(lap, ban_sao)
    lap.loc[1, cot_mau_thuan] = 31
    with pytest.raises(DuLieuError):
        lam_sach(lap)


@pytest.mark.parametrize("cot", ["sex_of_casualty", "car_passenger", "casualty_class",
                                 "casualty_injury_based"])
def test_ma_danh_muc_casualty_ngoai_mien(cot, nan_nhan) -> None:
    goc = nan_nhan.drop_duplicates().copy()
    goc[cot] = 999
    with pytest.raises(DuLieuError, match="ngoài miền"):
        lam_sach(goc)


@pytest.mark.parametrize("cot", ["vehicle_type", "first_point_of_impact"])
def test_ma_danh_muc_vehicle_ngoai_mien(cot) -> None:
    goc = pd.DataFrame({
        "collision_index": ["2024A"], "vehicle_reference": [1],
        "collision_year": [2024], "vehicle_type": [9],
        "age_of_vehicle": [4], "age_of_driver": [30], "first_point_of_impact": [1],
    })
    goc[cot] = 999
    with pytest.raises(DuLieuError, match="ngoài miền"):
        lam_sach(goc)


def test_ma_danh_muc_unknown_hop_le(nan_nhan) -> None:
    goc = nan_nhan.drop_duplicates().assign(sex_of_casualty=9, car_passenger=9)
    sau = lam_sach(goc)
    assert sau.sex_of_casualty.tolist() == [9, 9]
    assert sau.car_passenger.tolist() == [9, 9]


@pytest.mark.parametrize("cot", ["age_of_casualty", "casualty_severity", "car_passenger"])
def test_thong_ke_khong_chap_nhan_xoa_gia_tri_hop_le(nan_nhan, cot) -> None:
    goc = nan_nhan.drop_duplicates()
    sau = lam_sach(goc)
    sau.loc[sau.index[-1], cot] = pd.NA
    with pytest.raises(DuLieuError, match="không đúng quy tắc"):
        thong_ke_lam_sach(goc, sau)


def test_thong_ke_khong_chap_nhan_tu_dien_o_thieu(nan_nhan) -> None:
    goc = nan_nhan.drop_duplicates().assign(sex_of_casualty=pd.NA)
    sau = lam_sach(goc)
    sau.loc[sau.index[0], "sex_of_casualty"] = 1
    with pytest.raises(DuLieuError, match="phát sinh"):
        thong_ke_lam_sach(goc, sau)


def test_nhan_thuong_tich_khong_hop_le(nan_nhan) -> None:
    goc = nan_nhan.drop_duplicates().assign(casualty_severity="khong_ro")
    with pytest.raises(DuLieuError, match="nhãn danh mục"):
        lam_sach(goc)
