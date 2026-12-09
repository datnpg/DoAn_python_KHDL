"""Dinh nghia ngoai le va lop co so cho cac bo lam sach du lieu."""

from abc import ABC, abstractmethod

import pandas as pd


class DuLieuError(Exception):
    """Ngoai le khi du lieu khong dap ung yeu cau.

    Su dung khi bang du lieu rong, thieu cot bat buoc,
    khoa khong hop le hoac gia tri vi pham quy tac du lieu.
    """

    pass


class BoLamSach(ABC):
    """Lop co so truu tuong cho cac bo lam sach du lieu.

    Cac lop con phai trien khai phuong thuc lam_sach()
    theo quy tac rieng cua tung bang du lieu.
    """

    @abstractmethod
    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach va chuan hoa bang du lieu dau vao.

        Tham so:
            df: DataFrame chua du lieu can lam sach.

        Tra ve:
            DataFrame moi da duoc lam sach, khong thay doi df goc.

        Ngoai le:
            DuLieuError: Khi du lieu khong dap ung yeu cau.
        """
        raise NotImplementedError("Lop con phai trien khai lam_sach()")