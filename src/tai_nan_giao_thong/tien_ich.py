import logging
import pandas as pd
from .lop_co_so import DuLieuError

""" xây dựng các hàm làm sạch và chuẩn hóa dùng chung """

def kiem_tra_bang(
    df: pd.DataFrame,
    cot_bat_buoc: list[str]
) -> None:
    """Kiểm tra cấu trúc bảng dữ liệu.

    Tham so:
        df: Bảng dữ liệu đầu vào.
        cot_bat_buoc: Danh sách các cột bắt buộc.

    Tra ve:
        None nếu bảng hợp lệ.

    Ngoai le:
        DuLieuError: Khi bảng rỗng hoặc thiếu cột.
    """
    if not isinstance(df, pd.DataFrame) or not df.columns.is_unique:
        raise DuLieuError("Cần một DataFrame có tên cột duy nhất.")
    if df.empty:
        raise DuLieuError("Bảng dữ liệu rỗng")

    cot_thieu = [
        cot for cot in cot_bat_buoc
        if cot not in df.columns
    ]

    if cot_thieu:
        raise DuLieuError(f"Thiếu cột: {cot_thieu}")

def xu_ly_ma_thieu(
    s: pd.Series,
    ma_thieu: list[object]
) -> pd.Series:
    """Chuyển các mã thiếu được chỉ định thành pd.NA.

    Tham so:
        s: Cột dữ liệu cần xử lý.
        ma_thieu: Danh sách mã biểu diễn giá trị thiếu.

    Tra ve:
        Series mới sau khi xử lý.

    Ngoai le:
        Không chủ động phát sinh ngoại lệ.
    """
    dang_chuoi = s.astype("string").str.strip().str.upper()
    nhan = [str(ma).strip().upper() for ma in ma_thieu]

    mat_na = s.isin(ma_thieu) | dang_chuoi.isin(nhan)

    return s.mask(mat_na, pd.NA)

def chuan_hoa_ma_dinh_danh(
    s: pd.Series,
    ma_thieu: list[object]
) -> pd.Series:
    """Chuẩn hóa mã định danh về dạng chuỗi.

    Tham so:
        s: Cột chứa mã định danh.
        ma_thieu: Danh sách mã biểu diễn giá trị thiếu.

    Tra ve:
        Series kiểu string đã được chuẩn hóa.

    Ngoai le:
        Không chủ động phát sinh ngoại lệ.
    """
    ket_qua = s.astype("string").str.strip()

    return xu_ly_ma_thieu(ket_qua, ma_thieu)

def chuyen_so_nguyen(s: pd.Series) -> pd.Series:
    """Chuẩn hóa cột dữ liệu về kiểu số nguyên Int64.

    Tham so:
        s: Cột dữ liệu cần chuyển đổi.

    Tra ve:
        Series kiểu Int64 hỗ trợ giá trị thiếu.

    Ngoai le:
        DuLieuError: Khi có giá trị không phải số nguyên.
    """
    so = pd.to_numeric(s, errors="coerce")

    khong_hop_le = s.notna() & (
        so.isna() | so.mod(1).ne(0).fillna(False)
    )

    if khong_hop_le.any():
        raise DuLieuError(
            f"Cột {s.name}: có giá trị không phải số nguyên"
        )

    return so.astype("Int64")

def kiem_tra_khoa(
    df: pd.DataFrame,
    cot_khoa: list[str]
) -> None:
    """Kiểm tra tính toàn vẹn của khóa chính.

    Tham so:
        df: Bảng dữ liệu đã chuẩn hóa mã định danh.
        cot_khoa: Danh sách các cột tạo thành khóa.

    Tra ve:
        None nếu khóa hợp lệ.

    Ngoai le:
        DuLieuError: Khi bảng rỗng, thiếu cột khóa,
            danh sách cột khóa rỗng, khóa thiếu hoặc trùng lặp.
    """
    if not cot_khoa:
        raise DuLieuError("Danh sách cột khóa rỗng")
    kiem_tra_bang(df, cot_khoa)

    khoa = df[cot_khoa]

    if khoa.isna().any().any():
        raise DuLieuError("Khóa chứa giá trị thiếu")

    if khoa.duplicated().any():
        raise DuLieuError("Khóa bị trùng lặp")

def chuan_hoa_ngay(
    s: pd.Series,
    dinh_dang: str
) -> pd.Series:
    """Chuẩn hóa cột dữ liệu ngày tháng.

    Tham so:
        s: Cột chứa dữ liệu ngày tháng.
        dinh_dang: Định dạng ngày tháng đầu vào.

    Tra ve:
        Series kiểu datetime.

    Ngoai le:
        DuLieuError: Khi tồn tại ngày không hợp lệ.
    """
    ngay = pd.to_datetime(
        s,
        format=dinh_dang,
        errors="coerce"
    )

    khong_hop_le = s.notna() & ngay.isna()

    if khong_hop_le.any():
        raise DuLieuError(
            f"Cột {s.name}: có ngày không hợp lệ"
        )

    return ngay

