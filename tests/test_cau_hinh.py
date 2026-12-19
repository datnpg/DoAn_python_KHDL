
"""Kiem thu lop doc cau hinh cua do an."""

from pathlib import Path

import pytest
import yaml

from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


ROOT = Path(__file__).resolve().parents[1]


# ==========================================
# 1. DU LIEU KIEM THU
# ==========================================

@pytest.fixture
def du_lieu_mau() -> dict:
    """Doc cau hinh goc de tao cac truong hop kiem thu."""
    with (ROOT / "cau_hinh.yaml").open(
        "r", encoding="utf-8"
    ) as tep:
        return yaml.safe_load(tep)


def ghi_cau_hinh(
    tmp_path: Path,
    du_lieu: dict
) -> Path:
    """Ghi cau hinh mau vao tep tam."""
    tep = tmp_path / "cau_hinh.yaml"

    tep.write_text(
        yaml.safe_dump(du_lieu, allow_unicode=True),
        encoding="utf-8"
    )

    return tep


# ==========================================
# 2. KIEM TRA DOC CAU HINH
# ==========================================

def test_cau_hinh_mac_dinh(du_lieu_mau: dict) -> None:
    """Kiem tra doc duoc cau hinh mac dinh."""
    c = CauHinh()

    assert c.seed == du_lieu_mau["seed"]

    assert c.lay("phan_tich.so_mau_toi_thieu") == (
        du_lieu_mau["phan_tich"]["so_mau_toi_thieu"]
    )


def test_cau_hinh_doc_tep_khac(
    tmp_path: Path,
    du_lieu_mau: dict
) -> None:
    """Kiem tra doc tham so tu tep tuy chon."""
    du_lieu_mau["seed"] = 123
    du_lieu_mau["phan_tich"]["so_mau_toi_thieu"] = 50

    c = CauHinh(
        ghi_cau_hinh(tmp_path, du_lieu_mau)
    )

    assert c.seed == 123
    assert c.lay("phan_tich.so_mau_toi_thieu") == 50


