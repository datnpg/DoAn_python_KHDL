"""Kiem thu sau ham cong khai theo muc 5.2 va 5.5."""

from inspect import signature
from pathlib import Path

import pandas as pd
import pytest

import src.tai_nan_giao_thong as api
from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import DuLieuError


@pytest.fixture
def xe() -> pd.DataFrame:
    """Mau xe co mot ma thieu va mot dong lap hoan toan."""
    df = pd.DataFrame({
        "collision_index": ["202301000001", "202301000002"],
        "vehicle_reference": [1, 1],
        "age_of_vehicle": [-1, 7],
        "vehicle_type": [9, 9],
        "first_point_of_impact": [1, 1],
        "age_of_driver": [30, 40],
        "collision_year": [2023, 2023],
    })
    return pd.concat([df, df.iloc[[0]]], ignore_index=True)


@pytest.fixture
def bang_gop() -> pd.DataFrame:
    """Mau co du nam nhom tuoi, ba nhom xe va hai vi tri ngoi.

    Moi to hop co du so mau theo YAML. So ca KSI tang dan theo tung yeu to,
    de co dap so tinh tay cho ca ba so sanh.
    """
    c = CauHinh()
    n = max(c.lay("phan_tich.so_mau_toi_thieu"),
            c.lay("phan_tich.tuoi_nan_nhan.nguong_chinh"), 30)
    du_lieu = []
    for v, (tuoi, ma_tuoi) in enumerate([(10, 2), (20, 4), (30, 6), (50, 8), (70, 10)]):
        for x, tuoi_xe in enumerate([5, 10, 11]):
            for g, ghe in enumerate([1, 2]):
                for i in range(n):
                    du_lieu.append({
                        "collision_index": str(len(du_lieu)),
                        "casualty_reference": 1,
                        "age_of_vehicle": tuoi_xe,
                        "casualty_severity": 2 if i < 3 + 2*x + 3*g + v else 3,
                        "vehicle_type": 9,
                        "age_of_casualty": tuoi,
                        "age_band_of_casualty": ma_tuoi,
                        "speed_limit": 30,
                        "collision_year": c.lay("phan_tich.nam_bat_dau"),
                        "casualty_class": 2,
                        "car_passenger": ghe,
                    })
    return pd.DataFrame(du_lieu)


def test_api_chu_ky_va_all() -> None:
    expected = {
        "nap_du_lieu": (["duong_dan"], pd.DataFrame),
        "lam_sach": (["df"], pd.DataFrame),
        "thong_ke_lam_sach": (["truoc", "sau"], dict[str, int]),
        "tong_hop": (["df", "theo"], pd.DataFrame),
        "tra_loi_cau_hoi": (["df"], dict[str, object]),
        "ve_bieu_do": (["df", "thu_muc_ra"], list[Path]),
    }
    assert api.__all__ == list(expected)
    for ten, (tham_so, kieu_tra_ve) in expected.items():
        ham = getattr(api, ten)
        sig = signature(ham)
        assert list(sig.parameters) == tham_so
        assert sig.return_annotation == kieu_tra_ve
        assert all(p.annotation is not p.empty for p in sig.parameters.values())
        assert all(p.default is p.empty for p in sig.parameters.values())
        assert all(t in ham.__doc__ for t in ("Tham so:", "Tra ve:", "Ngoai le:"))


def test_nap_du_lieu_hop_le(xe, tmp_path) -> None:
    tep = tmp_path / "ten_bat_ky.csv"
    xe.to_csv(tep, index=False)
    truoc = tep.read_bytes()
    kq = api.nap_du_lieu(tep)
    assert len(kq) == len(xe)
    assert kq["collision_index"].tolist() == xe["collision_index"].tolist()
    assert tep.read_bytes() == truoc
    assert list(tmp_path.iterdir()) == [tep]


@pytest.mark.parametrize("loi", ["khong_ton_tai", "rong", "thieu_cot"])
def test_nap_du_lieu_ca_bien(xe, tmp_path, loi) -> None:
    tep = tmp_path / "mau.csv"
    if loi == "rong":
        xe.iloc[:0].to_csv(tep, index=False)
    elif loi == "thieu_cot":
        xe.drop(columns="vehicle_type").to_csv(tep, index=False)
    with pytest.raises(DuLieuError):
        api.nap_du_lieu(str(tep))


