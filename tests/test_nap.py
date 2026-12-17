from pathlib import Path

import pandas as pd
import pytest

from src.tai_nan_giao_thong.nap import (
    kiem_tra_tep,
    kiem_tra_cot_bat_buoc,
    doc_csv,
    nap_vehicle,
    nap_collision,
    nap_casualty,
    luu_csv,
)
from src.tai_nan_giao_thong.nap import nap_du_lieu
from src.tai_nan_giao_thong.lop_co_so import DuLieuError

@pytest.fixture
def csv_mau(tmp_path):
    """Tao CSV mau dung chung cho cac bai test."""
    tep = tmp_path / "mau.csv"
    tep.write_text("collision_index,age_of_vehicle,extra\n00012,-1,9\n00013,5,8\n", encoding="utf-8")
    return tep


# 1. Kiem tra tep

def test_tep_hop_le(csv_mau):
    assert kiem_tra_tep(str(csv_mau)) == csv_mau


def test_tep_khong_ton_tai(tmp_path):
    with pytest.raises(DuLieuError, match="khong_co.csv"):
        kiem_tra_tep(tmp_path / "khong_co.csv")


def test_duong_dan_la_thu_muc(tmp_path):
    with pytest.raises(DuLieuError, match="khong phai la tep"):
        kiem_tra_tep(tmp_path)


def test_tep_sai_dinh_dang(tmp_path):
    tep = tmp_path / "mau.txt"
    tep.write_text("abc", encoding="utf-8")
    with pytest.raises(DuLieuError, match="khong co dinh dang CSV"):
        kiem_tra_tep(tep)


def test_tep_rong(tmp_path):
    tep = tmp_path / "rong.csv"
    tep.touch()
    with pytest.raises(DuLieuError, match="CSV rong"):
        kiem_tra_tep(tep)


# 2. Kiem tra cot bat buoc

def test_du_cot():
    df = pd.DataFrame({"a": [1], "b": [2]})
    assert kiem_tra_cot_bat_buoc(df, cot_bat_buoc=["a", "b"]) is None


def test_thieu_cot():
    df = pd.DataFrame({"a": [1]})
    with pytest.raises(DuLieuError, match="Thieu cac cot bat buoc") as loi:
        kiem_tra_cot_bat_buoc(df, cot_bat_buoc=["a", "b", "c"])
    assert "['b', 'c']" in str(loi.value)


# 3. Doc CSV

def test_doc_csv(csv_mau):
    df = doc_csv(csv_mau, usecols=["collision_index", "age_of_vehicle"],
                 dtype={"collision_index": "string"})
    assert df.shape == (2, 2)
    assert set(df.columns) == {"collision_index", "age_of_vehicle"}
    assert df["collision_index"].tolist() == ["00012", "00013"]
    assert str(df["collision_index"].dtype) == "string"
    assert df["age_of_vehicle"].tolist() == [-1, 5]


def test_doc_csv_thieu_cot(csv_mau):
    with pytest.raises(DuLieuError, match="Thieu cac cot bat buoc"):
        doc_csv(csv_mau, usecols=["khong_co"])


def test_usecols_rong(csv_mau):
    with pytest.raises(DuLieuError, match="khong duoc rong"):
        doc_csv(csv_mau, usecols=[])


def test_usecols_sai_kieu(csv_mau):
    with pytest.raises(DuLieuError, match="phai la list"):
        doc_csv(csv_mau, usecols="collision_index")


def test_ten_cot_sai_kieu(csv_mau):
    with pytest.raises(DuLieuError, match="phai la chuoi"):
        doc_csv(csv_mau, usecols=[123])


def test_doc_csv_tuy_chinh(tmp_path):
    tep = tmp_path / "mau.csv"
    tep.write_text("ten;tuoi\nHà;20\n", encoding="utf-8-sig")
    df = doc_csv(tep, usecols=["ten", "tuoi"], sep=";", encoding="utf-8-sig")
    assert df.iloc[0].tolist() == ["Hà", 20]


def test_doc_csv_sai_cu_phap(tmp_path):
    tep = tmp_path / "loi.csv"
    tep.write_text('ma,ten\n1,"nhan chua dong\n', encoding="utf-8")
    with pytest.raises(DuLieuError, match="loi.csv") as loi:
        doc_csv(tep, usecols=["ma", "ten"])
    assert isinstance(loi.value.__cause__, pd.errors.ParserError)

# 4. Ba ham nap du lieu

COT_VEHICLE = [
    "collision_index",
    "vehicle_reference",
    "age_of_vehicle",
    "vehicle_type",
    "first_point_of_impact",
    "age_of_driver",
    "collision_year"
]

