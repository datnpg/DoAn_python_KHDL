
from pathlib import Path

import pandas as pd
import pytest
import yaml

from src.tai_nan_giao_thong.cau_hinh import CauHinh

from src.tai_nan_giao_thong.lop_co_so import (
    BoLamSach,
    DuLieuError
)

from src.tai_nan_giao_thong.lam_sach_vehicles import (
    chuan_hoa_khoa_vehicle,
    chuan_hoa_tuoi_vehicle,
    chuan_hoa_phan_loai_vehicle,
    kiem_tra_nam_vehicle,
    lam_sach_vehicle,
    chon_thuoc_tinh_vehicle,
    BoLamSachVehicle
)


# ==================================================
# 0. KHAI BAO DU LIEU KIEM THU
# ==================================================

COT_VEHICLE = [
    "collision_index",
    "vehicle_reference",
    "age_of_vehicle",
    "vehicle_type",
    "first_point_of_impact",
    "age_of_driver",
    "collision_year"
]

COT_KHOA = [
    "collision_index",
    "vehicle_reference"
]

COT_PHAN_LOAI = [
    "vehicle_type",
    "first_point_of_impact"
]

COT_SO_NGUYEN = [
    "vehicle_reference",
    "age_of_vehicle",
    "vehicle_type",
    "first_point_of_impact",
    "age_of_driver",
    "collision_year"
]

MA_THIEU = [
    -1,
    -1.0,
    "-1",
    "-1.0",
    "",
    "   ",
    "none",
    "NONE",
    "NA",
    "NAN",
    "NULL",
    " null ",
    None,
    pd.NA,
    float("nan")
]


@pytest.fixture
def df_vehicle():
    """Tạo bảng Vehicle mẫu cho mỗi bài kiểm thử."""

    return pd.DataFrame({
        "collision_index": [
            " 202301000001 ",
            "202301000001",
            "202201000002"
        ],
        "vehicle_reference": ["1", "2", "1"],
        "age_of_vehicle": [10, -1, 5],
        "vehicle_type": [9, 9, 1],
        "first_point_of_impact": [1, -1, 3],
        "age_of_driver": [35, 40, -1],
        "collision_year": [2023, 2023, 2022]
    })


@pytest.fixture(params=["lop", "ham"], ids=["BoLamSachVehicle", "ham_tuong_thich"])
def ham_lam_sach(request):
    """Kiem thu ca phuong thuc cua lop va ham tuong thich."""
    if request.param == "lop":
        return BoLamSachVehicle().lam_sach

    return lam_sach_vehicle


# ==================================================
# 1. KIEM TRA CHUAN HOA KHOA
# ==================================================

def test_chuan_hoa_khoa_vehicle(df_vehicle):
    ket_qua = chuan_hoa_khoa_vehicle(df_vehicle)

    assert ket_qua.loc[0, "collision_index"] == "202301000001"
    assert ket_qua.loc[0, "vehicle_reference"] == 1

    assert str(ket_qua["collision_index"].dtype) == "string"
    assert str(ket_qua["vehicle_reference"].dtype) == "Int64"

    assert not ket_qua[COT_KHOA].isna().any().any()


def test_khoa_vehicle_trung(df_vehicle):
    df_vehicle.loc[1, "vehicle_reference"] = "1"

    with pytest.raises(
        DuLieuError,
        match="Khóa bị trùng lặp"
    ):
        chuan_hoa_khoa_vehicle(df_vehicle)


def test_khoa_vehicle_trung_sau_chuan_hoa(df_vehicle):
    df_vehicle.loc[0, "vehicle_reference"] = "01"
    df_vehicle.loc[1, "vehicle_reference"] = "1"

    with pytest.raises(
        DuLieuError,
        match="Khóa bị trùng lặp"
    ):
        chuan_hoa_khoa_vehicle(df_vehicle)


def test_khoa_to_hop_hop_le(df_vehicle):
    """Một vụ tai nạn có thể chứa nhiều phương tiện."""

    ket_qua = chuan_hoa_khoa_vehicle(df_vehicle)

    assert ket_qua["collision_index"].duplicated().any()

    assert not ket_qua.duplicated(
        subset=COT_KHOA
    ).any()


