"""Kiểm thử phân tích tỷ lệ KSI theo nhóm tuổi nạn nhân."""

from pathlib import Path

import pandas as pd
import pytest
import yaml

from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.phan_tich_do_tuoi_nan_nhan import (
    PhanTichDoTuoi, chuan_bi_mau_do_tuoi, phan_tich_do_tuoi,
)


@pytest.fixture
def df_mau() -> pd.DataFrame:
    """Tạo dữ liệu gồm 4 cụm, 2 tầng và 5 nhóm tuổi."""
    rows = []
    nhom_ma = [2, 4, 6, 8, 10]
    tuoi = [8, 18, 30, 50, 70]
    n_moi_cum = [[2, 2, 2, 2, 2], [4, 2, 1, 2, 4]]
    ksi_tong = [[0, 2, 4, 6, 8], [16, 6, 2, 2, 0]]

    for cum in range(4):
        ref = 0
        for tang, (lop, toc_do, nam) in enumerate([(1, 30, 2023), (2, 60, 2024)]):
            for j, (ma, tuoi_that) in enumerate(zip(nhom_ma, tuoi)):
                n = n_moi_cum[tang][j]
                so_ksi = max(0, min(n, ksi_tong[tang][j] - cum * n))
                for i in range(n):
                    ref += 1
                    rows.append({
                        "collision_index": f"C{cum}",
                        "casualty_reference": ref,
                        "age_of_casualty": tuoi_that,
                        "age_band_of_casualty": ma,
                        "casualty_severity": 1 if i < so_ksi else 3,
                        "casualty_class": lop,
                        "speed_limit": toc_do,
                        "collision_year": nam,
                        "casualty_injury_based": int(i % 2 == 0),
                        "collision_injury_based": 0,
                        "police_force": 1,
                    })
    return pd.DataFrame(rows)


@pytest.fixture
def du_lieu_yaml() -> dict:
    """Đọc một bản cấu hình độc lập cho mỗi ca kiểm thử."""
    root = Path(__file__).resolve().parents[1]
    return yaml.safe_load((root / "cau_hinh.yaml").read_text(encoding="utf-8"))


def _ghi_cau_hinh(tmp_path: Path, du_lieu: dict) -> CauHinh:
    """Nạp cấu hình qua tệp YAML tạm như khi chạy phân tích."""
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(du_lieu, allow_unicode=True), encoding="utf-8")
    return CauHinh(tep)


@pytest.fixture
def cau_hinh_mau(tmp_path: Path, du_lieu_yaml: dict) -> CauHinh:
    """Đổi mã thương tích, bối cảnh, nhóm tham chiếu và ngưỡng trong YAML."""
    du_lieu = du_lieu_yaml
    du_lieu["phan_tich"]["ma_ksi"] = [7]
    du_lieu["phan_tich"]["nam_bat_dau"] = 2023
    du_lieu["lam_sach"]["casualties"]["ma_thuong_tich"] = {7: "Serious", 1: "Fatal", 3: "Slight"}
    du_lieu["phan_tich"]["tuoi_nan_nhan"].update(
        cot_boi_canh=["casualty_class", "speed_limit", "police_force"],
        nguong_chinh=2,
        nguong_do_nhay=[1, 5, 10],
        so_lan_bootstrap=20,
        random_state=42,
        nhom_tham_chieu="16–25",
    )
    return _ghi_cau_hinh(tmp_path, du_lieu)


@pytest.mark.parametrize("cot", ["casualty_severity", "is_ksi", "nhom_tuoi", "collision_index"])
def test_phan_tich_do_tuoi_cot_boi_canh_khong_hop_le(
    tmp_path: Path, du_lieu_yaml: dict, cot: str,
) -> None:
    """Báo tên cột ngay khi cấu hình dùng khóa, nhóm tuổi hoặc kết quả KSI làm bối cảnh."""
    du_lieu_yaml["phan_tich"]["tuoi_nan_nhan"]["cot_boi_canh"] = [
        "casualty_class", cot, "collision_year",
    ]
    cau_hinh = _ghi_cau_hinh(tmp_path, du_lieu_yaml)
    with pytest.raises(DuLieuError, match=cot):
        PhanTichDoTuoi(cau_hinh)


