from pathlib import Path

import pandas as pd


def kiem_tra_tep(duong_dan: str | Path) -> Path:
    """Kiem tra duong dan va tep CSV dau vao."""
    duong_dan = Path(duong_dan)

    if not duong_dan.exists():
        raise FileNotFoundError(f"Duong dan khong ton tai: {duong_dan}")

    if not duong_dan.is_file():
        raise ValueError(f"Duong dan khong phai la tep: {duong_dan}")

    if duong_dan.suffix.lower() != ".csv":
        raise ValueError(f"Tep khong co dinh dang CSV: {duong_dan}")

    if duong_dan.stat().st_size == 0:
        raise ValueError(f"Tep CSV rong: {duong_dan}")

    return duong_dan


def kiem_tra_cot_bat_buoc(
    df: pd.DataFrame,
    *,
    cot_bat_buoc: list[str]
) -> None:
    """Kiem tra cac cot bat buoc trong DataFrame."""
    cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]

    if cot_thieu:
        raise ValueError(f"Thieu cac cot bat buoc: {cot_thieu}")


def doc_csv(
    duong_dan: str | Path,
    *,
    usecols: list[str],
    encoding: str = "utf-8",
    sep: str = ",",
    dtype: dict[str, str] | None = None
) -> pd.DataFrame:
    """Doc cac cot can thiet tu tep CSV."""
    duong_dan = kiem_tra_tep(duong_dan)

    if not isinstance(usecols, list):
        raise TypeError("usecols phai la list")

    if not usecols:
        raise ValueError("Danh sach cot khong duoc rong")

    if not all(isinstance(cot, str) for cot in usecols):
        raise TypeError("Ten cot phai la chuoi")

    # Chi doc tieu de de kiem tra cot bat buoc
    df_header = pd.read_csv(
        duong_dan,
        encoding=encoding,
        sep=sep,
        nrows=0
    )
    kiem_tra_cot_bat_buoc(df_header, cot_bat_buoc=usecols)

    # Doc du lieu, bao toan kieu cot duoc chi dinh
    return pd.read_csv(
        duong_dan,
        usecols=usecols,
        encoding=encoding,
        sep=sep,
        dtype=dtype,
        low_memory=False
    )


def nap_vehicle(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu phuong tien."""
    cot_can_thiet = [
        "collision_index",
        "vehicle_reference",
        "age_of_vehicle",
        "vehicle_type",
        "first_point_of_impact",
        "age_of_driver",
        "collision_year"
    ]
    return doc_csv(
        duong_dan,
        usecols=cot_can_thiet,
        dtype={"collision_index": "string"}
    )


def nap_collision(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu vu tai nan."""

    cot_can_thiet = [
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

    return doc_csv(
        duong_dan,
        usecols=cot_can_thiet,
        dtype={"collision_index": "string",
               "collision_ref_no": "string"}
    )


def nap_casualty(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu nan nhan."""

    cot_can_thiet = [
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

    return doc_csv(
        duong_dan,
        usecols=cot_can_thiet,
        dtype={"collision_index": "string"}
    )


def luu_csv(
    df: pd.DataFrame,
    duong_dan: str | Path,
    *,
    encoding: str = "utf-8",
    sep: str = ",",
    index: bool = False,
    ghi_de: bool = False
) -> None:
    """Luu DataFrame thanh CSV, mac dinh khong ghi de."""
    duong_dan = Path(duong_dan)

    if duong_dan.suffix.lower() != ".csv":
        raise ValueError(f"Tep phai co dinh dang CSV: {duong_dan}")

    if duong_dan.exists() and not ghi_de:
        raise FileExistsError(f"Tep da ton tai: {duong_dan}")

    duong_dan.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        duong_dan,
        encoding=encoding,
        sep=sep,
        index=index,
        mode="w" if ghi_de else "x"
    )