@pytest.mark.parametrize("cot", COT_KHOA)
@pytest.mark.parametrize("gia_tri", MA_THIEU)
def test_khoa_vehicle_thieu(df_vehicle, cot, gia_tri):
    df_vehicle[cot] = df_vehicle[cot].astype("object")
    df_vehicle.loc[0, cot] = gia_tri

    with pytest.raises(
        DuLieuError,
        match="Khóa chứa giá trị thiếu"
    ):
        chuan_hoa_khoa_vehicle(df_vehicle)


@pytest.mark.parametrize("gia_tri", [0, -2, -10])
def test_vehicle_reference_khong_duong(
    df_vehicle,
    gia_tri
):
    df_vehicle["vehicle_reference"] = (
        df_vehicle["vehicle_reference"].astype("object")
    )

    df_vehicle.loc[0, "vehicle_reference"] = gia_tri

    with pytest.raises(
        DuLieuError,
        match="vehicle_reference phải lớn hơn 0"
    ):
        chuan_hoa_khoa_vehicle(df_vehicle)


@pytest.mark.parametrize("gia_tri", [1.5, 2.7, "abc"])
def test_vehicle_reference_sai_kieu(
    df_vehicle,
    gia_tri
):
    df_vehicle["vehicle_reference"] = (
        df_vehicle["vehicle_reference"].astype("object")
    )

    df_vehicle.loc[0, "vehicle_reference"] = gia_tri

    with pytest.raises(
        DuLieuError,
        match="không phải số nguyên"
    ):
        chuan_hoa_khoa_vehicle(df_vehicle)


@pytest.mark.parametrize("cot", COT_KHOA)
def test_chuan_hoa_khoa_thieu_cot(df_vehicle, cot):
    df_vehicle = df_vehicle.drop(columns=[cot])

    with pytest.raises(
        DuLieuError,
        match="Thiếu cột"
    ):
        chuan_hoa_khoa_vehicle(df_vehicle)


# ==================================================
# 2. KIEM TRA CHUAN HOA TUOI
# ==================================================

@pytest.mark.parametrize("cot", [
    "age_of_vehicle",
    "age_of_driver"
])
def test_chuan_hoa_tuoi_hop_le(cot):
    s = pd.Series(
        ["0", "10", "35", 50.0],
        name=cot,
        dtype="object"
    )

    ket_qua = chuan_hoa_tuoi_vehicle(s)

    assert ket_qua.tolist() == [0, 10, 35, 50]
    assert str(ket_qua.dtype) == "Int64"


@pytest.mark.parametrize("gia_tri", MA_THIEU)
def test_chuan_hoa_tuoi_thieu(gia_tri):
    s = pd.Series(
        [gia_tri],
        name="age_of_vehicle",
        dtype="object"
    )

    ket_qua = chuan_hoa_tuoi_vehicle(s)

    assert pd.isna(ket_qua.iloc[0])
    assert str(ket_qua.dtype) == "Int64"


@pytest.mark.parametrize("gia_tri", [-2, -10, -100])
def test_tuoi_am(gia_tri):
    s = pd.Series(
        [gia_tri],
        name="age_of_vehicle"
    )

    with pytest.raises(
        DuLieuError,
        match="tuổi âm"
    ):
        chuan_hoa_tuoi_vehicle(s)


@pytest.mark.parametrize("gia_tri", [
    2.5,
    3.7,
    "abc"
])
def test_tuoi_khong_phai_so_nguyen(gia_tri):
    s = pd.Series(
        [gia_tri],
        name="age_of_vehicle"
    )

    with pytest.raises(
        DuLieuError,
        match="không phải số nguyên"
    ):
        chuan_hoa_tuoi_vehicle(s)


def test_chuan_hoa_tuoi_khong_doi_du_lieu_goc():
    s = pd.Series(
        [10, -1, 20],
        name="age_of_vehicle"
    )

    ban_sao = s.copy(deep=True)

    chuan_hoa_tuoi_vehicle(s)

    pd.testing.assert_series_equal(
        s,
        ban_sao
    )

def test_lam_sach_tuoi_xe_bat_hop_ly(df_vehicle, ham_lam_sach):
    """Tuổi xe bằng 2023 phải được chuyển thành pd.NA."""

    df_vehicle["age_of_vehicle"] = 2023

    ket_qua = ham_lam_sach(df_vehicle)

    assert ket_qua["age_of_vehicle"].isna().all()