def test_phan_tich_do_tuoi_thieu_khoang_tuoi(tmp_path: Path, du_lieu_yaml: dict) -> None:
    """Báo mã 10 bị thiếu trước khi lọc mất các nạn nhân từ 66 đến 75 tuổi."""
    del du_lieu_yaml["lam_sach"]["casualties"]["nhom_tuoi"][10]
    cau_hinh = _ghi_cau_hinh(tmp_path, du_lieu_yaml)
    with pytest.raises(DuLieuError, match=r"thiếu.*\b10\b"):
        PhanTichDoTuoi(cau_hinh)


def test_phan_tich_do_tuoi_thua_khoang_tuoi(tmp_path: Path, du_lieu_yaml: dict) -> None:
    """Báo mã khoảng tuổi chưa có nhãn hoặc nhóm gộp."""
    du_lieu_yaml["lam_sach"]["casualties"]["nhom_tuoi"][12] = [121, 125]
    cau_hinh = _ghi_cau_hinh(tmp_path, du_lieu_yaml)
    with pytest.raises(DuLieuError, match=r"thừa.*\b12\b"):
        PhanTichDoTuoi(cau_hinh)


def test_chuan_bi_mau_va_tao_ksi(df_mau: pd.DataFrame) -> None:
    """Mẫu giữ thông tin bổ sung và gắn đúng cờ KSI cùng thứ tự nhóm."""
    mau = PhanTichDoTuoi().chuan_bi_du_lieu(df_mau)

    assert len(mau) == len(df_mau)
    assert mau["is_ksi"].eq(df_mau["casualty_severity"].isin([1, 2])).all()
    assert mau["nhom_tuoi"].notna().all()
    assert mau["casualty_injury_based"].equals(df_mau["casualty_injury_based"])
    assert mau["nhom_tuoi"].cat.categories.tolist() == [
        "0–15", "16–25", "26–45", "46–65", "66+"
    ]


@pytest.mark.parametrize("cot, gia_tri", [
    ("age_of_casualty", 130),
    ("age_of_casualty", -1),
    ("age_of_casualty", pd.NA),
    ("age_of_casualty", 8.5),
    ("age_band_of_casualty", 11),
    ("age_band_of_casualty", 99),
    ("casualty_severity", 9),
    ("collision_year", 2020),
    ("collision_year", 2026),
])
def test_loai_du_lieu_khong_hop_le(df_mau: pd.DataFrame, cot: str, gia_tri: object) -> None:
    """Một quan sát sai tiêu chí chỉ bị loại khỏi mẫu phân tích."""
    them = df_mau.iloc[[0]].copy()
    them["collision_index"] = "INVALID"
    them[cot] = gia_tri

    mau = PhanTichDoTuoi().chuan_bi_du_lieu(
        pd.concat([df_mau, them], ignore_index=True)
    )

    assert len(mau) == len(df_mau)
    assert "INVALID" not in mau["collision_index"].values


def test_thieu_cot_va_khoa_khong_hop_le(df_mau: pd.DataFrame) -> None:
    """Thiếu cột, khóa trùng và khóa thiếu đều gây DuLieuError."""
    with pytest.raises(DuLieuError):
        PhanTichDoTuoi().chuan_bi_du_lieu(df_mau.drop(columns="speed_limit"))

    trung = pd.concat([df_mau, df_mau.iloc[[0]]], ignore_index=True)
    with pytest.raises(DuLieuError):
        PhanTichDoTuoi().chuan_bi_du_lieu(trung)

    thieu = df_mau.copy()
    thieu.loc[0, "collision_index"] = pd.NA
    with pytest.raises(DuLieuError):
        PhanTichDoTuoi().chuan_bi_du_lieu(thieu)


def test_phan_tich_bang_rong(df_mau: pd.DataFrame) -> None:
    """Bảng có đủ cột nhưng không có dòng phải báo lỗi ngay từ bước chuẩn bị."""
    with pytest.raises(DuLieuError, match="rỗng"):
        PhanTichDoTuoi().phan_tich(df_mau.iloc[:0])


def test_nhom_vang_trong_toan_mau(df_mau: pd.DataFrame) -> None:
    """Giữ cột cho mọi nhóm dù mẫu chỉ có người ở một nhóm tuổi."""
    pt = PhanTichDoTuoi()
    df = df_mau.iloc[:1].assign(casualty_severity=2)
    mau = pt.chuan_bi_du_lieu(df)
    chi_tiet, gop = pt.tinh_ksi_theo_nhom_tuoi(mau)
    boi_canh = pt.tinh_ksi_cung_boi_canh(mau)
    assert chi_tiet.loc["6–10", "so_thuong_tich_nghiem_trong"] == 1
    assert gop.loc["0–15", "ty_le_ksi_pct"] == 100
    assert gop.loc["66+", "so_nan_nhan"] == 0
    assert pd.isna(gop.loc["66+", "ty_le_ksi_pct"])
    assert boi_canh["so_nan_nhan"]["66+"].eq(0).all()
    assert boi_canh["ty_le_ksi_pct"]["66+"].isna().all()