def test_lam_sach_hop_le(xe) -> None:
    ban_sao = xe.copy(deep=True)
    kq = api.lam_sach(xe)
    assert len(kq) == 2
    assert kq["age_of_vehicle"].isna().sum() == 1
    pd.testing.assert_frame_equal(kq, api.lam_sach(xe))
    pd.testing.assert_frame_equal(xe, ban_sao)


@pytest.mark.parametrize("loi", ["rong", "thieu_cot", "khoa_toan_na"])
def test_lam_sach_ca_bien(xe, loi) -> None:
    if loi == "rong":
        xe = xe.iloc[:0]
    elif loi == "thieu_cot":
        xe = xe.drop(columns="age_of_driver")
    else:
        xe = xe.assign(collision_index=pd.NA)
    with pytest.raises(DuLieuError):
        api.lam_sach(xe)


def test_thong_ke_lam_sach_tinh_tay(xe) -> None:
    # Mot dong lap, mot o tuoi thieu sau khi bo dong lap.
    sau = api.lam_sach(xe)
    ket_qua = api.thong_ke_lam_sach(xe, sau)
    assert ket_qua == {
        "gia_tri_thieu": 1, "ban_ghi_trung": 1,
        "kieu_sai": 0, "danh_muc_chuan_hoa": 0,
    }
    assert all(type(v) is int for v in ket_qua.values())
    assert api.thong_ke_lam_sach(xe, sau.iloc[::-1]) == ket_qua


def test_thong_ke_lam_sach_ca_bien(xe) -> None:
    with pytest.raises(DuLieuError):
        api.thong_ke_lam_sach(xe, pd.DataFrame())


def test_tong_hop_hop_le() -> None:
    df = pd.DataFrame({
        "nhom": ["A", "A", "B", "B", "B", None],
        "casualty_severity": [1, 3, 2, 2, pd.NA, 3],
    })
    goc = df.copy(deep=True)
    kq = api.tong_hop(df, ["nhom"]).set_index("nhom")
    assert kq.loc["A", "so_nan_nhan"] == 2
    assert kq.loc["A", "ty_le_ksi"] == 50
    assert kq.loc["B", "so_ksi"] == 2
    assert kq.loc["B", "ty_le_ksi"] == 100
    assert int(kq["so_nan_nhan"].sum()) == 5
    pd.testing.assert_frame_equal(df, goc)


@pytest.mark.parametrize("loi", ["rong", "thieu_cot", "toan_na", "nhom_rong"])
def test_tong_hop_ca_bien(loi) -> None:
    df = pd.DataFrame({"nhom": ["A"], "casualty_severity": [1]})
    theo = ["nhom"]
    if loi == "rong":
        df = df.iloc[:0]
    elif loi == "thieu_cot":
        df = df.drop(columns="nhom")
    elif loi == "toan_na":
        df = df.assign(casualty_severity=pd.NA)
    else:
        theo = []
    with pytest.raises(DuLieuError):
        api.tong_hop(df, theo)