@pytest.mark.parametrize("tuoi", [0, 1, 5, 10, 20, 50])
def test_lam_sach_bao_toan_tuoi_xe_hop_le(df_vehicle, tuoi, ham_lam_sach):
    """Các giá trị tuổi xe hợp lệ phải được giữ nguyên (tính cả tuoi = 0)"""

    df_vehicle["age_of_vehicle"] = tuoi

    ket_qua = ham_lam_sach(df_vehicle)

    assert ket_qua["age_of_vehicle"].eq(tuoi).all()

def test_kieu_du_lieu_tuoi_xe_sau_xu_ly(df_vehicle, ham_lam_sach):
    """Tuổi xe vẫn có kiểu Int64 sau khi xử lý."""

    df_vehicle["age_of_vehicle"] = 2023

    ket_qua = ham_lam_sach(df_vehicle)

    assert str(ket_qua["age_of_vehicle"].dtype) == "Int64"

# ==================================================
# 3. KIEM TRA MA PHAN LOAI
# ==================================================

def test_chuan_hoa_phan_loai_vehicle(df_vehicle):
    ket_qua = chuan_hoa_phan_loai_vehicle(df_vehicle)

    for cot in COT_PHAN_LOAI:
        assert str(ket_qua[cot].dtype) == "Int64"

    assert ket_qua.loc[0, "vehicle_type"] == 9
    assert ket_qua.loc[0, "first_point_of_impact"] == 1


@pytest.mark.parametrize("cot", COT_PHAN_LOAI)
@pytest.mark.parametrize("gia_tri", MA_THIEU)
def test_ma_phan_loai_thieu(df_vehicle, cot, gia_tri):
    df_vehicle[cot] = df_vehicle[cot].astype("object")
    df_vehicle.loc[0, cot] = gia_tri

    ket_qua = chuan_hoa_phan_loai_vehicle(df_vehicle)

    assert pd.isna(ket_qua.loc[0, cot])
    assert str(ket_qua[cot].dtype) == "Int64"


@pytest.mark.parametrize("cot", COT_PHAN_LOAI)
@pytest.mark.parametrize("gia_tri", ["abc", 1.5, 2.7])
def test_ma_phan_loai_sai_kieu(
    df_vehicle,
    cot,
    gia_tri
):
    df_vehicle[cot] = df_vehicle[cot].astype("object")
    df_vehicle.loc[0, cot] = gia_tri

    with pytest.raises(
        DuLieuError,
        match="không phải số nguyên"
    ):
        chuan_hoa_phan_loai_vehicle(df_vehicle)


@pytest.mark.parametrize("cot", COT_PHAN_LOAI)
def test_ma_phan_loai_thieu_cot(df_vehicle, cot):
    df_vehicle = df_vehicle.drop(columns=[cot])

    with pytest.raises(
        DuLieuError,
        match="Thiếu cột"
    ):
        chuan_hoa_phan_loai_vehicle(df_vehicle)


def test_ma_phan_loai_khong_doi_du_lieu_goc(df_vehicle):
    ban_sao = df_vehicle.copy(deep=True)

    chuan_hoa_phan_loai_vehicle(df_vehicle)

    pd.testing.assert_frame_equal(
        df_vehicle,
        ban_sao
    )


# ==================================================
# 4. KIEM TRA TINH NHAT QUAN CUA NAM
# ==================================================

def test_nam_vehicle_hop_le(df_vehicle):
    ket_qua = chuan_hoa_khoa_vehicle(df_vehicle)

    kiem_tra_nam_vehicle(ket_qua)


def test_nam_vehicle_khong_nhat_quan(df_vehicle):
    ket_qua = chuan_hoa_khoa_vehicle(df_vehicle)

    ket_qua.loc[0, "collision_year"] = 2020

    with pytest.raises(
        DuLieuError,
        match="không nhất quán"
    ):
        kiem_tra_nam_vehicle(ket_qua)


def test_nam_vehicle_thieu(df_vehicle):
    ket_qua = chuan_hoa_khoa_vehicle(df_vehicle)

    ket_qua["collision_year"] = (
        ket_qua["collision_year"].astype("Int64")
    )

    ket_qua.loc[0, "collision_year"] = pd.NA

    with pytest.raises(
        DuLieuError,
        match="không nhất quán"
    ):
        kiem_tra_nam_vehicle(ket_qua)


