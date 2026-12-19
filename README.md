# Tai nạn giao thông tại Great Britain, 2021–2025

[Chạy nhanh](#chay-nhanh) · [Chạy lần đầu](#bat-dau) · [Chạy lại](#chay-lai) · [Đọc kết quả](#ket-qua) · [Sửa lỗi](#sua-loi) · [Thư mục và thành viên](#thu-muc)

## Cau hoi phan tich

**Tỷ lệ nạn nhân tử vong hoặc bị thương nặng (KSI) khác nhau thế nào theo độ tuổi nạn nhân, tuổi phương tiện và vị trí ngồi trước và sau khi chuẩn hóa theo bối cảnh?**

KSI (*Killed or Seriously Injured*) gồm các trường hợp tử vong hoặc bị thương nặng (`casualty_severity` bằng 1 hoặc 2). Tỷ lệ KSI bằng số ca KSI chia cho số nạn nhân trong nhóm, nhân 100. Ví dụ, trong 100 nạn nhân có 2 người tử vong và 13 người bị thương nặng thì tỷ lệ KSI là 15%.

| Hướng phân tích | Các nhóm so sánh | Các biến dùng để phân tầng |
|---|---|---|
| Độ tuổi nạn nhân | 0–15, 16–25, 26–45, 46–65 và 66+ tuổi | Vai trò của nạn nhân, giới hạn tốc độ, năm xảy ra vụ tai nạn |
| Tuổi phương tiện | Xe 0–5, 6–10 và 11+ năm, xét người lái và hành khách ô tô hoặc taxi | Loại xe, nhóm tuổi nạn nhân, giới hạn tốc độ, năm, vai trò của nạn nhân |
| Vị trí ngồi | Hành khách ghế trước và ghế sau trên ô tô hoặc taxi | Loại xe, nhóm tuổi nạn nhân, giới hạn tốc độ, năm |

Nhóm so sánh tỷ lệ thô và tỷ lệ chuẩn hóa trên cùng tập nạn nhân ở các tầng đủ mẫu. Kết quả mô tả mối liên hệ trong số nạn nhân đã ghi nhận. Dữ liệu này không cho biết xác suất gặp tai nạn trong một chuyến đi hay chứng minh quan hệ nhân quả.

<a id="nguon-du-lieu"></a>

## Nguon du lieu

Nhóm dùng ba bảng STATS19 giai đoạn **2021–2025** do Bộ Giao thông Vận tải Vương quốc Anh (Department for Transport, DfT) công bố. Phạm vi Great Britain gồm England, Scotland và Wales, không bao gồm Bắc Ireland. Bấm tên bảng để tải CSV. [Trang công bố và hướng dẫn của DfT](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data#guidance-and-documentation)

| Bảng | Tên tệp trong `data/raw/` | Một dòng mô tả | Số dòng | Khóa chính |
|---|---|---|---:|---|
| [Collisions](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv) | `dft-road-casualty-statistics-collision-last-5-years.csv` | Một vụ tai nạn | 513.801 | `collision_index` |
| [Vehicles](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-vehicle-last-5-years.csv) | `dft-road-casualty-statistics-vehicle-last-5-years.csv` | Một xe trong vụ | 937.265 | `collision_index`, `vehicle_reference` |
| [Casualties](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-last-5-years.csv) | `dft-road-casualty-statistics-casualty-last-5-years.csv` | Một nạn nhân trong vụ | 652.821 | `collision_index`, `casualty_reference` |

**Nguồn và giấy phép dữ liệu.** [Road Safety Data – Department for Transport](https://www.data.gov.uk/dataset/cb7ae6f0-4be6-4935-9277-47e5ce24a11f/road-safety-data). Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

Chương trình lấy **Casualties** làm bảng gốc, ghép trái với **Vehicles** theo cặp `collision_index`, `vehicle_reference` và với **Collisions** theo `collision_index`. Mỗi dòng sau ghép vẫn ứng với một nạn nhân.

**Kiểm tra phiên bản dữ liệu.** Các liên kết “last-5-years” có thể đổi nội dung khi DfT công bố năm mới. Để tái lập kết quả 2021–2025, hãy đối chiếu với [kích thước và mã SHA-256 của ba tệp gốc](data/raw/CACH_LAY_DU_LIEU.md). Nếu một tệp không khớp, đừng dùng tệp đó để đối chiếu kết quả của nhóm. Nếu không lấy được bản dự phòng bên dưới, hãy xin nhóm bản dữ liệu đúng kỳ.

**Tải dự phòng khi liên kết lỗi hoặc mã không khớp.** Mở [thư mục dữ liệu tại commit `60d6ea7`](https://github.com/datnpg/DoAn_python_KHDL/tree/60d6ea7db2b106f82f7db17621a262536cec4e8c/data/raw). Mở từng CSV và chọn **Download raw file**. Chỉ lấy ba CSV, không thay mã nguồn hiện tại bằng mã cũ. Kiểm tra lại SHA-256 trước khi chạy.

<details>
<summary>Nếu đã clone đầy đủ lịch sử Git: lấy ba CSV mà không đổi nhánh</summary>

Từ thư mục gốc, chạy lệnh sau trong **cmd**. Chọn tên ZIP khác nếu đã có tệp cùng tên cần giữ.

```bat
git archive --format=zip --output=du_lieu_60d6ea7.zip 60d6ea7db2b106f82f7db17621a262536cec4e8c -- "data/raw/*.csv"
```

Giải nén ZIP vào thư mục riêng. Sao lưu các CSV hiện có trước khi chép ba tệp từ `data/raw/` trong bản giải nén sang `data/raw/` của đồ án. Nếu bạn dùng **Download ZIP** thay vì clone hoặc không có commit này, dùng liên kết tải dự phòng bên trên.

</details>

<details>
<summary>Cách kiểm tra SHA-256 trên Windows</summary>

SHA-256 giống như dấu vân tay của tệp. Mở cửa sổ lệnh theo bước 3 rồi chạy hai lệnh sau.

```bat
powershell -NoProfile -Command "Get-ChildItem -Path 'data/raw/*.csv' | Format-List Name,Length"
powershell -NoProfile -Command "Get-FileHash -Algorithm SHA256 -Path 'data/raw/*.csv' | Format-List Path,Hash"
```

Với từng tệp, đối chiếu `Length` (byte) và `Hash` với bảng hướng dẫn. Mã SHA-256 có thể viết hoa hoặc thường.

</details>

<a id="bat-dau"></a>

## Cach chay

Các bước dưới đây dùng **Command Prompt (cmd) trên Windows**. Bạn cần Internet để tải mã nguồn, dữ liệu và thư viện.

<a id="chay-nhanh"></a>

### Chạy nhanh

Nếu đã có Python, mã nguồn và ba CSV [đúng phiên bản](#nguon-du-lieu) trong `data/raw/`, mở **cmd** tại thư mục chứa `chay.py`. Nếu chưa có, bắt đầu từ [bước 1](#buoc-1). Sao lưu kết quả cũ nếu cần giữ lại.

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
python -m pytest tests -q
```

Nếu đã tạo `.venv`, bỏ qua dòng đầu. Khi cả chương trình và kiểm thử chạy thành công, [đối chiếu kết quả](#doi-chieu) mà không cần chạy lại các bước bên dưới.

<a id="buoc-1"></a>

### Bước 1. Tải đồ án và mở đúng thư mục

1. Mở [trang GitHub của đồ án](https://github.com/datnpg/DoAn_python_KHDL/tree/main). Nếu GitHub yêu cầu đăng nhập, hãy dùng tài khoản có quyền xem dự án.
2. Bấm nút **Code** màu xanh, chọn **Download ZIP**.
3. Nhấn **Windows + E**, mở **Downloads** (Tải xuống). Nhấp chuột phải vào tệp ZIP vừa tải, chọn **Extract All…** (Giải nén tất cả), rồi bấm **Extract**.
4. Mở thư mục vừa giải nén. Nếu bên trong còn một thư mục cùng tên, mở tiếp.

**Đúng chỗ khi** bạn thấy `chay.py`, `cau_hinh.yaml`, `requirements.txt` và thư mục `data` nằm cạnh nhau. Từ đây, ta gọi chỗ này là **thư mục gốc**. Giữ cửa sổ này mở.

> Nếu đã có mã nguồn trên máy, bạn chỉ cần mở thư mục chứa `chay.py`. Hãy dùng các tệp của cùng một phiên bản dự án.

### Bước 2. Tải đủ ba bảng dữ liệu

Trong thư mục gốc, mở **data** rồi mở **raw**. Nếu thiếu thư mục `raw`, nhấn **Ctrl + Shift + N** và đặt tên là `raw`.

Tải ba tệp CSV ở [Nguon du lieu](#nguon-du-lieu) (tổng cộng khoảng 255 MB).

1. Mở **Downloads**, chọn đúng ba tệp vừa tải rồi nhấn **Ctrl + C**.
2. Quay lại thư mục **raw**, nhấn **Ctrl + V**. Đặt ba tệp ngay trong đó.
3. Nếu không thấy đuôi `.csv`, bật **View → Show → File name extensions** trên Windows 11 hoặc **View → File name extensions** trên Windows 10. Xóa phần thừa như ` (1)` trong tên nếu có. Đừng thêm đuôi `.csv` lần thứ hai.
4. Nhấn **Alt + ↑** hai lần để trở về thư mục gốc.

### Bước 3. Mở cửa sổ lệnh và kiểm tra Python

1. Trong thư mục gốc, nhấn **Alt + D** để chọn thanh địa chỉ ở phía trên.
2. Gõ `cmd` rồi nhấn **Enter**. Một cửa sổ lệnh sẽ mở ngay tại thư mục này.
3. Sao chép từng dòng lệnh bên dưới, dán vào cửa sổ bằng **Ctrl + V**, rồi nhấn **Enter**. Chờ đến khi dòng có dấu `>` hiện lại mới nhập lệnh tiếp theo.

```bat
dir chay.py
python --version
```

**Đúng khi** lệnh đầu liệt kê `chay.py` và lệnh sau hiện phiên bản Python, ví dụ `Python 3.14.x` với `x` là số bản cập nhật.

Nếu máy chưa có Python hoặc chỉ mở Microsoft Store, hãy tải [Python cho Windows](https://www.python.org/downloads/windows/). Nhóm khuyến nghị Python 3.14 bản 64-bit. Chạy trình cài đặt, tích **Add python.exe to PATH** nếu có, rồi chọn **Install Now** nếu được hỏi. Đóng cửa sổ lệnh cũ, mở lại bằng cách trên và thử lại `python --version`.

Trước khi chạy phân tích, [kiểm tra kích thước và SHA-256](#nguon-du-lieu) của ba CSV.

### Bước 4. Tạo và bật môi trường ảo

Môi trường ảo là thư mục riêng chứa các thư viện mà đồ án cần. Lệnh đầu tạo thư mục này, lệnh thứ hai bật nó.

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**Đúng khi** đầu dòng lệnh xuất hiện `(.venv)`. Giữ cửa sổ này mở để làm tiếp.

### Bước 5. Cài thư viện

```bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

Máy sẽ tải nhiều gói nên màn hình có thể chạy nhiều dòng chữ. Nếu thấy `ERROR`, xem [cách sửa lỗi](#sua-loi) trước khi tiếp tục. Khi cài xong, lệnh cuối nên báo `No broken requirements found.`

### Bước 6. Chạy chương trình

Đóng các bảng kết quả đang mở trong Excel. Chương trình có thể ghi đè các tệp kết quả trùng tên. Nếu cần giữ kết quả cũ, hãy sao chép chúng sang nơi khác trước.

```bat
python chay.py
```

Bạn chỉ cần chạy một lệnh này. Chương trình sẽ đọc dữ liệu, làm sạch, ghép bảng, phân tích và lưu biểu đồ.

Sau mỗi giai đoạn thành công, cửa sổ lệnh hiện một dòng. Khi chạy toàn bộ, bạn sẽ thấy đủ bốn dòng theo thứ tự sau.

```text
[xong] nap
[xong] lam-sach
[xong] phan-tich
[xong] bieu-do
```

Mở `ket_qua/nhat_ky.log` để xem số dòng, thời gian từng giai đoạn, tiến độ Cluster Bootstrap và chi tiết lỗi. Bootstrap lấy mẫu lại nhiều lần theo vụ tai nạn để ước lượng độ bất định. Bước này có thể mất thời gian.

**Xem ảnh đầu tiên ngay** bằng cách chạy lệnh sau rồi nhấp đúp vào ảnh trong thư mục vừa mở.

```bat
explorer ket_qua\hinh\vi_tri_ngoi
```

Kiểm tra **Date modified** (Ngày sửa đổi) của `ket_qua/chi_tiet.json`, mở bằng Notepad và tìm `"trang_thai": "Thanh cong"`.

<a id="doi-chieu"></a>

### Kết quả mong đợi

Sau khi thấy đủ bốn dòng `[xong]`, đối chiếu các tệp vừa tạo với bảng dưới đây. Các mốc này áp dụng cho ba CSV đúng SHA-256 và cấu hình mặc định.

| Tệp hoặc thư mục | Kết quả cần kiểm tra |
|---|---|
| `data/processed/bang_gop.csv` | 652.821 dòng dữ liệu × 27 cột, mỗi dòng là một nạn nhân |
| `ket_qua/bang/thong_ke_lam_sach.csv` | Tổng cột `gia_tri_thieu` là 413.211 ô. Cả ba bảng đều giữ nguyên số dòng |
| `ket_qua/bang/` | 23 CSV: 1 bảng làm sạch và 22 bảng phân tích (6 tuổi xe, 6 vị trí ngồi, 10 tuổi nạn nhân). Báo cáo ghép bảng `bao_cao_chat_luong_ghep_bang.json` được tính riêng |
| `ket_qua/hinh/` | 9 ảnh PNG: 4 về tuổi xe, 1 về vị trí ngồi và 4 về tuổi nạn nhân |
| `ket_qua/tom_tat.json` | Đúng 13 khóa bắt buộc, gồm thông tin nhóm, câu hỏi, nguồn dữ liệu, số dòng, thống kê làm sạch, kết quả chính, danh sách ảnh và bảng, seed, phiên bản Python và thời gian chạy |
| `ket_qua/chi_tiet.json` | Bốn khóa `trang_thai`, `du_lieu`, `ket_qua_phan_tich` và `bootstrap`. Xem kích thước bảng ghép trong `du_lieu` |

Để xem trạng thái, số dòng và số cột của bảng ghép mà không mở CSV lớn, chạy:

```bat
python -c "import json; from pathlib import Path; d=json.loads(Path('ket_qua/chi_tiet.json').read_text(encoding='utf-8')); b=d['du_lieu']; print(d['trang_thai'], b['so_dong_bang_gop'], 'x', b['so_cot_bang_gop'])"
```

Kết quả mong đợi: `Thanh cong 652821 x 27`. Nếu khác, kiểm tra thời điểm tạo báo cáo, mã SHA-256, cấu hình và `ket_qua/nhat_ky.log`.

### Chạy từng giai đoạn

Để chạy riêng, dùng các lệnh dưới đây theo thứ tự từ thư mục gốc. Khi chạy lại một bước, chương trình xóa `ket_qua/tom_tat.json`, `ket_qua/chi_tiet.json` và các tệp trạng thái từ bước đó trở đi. Chạy tiếp đến `bieu-do` để tạo lại cả hai báo cáo.

```bat
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

`nap` lưu ba bảng đã đọc vào `data/interim/_chay/`. `lam-sach` làm sạch rồi ghép bảng. `phan-tich` tính các chỉ số, độ nhạy và Bootstrap. `bieu-do` đọc các CSV kết quả để vẽ 9 ảnh PNG, ghi bản tóm tắt rồi ghi trạng thái thành công trong bản chi tiết.

Dùng `python chay.py --help` để xem tùy chọn. Lệnh `python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml` tương đương `python chay.py`. Nếu dùng YAML khác, truyền cùng tệp qua `--cau-hinh` cho từng bước.

**Khi đổi cấu hình.** Mỗi bước lưu mã nhận diện nội dung YAML. Nếu cấu hình đã thay đổi hoặc tệp trung gian được tạo từ bản cũ, hãy chạy lại toàn bộ bằng `python chay.py` (thêm `--cau-hinh` nếu dùng tệp riêng). Cách này tránh ghi seed mới cho kết quả Bootstrap cũ.

**Tùy chỉnh phân tầng.** Với tuổi xe và vị trí ngồi, có thể chọn hoặc sắp xếp lại các biến trong danh sách `cot_boi_canh` mặc định của từng hướng. Cần giữ ít nhất một biến và không lặp tên. Nếu bỏ tốc độ hoặc nhóm tuổi nạn nhân, giá trị thiếu của biến đã bỏ sẽ không khiến nạn nhân bị loại khỏi mẫu chung. Điều kiện về năm nghiên cứu và đối tượng khảo sát vẫn áp dụng. Với `ma_vi_tri`, giữ mã 1 cho ghế trước và 2 cho ghế sau, chỉ đổi nhãn. Khi thay đổi cấu hình, hãy đối chiếu lại nhận xét viết sẵn trong notebook vì các số liệu minh họa dùng cấu hình mặc định.

### Bước 7. Chạy kiểm thử bằng pytest

Quay lại cửa sổ có `(.venv)`. Lệnh sau chạy các bài kiểm tra tự động trong thư mục `tests`.

```bat
python -m pytest tests -q
```

Dòng cuối cho biết số ca đạt (`passed`). Nếu có `failed` hoặc `error`, chạy lệnh sau để dừng tại lỗi đầu tiên và xem tên bài kiểm tra.

```bat
python -m pytest tests -x -v
```

Nếu chỉ muốn kiểm tra phần ghép bảng, dùng `python -m pytest tests/test_ghep_bang.py -v`.

<a id="chay-lai"></a>

### Lần sau mở lại đồ án

Mở thư mục chứa `chay.py`, nhấn **Alt + D**, gõ `cmd` và nhấn **Enter**. Nếu dữ liệu và thư viện vẫn còn nguyên, chỉ cần chạy hai dòng sau.

```bat
.venv\Scripts\activate.bat
python chay.py
```

Khi làm xong, gõ `deactivate` hoặc đóng cửa sổ.

<a id="sua-loi"></a>

### Khi gặp lỗi

Đọc dòng cuối cùng của thông báo lỗi trước. Nếu cửa sổ đã đóng, hãy mở `ket_qua/nhat_ky.log` bằng Notepad nếu tệp đã được tạo. Kéo xuống cuối để xem lần chạy mới nhất.

| Dấu hiệu | Cách xử lý |
|---|---|
| `python is not recognized` hoặc mở Microsoft Store | Quay lại bước 3. Nếu `py --version` chạy được, dùng `py -m venv .venv` để tạo môi trường rồi bật nó như bước 4. |
| `can't open file` kèm `chay.py` | Mở đúng thư mục chứa `chay.py` rồi gõ `cmd` trên thanh địa chỉ. |
| Không thấy `(.venv)` hoặc PowerShell báo chặn chạy script | Mở **cmd** như bước 3 rồi chạy `.venv\Scripts\activate.bat`. |
| `ModuleNotFoundError` hoặc `No module named pytest` | Bật lại môi trường ở bước 4 và cài lại thư viện ở bước 5. |
| `No matching distribution found` | Kiểm tra tên gói báo lỗi, phiên bản Python và kết nối mạng. Thử lại bước 5 với Python 3.14 64-bit. Nếu vẫn lỗi, gửi nhóm dòng báo lỗi có tên và phiên bản gói. |
| Không tìm thấy CSV hoặc báo thiếu cột | Gõ `dir data\raw\*.csv`. Đối chiếu ba tên với [bảng nguồn](#nguon-du-lieu), kiểm tra đuôi kép `.csv.csv` và phiên bản dữ liệu. |
| `Thieu khoa cau hinh` | Kiểm tra `chay.py`, `cau_hinh.yaml` và `src` có cùng phiên bản. Nếu đã trộn nhiều bản, tải lại ZIP vào thư mục mới và chép ba CSV vào đó. |
| `PermissionError` khi ghi kết quả | Đóng tệp đang mở trong Excel, kiểm tra quyền ghi vào thư mục rồi chạy lại. |
| Chưa thấy ảnh khi đang chạy Bootstrap | Chờ dòng `[xong] bieu-do`. Nếu có thông báo `Loi giai doan`, xem cuối `ket_qua/nhat_ky.log`. |

<a id="thu-muc"></a>

## Cau truc thu muc

| Tệp hoặc thư mục | Dùng để làm gì? |
|---|---|
| [chay.py](chay.py) | Điểm bắt đầu để chạy toàn bộ đồ án |
| [cau_hinh.yaml](cau_hinh.yaml) | Lưu đường dẫn, năm phân tích, nhóm tuổi và các ngưỡng so sánh |
| [requirements.txt](requirements.txt) | Danh sách thư viện và phiên bản cần cài |
| `data/raw/` | Nơi bạn đặt ba tệp CSV gốc |
| `data/external/` | Dữ liệu bổ sung nếu có |
| `data/interim/` | Ba tệp `*_clean.csv` sau khi chọn cột. Thư mục con `_chay/` chứa CSV đã nạp và JSON trạng thái từng bước |
| `data/processed/bang_gop.csv` | Bảng đã ghép, mỗi dòng ứng với một nạn nhân. Chương trình tự tạo tệp này |
| [src/tai_nan_giao_thong/](src/tai_nan_giao_thong/) | Mã đọc, làm sạch, ghép, phân tích dữ liệu và vẽ biểu đồ |
| [notebooks/](notebooks/) | Các sổ tay để xem từng bước khám phá và phân tích dữ liệu |
| [tests/](tests/) | Các bài kiểm tra tự động |
| `ket_qua/` | Bảng trong `bang/`, ảnh trong `hinh/`, tóm tắt 13 khóa trong `tom_tat.json`, trạng thái và kết quả chi tiết trong `chi_tiet.json`, nhật ký trong `nhat_ky.log` |
| [reports/do_tuoi/](reports/do_tuoi/) | Các bảng và hình phân tích độ tuổi đã lưu trong kho. CLI ghi kết quả mới vào `ket_qua/` |
| [tai_lieu/](tai_lieu/) | [Từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md) và nơi lưu báo cáo, slide |
| [DUONG_DAN_KHO.txt](DUONG_DAN_KHO.txt) | Địa chỉ kho GitHub |

### Thành viên và phân công

| Thành viên | Công việc phụ trách |
|---|---|
| Đức Huy | Xây dựng lớp cơ sở dùng chung cho các bộ làm sạch và kiểm tra cách xử lý lỗi dữ liệu |
| Tuấn Đạt | Xây dựng bộ nhận diện bảng, tích hợp làm sạch tự động và viết hướng dẫn sử dụng |
| Gia Đạt | Thiết lập cấu hình, xây dựng lớp đọc cấu hình và xử lý dữ liệu phương tiện |

Cả ba thành viên cùng tham gia khám phá dữ liệu, kiểm thử và đối chiếu kết quả phân tích. Xem chi tiết trong [bảng phân công](PHAN_CONG.md).

## Danh sach lop

Các tệp dưới đây nằm trong [src/tai_nan_giao_thong/](src/tai_nan_giao_thong/).

| Tên lớp | Tệp chứa lớp | Trách nhiệm |
|---|---|---|
| `CauHinh` | `cau_hinh.py` | Đọc và kiểm tra YAML, cung cấp bản sao giá trị theo khóa và xác định đường dẫn trong dự án. |
| `DuLieuError` | `lop_co_so.py` | Báo lỗi cấu hình hoặc dữ liệu vi phạm quy tắc của dự án. |
| `BoNapDuLieu` | `nap.py` | Nạp các cột CSV theo cấu hình của bảng chỉ định hoặc nhận diện bảng qua tiêu đề. |
| `BoLamSach` | `lop_co_so.py` | Lớp trừu tượng quy định phương thức `lam_sach(df)` cho các bộ làm sạch. |
| `BoLamSachCollisions` | `lam_sach_collisions.py` | Chuẩn hóa mã vụ, tốc độ, ngày giờ và kiểm tra năm xảy ra vụ tai nạn. |
| `BoLamSachVehicle` | `lam_sach_vehicles.py` | Kiểm tra khóa xe, tuổi xe, tuổi người lái, mã phân loại và năm. |
| `BoLamSachCasualty` | `lam_sach_casualties.py` | Kiểm tra khóa nạn nhân, tuổi và nhóm tuổi, mã thương tích, các mã phân loại và năm. |
| `BoLamSachTuDong` | `lam_sach.py` | Nhận diện bảng qua các cột đặc trưng và gọi bộ làm sạch hoặc thống kê tương ứng. |
| `ThongKeLamSach` | `thong_ke_lam_sach.py` | Đối chiếu dữ liệu theo khóa và đếm bốn loại thay đổi sau làm sạch. |
| `BoPhanTich` | `phan_tich.py` | Tổng hợp KSI theo nhóm, điều phối ba hướng phân tích và tóm tắt chênh lệch. |
| `PhanTichDoTuoi` | `phan_tich_do_tuoi_nan_nhan.py` | Phân tích độ tuổi nạn nhân, chuẩn hóa, kiểm tra độ nhạy và thực hiện Cluster Bootstrap. |
| `KetQuaDoTuoi` | `phan_tich_do_tuoi_nan_nhan.py` | Khai báo cấu trúc `TypedDict` của kết quả phân tích độ tuổi nạn nhân. |
| `BoVeBieuDo` | `bieu_do.py` | Phân tích bảng ghép và xuất các biểu đồ PNG vào thư mục được chỉ định. |

## Quyet dinh lam sach du lieu

Trên ba tệp đúng SHA-256, chương trình chuyển **413.211 ô** có mã thiếu hoặc giá trị bất thường thành giá trị thiếu. Một người có thể thiếu cả tuổi và nhóm tuổi. Cả 2.103.887 dòng đầu vào được giữ lại. Xem `ket_qua/bang/thong_ke_lam_sach.csv` và [quy tắc trong YAML](cau_hinh.yaml).

| Khuyết tật gặp phải | Cách xử lý | Lý do lựa chọn |
|---|---|---|
| Collisions có 3 ô `speed_limit` bằng `-1`. Mã `99` có trong quy tắc, xuất hiện 0 lần. | Đổi `-1` và `99` thành `pd.NA`, giữ dòng và kiểm tra các tốc độ còn lại là số nguyên. | Giữ thông tin về vụ tai nạn, tránh tạo tầng từ mã tốc độ chưa biết. |
| Trong cột `age_of_vehicle` của Vehicles, 218.244 ô có giá trị `-1` và 26 ô có giá trị `2023`. | Đánh dấu thiếu cả hai giá trị, giữ tuổi 0 và tách nhóm thiếu tuổi trong bảng chất lượng. | Tránh xếp tuổi bất thường vào nhóm xe 11+ hoặc gán tuổi 0 cho xe thiếu thông tin. |
| Vehicles có mã `-1` ở tuổi người lái (142.240 ô), loại xe (661) và điểm va chạm đầu tiên (14.595). | Đổi mã thiếu theo YAML, kiểm tra tuổi còn lại và miền mã phân loại. | Giữ các thuộc tính khác của xe để ghép với nạn nhân. |
| Casualties có 14.106 nạn nhân cùng thiếu tuổi và nhóm tuổi, 6.304 ô thiếu giới tính và 2.926 ô thiếu vị trí ghế (mã `-1`). | Chuyển mã thiếu thành `pd.NA`. Kiểm tra tuổi 0–120, sự khớp nhau giữa tuổi và nhóm tuổi, cùng miền mã giới tính và ghế. | Mỗi hướng chọn mẫu theo thông tin cần dùng, tránh tự gán tuổi hoặc vị trí ghế. |

**Các kiểm tra dự phòng.** Cả ba bảng ghi nhận 0 dòng trùng hoàn toàn, 0 ô sửa sai kiểu và 0 ô chuẩn hóa lại danh mục theo bộ đếm. Khi gặp dòng trùng toàn bộ các cột đã nạp, bộ làm sạch giữ dòng đầu. Khóa thiếu hoặc vẫn trùng sau chuẩn hóa gây `DuLieuError` để tránh ghép sai nạn nhân. Chương trình còn kiểm tra ngày và giờ, đối chiếu năm, chấp nhận mã hoặc nhãn thương tích theo YAML và yêu cầu mức thương tích hợp lệ.

**Quan sát bổ sung trên CSV gốc.** Trong Vehicles, bỏ khoảng trắng ở hai đầu và thống nhất chữ hoa của `generic_make_model` làm thay đổi 1.275 ô và giảm số nhãn phân biệt từ 957 xuống 938. Cột này nằm ngoài bảy cột phương tiện dùng trong phân tích. Trong Collisions, khi pandas 3.1.1 đọc mặc định toàn bộ CSV, mỗi cột `collision_index` và `collision_ref_no` có 5.897 mã bị suy thành số. Riêng `collision_ref_no` mất số 0 đầu ở 5.889 mã. Lỗi phát sinh lúc đọc. Bộ nạp khai báo kiểu chuỗi và giữ nguyên toàn bộ mã. Hai khảo sát này được ghi riêng trong [notebook phương tiện](notebooks/01_explore_vehicles.ipynb) và [notebook vụ tai nạn](notebooks/01_explore_collisions.ipynb).

**Ca mô phỏng trong kiểm thử.** Tệp `tests/du_lieu_mau/nan_nhan_4_loi.csv` chứa dòng lặp, mã thiếu, khóa cần chuẩn hóa và nhãn thương tích viết khác nhau để kiểm tra bộ đếm. Thống kê 413.211 ô ở trên chỉ sử dụng ba CSV gốc.

<a id="ket-qua"></a>

## Ket qua chinh

Bảng ghép có **652.821 nạn nhân**, trong đó **137.044 ca KSI**. Cả ba so sánh dưới đây lấy từ `ket_qua/tom_tat.json` và các bảng CSV do `python chay.py` tạo với cấu hình mặc định. Mỗi hướng có tiêu chí chọn mẫu riêng.

| Hướng phân tích | Toàn mẫu hợp lệ | Ngưỡng mỗi nhóm trong một tầng | Số tầng giữ lại | Mẫu chung | Ca KSI trong mẫu chung |
|---|---:|---:|---:|---:|---:|
| Độ tuổi nạn nhân | 638.715 | 20 | 70 | 583.719 | 123.917 |
| Tuổi phương tiện | 328.338 | 30 | 493 | 308.743 | 46.229 |
| Vị trí ngồi | 102.938 | 30 | 222 | 83.120 | 13.804 |

**Phạm vi của kết quả chuẩn hóa.** Mẫu ban đầu của hai phân tích tuổi xe và vị trí ngồi gồm cả ô tô con và taxi. Ở ngưỡng 30 nạn nhân mỗi nhóm, cả 493 tầng tuổi xe và 222 tầng vị trí ngồi đều thuộc ô tô con (mã 9). Không có tầng taxi nào đạt ngưỡng, nên không thể suy rộng hai kết quả chuẩn hóa này cho taxi.

**Toàn mẫu hợp lệ** gồm những nạn nhân đủ thông tin để xếp vào nhóm so sánh. Ví dụ, phân tích tuổi phương tiện bắt đầu với 354.843 người lái và hành khách. Trong số đó, 26.505 người thiếu thông tin hợp lệ về tuổi xe, còn 328.338 người có thể xếp nhóm. **Mẫu chung** chỉ gồm những nạn nhân thuộc các tầng có đủ thông tin bối cảnh và đạt ngưỡng ở mọi nhóm.

Tỷ lệ thô tính trực tiếp từ số ca KSI và số nạn nhân của từng nhóm. Tỷ lệ chuẩn hóa là trung bình các tỷ lệ theo tầng, dùng chung trọng số bằng tỷ trọng nạn nhân của mỗi tầng trong mẫu chung. Trong bảng sau, mỗi cặp ghi theo thứ tự **nhóm A / nhóm B**. Chênh lệch bằng A trừ B, tính bằng **điểm phần trăm** trước khi làm tròn.

| Nhóm A / nhóm B | KSI thô toàn mẫu hợp lệ | KSI thô mẫu chung | KSI chuẩn hóa mẫu chung | Chênh thô mẫu chung | Chênh chuẩn hóa |
|---|---:|---:|---:|---:|---:|
| Nạn nhân 66+ / 26–45 tuổi | 31,32% / 18,13% | 31,32% / 18,02% | 29,29% / 18,62% | +13,29 | **+10,66** |
| Xe 11+ / 0–5 năm | 16,47% / 13,43% | 16,63% / 13,71% | 16,39% / 13,92% | +2,92 | **+2,47** |
| Ghế sau / ghế trước | 15,79% / 16,42% | 17,09% / 16,34% | 19,09% / 15,56% | +0,75 | **+3,53** |

### Trọng số khi lấy mẫu Bootstrap

Cả ba hướng đều lấy mẫu lại theo vụ tai nạn và giữ tập tầng đã chọn. Phân tích tuổi xe và vị trí ngồi giữ trọng số gốc để so sánh với cùng một cơ cấu bối cảnh. Phân tích tuổi nạn nhân tính lại trọng số theo số người trong từng mẫu lặp, nên khoảng tin cậy còn phản ánh biến động về cơ cấu tầng. Hai hướng đầu dùng `seed` chung, hướng tuổi nạn nhân dùng `phan_tich.tuoi_nan_nhan.random_state`.

### Khoảng tin cậy tuổi phương tiện

Cluster Bootstrap theo mã vụ tai nạn, giữ cố định các tầng đủ mẫu và trọng số chuẩn hóa ban đầu. Với cấu hình mặc định, 1.000/1.000 lần hợp lệ trên 219.538 vụ. Khoảng tin cậy (phân vị 2,5% và 97,5%) của chênh lệch chuẩn hóa so với xe 0–5 tuổi:

| Nhóm so sánh | Chênh lệch (điểm phần trăm) | Khoảng tin cậy 95% |
|---|---:|---:|
| Xe 6–10 năm | +0,21 | [−0,17; +0,57] |
| Xe 11+ năm | +2,47 | [+2,13; +2,78] |

Số liệu đầy đủ trong `ket_qua/bang/tuoi_phuong_tien/tuoi_phuong_tien_bootstrap.csv` và `chi_tiet.json`. Các khoảng này phản ánh độ bất định có điều kiện trên mẫu chung đã chọn. Không suy ra tác động nhân quả.

### Thử đọc biểu đồ vị trí ngồi

Mở `ket_qua/hinh/vi_tri_ngoi/vi_tri_ngoi_ty_le_ksi.png` sau khi chạy. Ba cặp cột lần lượt biểu diễn toàn mẫu hợp lệ, tỷ lệ thô trên mẫu chung và tỷ lệ chuẩn hóa trên mẫu chung. Cột càng cao thì tỷ lệ KSI càng lớn.

Trên cùng 83.120 hành khách, tỷ lệ KSI ở ghế sau cao hơn ghế trước 0,75 điểm phần trăm khi tính thô và 3,53 điểm phần trăm sau chuẩn hóa. Việc chuyển từ cặp cột thứ nhất sang cặp thứ hai thay đổi mẫu quan sát. Chỉ hai cặp cuối dùng cùng tập hành khách.

### Tìm bảng số liệu

Mở `ket_qua/bang/`. Bạn có thể nhấp đúp tệp CSV để xem bằng Excel. Nếu tất cả chữ dồn vào một cột, trong Excel chọn **Data → From Text/CSV**, chọn tệp, chọn dấu phẩy **Comma** và bấm **Load**.

| Muốn xem gì? | Tệp cần mở trong `ket_qua/bang/` |
|---|---|
| Xe 0–5, 6–10 và 11 năm trở lên khác nhau thế nào? | `tuoi_phuong_tien/tuoi_phuong_tien_so_sanh.csv` |
| Tỷ lệ ở ghế trước và ghế sau chênh nhau bao nhiêu? | `vi_tri_ngoi/vi_tri_ngoi_so_sanh.csv` |
| Kết quả của các nhóm 0–15, 16–25, 26–45, 46–65 và 66+ | `tuoi_nan_nhan/tuoi_nan_nhan_bang_ket_qua_chinh.csv` |
| Dữ liệu thay đổi thế nào sau làm sạch? | `thong_ke_lam_sach.csv` |
| Ba bảng có ghép khớp nhau không? | `bao_cao_chat_luong_ghep_bang.json` (mở bằng Notepad) |

<details>
<summary>Tra cứu đầy đủ 22 bảng phân tích trong ba thư mục con</summary>

Mỗi tệp bắt đầu bằng tên thư mục của nó. Ví dụ, trong `vi_tri_ngoi`, phần đuôi `_tong_the.csv` ứng với `vi_tri_ngoi_tong_the.csv`.

**Tuổi phương tiện (6 bảng) và vị trí ngồi (6 bảng)**

| Phần đuôi tên tệp | Nội dung |
|---|---|
| `_tong_the.csv` | Số liệu theo nhóm trước khi giới hạn về các bối cảnh đủ mẫu |
| `_so_sanh.csv` | Tỷ lệ thô, tỷ lệ chuẩn hóa và chênh lệch giữa các nhóm |
| `_phan_tang.csv` | Kết quả chi tiết theo từng bối cảnh, còn gọi là từng tầng |
| `_chat_luong.csv` | Thông tin về dữ liệu dùng được và các giới hạn của mẫu |
| `_do_nhay.csv` | Kết quả thay đổi thế nào khi tăng hoặc giảm số người tối thiểu cần có để so sánh |
| `_bootstrap.csv` | Có ở tuổi xe và vị trí ngồi. Ước lượng độ bất định bằng cách lấy mẫu lại theo vụ tai nạn |

**Tuổi nạn nhân (10 bảng)**

| Phần đuôi tên tệp | Nội dung |
|---|---|
| `_bang_11_nhom.csv`, `_bang_5_nhom.csv` | Thống kê theo 11 nhóm tuổi ban đầu và 5 nhóm sau khi gộp |
| `_bao_cao_mau.csv` | Số nạn nhân được giữ và loại qua từng bước chọn mẫu. Mẫu đủ điều kiện là mốc 100%, nên dòng trước khi xét điều kiện để trống tỷ lệ |
| `_bang_ket_qua_chinh.csv` | So sánh tỷ lệ KSI giữa các nhóm tuổi |
| `_bang_trong_so_chinh.csv` | Mức đóng góp của từng bối cảnh vào kết quả chuẩn hóa |
| `_bang_n.csv`, `_bang_ksi.csv` | Tổng số nạn nhân và số nạn nhân KSI theo bối cảnh và nhóm tuổi |
| `_bang_nhay_cam_tong_quan.csv`, `_bang_nhay_cam_theo_tuoi.csv` | Ảnh hưởng của việc thay đổi ngưỡng số mẫu, xét chung và theo tuổi |
| `_bang_bootstrap.csv` | Độ bất định của kết quả theo nhóm tuổi |

</details>

### Tìm 9 biểu đồ

Mở `ket_qua/hinh/`, chọn thư mục bên dưới rồi mở ảnh PNG. Các số 01–04 nằm trong tên ảnh.

| Thư mục | Ảnh | Cách đọc |
|---|---|---|
| `tuoi_phuong_tien` | 01 | So sánh tỷ lệ KSI của ba nhóm tuổi xe |
| `tuoi_phuong_tien` | 02 | Xem tỷ lệ từng nhóm thay đổi thế nào sau chuẩn hóa |
| `tuoi_phuong_tien` | 03 | So sánh các trường hợp có và thiếu thông tin tuổi xe |
| `tuoi_phuong_tien` | 04 | Tỷ lệ KSI chuẩn hóa và khoảng tin cậy 95% Cluster Bootstrap |
| `vi_tri_ngoi` | `vi_tri_ngoi_ty_le_ksi.png` | Đọc ba cặp cột như ví dụ ở trên |
| `tuoi_nan_nhan` | 01 | Tìm nhóm tuổi có tỷ lệ KSI cao nhất trong năm nhóm |
| `tuoi_nan_nhan` | 02 | So sánh tỷ lệ thô và chuẩn hóa của từng nhóm tuổi |
| `tuoi_nan_nhan` | 03 | Xem còn giữ được bao nhiêu phần trăm mẫu khi đổi ngưỡng |
| `tuoi_nan_nhan` | 04 | Xem khoảng tin cậy 95%. Khoảng càng rộng thì ước lượng càng kém chính xác |

## Moi truong

- **Nhóm khuyến nghị** Python 3.14 bản 64-bit. Hướng dẫn trên dùng `cmd` của Windows.
- **Môi trường nhóm ghi nhận khi thử nghiệm:** Windows 11, Python 3.14.7. Các phiên bản trong [requirements.txt](requirements.txt) gồm pandas 3.1.1, NumPy 2.5.5, Matplotlib 3.11.2 và pytest 9.2.0.
- Khi báo cáo kết quả, lấy phiên bản Python từ `ket_qua/tom_tat.json` của lần chạy tương ứng.
- Sau khi bật môi trường ảo, chạy `python -m pip install -r requirements.txt` rồi `python -m pip check`. Xem [danh sách phiên bản phụ thuộc](requirements.txt) và [các bước cài đặt](#bat-dau).

Sau khi chạy toàn bộ chương trình, dùng lệnh đầu để xem hệ điều hành và Python đang bật. Lệnh thứ hai đọc phiên bản Python và thời gian thực thi (giây) của lần chạy đã ghi trong báo cáo.

```bat
python -c "import platform; print(platform.system(), platform.release(), platform.python_version())"
python -c "import json; from pathlib import Path; d=json.loads(Path('ket_qua/tom_tat.json').read_text(encoding='utf-8-sig')); print(d['phien_ban_python'], d['thoi_gian_chay_giay'])"
```
