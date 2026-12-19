"""Doc, kiem tra va cung cap cau hinh chung cua do an."""

import hashlib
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

    def __repr__(self) -> str:
        """Nhan dien tep cau hinh trong nhat ky ma khong lo thu muc.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Ten lop va ten tep YAML, khong kem noi dung cau hinh.

        Ngoai le:
            Khong chu dong phat sinh ngoai le.
        """
        return f"CauHinh(tep={self._tep.name!r})"

    def __getitem__(self, khoa: str) -> Any:
        """Truy xuat cau hinh bang dau ngoac vuong nhu khi goi lay().

        Tham so:
            khoa: Khoa don hoac cac khoa long nhau cach boi dau cham.

        Tra ve:
            Ban sao cua gia tri tuong ung.

        Ngoai le:
            DuLieuError: Khi khong tim thay khoa.
        """
        return self.lay(khoa)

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

    @staticmethod
    def _duong_dan_tuong_doi(ten: str, gia_tri: object) -> Path:
        """Kiem tra duong dan trong YAML truoc khi ghep voi thu muc goc.

        Tham so:
            ten: Ten khoa trong muc duong_dan.
            gia_tri: Gia tri doc tu YAML.

        Tra ve:
            Duong dan tuong doi dang Path.

        Ngoai le:
            DuLieuError: Khi gia tri khong phai chuoi, rong,
                la duong dan tuyet doi hoac co ten o dia.
        """
        if not isinstance(gia_tri, str) or not gia_tri.strip():
            raise DuLieuError(
                f"Duong dan khong hop le: {ten}"
            )

        path = Path(gia_tri)

        if path.is_absolute() or PureWindowsPath(gia_tri).drive:
            raise DuLieuError(
                f"Duong dan phai tuong doi: {ten}"
            )

        return path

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
        path = self._duong_dan_tuong_doi(ten, gia_tri)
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

    def ma_cau_hinh(self) -> str:
        """Nhận diện cấu hình đã đọc, bỏ qua chú thích và thứ tự khóa."""
        noi_dung = yaml.safe_dump(self._du_lieu, sort_keys=True)
        return hashlib.sha256(noi_dung.encode("utf-8")).hexdigest()

    def _kiem_tra_phan_tang(self) -> None:
        """Chỉ hỗ trợ các biến đã có quy tắc kiểm tra dữ liệu."""
        chung = {"vehicle_type", "age_band_of_casualty", "speed_limit", "collision_year"}
        for muc, hop_le in (("vi_tri_ngoi", chung),
                            ("tuoi_phuong_tien", chung | {"casualty_class"})):
            khoa = f"phan_tich.{muc}.cot_boi_canh"
            cot = self.lay(khoa)
            if (not isinstance(cot, list) or not cot
                    or any(not isinstance(x, str) or x not in hop_le for x in cot)
                    or len(set(cot)) != len(cot)):
                raise DuLieuError(f"{khoa} phai gom cac cot hop le, khong trung")
        ghe = self.lay("phan_tich.vi_tri_ngoi.ma_vi_tri")
        if (not isinstance(ghe, dict) or set(ghe) != {1, 2}
                or any(type(k) is not int for k in ghe)
                or any(not isinstance(v, str) or not v.strip() or v != v.strip()
                       for v in ghe.values())
                or ghe[1].casefold() == ghe[2].casefold()):
            raise DuLieuError("ma_vi_tri can hai nhan khac nhau cho ma 1 va 2")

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
        "collisions_sach", "vehicles_sach", "casualties_sach",
        "bang_gop", "ket_qua", "bang", "hinh",
        "bao_cao_chat_luong", "tom_tat", "chi_tiet", "nhat_ky"
]

        for ten in cac_duong_dan:
            self.duong_dan(ten)
        if self.duong_dan("chi_tiet") == self.duong_dan("tom_tat"):
            raise DuLieuError("Duong dan chi_tiet va tom_tat phai khac nhau")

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

        self._kiem_tra_phan_tang()
        so_lan = self.lay("phan_tich.tuoi_phuong_tien.so_lan_bootstrap")
        if type(so_lan) is not int or so_lan < 2:
            raise DuLieuError("so_lan_bootstrap tuoi phuong tien phai la so nguyen >= 2")

        # 9. Kiem tra cau hinh tuoi nan nhan
        if "tuoi_nan_nhan" in self.lay("phan_tich"):
            self._kiem_tra_tuoi_nan_nhan()

    def _kiem_tra_tuoi_nan_nhan(self) -> None:
        """Kiểm tra cấu hình phân tích độ tuổi nạn nhân."""

        c = self.lay("phan_tich.tuoi_nan_nhan")

        if not isinstance(c, dict):
            raise DuLieuError(
                "tuoi_nan_nhan phải là một từ điển"
            )

        # 1. Kiểm tra tham số nguyên dương
        for khoa in ["nguong_chinh", "so_lan_bootstrap"]:
            gia_tri = self.lay(
                f"phan_tich.tuoi_nan_nhan.{khoa}"
            )

            if type(gia_tri) is not int or gia_tri <= 0:
                raise DuLieuError(
                    f"{khoa} phải là số nguyên dương"
                )

        # 2. Kiểm tra random state
        seed = self.lay(
            "phan_tich.tuoi_nan_nhan.random_state"
        )

        if type(seed) is not int or seed < 0:
            raise DuLieuError(
                "random_state phải là số nguyên không âm"
            )

        # 3. Kiểm tra các ngưỡng độ nhạy
        nguong = self.lay(
            "phan_tich.tuoi_nan_nhan.nguong_do_nhay"
        )

        if (
            not isinstance(nguong, list)
            or not nguong
            or any(
                type(n) is not int or n <= 0
                for n in nguong
            )
            or len(nguong) != len(set(nguong))
        ):
            raise DuLieuError(
                "Danh sách ngưỡng độ nhạy không hợp lệ"
            )

        # 4. Kiểm tra nhóm tuổi và biến bối cảnh
        for khoa, so_luong in [
            ("nhom_tuoi", 5),
            ("cot_boi_canh", 3),
        ]:
            ds = self.lay(
                f"phan_tich.tuoi_nan_nhan.{khoa}"
            )

            if (
                not isinstance(ds, list)
                or len(ds) != so_luong
                or not all(
                    isinstance(x, str) and x.strip()
                    for x in ds
                )
                or len(ds) != len(set(ds))
            ):
                raise DuLieuError(
                    f"Danh sách {khoa} không hợp lệ"
                )

        # 5. Kiểm tra nhóm tham chiếu
        nhom_tuoi = self.lay(
            "phan_tich.tuoi_nan_nhan.nhom_tuoi"
        )

        tham_chieu = self.lay(
            "phan_tich.tuoi_nan_nhan.nhom_tham_chieu"
        )

        if tham_chieu not in nhom_tuoi:
            raise DuLieuError(
                "Nhóm tuổi tham chiếu không hợp lệ"
            )

        # 6. Kiểm tra ánh xạ 11 nhóm tuổi
        ma_tuoi = set(range(1, 12))

        nhan = self.lay(
            "phan_tich.tuoi_nan_nhan.nhan_nhom_tuoi"
        )

        gop = self.lay(
            "phan_tich.tuoi_nan_nhan.gop_nhom_tuoi"
        )

        for bang_ma in [nhan, gop]:
            if (
                not isinstance(bang_ma, dict)
                or set(bang_ma) != ma_tuoi
                or not all(
                    isinstance(x, str) and x.strip()
                    for x in bang_ma.values()
                )
            ):
                raise DuLieuError(
                    "Bảng mã nhóm tuổi không hợp lệ"
                )

        if len(set(nhan.values())) != 11:
            raise DuLieuError(
                "Nhãn 11 nhóm tuổi phải khác nhau"
            )

        if set(gop.values()) != set(nhom_tuoi):
            raise DuLieuError(
                "Ánh xạ gộp nhóm tuổi không hợp lệ"
            )