def test_ma_nam_vehicle_khong_hop_le(df_vehicle):
    df_vehicle.loc[0, "collision_index"] = "ABC001"

    ket_qua = chuan_hoa_khoa_vehicle(df_vehicle)

    with pytest.raises(
        DuLieuError,
        match="không nhất quán"
    ):
        kiem_tra_nam_vehicle(ket_qua)


@pytest.mark.parametrize("cot", [
    "collision_index",
    "collision_year"
])
def test_kiem_tra_nam_thieu_cot(df_vehicle, cot):
    df_vehicle = df_vehicle.drop(columns=[cot])

    with pytest.raises(
        DuLieuError,
        match="Thiếu cột"
    ):
        kiem_tra_nam_vehicle(df_vehicle)


# ==================================================
# 5. KIEM TRA HAM LAM SACH TONG HOP
# ==================================================

def test_lam_sach_vehicle(df_vehicle, ham_lam_sach):
    ket_qua = ham_lam_sach(df_vehicle)

    mong_doi = pd.DataFrame({
        "collision_index": pd.Series(
            [
                "202301000001",
                "202301000001",
                "202201000002"
            ],
            dtype="string"
        ),
        "vehicle_reference": pd.Series(
            [1, 2, 1],
            dtype="Int64"
        ),
        "age_of_vehicle": pd.Series(
            [10, pd.NA, 5],
            dtype="Int64"
        ),
        "vehicle_type": pd.Series(
            [9, 9, 1],
            dtype="Int64"
        ),
        "first_point_of_impact": pd.Series(
            [1, pd.NA, 3],
            dtype="Int64"
        ),
        "age_of_driver": pd.Series(
            [35, 40, pd.NA],
            dtype="Int64"
        ),
        "collision_year": pd.Series(
            [2023, 2023, 2022],
            dtype="Int64"
        )
    })

    pd.testing.assert_frame_equal(
        ket_qua,
        mong_doi
    )


def test_lam_sach_vehicle_kieu_du_lieu(df_vehicle, ham_lam_sach):
    ket_qua = ham_lam_sach(df_vehicle)

    assert str(ket_qua["collision_index"].dtype) == "string"

    for cot in COT_SO_NGUYEN:
        assert str(ket_qua[cot].dtype) == "Int64"


def test_lam_sach_vehicle_bao_toan_kich_thuoc(df_vehicle, ham_lam_sach):
    ket_qua = ham_lam_sach(df_vehicle)

    assert ket_qua.shape == df_vehicle.shape

    assert ket_qua.columns.tolist() == (
        df_vehicle.columns.tolist()
    )


def test_lam_sach_vehicle_bao_toan_index(df_vehicle, ham_lam_sach):
    df_vehicle.index = [10, 20, 30]

    ket_qua = ham_lam_sach(df_vehicle)

    pd.testing.assert_index_equal(
        ket_qua.index,
        df_vehicle.index
    )


def test_lam_sach_vehicle_bao_toan_cot_bo_sung(
    df_vehicle, ham_lam_sach
):
    df_vehicle["cot_bo_sung"] = ["A", "B", "C"]

    ket_qua = ham_lam_sach(df_vehicle)

    pd.testing.assert_series_equal(
        ket_qua["cot_bo_sung"],
        df_vehicle["cot_bo_sung"]
    )


def test_lam_sach_khong_thay_doi_du_lieu_goc(df_vehicle, ham_lam_sach):
    ban_sao = df_vehicle.copy(deep=True)

    ham_lam_sach(df_vehicle)

    pd.testing.assert_frame_equal(
        df_vehicle,
        ban_sao
    )


def test_lam_sach_vehicle_nhieu_lan(df_vehicle, ham_lam_sach):
    lan_1 = ham_lam_sach(df_vehicle)
    lan_2 = ham_lam_sach(lan_1)

    pd.testing.assert_frame_equal(
        lan_1,
        lan_2
    )


def test_lam_sach_vehicle_khong_trung_khoa(df_vehicle, ham_lam_sach):
    ket_qua = ham_lam_sach(df_vehicle)

    assert not ket_qua.duplicated(
        subset=COT_KHOA
    ).any()


