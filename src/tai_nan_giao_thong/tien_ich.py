import pandas as pd
from .lop_co_so import DuLieuError

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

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


"""========Cac ham ve va luu bieu do dung chung cho do an.========"""

def ve_bieu_do_cot(df: pd.DataFrame, *, cot_nhom: str, cot_gia_tri: str,
                  tieu_de: str, nhan_y: str, gioi_han_y=None):
    """Ve bieu do cot va tra ve Figure, Axes; khong sua bang dau vao."""
    kiem_tra_bang(df, [cot_nhom, cot_gia_tri])
   
    gia_tri = pd.to_numeric(df[cot_gia_tri], errors="raise")

    if np.isinf(gia_tri.to_numpy(dtype=float, na_value=np.nan)).any():
        raise ValueError("Gia tri bieu do khong duoc vo han")
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    bars = ax.bar(df[cot_nhom].astype(str), gia_tri.to_numpy(dtype=float, na_value=np.nan),
                  color="#367a89")
    ax.bar_label(bars, labels=[f"{v:.2f}" if pd.notna(v) else "N/A" for v in gia_tri],
                 padding=4, fontsize=9)
    ax.set(title=tieu_de, ylabel=nhan_y)
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)

    if gioi_han_y is not None:
        ax.set_ylim(*gioi_han_y)
    else:
        ax.margins(y=.17)
    return fig, ax


def ve_so_sanh_ty_le_ksi(df: pd.DataFrame, *, cot_nhom: str = "nhom_tuoi",
                         cot_tho: str = "ty_le_tho",
                         cot_chuan_hoa: str = "ty_le_chuan_hoa"):
    """So sanh ty le KSI tho va chuan hoa tren cung mau bang cot ghep."""
    kiem_tra_bang(df, [cot_nhom, cot_tho, cot_chuan_hoa])
    
    values = df[[cot_tho, cot_chuan_hoa]].apply(pd.to_numeric, errors="raise")
    
    if (values.isna().any().any() or not values.ge(0).all().all()
            or not values.le(100).all().all()):
        raise ValueError("Ty le KSI phai nam trong [0, 100] va khong thieu")
    x = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(8.5, 4.8), layout="constrained")
    
    for vi_tri, cot, nhan, mau in [(-.19, cot_tho, "Thô (mẫu chung)", "#758b99"),
                                  (.19, cot_chuan_hoa, "Chuẩn hóa theo tầng", "#157a72")]:
        bars = ax.bar(x + vi_tri, values[cot], .36, label=nhan, color=mau)
        ax.bar_label(bars, fmt="%.2f%%", padding=4, fontsize=9)
    ax.set_xticks(x, df[cot_nhom].astype(str))
    ax.set(title="Tỷ lệ KSI trước và sau chuẩn hóa", ylabel="Tỷ lệ KSI (%)",
           ylim=(0, min(115, max(5, float(values.max().max()) * 1.35))))
    ax.legend(loc="upper right")
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)
    return fig, ax


def luu_bieu_do(fig, duong_dan: str | Path, *, dpi: int = 180) -> Path:
    """Luu Figure ra tep anh, tu tao thu muc neu chua co."""
    path = Path(duong_dan)
    if path.suffix.lower() not in {".png", ".pdf", ".svg"}:
        raise ValueError("Chi ho tro PNG, PDF, SVG")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    return path
