
"""Doc, kiem tra va cung cap cau hinh chung cua do an."""

from copy import deepcopy
from pathlib import Path, PureWindowsPath
from typing import Any

import yaml

from .lop_co_so import DuLieuError


class CauHinh:
    """Quan ly cau hinh chung duoc doc tu tep YAML."""

    def __init__(
        self,
        duong_dan: str | Path = "cau_hinh.yaml"
    ) -> None:
        """Doc tep YAML va kiem tra cac gia tri cau hinh.

        Tham so:
            duong_dan: Duong dan den tep cau hinh.

        Tra ve:
            None.

        Ngoai le:
            DuLieuError: Khi tep hoac cau hinh khong hop le.
        """
        self._thu_muc_goc = Path(__file__).resolve().parents[2]
        self._tep = self._thu_muc_goc / duong_dan

        try:
            with self._tep.open("r", encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)

        except (OSError, UnicodeError, yaml.YAMLError) as loi:
            raise DuLieuError(
                f"Khong doc duoc cau hinh {self._tep}: {loi}"
            ) from loi

        if not isinstance(du_lieu, dict):
            raise DuLieuError(
                "Cau hinh phai la mot tu dien YAML"
            )

        self._du_lieu = du_lieu
        self._kiem_tra()

    def lay(self, khoa: str) -> Any:
        """Lay gia tri cau hinh theo khoa, ho tro khoa long nhau.

        Tham so:
            khoa: Vi du 'phan_tich.so_mau_toi_thieu'.

        Tra ve:
            Ban sao cua gia tri tuong ung.

        Ngoai le:
            DuLieuError: Khi khong tim thay khoa.
        """
        gia_tri = self._du_lieu

        for phan in khoa.split("."):
            if not isinstance(gia_tri, dict) or phan not in gia_tri:
                raise DuLieuError(
                    f"Thieu khoa cau hinh: {khoa}"
                )

            gia_tri = gia_tri[phan]

        return deepcopy(gia_tri)

    def duong_dan(self, ten: str) -> Path:
        """Chuyen duong dan cau hinh thanh doi tuong Path.

        Tham so:
            ten: Ten khoa trong muc duong_dan.

        Tra ve:
            Duong dan tinh tu thu muc goc cua du an.

        Ngoai le:
            DuLieuError: Khi duong dan khong hop le.
        """
        gia_tri = self.lay(f"duong_dan.{ten}")

        if not isinstance(gia_tri, str) or not gia_tri.strip():
            raise DuLieuError(
                f"Duong dan khong hop le: {ten}"
            )

        path = Path(gia_tri)

        if path.is_absolute() or PureWindowsPath(gia_tri).drive:
            raise DuLieuError(
                f"Duong dan phai tuong doi: {ten}"
            )

        ket_qua = (self._thu_muc_goc / path).resolve()

        if not ket_qua.is_relative_to(self._thu_muc_goc):
            raise DuLieuError(
                f"Duong dan nam ngoai du an: {ten}"
            )

        return ket_qua

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed da duoc kiem tra."""
        return self.lay("seed")

    def _kiem_tra(self) -> None:
        """Kiem tra cac muc va tham so cau hinh quan trong."""

        # 1. Kiem tra cac muc cau hinh
        cac_muc = [
            "duong_dan",
            "csv",
            "nap",
            "lam_sach",
            "ghep_bang",
            "phan_tich",
            "bieu_do",
            "nhat_ky"
        ]

        for muc in cac_muc:
            if not isinstance(self.lay(muc), dict):
                raise DuLieuError(
                    f"Muc {muc} phai la tu dien"
                )

        # 2. Kiem tra cac duong dan
        cac_duong_dan = [
            "raw", "external", "interim", "processed",
            "collisions", "vehicles", "casualties",
            "bang_gop", "ket_qua", "bang", "hinh",
            "bao_cao_chat_luong", "tom_tat", "nhat_ky"
        ]

        for ten in cac_duong_dan:
            self.duong_dan(ten)

        # 3. Kiem tra seed
        if type(self.seed) is not int or self.seed < 0:
            raise DuLieuError(
                "seed phai la so nguyen khong am"
            )

        # 4. Kiem tra nguong phan tich
        nguong = self.lay("phan_tich.so_mau_toi_thieu")

        if type(nguong) is not int or nguong <= 0:
            raise DuLieuError(
                "so_mau_toi_thieu phai la so nguyen duong"
            )

        # 5. Kiem tra khoang nam nghien cuu
        nam_dau = self.lay("phan_tich.nam_bat_dau")
        nam_cuoi = self.lay("phan_tich.nam_ket_thuc")

        if type(nam_dau) is not int or type(nam_cuoi) is not int:
            raise DuLieuError("Nam phai la so nguyen")

        if nam_dau > nam_cuoi:
            raise DuLieuError(
                "nam_bat_dau khong duoc lon hon nam_ket_thuc"
            )

        # 6. Kiem tra danh sach cot cua ba bang
        for bang in ["collisions", "vehicles", "casualties"]:

            cot_nap = self.lay(f"nap.{bang}.cot")

            if (
                not isinstance(cot_nap, list)
                or not cot_nap
                or not all(
                    isinstance(cot, str) and cot.strip()
                    for cot in cot_nap
                )
                or len(cot_nap) != len(set(cot_nap))
            ):
                raise DuLieuError(
                    f"Danh sach cot nap khong hop le: {bang}"
                )

            for muc in ["khoa", "cot_bat_buoc", "cot_phan_tich"]:
                cot = self.lay(f"lam_sach.{bang}.{muc}")

                if (
                    not isinstance(cot, list)
                    or not cot
                    or not all(isinstance(x, str) for x in cot)
                    or not set(cot).issubset(cot_nap)
                ):
                    raise DuLieuError(
                        f"Danh sach {muc} khong hop le: {bang}"
                    )

        # 7. Kiem tra tham so ghep bang
        if self.lay("ghep_bang.how") not in ("left", "inner"):
            raise DuLieuError(
                "ghep_bang.how phai la left hoac inner"
            )

        if type(self.lay("ghep_bang.strict_keys")) is not bool:
            raise DuLieuError(
                "strict_keys phai la true hoac false"
            )

        # 8. Kiem tra cau hinh bieu do
        dpi = self.lay("bieu_do.dpi")

        if type(dpi) is not int or dpi <= 0:
            raise DuLieuError(
                "dpi phai la so nguyen duong"
            )
