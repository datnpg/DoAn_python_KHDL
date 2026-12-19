
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest



"""========== Test phan tich ty le tu vong hoac thuong tich nghiem trong (KSI) theo vi tri ngoi =========="""
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import (
    bootstrap_vi_tri_ngoi,
    phan_tich_vi_tri_ngoi,
)


def tao_mau():
    """Tao du lieu mau gom 10 hanh khach o hai muc gioi han toc do 30 va 60 mph."""
    # Tầng 30 mph: trước 1/2 KSI, sau 0/2.
    # Tầng 60 mph: trước 1/4 KSI, sau 2/2.
    return pd.DataFrame({
        "casualty_class": [2] * 10,
        "vehicle_type": [9] * 10,
        "car_passenger": [1, 1, 2, 2, 1, 1, 1, 1, 2, 2],
        "casualty_severity": [1, 3, 3, 3, 2, 3, 3, 3, 1, 2],
        "age_band_of_casualty": [6] * 10,
        "speed_limit": [30] * 4 + [60] * 6,
        "collision_year": [2024] * 10,
    })


def test_phan_tang():
    """Kiem tra so hanh khach, ty le KSI va chenh lech giua hai vi tri trong tung tang."""
    kq = phan_tich_vi_tri_ngoi(tao_mau(), 2)
    bang = kq["phan_tang"].sort_values("speed_limit")
    assert bang["n_truoc"].tolist() == [2, 4]
    assert bang["n_sau"].tolist() == [2, 2]
    assert bang["ty_le_truoc"].tolist() == [50, 25]
    assert bang["ty_le_sau"].tolist() == [0, 100]
    assert bang["chenh_lech_diem_phan_tram"].tolist() == [-50, 75]


def test_so_sanh_va_chuan_hoa():
    """Kiem tra ty le KSI tho, ty le chuan hoa, chenh lech sau chuan hoa va tong trong so."""
    kq = phan_tich_vi_tri_ngoi(tao_mau(), 2)
    bang = kq["so_sanh"]
    assert abs(bang.loc[0, "ty_le_truoc"] - 100 * 2 / 6) < 1e-9
    assert bang.loc[0, "ty_le_sau"] == 50
    assert bang.loc[1, "ty_le_truoc"] == 35
    assert bang.loc[1, "ty_le_sau"] == 60
    assert bang.loc[1, "chenh_lech_diem_phan_tram"] == 25
    assert abs(kq["phan_tang"]["trong_so"].sum() - 1) < 1e-9


def test_loai_nhom_khong_hop_le():
    """Kiem tra viec loai cac ban ghi co vi tri ngoi, vai tro hoac loai xe ngoai pham vi nghien cuu."""
    df = tao_mau()
    extra = pd.concat([df.iloc[[0]]] * 4, ignore_index=True)
    extra.loc[0, "car_passenger"] = 0
    extra.loc[1, "car_passenger"] = 9
    extra.loc[2, "casualty_class"] = 1
    extra.loc[3, "vehicle_type"] = 11
    kq = phan_tich_vi_tri_ngoi(pd.concat([df, extra]), 2)
    assert kq["so_nan_nhan_eligible"] == 10


def test_loai_tang_thieu_mau_va_dung_cung_mau():
    """Kiem tra mau chung con 10 hanh khach thuoc hai tang sau khi loai tang 70 mph thieu mau."""
    df = tao_mau()
    extra = df.iloc[[0]].copy()
    extra["speed_limit"] = 70
    kq = phan_tich_vi_tri_ngoi(pd.concat([df, extra]), 2)
    assert kq["so_nan_nhan_eligible"] == 11
    assert kq["so_nan_nhan_mau_chung"] == 10
    assert kq["so_tang_du_mau"] == 2


def test_bo_qua_boi_canh_thieu():
    """Kiem tra hanh khach thieu gioi han toc do van thuoc mau tong the nhung duoc loai khi phan tang."""
    df = tao_mau()
    extra = df.iloc[[0]].copy()
    extra["speed_limit"] = pd.NA
    kq = phan_tich_vi_tri_ngoi(pd.concat([df, extra]), 2)
    assert kq["so_nan_nhan_eligible"] == 11
    assert kq["so_nan_nhan_du_boi_canh"] == 10