def test_quy_trinh_chinh_doc_lap(df_mau: pd.DataFrame, monkeypatch: pytest.MonkeyPatch) -> None:
    """Phân tích chính chạy độc lập với bootstrap và giữ nguyên bảng đầu vào."""
    def cam_bootstrap(*args: object, **kwargs: object) -> None:
        pytest.fail("Quy trình chính đã gọi bootstrap")

    monkeypatch.setattr(PhanTichDoTuoi, "bootstrap", cam_bootstrap)
    goc = df_mau.copy(deep=True)
    kq = PhanTichDoTuoi().phan_tich(df_mau, nguong_chinh=2)

    pd.testing.assert_frame_equal(df_mau, goc)
    assert "bang_bootstrap" not in kq and "so_lan_bootstrap_hop_le" not in kq
    assert not any(cot.startswith("ci_") for cot in kq["bang_ket_qua_chinh"])


def test_bang_thong_ke_va_chuan_hoa(df_mau: pd.DataFrame) -> None:
    """Đối chiếu tỷ lệ, trọng số hai tầng và chênh lệch với kết quả tính tay."""
    kq = PhanTichDoTuoi().phan_tich(df_mau, nguong_chinh=2)

    for ten in ["bang_11_nhom", "bang_5_nhom"]:
        assert kq[ten]["so_nan_nhan"].sum() == len(df_mau)
        assert kq[ten]["so_ksi"].sum() == df_mau["casualty_severity"].isin([1, 2]).sum()
    assert kq["bang_11_nhom"].loc["0–5", "so_nan_nhan"] == 0
    assert pd.isna(kq["bang_11_nhom"].loc["0–5", "ty_le_ksi_pct"])
    assert kq["bang_5_nhom"].loc["0–15", "ty_le_ksi_pct"] == pytest.approx(100 * 16 / 24)
    assert kq["so_tang_giu"] == 2
    assert kq["so_nan_nhan_giu"] == len(kq["df_chuan_hoa"]) == len(df_mau)
    trong_so = kq["bang_trong_so_chinh"]["trong_so"]
    assert trong_so.loc[(1, 30, 2023)] == pytest.approx(40 / 92)
    assert trong_so.loc[(2, 60, 2024)] == pytest.approx(52 / 92)

    ty_le = kq["bang_ty_le_ksi_boi_canh"]
    assert ty_le.loc[(1, 30, 2023), "0–15"] == 0
    assert ty_le.loc[(2, 60, 2024), "0–15"] == 100
    bang = kq["bang_ket_qua_chinh"]
    assert bang.loc["66+", "ty_le_ksi_chuan_hoa_pct"] == pytest.approx(100 * 40 / 92)
    delta_tho = 100 * 16 / 24 - 50
    delta_chuan = 100 * 52 / 92 - 50
    assert bang.loc["0–15", "delta_tho_pp"] == pytest.approx(delta_tho)
    assert bang.loc["0–15", "delta_chuan_hoa_pp"] == pytest.approx(delta_chuan)
    thay_doi_do_lon = abs(delta_chuan) - abs(delta_tho)
    assert bang.loc["0–15", "thay_doi_do_lon_pp"] == pytest.approx(thay_doi_do_lon)
    assert bang.loc["26–45", "delta_chuan_hoa_pp"] == 0


@pytest.mark.parametrize("cot, gia_tri", [
    ("speed_limit", -1), ("speed_limit", 99), ("speed_limit", float("inf")),
    ("speed_limit", 31), ("casualty_class", 0), ("casualty_class", 2.5),
])
def test_ma_ngoai_mien_chi_loai_khoi_phan_tang(df_mau, cot, gia_tri):
    df = df_mau.copy()
    df[cot] = df[cot].astype(float)
    df.loc[df.index[0], cot] = gia_tri
    kq = PhanTichDoTuoi().phan_tich(df, nguong_chinh=2)
    assert len(kq["df_mau"]) == len(df)
    assert pd.isna(kq["df_mau"].iloc[0][cot])
    assert kq["bang_n"].to_numpy().sum() == len(df) - 1
    assert kq["so_nan_nhan_giu"] == len(df) - 1