def chuan_hoa_gio(
    s: pd.Series,
    dinh_dang: str
) -> pd.Series:
    """Chuẩn hóa cột dữ liệu thời gian.

    Tham so:
        s: Cột chứa dữ liệu thời gian.
        dinh_dang: Định dạng thời gian đầu vào.

    Tra ve:
        Series kiểu string chứa thời gian đã chuẩn hóa.

    Ngoai le:
        DuLieuError: Khi tồn tại giờ không hợp lệ.
    """
    gio = pd.to_datetime(
        s,
        format=dinh_dang,
        errors="coerce"
    )

    khong_hop_le = s.notna() & gio.isna()

    if khong_hop_le.any():
        raise DuLieuError(
            f"Cột {s.name}: có giờ không hợp lệ"
        )

    return gio.dt.strftime("%H:%M").astype("string")

def chuan_hoa_danh_muc(
    s: pd.Series,
    bang_ma: dict
) -> pd.Series:
    """Chuẩn hóa dữ liệu phân loại theo bảng mã.

    Tham so:
        s: Cột chứa mã phân loại.
        bang_ma: Từ điển ánh xạ mã sang nhãn chuẩn.

    Tra ve:
        Series kiểu category đã chuẩn hóa.

    Ngoai le:
        DuLieuError: Khi tồn tại mã ngoài bảng mã.
    """
    ket_qua = s.map(bang_ma)

    khong_hop_le = s.notna() & ket_qua.isna()

    if khong_hop_le.any():
        raise DuLieuError(
            f"Cột {s.name}: có mã danh mục không hợp lệ"
        )

    return ket_qua.astype("category")

def loai_ban_ghi_trung(df: pd.DataFrame) -> pd.DataFrame:
    """Loai bo ban sao trung toan bo cot, giu dong dau tien va ghi nhat ky.

    Tham so:
        df: Bang nguon, truoc khi chuan hoa.
    Tra ve:
        Ban sao neu co dong lap, hoac bang goc neu khong co dong lap.
        Bo lam sach phai sao chep truoc khi sua gia tri.
    Ngoai le:
        DuLieuError: Khi bang khong hop le.
    """
    kiem_tra_bang(df, [])
    lap = df.duplicated(keep="first")
    so_lap = int(lap.sum())
    if so_lap:
        logging.getLogger(__name__).info("Ban ghi trung hoan toan da loai: %d", so_lap)
        return df.loc[~lap].copy()
    return df


def kiem_tra_mien_danh_muc(s: pd.Series, mien: list[int]) -> None:
    """Kiem tra ma so theo mien cau hinh, khong coi NA la ma sai.

    Tham so:
        s: Cot ma da chuan hoa.
        mien: Danh sach ma duoc chap nhan.
    Tra ve:
        None neu hop le.
    Ngoai le:
        DuLieuError: Neu co ma ngoai mien hoac cau hinh khong hop le.
    """
    if not isinstance(mien, list) or not mien or any(type(x) is not int for x in mien):
        raise DuLieuError(f"Cột {s.name}: miền danh mục cấu hình không hợp lệ")
    sai = s.notna() & ~s.isin(mien)
    if sai.any():
        mau = s.loc[sai].drop_duplicates().head(5).tolist()
        raise DuLieuError(f"Cột {s.name}: có mã danh mục ngoài miền: {mau}")


def doi_nhan_sang_ma(s: pd.Series, bang_ma: dict[int, str]) -> pd.Series:
    """Chuyen nhan danh muc (khong phan biet hoa thuong) ve ma so.

    Tham so:
        s: Cot ma so, chuoi so hoac nhan van ban.
        bang_ma: Anh xa ma so sang nhan chuan.
    Tra ve:
        Series Int64, giu ma so hop le va NA.
    Ngoai le:
        DuLieuError: Neu nhan khong xac dinh hoac bang ma mo ho.
    """
    if not isinstance(bang_ma, dict) or not bang_ma or any(
        type(k) is not int or not isinstance(v, str) or not v.strip()
        for k, v in bang_ma.items()
    ):
        raise DuLieuError("Bảng mã danh mục không hợp lệ")
    nguoc = {v.strip().casefold(): k for k, v in bang_ma.items()}
    if len(nguoc) != len(bang_ma):
        raise DuLieuError("Bảng mã có nhãn không duy nhất")
    so = pd.to_numeric(s, errors="coerce")
    can_doi = s.notna() & so.isna()
    if can_doi.any():
        nhan = s.loc[can_doi].astype("string").str.strip().str.casefold()
        ma = nhan.map(nguoc)
        if ma.isna().any():
            raise DuLieuError(f"Cột {s.name}: có nhãn danh mục không hợp lệ")
        so = so.copy()
        so.loc[can_doi] = ma
    ket_qua = chuyen_so_nguyen(so)
    kiem_tra_mien_danh_muc(ket_qua, list(bang_ma))
    return ket_qua