def test_khong_sua_df_goc():
    """Xac nhan du lieu dau vao duoc giu nguyen sau khi phan tich."""
    df = tao_mau()
    ban_sao = df.copy(deep=True)
    phan_tich_vi_tri_ngoi(df, 2)
    pd.testing.assert_frame_equal(df, ban_sao)


def test_thieu_cot():
    """Kieu tra ham phat sinh DuLieuError khi thieu cot speed_limit."""
    with pytest.raises(DuLieuError):
        phan_tich_vi_tri_ngoi(tao_mau().drop(columns="speed_limit"), 2)


def test_khong_co_tang_du_mau():
    """Kiem tra ham phat sinh DuLieuError khi moi tang deu thieu mau o it nhat mot vi tri."""
    with pytest.raises(DuLieuError):
        phan_tich_vi_tri_ngoi(tao_mau(), 3)


def test_nguong_khong_hop_le():
    """Kiem tra ham phat sinh ValueError khi nguong so mau toi thieu bang 0."""
    with pytest.raises(DuLieuError, match="so_mau_toi_thieu"):
        phan_tich_vi_tri_ngoi(tao_mau(), 0)


def tao_mau_bootstrap():
    """Gan 10 hanh khach cua mau hai tang vao hai vu tai nan A va B."""
    df = tao_mau()
    df["collision_index"] = [
        "A", "B", "A", "B",
        "A", "B", "B", "B", "A", "B",
    ]
    return df


def test_bootstrap_vi_tri_ngoi():
    """Kiem tra cau truc bang, chenh lech chuan hoa va so vu duoc lay mau."""
    df = tao_mau_bootstrap()
    ket_qua = phan_tich_vi_tri_ngoi(df, 2)
    so_lan = 12
    bang = bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=so_lan, random_state=42)

    assert isinstance(bang, pd.DataFrame)
    assert len(bang) == 1
    assert bang.columns.tolist() == [
        "chenh_chuan_hoa", "can_duoi_95", "can_tren_95",
        "so_vu", "so_lan_hop_le", "so_lan_thu",
    ]
    dong = bang.iloc[0]
    assert dong["chenh_chuan_hoa"] == pytest.approx(25)
    assert dong["so_vu"] == 2
    assert dong["so_lan_thu"] == so_lan
    # Moi vu deu co hanh khach o ca hai vi tri trong tung tang.
    assert dong["so_lan_hop_le"] == so_lan


def test_bootstrap_tai_lap():
    """Kiem tra hai lan chay cung hat giong cho cung bang ket qua."""
    df = tao_mau_bootstrap()
    ket_qua = phan_tich_vi_tri_ngoi(df, 2)
    kq_1 = bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=12, random_state=42)
    kq_2 = bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=12, random_state=42)

    pd.testing.assert_frame_equal(kq_1, kq_2)


@pytest.mark.parametrize("so_lan", [12, 1])
def test_bootstrap_khoang_tin_cay(so_lan):
    """Kiem tra mien cua hai can va truong hop chi co mot lan lap hop le."""
    df = tao_mau_bootstrap()
    ket_qua = phan_tich_vi_tri_ngoi(df, 2)
    dong = bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=so_lan, random_state=42).iloc[0]
    can_duoi, can_tren = dong["can_duoi_95"], dong["can_tren_95"]

    if so_lan == 1:
        assert dong["so_lan_hop_le"] == 1
        assert pd.isna(can_duoi) and pd.isna(can_tren)
    else:
        assert dong["so_lan_hop_le"] >= 2
        assert np.isfinite(can_duoi) and np.isfinite(can_tren)
        assert -100 <= can_duoi <= can_tren <= 100