def test_lam_sach_vehicle_khong_thieu_khoa(df_vehicle, ham_lam_sach):
    ket_qua = ham_lam_sach(df_vehicle)

    assert not ket_qua[COT_KHOA].isna().any().any()


@pytest.mark.parametrize("cot", COT_VEHICLE)
def test_lam_sach_vehicle_thieu_cot(df_vehicle, cot, ham_lam_sach):
    df_vehicle = df_vehicle.drop(columns=[cot])

    with pytest.raises(
        DuLieuError,
        match="Thiếu cột"
    ):
        ham_lam_sach(df_vehicle)


def test_lam_sach_vehicle_bang_rong(df_vehicle, ham_lam_sach):
    df_rong = df_vehicle.iloc[0:0]

    with pytest.raises(
        DuLieuError,
        match="Bảng dữ liệu rỗng"
    ):
        ham_lam_sach(df_rong)


def test_lam_sach_vehicle_khoa_trung(df_vehicle, ham_lam_sach):
    df_vehicle.loc[1, "vehicle_reference"] = "1"

    with pytest.raises(
        DuLieuError,
        match="Khóa bị trùng lặp"
    ):
        ham_lam_sach(df_vehicle)


@pytest.mark.parametrize("cot", [
    "age_of_vehicle",
    "age_of_driver"
])
def test_lam_sach_vehicle_tuoi_am(df_vehicle, cot, ham_lam_sach):
    df_vehicle.loc[0, cot] = -2

    with pytest.raises(
        DuLieuError,
        match="tuổi âm"
    ):
        ham_lam_sach(df_vehicle)


def test_lam_sach_vehicle_nam_khong_nhat_quan(df_vehicle, ham_lam_sach):
    df_vehicle.loc[0, "collision_year"] = 2020

    with pytest.raises(
        DuLieuError,
        match="không nhất quán"
    ):
        ham_lam_sach(df_vehicle)


def test_lam_sach_vehicle_nam_thieu(df_vehicle, ham_lam_sach):
    df_vehicle.loc[0, "collision_year"] = -1

    with pytest.raises(
        DuLieuError,
        match="không nhất quán"
    ):
        ham_lam_sach(df_vehicle)


# ==================================================
# 6. KIEM TRA LUA CHON THUOC TINH
# ==================================================

def test_chon_thuoc_tinh_vehicle(df_vehicle):
    df_vehicle["cot_bo_sung"] = 100

    ket_qua = chon_thuoc_tinh_vehicle(df_vehicle)

    assert ket_qua.columns.tolist() == COT_VEHICLE

    pd.testing.assert_frame_equal(
        ket_qua,
        df_vehicle[COT_VEHICLE]
    )


@pytest.mark.parametrize("cot", COT_VEHICLE)
def test_chon_thuoc_tinh_vehicle_thieu_cot(
    df_vehicle,
    cot
):
    df_vehicle = df_vehicle.drop(columns=[cot])

    with pytest.raises(
        DuLieuError,
        match="Thiếu cột"
    ):
        chon_thuoc_tinh_vehicle(df_vehicle)


def test_chon_thuoc_tinh_vehicle_bang_rong(df_vehicle):
    df_rong = df_vehicle.iloc[0:0]

    with pytest.raises(
        DuLieuError,
        match="Bảng dữ liệu rỗng"
    ):
        chon_thuoc_tinh_vehicle(df_rong)


def test_chon_thuoc_tinh_vehicle_tao_ban_sao(df_vehicle):
    ban_sao = df_vehicle.copy(deep=True)

    ket_qua = chon_thuoc_tinh_vehicle(df_vehicle)

    ket_qua.loc[0, "age_of_vehicle"] = 100

    pd.testing.assert_frame_equal(
        df_vehicle,
        ban_sao
    )


# ==================================================
# 7. KIEM TRA LOP BO LAM SACH VEHICLE
# ==================================================

def test_ke_thua_bo_lam_sach_vehicle():
    assert issubclass(
        BoLamSachVehicle,
        BoLamSach
    )


def test_khoi_tao_bo_lam_sach_vehicle():
    bo_lam_sach = BoLamSachVehicle()

    assert isinstance(
        bo_lam_sach,
        BoLamSach
    )


