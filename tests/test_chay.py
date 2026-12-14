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


def doc_tom_tat(du_an):
    return json.loads((du_an / "ket_qua/tom_tat.json").read_text(encoding="utf-8"))


def test_tat_ca_va_tung_giai_doan(du_an):
    """Chay mac dinh, chay tach roi doi chieu ket qua va anh."""
    thanh_cong(chay(du_an), *GIAI_DOAN)
    tom_tat = doc_tom_tat(du_an)
    assert set(tom_tat) >= {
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
    assert tom_tat["du_lieu"]["so_dong_bang_gop"] == 120
    assert len(tom_tat["bang"]) == 22  # 21 bang phan tich + 1 bang lam sach
    assert len(tom_tat["hinh"]) == 8
    for ten in tom_tat["bang"] + tom_tat["hinh"]:
        assert not Path(ten).is_absolute()
        assert (du_an / ten).stat().st_size > 0

    # Xoa moi san pham sinh ra, chay lai tung giai doan voi YAML tuy chinh.
    for ten in ("data/interim", "data/processed", "ket_qua"):
        shutil.rmtree(du_an / ten)
    for ten in GIAI_DOAN[:-1]:
        thanh_cong(chay(du_an, "--giai-doan", ten, "--cau-hinh", "mau.yaml"), ten)
    # Bieu do phai chay rieng ngay ca khi bang gop va raw khong con san.
    shutil.rmtree(du_an / "data/raw")
    shutil.rmtree(du_an / "data/processed")
    thanh_cong(chay(du_an, "--giai-doan", "bieu-do", "--cau-hinh", "mau.yaml"), "bieu-do")
    tom_tat_moi = doc_tom_tat(du_an)
    assert {k: v for k, v in tom_tat_moi.items() if k != "thoi_gian_chay_giay"} == {
        k: v for k, v in tom_tat.items() if k != "thoi_gian_chay_giay"
    }


def test_giai_doan_sai(du_an):
    kq = chay(du_an, "--giai-doan", "sai")
    assert kq.returncode != 0
    assert "invalid choice" in kq.stderr
    assert "Traceback" not in kq.stderr


def test_thieu_tep(du_an):
    tep = next((du_an / "data/raw").glob("*collision*"))
    tep.unlink()
    kq = chay(du_an, "--giai-doan", "nap")
    assert kq.returncode != 0
    assert tep.name in kq.stderr
    assert "[xong]" not in kq.stdout
    assert "Traceback" not in kq.stderr
    assert "Traceback" in (du_an / "ket_qua/nhat_ky.log").read_text(encoding="utf-8")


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