def test_bootstrap_theo_vu_tai_nan(monkeypatch):
    """Doi chieu ba luot lay nguyen vu AA, AB, BB voi cac phan vi tinh tay."""
    df = tao_mau_bootstrap()
    ket_qua = phan_tich_vi_tri_ngoi(df, 2)
    cac_luot = iter([[0, 0], [0, 1], [1, 1]])

    class BoSinhTheoVu:
        def integers(self, so_vu, size):
            assert so_vu == 2
            assert size == 2
            return next(cac_luot)

    monkeypatch.setattr(np.random, "default_rng", lambda _: BoSinhTheoVu())
    dong = bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=3, random_state=42).iloc[0]

    assert next(cac_luot, None) is None
    assert dong["so_vu"] == 2
    assert dong["so_lan_thu"] == 3
    assert dong["so_lan_hop_le"] == 3
    assert dong["chenh_chuan_hoa"] == pytest.approx(25)
    # Với trọng số (0.4, 0.6), chênh lệch của AA, AB, BB lần lượt là
    # 0.4*(-100) + 0.6*0 = -40, 0.4*(-50) + 0.6*75 = 25, 0.4*0 + 0.6*100 = 60.
    assert dong["can_duoi_95"] == pytest.approx(-36.75)
    assert dong["can_tren_95"] == pytest.approx(58.25)


@pytest.mark.parametrize(("so_lan", "random_state"), [
    (0, 42), (-1, 42), (1.5, 42), ("100", 42), (True, 42), (None, 42),
    (12, -1), (12, 1.5), (12, "42"), (12, True), (12, None),
])
def test_bootstrap_tham_so_sai(so_lan, random_state):
    """Kiem tra DuLieuError khi chi mot trong hai tham so khong hop le."""
    df = tao_mau_bootstrap()
    ket_qua = phan_tich_vi_tri_ngoi(df, 2)
    with pytest.raises(DuLieuError):
        bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=so_lan, random_state=random_state)


def test_bootstrap_khong_sua_du_lieu_goc():
    """Doi chieu du lieu dau vao va tung ket qua phan tich voi ban sao sau."""
    df = tao_mau_bootstrap()
    ket_qua = phan_tich_vi_tri_ngoi(df, 2)
    df_goc = df.copy(deep=True)
    ket_qua_goc = deepcopy(ket_qua)

    bootstrap_vi_tri_ngoi(df, ket_qua, so_lan=12, random_state=42)

    pd.testing.assert_frame_equal(df, df_goc, check_exact=True)
    assert ket_qua.keys() == ket_qua_goc.keys()
    for ten, gia_tri_goc in ket_qua_goc.items():
        if isinstance(gia_tri_goc, pd.DataFrame):
            pd.testing.assert_frame_equal(ket_qua[ten], gia_tri_goc, check_exact=True)
        else:
            assert ket_qua[ten] == gia_tri_goc


def test_bootstrap_ghe_doi_cot_va_nhan_yaml(tmp_path):
    """Nhãn ghế và tập tầng cùng tuân theo YAML."""
    from pathlib import Path
    import yaml
    from src.tai_nan_giao_thong.cau_hinh import CauHinh

    cfg = yaml.safe_load((Path(__file__).resolve().parents[1] / "cau_hinh.yaml").read_text(encoding="utf-8"))
    cfg["phan_tich"]["vi_tri_ngoi"].update(
        cot_boi_canh=["vehicle_type"], ma_vi_tri={1: "Trước", 2: "Sau"})
    p = tmp_path / "ghe.yaml"
    p.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    c = CauHinh(p)
    df = tao_mau().drop(columns="speed_limit").assign(collision_index=range(10))
    kq = phan_tich_vi_tri_ngoi(df, 2, cau_hinh=c)
    assert list(kq["tong_the"].index) == ["Trước", "Sau"]
    assert kq["so_tang_du_mau"] == 1
    b = bootstrap_vi_tri_ngoi(df, kq, 50, 42, cau_hinh=c)
    assert b.loc[0, "so_lan_hop_le"] >= 2
    assert b.loc[0, "chenh_chuan_hoa"] == pytest.approx(100 / 6)