def test_bo_lam_sach_vehicle(df_vehicle):
    bo_lam_sach = BoLamSachVehicle()

    ket_qua = bo_lam_sach.lam_sach(df_vehicle)

    mong_doi = lam_sach_vehicle(df_vehicle)

    pd.testing.assert_frame_equal(
        ket_qua,
        mong_doi
    )


def test_bo_lam_sach_vehicle_du_lieu_khong_hop_le(
    df_vehicle
):
    bo_lam_sach = BoLamSachVehicle()

    df_vehicle = df_vehicle.drop(
        columns=["collision_index"]
    )

    with pytest.raises(
        DuLieuError,
        match="Thiếu cột"
    ):
        bo_lam_sach.lam_sach(df_vehicle)


def test_lop_khong_goi_nguoc_ham_tuong_thich(df_vehicle, monkeypatch):
    """Lop phai tu trien khai quy trinh, khong goi ham bao ben ngoai."""
    from src.tai_nan_giao_thong import lam_sach_vehicles as module

    def ham_cam_goi(*args, **kwargs):
        pytest.fail("BoLamSachVehicle khong duoc goi lam_sach_vehicle()")

    monkeypatch.setattr(module, "lam_sach_vehicle", ham_cam_goi)

    ket_qua = BoLamSachVehicle().lam_sach(df_vehicle)

    assert ket_qua.loc[0, "collision_index"] == "202301000001"
    assert ket_qua.loc[0, "vehicle_reference"] == 1
    assert pd.isna(ket_qua.loc[1, "age_of_vehicle"])


def test_ham_tuong_thich_uy_quyen_cho_lop(df_vehicle, monkeypatch):
    """Ham tuong thich phai uy quyen cho phuong thuc cua lop."""
    mong_doi = df_vehicle.copy(deep=True)
    cau_hinh = CauHinh()
    cac_lan_goi = []

    def lam_sach_gia(self, df):
        cac_lan_goi.append((self, df))
        return mong_doi

    monkeypatch.setattr(BoLamSachVehicle, "lam_sach", lam_sach_gia)

    ket_qua = lam_sach_vehicle(df_vehicle, cau_hinh=cau_hinh)

    assert ket_qua is mong_doi
    assert len(cac_lan_goi) == 1
    bo_lam_sach, dau_vao = cac_lan_goi[0]
    assert bo_lam_sach._cau_hinh is cau_hinh
    assert dau_vao is df_vehicle


@pytest.mark.parametrize("kieu_goi", ["lop", "ham"])
def test_bo_lam_sach_vehicle_cau_hinh_tuy_chinh(
    df_vehicle, tmp_path, kieu_goi
):
    """Kiem tra cau hinh tuy chinh duoc truyen vao ca hai giao dien."""
    tep_mac_dinh = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    du_lieu = yaml.safe_load(tep_mac_dinh.read_text(encoding="utf-8"))
    du_lieu["lam_sach"]["vehicles"]["tuoi_xe_bat_thuong"] = [99]

    tep_tuy_chinh = tmp_path / "cau_hinh.yaml"
    tep_tuy_chinh.write_text(
        yaml.safe_dump(du_lieu, allow_unicode=True),
        encoding="utf-8"
    )
    cau_hinh = CauHinh(tep_tuy_chinh)

    df_vehicle["age_of_vehicle"] = [99, 2023, 5]
    df_goc = df_vehicle.copy(deep=True)

    if kieu_goi == "lop":
        ket_qua = BoLamSachVehicle(cau_hinh=cau_hinh).lam_sach(df_vehicle)
    else:
        ket_qua = lam_sach_vehicle(df_vehicle, cau_hinh=cau_hinh)

    assert pd.isna(ket_qua.loc[0, "age_of_vehicle"])
    assert ket_qua.loc[1, "age_of_vehicle"] == 2023
    assert ket_qua.loc[2, "age_of_vehicle"] == 5
    assert str(ket_qua["age_of_vehicle"].dtype) == "Int64"
    pd.testing.assert_frame_equal(df_vehicle, df_goc)

    # Cau hinh mac dinh khong bi thay doi.
    mac_dinh = BoLamSachVehicle().lam_sach(df_vehicle)
    assert mac_dinh.loc[0, "age_of_vehicle"] == 99
    assert pd.isna(mac_dinh.loc[1, "age_of_vehicle"])
