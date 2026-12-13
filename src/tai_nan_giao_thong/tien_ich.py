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