def test_cau_hinh_duong_dan(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kiem tra duong dan khong phu thuoc thu muc dang chay."""
    monkeypatch.chdir(tmp_path)

    c = CauHinh()

    mong_doi = (
        ROOT / c.lay("duong_dan.bang_gop")
    ).resolve()

    assert c.duong_dan("bang_gop") == mong_doi


def test_cau_hinh_khong_thay_doi_du_lieu() -> None:
    """Kiem tra gia tri tra ve khong sua cau hinh noi bo."""
    c = CauHinh()

    ban_dau = c.lay("nap.vehicles.cot")
    ban_sao = c.lay("nap.vehicles.cot")

    ban_sao.clear()

    assert c.lay("nap.vehicles.cot") == ban_dau


def test_repr_chi_hien_ten_tep(tmp_path: Path, du_lieu_mau: dict) -> None:
    """Nhat ky khong duoc chua duong dan tuyet doi hay noi dung YAML."""
    du_lieu_mau["bi_mat"] = "gia_tri_rieng"
    tep = ghi_cau_hinh(tmp_path, du_lieu_mau).rename(tmp_path / "tuy_chon.yaml")
    c = CauHinh(tep)

    mo_ta = repr(c)

    assert isinstance(mo_ta, str)
    assert mo_ta == "CauHinh(tep='tuy_chon.yaml')"
    assert {khoa: c.lay(khoa) for khoa in du_lieu_mau} == du_lieu_mau


@pytest.mark.parametrize("khoa", ["seed", "phan_tich.so_mau_toi_thieu", "do_an"])
def test_getitem_tuong_duong_lay(khoa: str) -> None:
    c = CauHinh()
    assert c[khoa] == c.lay(khoa)


@pytest.mark.parametrize("khoa", ["phan_tich.khong_ton_tai", "seed.con"])
def test_getitem_giu_nguyen_ngoai_le(khoa: str) -> None:
    c = CauHinh()
    with pytest.raises(DuLieuError) as loi_lay:
        c.lay(khoa)
    with pytest.raises(DuLieuError) as loi_getitem:
        c[khoa]

    assert loi_getitem.type is loi_lay.type
    assert loi_getitem.value.args == loi_lay.value.args


def test_getitem_sao_chep_sau(du_lieu_mau: dict) -> None:
    c = CauHinh()
    ban_sao = c["nap.vehicles"]
    ban_sao["cot"].clear()
    assert c.lay("nap.vehicles") == du_lieu_mau["nap"]["vehicles"]


def test_duong_dan_tuong_doi_hop_le(du_lieu_mau: dict) -> None:
    ten = "bang_gop"
    gia_tri = du_lieu_mau["duong_dan"][ten]
    path = CauHinh._duong_dan_tuong_doi(ten, gia_tri)

    assert path == Path(gia_tri)
    assert CauHinh().duong_dan(ten) == (ROOT / path).resolve()


@pytest.mark.parametrize("gia_tri, loi", [
    (None, "Duong dan khong hop le"),
    ("   ", "Duong dan khong hop le"),
    ("C:/data/bang.csv", "Duong dan phai tuong doi"),
    ("C:bang.csv", "Duong dan phai tuong doi"),
])
def test_duong_dan_tuong_doi_giu_nguyen_loi(
    tmp_path: Path, du_lieu_mau: dict, gia_tri: object, loi: str
) -> None:
    ten = "bang_gop"
    du_lieu_mau["duong_dan"][ten] = gia_tri
    with pytest.raises(DuLieuError) as loi_tinh:
        CauHinh._duong_dan_tuong_doi(ten, gia_tri)
    with pytest.raises(DuLieuError) as loi_doc:
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))

    assert str(loi_tinh.value) == str(loi_doc.value) == f"{loi}: {ten}"


# ==========================================
# 3. KIEM TRA TEP YAML
# ==========================================

def test_cau_hinh_tep_khong_ton_tai(
    tmp_path: Path
) -> None:
    """Kiem tra ngoai le khi tep khong ton tai."""
    with pytest.raises(DuLieuError):
        CauHinh(tmp_path / "khong_ton_tai.yaml")


@pytest.mark.parametrize(
    "noi_dung",
    ["", "phan_tich: [", "- 1\n- 2"]
)
def test_cau_hinh_yaml_khong_hop_le(
    tmp_path: Path,
    noi_dung: str
) -> None:
    """Kiem tra tep rong, sai cu phap hoac sai cau truc."""
    tep = tmp_path / "cau_hinh.yaml"

    tep.write_text(
        noi_dung,
        encoding="utf-8"
    )

    with pytest.raises(DuLieuError):
        CauHinh(tep)


def test_cau_hinh_thieu_muc(
    tmp_path: Path,
    du_lieu_mau: dict
) -> None:
    """Kiem tra cau hinh thieu muc bat buoc."""
    del du_lieu_mau["phan_tich"]

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


def test_cau_hinh_lay_khoa_khong_ton_tai() -> None:
    """Kiem tra truy cap khoa khong ton tai."""
    c = CauHinh()

    with pytest.raises(DuLieuError):
        c.lay("phan_tich.khoa_khong_ton_tai")


# ==========================================
# 4. KIEM TRA GIA TRI CAU HINH
# ==========================================

@pytest.mark.parametrize(
    "seed", [-1, 1.5, "42", True]
)
def test_cau_hinh_seed_khong_hop_le(
    tmp_path: Path,
    du_lieu_mau: dict,
    seed: object
) -> None:
    """Kiem tra seed am hoac khong phai so nguyen."""
    du_lieu_mau["seed"] = seed

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


@pytest.mark.parametrize(
    "nguong", [0, -1, 2.5, "30", True]
)
def test_cau_hinh_nguong_khong_hop_le(
    tmp_path: Path,
    du_lieu_mau: dict,
    nguong: object
) -> None:
    """Kiem tra nguong phan tich khong hop le."""
    du_lieu_mau["phan_tich"]["so_mau_toi_thieu"] = nguong

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


def test_cau_hinh_khoang_nam_khong_hop_le(
    tmp_path: Path,
    du_lieu_mau: dict
) -> None:
    """Kiem tra nam bat dau lon hon nam ket thuc."""
    phan_tich = du_lieu_mau["phan_tich"]

    phan_tich["nam_bat_dau"] = (
        phan_tich["nam_ket_thuc"] + 1
    )

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


@pytest.mark.parametrize(
    "duong_dan",
    ["", "/tmp/bang.csv", "C:/data/bang.csv", "../bang.csv"]
)
def test_cau_hinh_duong_dan_khong_hop_le(
    tmp_path: Path,
    du_lieu_mau: dict,
    duong_dan: str
) -> None:
    """Kiem tra duong dan rong, tuyet doi hoac ngoai du an."""
    du_lieu_mau["duong_dan"]["bang_gop"] = duong_dan

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


@pytest.mark.parametrize(
    "cot",
    [[], ["collision_index", "collision_index"]]
)
def test_cau_hinh_cot_nap_khong_hop_le(
    tmp_path: Path,
    du_lieu_mau: dict,
    cot: list[str]
) -> None:
    """Kiem tra danh sach cot nap rong hoac trung nhau."""
    du_lieu_mau["nap"]["vehicles"]["cot"] = cot

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


def test_cau_hinh_tham_so_ghep_bang(
    tmp_path: Path,
    du_lieu_mau: dict
) -> None:
    """Kiem tra kieu ghep bang khong duoc ho tro."""
    du_lieu_mau["ghep_bang"]["how"] = "outer"

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


def test_cau_hinh_dpi_khong_hop_le(
    tmp_path: Path,
    du_lieu_mau: dict
) -> None:
    """Kiem tra do phan giai bieu do khong hop le."""
    du_lieu_mau["bieu_do"]["dpi"] = 0

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))
# ==========================================
# 5. KIEM TRA CAU HINH TUOI NAN NHAN
# ==========================================

KHOA_TUOI = "phan_tich.tuoi_nan_nhan"


def test_cau_hinh_tuoi_hop_le(tmp_path, du_lieu_mau):
    c = CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))

    assert c.lay(KHOA_TUOI) == (
        du_lieu_mau["phan_tich"]["tuoi_nan_nhan"]
    )


@pytest.mark.parametrize("khoa, gia_tri", [
    ("nguong_chinh", 0),
    ("nguong_chinh", -1),
    ("nguong_chinh", 2.5),
    ("nguong_chinh", True),
    ("nguong_chinh", "20"),

    ("so_lan_bootstrap", 0),
    ("so_lan_bootstrap", -1),
    ("so_lan_bootstrap", 2.5),
    ("so_lan_bootstrap", True),

    ("random_state", -1),
    ("random_state", 2.5),
    ("random_state", True),

    ("nguong_do_nhay", []),
    ("nguong_do_nhay", [1, 0, 20]),
    ("nguong_do_nhay", [10, 10, 20]),
    ("nguong_do_nhay", [1, 2.5]),
    ("nguong_do_nhay", "10, 20"),

    ("nhom_tuoi", []),
    ("nhom_tuoi", ["A", "A", "B", "C", "D"]),
    ("nhom_tham_chieu", "KHONG_HOP_LE"),

    ("cot_boi_canh", []),
    ("cot_boi_canh", ["A", "A", "B"]),

    ("nhan_nhom_tuoi", {}),
    ("gop_nhom_tuoi", {}),
])
def test_cau_hinh_tuoi_khong_hop_le(
    tmp_path, du_lieu_mau, khoa, gia_tri
):
    du_lieu_mau["phan_tich"]["tuoi_nan_nhan"][khoa] = gia_tri

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


@pytest.mark.parametrize("khoa", [
    "nguong_chinh",
    "nguong_do_nhay",
    "so_lan_bootstrap",
    "random_state",
    "nhom_tham_chieu",
    "cot_boi_canh",
    "nhom_tuoi",
    "nhan_nhom_tuoi",
    "gop_nhom_tuoi",
])
def test_cau_hinh_tuoi_thieu_khoa(
    tmp_path, du_lieu_mau, khoa
):
    del du_lieu_mau["phan_tich"]["tuoi_nan_nhan"][khoa]

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


@pytest.mark.parametrize("khoa, ma, gia_tri", [
    ("nhan_nhom_tuoi", 1, "6–10"),
    ("nhan_nhom_tuoi", 1, ""),
    ("nhan_nhom_tuoi", 12, "121+"),
    ("gop_nhom_tuoi", 1, "KHONG_HOP_LE"),
])
def test_cau_hinh_bang_ma_tuoi(
    tmp_path, du_lieu_mau, khoa, ma, gia_tri
):
    du_lieu_mau["phan_tich"]["tuoi_nan_nhan"][khoa][ma] = gia_tri

    with pytest.raises(DuLieuError):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))


def test_cau_hinh_tuoi_tuong_thich_cu(
    tmp_path, du_lieu_mau
):
    del du_lieu_mau["phan_tich"]["tuoi_nan_nhan"]

    c = CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))

    assert "tuoi_nan_nhan" not in c.lay("phan_tich")


@pytest.mark.parametrize("khoa,gia_tri", [
    ("cot_boi_canh", []), ("cot_boi_canh", ["speed_limit"] * 2),
    ("cot_boi_canh", ["khong_ton_tai"]), ("cot_boi_canh", "vehicle_type"),
    ("ma_vi_tri", {1: "A", 2: "A"}), ("ma_vi_tri", {1: "A", 3: "B"}),
    ("ma_vi_tri", {1: "", 2: "B"}),
])
def test_kiem_tra_phan_tang_yaml(tmp_path, du_lieu_mau, khoa, gia_tri):
    """Từ chối các cột hoặc nhãn không hợp lệ."""
    du_lieu_mau["phan_tich"]["vi_tri_ngoi"][khoa] = gia_tri
    with pytest.raises(DuLieuError, match=khoa):
        CauHinh(ghi_cau_hinh(tmp_path, du_lieu_mau))
