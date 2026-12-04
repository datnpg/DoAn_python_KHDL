from abc import ABC, abstractmethod
import pandas as pd

class DuLieuError(Exception):
    """Ngoại lệ khi dữ liệu không đáp ứng yêu cầu."""
    pass


class BoLamSach(ABC):
    """Lớp cơ sở trừu tượng cho các bộ làm sạch dữ liệu."""

    @abstractmethod
    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm sạch và trả về bảng dữ liệu mới."""
        pass