def test_mien_khac_nhau_cua_cung_ma(df_mau, cau_hinh_mau):
    df = df_mau.assign(police_force=99)
    df.loc[df.index[0], "police_force"] = 100
    mau = PhanTichDoTuoi(cau_hinh_mau).chuan_bi_du_lieu(df)
    assert mau.police_force.isna().sum() == 1
    assert mau.police_force.eq(99).sum() == len(df) - 1


def test_mau_chung_va_o_trong(df_mau: pd.DataFrame) -> None:
    """Phân biệt ô vắng, tỷ lệ 0% và quan sát thiếu bối cảnh khi chuẩn hóa."""
    thieu_tang = (df_mau["casualty_class"] == 2) & (df_mau["age_of_casualty"] == 8)
    df = df_mau.loc[~thieu_tang].copy()
    df.loc[df.index[0], "speed_limit"] = pd.NA

    kq = PhanTichDoTuoi().phan_tich(df, nguong_chinh=2)
    assert len(kq["df_mau"]) == len(df)
    assert kq["bang_n"].loc[(2, 60, 2024), "0–15"] == 0
    assert pd.isna(kq["bang_ty_le_ksi_boi_canh"].loc[(2, 60, 2024), "0–15"])
    assert kq["so_tang_giu"] == 1
    assert kq["so_nan_nhan_giu"] == 39
    assert kq["ty_le_giu_mau_pct"] == pytest.approx(100 * 39 / len(df))
    bang = kq["bang_ket_qua_chinh"]
    assert bang.loc["66+", "ty_le_ksi_tho_toan_mau_pct"] == pytest.approx(100 * 8 / 24)
    assert bang.loc["66+", "ty_le_ksi_tho_cung_mau_pct"] == 100
    pd.testing.assert_series_equal(
        bang["delta_tho_pp"], bang["delta_chuan_hoa_pp"], check_names=False,
    )


def test_do_nhay_nguong(df_mau: pd.DataFrame) -> None:
    """Các tầng chỉ được giữ nếu mọi nhóm đạt ngưỡng đang xét."""
    kq = PhanTichDoTuoi().phan_tich(df_mau, nguong_chinh=2, nguong_nhay_cam=(1, 5, 10))
    bang = kq["bang_nhay_cam_tong_quan"].set_index("nguong_n")
    assert bang["so_tang_giu"].to_dict() == {1: 2, 5: 1, 10: 0, 2: 2}
    assert set(kq["bang_nhay_cam_theo_tuoi"]["nguong_n"]) == {1, 2, 5}


def test_khong_du_du_lieu(df_mau: pd.DataFrame) -> None:
    """Phân biệt mẫu rỗng, thiếu toàn bộ bối cảnh và thiếu tầng đạt ngưỡng."""
    pt = PhanTichDoTuoi()
    with pytest.raises(DuLieuError, match="Không có nạn nhân"):
        pt.phan_tich(df_mau.assign(age_of_casualty=-1))
    with pytest.raises(DuLieuError, match="đủ thông tin bối cảnh"):
        pt.phan_tich(df_mau.assign(speed_limit=pd.NA))
    with pytest.raises(DuLieuError, match="n=100"):
        pt.phan_tich(df_mau, nguong_chinh=100)


def test_phan_tich_doc_yaml(df_mau: pd.DataFrame, cau_hinh_mau: CauHinh) -> None:
    """Tất cả các bước dùng cùng mã thương tích, mã KSI, năm và bối cảnh từ YAML."""
    df = df_mau.replace({"casualty_severity": {1: 7}})
    df.loc[df.index[0], "collision_year"] = 2022
    pt = PhanTichDoTuoi(cau_hinh_mau)
    kq = pt.phan_tich(df)
    bang = kq["bang_ket_qua_chinh"]
    assert len(kq["df_mau"]) == len(df) - 1
    assert kq["bang_n"].index.names == ["casualty_class", "speed_limit", "police_force"]
    for cot in ["so_ksi", "so_thuong_tich_nghiem_trong"]:
        assert kq["bang_11_nhom"][cot].sum() == df["casualty_severity"].eq(7).sum()
    assert kq["bang_11_nhom"]["so_tu_vong"].sum() == 0
    assert kq["so_tang_giu"] == 2
    assert kq["bang_nhay_cam_tong_quan"]["nguong_n"].tolist() == [1, 5, 10, 2]
    assert bang.loc["16–25", "delta_tho_pp"] == 0
    assert bang.loc["16–25", "delta_chuan_hoa_pp"] == 0

    kq_khac = pt.phan_tich(df, nguong_chinh=5, nguong_nhay_cam=(5,))
    assert kq_khac["so_tang_giu"] == 1
    assert kq_khac["bang_nhay_cam_tong_quan"]["nguong_n"].tolist() == [5]