def test_tra_loi_cau_hoi_hop_le(bang_gop, tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    ban_sao = bang_gop.copy(deep=True)
    n = len(bang_gop) // (5 * 3 * 2)
    kq = api.tra_loi_cau_hoi(bang_gop)
    assert kq == {
        "chenh_lech_ksi_xe_11_cong_so_voi_0_5_chuan_hoa_pp": round(400 / n, 2),
        "chenh_lech_ksi_ghe_sau_so_voi_ghe_truoc_chuan_hoa_pp": round(300 / n, 2),
        "nhom_tuoi_nan_nhan_so_sanh": "66+ so voi 26–45",
        "chenh_lech_ksi_nhom_tuoi_cao_nhat_so_voi_tham_chieu_chuan_hoa_pp":
            round(200 / n, 2),
    }
    pd.testing.assert_frame_equal(bang_gop, ban_sao)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("loi", ["rong", "thieu_cot", "khong_du_mau"])
def test_tra_loi_cau_hoi_ca_bien(bang_gop, loi) -> None:
    if loi == "rong":
        bang_gop = bang_gop.iloc[:0]
    elif loi == "thieu_cot":
        bang_gop = bang_gop.drop(columns="age_of_vehicle")
    else:
        bang_gop = bang_gop.iloc[:1]
    with pytest.raises(DuLieuError):
        api.tra_loi_cau_hoi(bang_gop)


def test_ve_bieu_do_hop_le(bang_gop, tmp_path) -> None:
    ban_sao = bang_gop.copy(deep=True)
    goc = tmp_path / "anh"
    ds = api.ve_bieu_do(bang_gop, str(goc))
    assert len(ds) == len(set(ds)) == 8
    assert set(ds) == set(goc.rglob("*.png"))
    for tep in ds:
        assert isinstance(tep, Path)
        assert tep.is_relative_to(goc)
        assert tep.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert list(tmp_path.iterdir()) == [goc]
    pd.testing.assert_frame_equal(bang_gop, ban_sao)


@pytest.mark.parametrize("loi", ["rong", "thieu_cot", "duong_dan_la_tep"])
def test_ve_bieu_do_ca_bien(bang_gop, tmp_path, loi) -> None:
    goc = tmp_path / "anh"
    if loi == "rong":
        bang_gop = bang_gop.iloc[:0]
    elif loi == "thieu_cot":
        bang_gop = bang_gop.drop(columns="car_passenger")
    else:
        goc.write_text("khong ghi de", encoding="utf-8")
    with pytest.raises(DuLieuError):
        api.ve_bieu_do(bang_gop, goc)
    assert not list(tmp_path.rglob("*.png"))
    if loi == "duong_dan_la_tep":
        assert goc.read_text(encoding="utf-8") == "khong ghi de"


def test_tra_loi_cau_hoi_nam_khac_theo_cau_hinh(bang_gop, monkeypatch) -> None:
    """Cau hoi phai van chay neu nam nghien cuu trong YAML thay doi."""
    kq_goc = api.tra_loi_cau_hoi(bang_gop)
    lay_goc = CauHinh.lay

    def lay_nam_moi(self, khoa):
        if khoa in {"phan_tich.nam_bat_dau", "phan_tich.nam_ket_thuc"}:
            return 2030
        return lay_goc(self, khoa)

    monkeypatch.setattr(CauHinh, "lay", lay_nam_moi)
    assert api.tra_loi_cau_hoi(bang_gop.assign(collision_year=2030)) == kq_goc


def test_tra_loi_cau_hoi_so_sanh_nhom_cao_tuoi_nhat(bang_gop) -> None:
    """So sanh nhom cao tuoi nhat ke ca khi KSI khong cao nhat."""
    mau = bang_gop.copy()
    mau.loc[mau["age_of_casualty"].eq(70), "casualty_severity"] = 3
    kq = api.tra_loi_cau_hoi(mau)
    n = len(mau) // (5 * 3 * 2)
    assert kq["nhom_tuoi_nan_nhan_so_sanh"] == "66+ so voi 26–45"
    assert kq["chenh_lech_ksi_nhom_tuoi_cao_nhat_so_voi_tham_chieu_chuan_hoa_pp"] == round(-850 / n, 2)


def test_bootstrap_vi_tri_ngoai_ma_ksi_mac_dinh(bang_gop, monkeypatch) -> None:
    """Bootstrap va phan tich cung doc quy tac KSI tu cau hinh duoc truyen."""
    from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import (
        bootstrap_vi_tri_ngoi, phan_tich_vi_tri_ngoi,
    )

    c = CauHinh()
    lay_goc = c.lay
    monkeypatch.setattr(c, "lay", lambda khoa: [1] if khoa == "phan_tich.ma_ksi" else lay_goc(khoa))
    ket_qua = phan_tich_vi_tri_ngoi(bang_gop, cau_hinh=c)
    kq = bootstrap_vi_tri_ngoi(bang_gop, ket_qua, 20, 42, cau_hinh=c)
    assert kq.loc[0, "chenh_chuan_hoa"] == 0
    assert kq.loc[0, "can_duoi_95"] == 0
    assert kq.loc[0, "can_tren_95"] == 0
