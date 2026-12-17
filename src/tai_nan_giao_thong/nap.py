from pathlib import Path
from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError

import pandas as pd


def kiem_tra_tep(duong_dan: str | Path) -> Path:
    """Kiem tra duong dan va tep CSV dau vao."""
    duong_dan = Path(duong_dan)

    if not duong_dan.exists():
        raise DuLieuError(f"Duong dan khong ton tai: {duong_dan}")

    if not duong_dan.is_file():
        raise DuLieuError(f"Duong dan khong phai la tep: {duong_dan}")

    if duong_dan.suffix.lower() != ".csv":
        raise DuLieuError(f"Tep khong co dinh dang CSV: {duong_dan}")

    if duong_dan.stat().st_size == 0:
        raise DuLieuError(f"Tep CSV rong: {duong_dan}")

    return duong_dan


def kiem_tra_cot_bat_buoc(
    df: pd.DataFrame,
    *,
    cot_bat_buoc: list[str]
) -> None:
    """Kiem tra cac cot bat buoc trong DataFrame."""
    cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]

    if cot_thieu:
        raise DuLieuError(f"Thieu cac cot bat buoc: {cot_thieu}")


def doc_csv(
    duong_dan: str | Path,
    *,
    usecols: list[str],
    encoding: str = "utf-8",
    sep: str = ",",
    dtype: dict[str, str] | None = None
) -> pd.DataFrame:
    """Doc cac cot can thiet tu tep CSV.

    Tham so:
        duong_dan: Tep CSV dau vao.
        usecols: Danh sach ten cot can doc.
        encoding, sep, dtype: Bang ma, dau phan cach va kieu cot khi doc.
    Tra ve:
        DataFrame gom cac cot duoc chon.
    Ngoai le:
        DuLieuError: Khi tep, cot hoac tham so doc khong hop le.
    """
    duong_dan = kiem_tra_tep(duong_dan)

    if not isinstance(usecols, list):
        raise DuLieuError("usecols phai la list")

    if not usecols:
        raise DuLieuError("usecols khong duoc rong")

    if not all(isinstance(cot, str) for cot in usecols):
        raise DuLieuError("Ten cot trong usecols phai la chuoi")

    try:
        df_header = pd.read_csv(duong_dan, encoding=encoding, sep=sep, nrows=0)
        kiem_tra_cot_bat_buoc(df_header, cot_bat_buoc=usecols)
        return pd.read_csv(
            duong_dan, usecols=usecols, encoding=encoding, sep=sep,
            dtype=dtype, low_memory=False,
        )
    except (OSError, ValueError, TypeError, DuLieuError) as loi:
        raise DuLieuError(f"Khong doc duoc tep {duong_dan}: {loi}") from loi