def test_bootstrap_rieng_va_ham_cu(df_mau: pd.DataFrame, cau_hinh_mau: CauHinh) -> None:
    """Bootstrap gọi riêng tái lập được kết quả và notebook vẫn nhận đủ các bảng."""
    df = df_mau.replace({"casualty_severity": {1: 7}})
    pt = PhanTichDoTuoi(cau_hinh_mau)
    chinh = pt.phan_tich(df)
    ci, so_lan = pt.bootstrap(chinh)
    day_du = phan_tich_do_tuoi(df, so_lan_bootstrap=20, random_state=42, cau_hinh=cau_hinh_mau)
    assert day_du["so_lan_bootstrap_hop_le"] == so_lan == 20
    pd.testing.assert_frame_equal(ci, day_du["bang_bootstrap"])
    pd.testing.assert_frame_equal(chuan_bi_mau_do_tuoi(df, cau_hinh=cau_hinh_mau), chinh["df_mau"])
    assert "bang_bootstrap" not in chinh
    for cot in chinh:
        if isinstance(chinh[cot], pd.DataFrame):
            pd.testing.assert_frame_equal(chinh[cot], day_du[cot])
        else:
            assert chinh[cot] == day_du[cot]
    for duoi, tren in [
        ("ci_95_duoi_pct", "ci_95_tren_pct"),
        ("ci_delta_duoi_pp", "ci_delta_tren_pp"),
        ("ci_thay_doi_duoi_pp", "ci_thay_doi_tren_pp"),
    ]:
        assert ci[duoi].le(ci[tren]).all()
    assert ci["ci_95_duoi_pct"].between(0, 100).all()
    assert ci["ci_95_tren_pct"].between(0, 100).all()
    assert pt.bootstrap(chinh, so_lan_bootstrap=5)[1] == 5


def test_bootstrap_thieu_nhom_van_co_ket_qua_chinh(df_mau: pd.DataFrame) -> None:
    """Khi mẫu lặp mất một nhóm tuổi, bảng so sánh chính vẫn dùng được."""
    df = df_mau.drop_duplicates("age_band_of_casualty").copy()
    df["collision_index"] = df["age_band_of_casualty"].astype(str)
    pt = PhanTichDoTuoi()
    kq = pt.phan_tich(df, nguong_chinh=1)
    with pytest.raises(DuLieuError, match="Bootstrap hợp lệ"):
        pt.bootstrap(kq, so_lan_bootstrap=1, random_state=42)
    assert kq["so_nan_nhan_giu"] == 5
    assert kq["bang_ket_qua_chinh"]["ty_le_ksi_chuan_hoa_pct"].notna().all()


@pytest.mark.parametrize("kwargs", [
    {"nguong_chinh": 0}, {"nguong_chinh": True},
    {"nguong_nhay_cam": (1, 0, 5)}, {"nguong_nhay_cam": []},
])
def test_nguong_khong_hop_le(df_mau: pd.DataFrame, kwargs: dict) -> None:
    """Ngưỡng không hợp lệ gây ngoại lệ dữ liệu của dự án."""
    with pytest.raises(DuLieuError, match=next(iter(kwargs))):
        PhanTichDoTuoi().phan_tich(df_mau, **kwargs)


@pytest.mark.parametrize("kwargs", [
    {"so_lan_bootstrap": 0}, {"so_lan_bootstrap": 1.5},
    {"random_state": -1}, {"random_state": True},
])
def test_tham_so_bootstrap_khong_hop_le(df_mau: pd.DataFrame, kwargs: dict) -> None:
    """Chỉ bước bootstrap cần kiểm tra số lần lặp và hạt giống ngẫu nhiên."""
    pt = PhanTichDoTuoi()
    kq = pt.phan_tich(df_mau, nguong_chinh=2)
    with pytest.raises(DuLieuError, match=next(iter(kwargs))):
        pt.bootstrap(kq, **kwargs)