COT_COLLISION = [
    "collision_index",
    "collision_severity",
    "collision_year",
    "collision_ref_no",
    "date",
    "time",
    "day_of_week",
    "road_type",
    "speed_limit",
    "light_conditions",
    "weather_conditions",
    "road_surface_conditions",
    "urban_or_rural_area",
    "number_of_vehicles",
    "number_of_casualties",
    "collision_injury_based",
    "police_force",
    "first_road_class"
]

COT_CASUALTY = [
    "collision_index",
    "vehicle_reference",
    "casualty_reference",
    "casualty_class",
    "sex_of_casualty",
    "age_of_casualty",
    "age_band_of_casualty",
    "casualty_severity",
    "casualty_type",
    "car_passenger",
    "bus_or_coach_passenger",
    "collision_year",
    "casualty_injury_based"
]

@pytest.mark.parametrize("ham_nap, cot", [
    (nap_vehicle, COT_VEHICLE),
    (nap_collision, COT_COLLISION),
    (nap_casualty, COT_CASUALTY),
])

def test_nap_du_lieu(tmp_path, ham_nap, cot):
    du_lieu = {ten: [1] for ten in cot}
    du_lieu["collision_index"] = ["00012"]

    # Bo sung kiem tra ma ho so tai nan
    if "collision_ref_no" in cot:
        du_lieu["collision_ref_no"] = ["00034"]

    du_lieu["extra"] = [99]

    tep = tmp_path / "mau.csv"
    pd.DataFrame(du_lieu).to_csv(tep, index=False)

    df = ham_nap(tep)

    assert df.shape == (1, len(cot))
    assert set(df.columns) == set(cot)

    assert df.loc[0, "collision_index"] == "00012"
    assert str(df["collision_index"].dtype) == "string"

    # Kiem tra bao toan collision_ref_no
    if "collision_ref_no" in cot:
        assert df.loc[0, "collision_ref_no"] == "00034"
        assert str(df["collision_ref_no"].dtype) == "string"

    pd.testing.assert_frame_equal(nap_du_lieu(tep), df)

def test_nap_du_lieu_thieu_cot(csv_mau: Path) -> None:
    """Kiem tra khong nhan dien duoc bang thieu cot."""
    with pytest.raises(DuLieuError):
        nap_du_lieu(csv_mau)


def test_nap_du_lieu_khong_ton_tai(tmp_path: Path) -> None:
    """Kiem tra tep dau vao khong ton tai."""
    with pytest.raises(DuLieuError):
        nap_du_lieu(tmp_path / "khong_co.csv")

@pytest.mark.parametrize("ham_nap", [nap_vehicle, nap_collision, nap_casualty])
def test_nap_thieu_cot(csv_mau, ham_nap):
    with pytest.raises(DuLieuError, match="Thieu cac cot bat buoc"):
        ham_nap(csv_mau)


# 5. Luu CSV

def test_luu_csv(tmp_path):
    df = pd.DataFrame({"collision_index": ["00012"], "tuoi": [5]})
    tep = tmp_path / "interim" / "mau.csv"
    luu_csv(df, tep)
    assert tep.is_file()
    ket_qua = pd.read_csv(tep, dtype={"collision_index": "string"})
    pd.testing.assert_frame_equal(ket_qua, df.astype({"collision_index": "string"}))


def test_luu_sai_dinh_dang(tmp_path):
    with pytest.raises(DuLieuError, match="dinh dang CSV"):
        luu_csv(pd.DataFrame({"a": [1]}), tmp_path / "mau.txt")


def test_khong_ghi_de(csv_mau):
    noi_dung_cu = csv_mau.read_bytes()
    with pytest.raises(DuLieuError, match="mau.csv"):
        luu_csv(pd.DataFrame({"a": [1]}), csv_mau)
    assert csv_mau.read_bytes() == noi_dung_cu


def test_cho_phep_ghi_de(csv_mau):
    df = pd.DataFrame({"a": [99]})
    luu_csv(df, csv_mau, ghi_de=True)
    pd.testing.assert_frame_equal(pd.read_csv(csv_mau), df)


def test_luu_tuy_chinh(tmp_path):
    tep = tmp_path / "mau.csv"
    df = pd.DataFrame({"ten": ["Hà"], "tuoi": [20]})
    luu_csv(df, tep, sep=";", encoding="utf-8-sig", index=True)
    pd.testing.assert_frame_equal(pd.read_csv(tep, sep=";", encoding="utf-8-sig", index_col=0), df)
