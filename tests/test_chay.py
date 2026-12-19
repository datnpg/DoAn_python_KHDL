"""Kiem thu CLI bang du lieu CSV nho, khong can Internet hay du lieu that."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

import pandas as pd
import pytest
import yaml


GOC = Path(__file__).resolve().parents[1]
GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do")


@pytest.fixture
def du_an(tmp_path):
    """Tao ban sao du an doc lap va ba bang mau du ca 3 huong phan tich."""
    shutil.copytree(GOC / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(GOC / "chay.py", tmp_path / "chay.py")
    cfg = yaml.safe_load((GOC / "cau_hinh.yaml").read_text(encoding="utf-8"))
    cfg["do_an"]["nhom"] = "01"
    cfg["phan_tich"]["so_mau_toi_thieu"] = 2
    cfg["phan_tich"]["nguong_do_nhay"] = [1, 2, 100]
    cfg["phan_tich"]["vi_tri_ngoi"]["so_lan_bootstrap"] = 10
    cfg["phan_tich"]["tuoi_phuong_tien"]["so_lan_bootstrap"] = 50
    cfg["phan_tich"]["tuoi_nan_nhan"].update(
        nguong_chinh=2, nguong_do_nhay=[1, 2, 100], so_lan_bootstrap=10
    )
    cfg["bieu_do"]["dpi"] = 60
    # Kiem tra ca CSV dung dau cham phay va cau hinh tuy chinh.
    cfg["csv"]["sep"] = ";"
    (tmp_path / "mau.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    (tmp_path / "cau_hinh.yaml").write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")

    collisions, vehicles, casualties = [], [], []
    for tuoi, ma in [(10, 2), (20, 4), (30, 6), (50, 8), (70, 10)]:
        for tuoi_xe in (3, 8, 15):
            for ghe in (1, 2):
                for lap in range(4):
                    i = len(collisions) + 1
                    ma_vu = f"202401{i:07d}"
                    severity = 2 if lap < ghe else 3
                    collisions.append(dict(
                        collision_index=ma_vu, collision_ref_no=f"{i:06d}",
                        collision_severity=severity, collision_year=2024,
                        date="29/02/2024", time="07:05", day_of_week=5,
                        road_type=6, speed_limit=30, light_conditions=1,
                        weather_conditions=1, road_surface_conditions=1,
                        urban_or_rural_area=1, number_of_vehicles=1, number_of_casualties=1,
                        collision_injury_based=1, police_force=1, first_road_class=3,
                    ))
                    vehicles.append(dict(
                        collision_index=ma_vu, vehicle_reference=1,
                        age_of_vehicle=tuoi_xe, vehicle_type=9, first_point_of_impact=1,
                        age_of_driver=-1 if lap == 0 else 40, collision_year=2024,
                    ))
                    casualties.append(dict(
                        collision_index=ma_vu, vehicle_reference=1, casualty_reference=1,
                        casualty_class=2, sex_of_casualty=1, age_of_casualty=tuoi,
                        age_band_of_casualty=ma, casualty_severity=severity,
                        casualty_type=9, car_passenger=ghe, bus_or_coach_passenger=0,
                        collision_year=2024, casualty_injury_based=1,
                    ))
    # Mot dong trung hoan toan va mot ma tuoi xe thieu.
    vehicles.append(vehicles[0].copy())
    vehicles[1]["age_of_vehicle"] = -1
    for ten, bang in zip(("collisions", "vehicles", "casualties"),
                         (collisions, vehicles, casualties)):
        tep = tmp_path / cfg["duong_dan"][ten]
        tep.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(bang).to_csv(tep, index=False, sep=";")
    return tmp_path


def chay(du_an, *args):
    """Goi CLI that va lay ma thoat, stdout, stderr."""
    return subprocess.run([sys.executable, str(du_an / "chay.py"), *args],
                          cwd=du_an.parent, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=120)


def thanh_cong(kq, *giai_doan):
    assert kq.returncode == 0, kq.stderr
    assert kq.stdout.splitlines() == [f"[xong] {ten}" for ten in giai_doan]


def doc_json(tep):
    def hang_so_sai(gia_tri):
        pytest.fail(f"{tep} chua hang so JSON khong hop le: {gia_tri}")

    return json.loads(tep.read_text(encoding="utf-8"), parse_constant=hang_so_sai)


def test_tat_ca_va_tung_giai_doan(du_an):
    """Chay mac dinh, chay tach roi doi chieu ket qua va anh."""
    thanh_cong(chay(du_an), *GIAI_DOAN)
    tep_tom_tat = du_an / "ket_qua/tom_tat.json"
    tep_chi_tiet = du_an / "ket_qua/chi_tiet.json"
    tom_tat = doc_json(tep_tom_tat)
    chi_tiet = doc_json(tep_chi_tiet)
    assert set(tom_tat) == {
        "nhom", "thanh_vien", "cau_hoi", "nguon_du_lieu",
        "so_dong_tho", "so_dong_sach", "thong_ke_lam_sach", "ket_qua",
        "hinh", "bang", "seed", "phien_ban_python", "thoi_gian_chay_giay",
    }
    assert tom_tat["nhom"] == "01"
    assert len(tom_tat["ket_qua"]) >= 3
    assert all(type(v) in (int, float, str) for v in tom_tat["ket_qua"].values())
    assert tom_tat["so_dong_tho"] == 361
    assert tom_tat["so_dong_sach"] == 360
    assert tom_tat["thong_ke_lam_sach"]["ban_ghi_trung"] == 1
    assert tom_tat["thong_ke_lam_sach"]["gia_tri_thieu"] > 0
    assert set(chi_tiet) == {"du_lieu", "ket_qua_phan_tich", "bootstrap", "trang_thai"}
    assert chi_tiet["trang_thai"] == "Thanh cong"
    assert chi_tiet["du_lieu"]["so_dong_bang_gop"] == 120
    phan_tich = doc_json(du_an / "data/interim/_chay/phan-tich.json")
    for khoa in ("du_lieu", "ket_qua_phan_tich", "bootstrap"):
        assert chi_tiet[khoa] == phan_tich[khoa]
    assert all(d["so_lan_thu"] == 50 for d in chi_tiet["bootstrap"]["tuoi_phuong_tien"])
    assert len(tom_tat["bang"]) == 23  # 22 bang phan tich + 1 bang lam sach
    assert len(tom_tat["hinh"]) == 9
    cac_bang = {
        "tuoi_phuong_tien": ["tong_the", "so_sanh", "phan_tang", "chat_luong", "do_nhay", "bootstrap"],
        "vi_tri_ngoi": ["tong_the", "so_sanh", "phan_tang", "chat_luong", "do_nhay", "bootstrap"],
        "tuoi_nan_nhan": ["bang_11_nhom", "bang_5_nhom", "bang_ket_qua_chinh",
                          "bang_trong_so_chinh", "bang_n", "bang_ksi", "bao_cao_mau",
                          "bang_nhay_cam_tong_quan", "bang_nhay_cam_theo_tuoi", "bang_bootstrap"],
    }
    assert set(tom_tat["bang"]) == {"ket_qua/bang/thong_ke_lam_sach.csv"} | {
        f"ket_qua/bang/{nhom}/{nhom}_{ten}.csv" for nhom, bang in cac_bang.items() for ten in bang
    }
    assert set(tom_tat["hinh"]) == {
        tep.relative_to(du_an).as_posix() for tep in (du_an / "ket_qua/hinh").rglob("*.png")
    }
    san_pham = {}
    for ten in tom_tat["bang"] + tom_tat["hinh"]:
        assert not Path(ten).is_absolute()
        assert (du_an / ten).stat().st_size > 0
        san_pham[ten] = (du_an / ten).read_bytes()

    # Xoa moi san pham sinh ra, chay lai tung giai doan voi YAML tuy chinh.
    for ten in ("data/interim", "data/processed", "ket_qua"):
        shutil.rmtree(du_an / ten)
    for ten in GIAI_DOAN[:-1]:
        thanh_cong(chay(du_an, "--giai-doan", ten, "--cau-hinh", "mau.yaml"), ten)
    # Bieu do phai chay rieng ngay ca khi bang gop va raw khong con san.
    shutil.rmtree(du_an / "data/raw")
    shutil.rmtree(du_an / "data/processed")
    thanh_cong(chay(du_an, "--giai-doan", "bieu-do", "--cau-hinh", "mau.yaml"), "bieu-do")
    assert doc_json(tep_chi_tiet) == chi_tiet
    for ten, noi_dung in san_pham.items():
        assert (du_an / ten).read_bytes() == noi_dung, ten
    tom_tat_moi = doc_json(tep_tom_tat)
    assert {k: v for k, v in tom_tat_moi.items() if k != "thoi_gian_chay_giay"} == {
        k: v for k, v in tom_tat.items() if k != "thoi_gian_chay_giay"
    }

    # Loi khi ghi tep cuoi khong duoc de lai bao cao thanh cong cua lan truoc.
    tep_chi_tiet.with_suffix(".tmp").mkdir()
    kq = chay(du_an, "--giai-doan", "bieu-do")
    assert kq.returncode != 0
    assert "chi_tiet.tmp" in kq.stderr
    assert "[xong]" not in kq.stdout
    assert not tep_tom_tat.exists() and not tep_chi_tiet.exists()


def test_giai_doan_sai(du_an):
    kq = chay(du_an, "--giai-doan", "sai")
    assert kq.returncode != 0
    assert "invalid choice" in kq.stderr
    assert "Traceback" not in kq.stderr


def test_thieu_tep(du_an):
    thu_muc = du_an / "ket_qua"
    thu_muc.mkdir()
    for ten in ("tom_tat.json", "chi_tiet.json"):
        (thu_muc / ten).write_text("{}", encoding="utf-8")
    tep = next((du_an / "data/raw").glob("*collision*"))
    tep.unlink()
    kq = chay(du_an, "--giai-doan", "nap")
    assert kq.returncode != 0
    assert tep.name in kq.stderr
    assert "[xong]" not in kq.stdout
    assert "Traceback" not in kq.stderr
    assert "Traceback" in (du_an / "ket_qua/nhat_ky.log").read_text(encoding="utf-8")
    assert not (thu_muc / "tom_tat.json").exists()
    assert not (thu_muc / "chi_tiet.json").exists()


def test_thieu_cot(du_an):
    tep = next((du_an / "data/raw").glob("*collision*"))
    df = pd.read_csv(tep, sep=";").drop(columns="speed_limit")
    df.to_csv(tep, sep=";", index=False)
    kq = chay(du_an, "--giai-doan", "nap")
    assert kq.returncode != 0
    assert tep.name in kq.stderr and "speed_limit" in kq.stderr
    assert "Traceback" not in kq.stderr


@pytest.mark.parametrize("ten,chay_truoc", [
    ("lam-sach", "nap"), ("phan-tich", "lam-sach"), ("bieu-do", "phan-tich"),
])
def test_thieu_giai_doan_truoc(du_an, ten, chay_truoc):
    kq = chay(du_an, "--giai-doan", ten)
    assert kq.returncode != 0
    assert f"--giai-doan {chay_truoc}" in kq.stderr
    assert "Traceback" not in kq.stderr


def test_cau_hinh_khong_ton_tai(du_an):
    kq = chay(du_an, "--cau-hinh", "khong_co.yaml")
    assert kq.returncode != 0
    assert "khong_co.yaml" in kq.stderr
    assert "Traceback" not in kq.stderr


def test_doi_seed_khi_ve_lai(du_an):
    """Không ghi seed mới cho các ước lượng Bootstrap cũ."""
    p = du_an / "mau.yaml"
    cfg = yaml.safe_load(p.read_text(encoding="utf-8"))
    cfg["phan_tich"]["vi_tri_ngoi"]["ma_vi_tri"] = {1: "Trước", 2: "Sau"}
    p.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    thanh_cong(chay(du_an, "--cau-hinh", "mau.yaml"), *GIAI_DOAN)
    bang = du_an / "ket_qua/bang/tuoi_nan_nhan/tuoi_nan_nhan_bao_cao_mau.csv"
    ty_le = pd.read_csv(bang, sep=";")["ty_le_tren_mau_du_dieu_kien_pct"]
    assert pd.isna(ty_le.iloc[0]) and ty_le.iloc[1] == 100
    cfg["seed"] += 1
    p.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    loi = chay(du_an, "--giai-doan", "bieu-do", "--cau-hinh", "mau.yaml")
    assert loi.returncode != 0 and "Cau hinh da thay doi" in loi.stderr
    assert not (du_an / "ket_qua/tom_tat.json").exists()