class BoNapDuLieu:
    """Nap du lieu CSV theo cau hinh chung cua do an."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Nhan doi tuong cau hinh de su dung khi nap du lieu.

        Tham so:
            cau_hinh: Doi tuong cau hinh da duoc kiem tra.
        """
        self._cau_hinh = cau_hinh

    def nap_bang(
        self,
        duong_dan: str | Path,
        ten_bang: str
    ) -> pd.DataFrame:
        """Nap bang CSV da biet loai.

        Tham so:
            duong_dan: Duong dan tep CSV.
            ten_bang: collisions, vehicles hoac casualties.

        Tra ve:
            DataFrame gom cac cot trong cau hinh.

        Ngoai le:
            DuLieuError: Khi ten bang, tep CSV hoac cot khong hop le.
        """
        return doc_csv(
            duong_dan,
            usecols=self._cau_hinh.lay(
                f"nap.{ten_bang}.cot"
            ),
            dtype=self._cau_hinh.lay(
                f"nap.{ten_bang}.dtype"
            ),
            encoding=self._cau_hinh.lay("csv.encoding"),
            sep=self._cau_hinh.lay("csv.sep")
        )

    def nap_tu_dong(
        self,
        duong_dan: str | Path
    ) -> pd.DataFrame:
        """Nhan dien loai bang theo cac cot CSV va nap du lieu.

        Tham so:
            duong_dan: Duong dan tep CSV.

        Tra ve:
            DataFrame cua bang duoc nhan dien.

        Ngoai le:
            DuLieuError: Khi tep loi, thieu cot
                hoac loai bang khong ro rang.
        """
        try:
            tep = kiem_tra_tep(duong_dan)

            tieu_de = pd.read_csv(
                tep,
                encoding=self._cau_hinh.lay("csv.encoding"),
                sep=self._cau_hinh.lay("csv.sep"),
                nrows=0
            )

            cot_co = set(tieu_de.columns)

            cac_bang = [
                "collisions",
                "vehicles",
                "casualties"
            ]

            cot_thieu = {
                bang: sorted(
                    set(
                        self._cau_hinh.lay(f"nap.{bang}.cot")
                    ) - cot_co
                )
                for bang in cac_bang
            }

            phu_hop = [
                bang for bang in cac_bang
                if not cot_thieu[bang]
            ]

            if not phu_hop:
                raise DuLieuError(
                    f"Khong nhan dien duoc bang {tep}: "
                    f"thieu cot {cot_thieu}"
                )

            if len(phu_hop) != 1:
                raise DuLieuError(
                    f"Tep {tep} phu hop nhieu loai bang: "
                    f"{phu_hop}"
                )

            df = self.nap_bang(tep, phu_hop[0])
            if df.empty:
                raise DuLieuError(f"Tep CSV khong co ban ghi: {tep}")
            return df

        except (OSError, ValueError, TypeError) as loi:
            raise DuLieuError(
                f"Khong nap duoc tep {duong_dan}: {loi}"
            ) from loi


def nap_vehicle(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu phuong tien."""
    return BoNapDuLieu(CauHinh()).nap_bang(
        duong_dan, "vehicles"
    )


def nap_collision(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu vu tai nan."""
    return BoNapDuLieu(CauHinh()).nap_bang(
        duong_dan, "collisions"
    )


def nap_casualty(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu nan nhan."""
    return BoNapDuLieu(CauHinh()).nap_bang(
        duong_dan, "casualties"
    )


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Tu dong nhan dien va nap du lieu tu tep CSV.

    Tham so:
        duong_dan: Duong dan tep CSV dau vao.

    Tra ve:
        DataFrame gom cac cot can thiet theo cau hinh.

    Ngoai le:
        DuLieuError: Khi khong doc hoac nhan dien duoc bang.
    """
    return BoNapDuLieu(CauHinh()).nap_tu_dong(duong_dan)


def luu_csv(
    df: pd.DataFrame,
    duong_dan: str | Path,
    *,
    encoding: str = "utf-8",
    sep: str = ",",
    index: bool = False,
    ghi_de: bool = False
) -> None:
    """Luu DataFrame thanh CSV, mac dinh khong ghi de.

    Tham so:
        df, duong_dan: Bang can luu va tep dich.
        encoding, sep, index: Bang ma, dau phan cach va tuy chon ghi chi muc.
        ghi_de: Cho phep thay noi dung tep cu.
    Tra ve:
        None.
    Ngoai le:
        DuLieuError: Khi duong dan sai, tep da ton tai ma chua cho
            ghi de, hoac khong ghi duoc CSV.
    """
    duong_dan = Path(duong_dan)

    if duong_dan.suffix.lower() != ".csv":
        raise DuLieuError(f"Tep phai co dinh dang CSV: {duong_dan}")

    if duong_dan.exists() and not ghi_de:
        raise DuLieuError(f"Tep da ton tai: {duong_dan}")

    try:
        duong_dan.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(
            duong_dan, encoding=encoding, sep=sep, index=index,
            mode="w" if ghi_de else "x",
        )
    except (OSError, ValueError, TypeError) as loi:
        raise DuLieuError(f"Khong ghi duoc tep {duong_dan}: {loi}") from loi
