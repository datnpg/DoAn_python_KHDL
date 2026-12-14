# Tai nạn giao thông tại Anh, 2021–2025

**Ngồi ghế sau có tỷ lệ bị thương nặng hoặc tử vong cao hơn ghế trước không?** Nếu chỉ so sánh những hành khách cùng nhóm tuổi, cùng loại xe, cùng giới hạn tốc độ và cùng năm xảy ra tai nạn, câu trả lời thay đổi thế nào?

Đồ án đặt câu hỏi tương tự cho **tuổi nạn nhân** và **tuổi phương tiện**. Nhóm dùng ba bảng dữ liệu của Bộ Giao thông Vận tải Anh (DfT) để nối thông tin về từng nạn nhân với xe và vụ tai nạn liên quan.

**KSI** là viết tắt của *Killed or Seriously Injured*, tức tử vong hoặc bị thương nặng. Ví dụ, trong 100 nạn nhân có 2 người tử vong và 13 người bị thương nặng thì tỷ lệ KSI là **15%**. Mẫu số ở đây là số nạn nhân trong nhóm đang xét. Tỷ lệ này không cho biết xác suất gặp tai nạn trong một chuyến đi.

[Chạy lần đầu](#bat-dau) · [Chạy lại](#chay-lai) · [Đọc kết quả](#ket-qua) · [Sửa lỗi](#sua-loi) · [Thư mục và thành viên](#thu-muc)

<a id="bat-dau"></a>

## Chạy lần đầu trên Windows

Bạn cần máy tính có Internet. Hãy làm lần lượt từ bước 1 đến bước 7. Bạn có thể dùng ngay các công cụ có sẵn của Windows để tải, giải nén và gõ lệnh.

### Bước 1. Tải đồ án và mở đúng thư mục

1. Mở [trang GitHub của đồ án](https://github.com/datnpg/DoAn_python_KHDL/tree/main). Nếu GitHub yêu cầu đăng nhập, hãy dùng tài khoản có quyền xem dự án.
2. Bấm nút **Code** màu xanh, chọn **Download ZIP**.
3. Nhấn **Windows + E**, mở **Downloads** (Tải xuống). Nhấp chuột phải vào tệp ZIP vừa tải, chọn **Extract All…** (Giải nén tất cả), rồi bấm **Extract**.
4. Mở thư mục vừa giải nén. Nếu bên trong còn một thư mục cùng tên, mở tiếp.

**Đúng chỗ khi** bạn thấy `chay.py`, `cau_hinh.yaml`, `requirements.txt` và thư mục `data` nằm cạnh nhau. Từ đây, ta gọi chỗ này là **thư mục gốc**. Giữ cửa sổ này mở.

> Nếu đã có mã nguồn trên máy, bạn chỉ cần mở thư mục chứa `chay.py`. Hãy dùng các tệp của cùng một phiên bản dự án.

### Bước 2. Tải đủ ba bảng dữ liệu

Trong thư mục gốc, mở **data** rồi mở **raw**. Nếu thiếu thư mục `raw`, nhấn **Ctrl + Shift + N** và đặt tên là `raw`.

Bấm lần lượt ba liên kết trong cột đầu. Mỗi liên kết tải một tệp CSV, tức một bảng dữ liệu. Tổng dung lượng khoảng 255 MB.

| Bấm để tải | Tên tệp phải giữ nguyên | Một dòng mô tả |
|---|---|---|
| [Vụ tai nạn](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv) | `dft-road-casualty-statistics-collision-last-5-years.csv` | Một vụ tai nạn |
| [Phương tiện](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-vehicle-last-5-years.csv) | `dft-road-casualty-statistics-vehicle-last-5-years.csv` | Một xe liên quan |
| [Nạn nhân](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-last-5-years.csv) | `dft-road-casualty-statistics-casualty-last-5-years.csv` | Một người bị thương hoặc tử vong |

1. Mở **Downloads**, chọn đúng ba tệp vừa tải rồi nhấn **Ctrl + C**.
2. Quay lại thư mục **raw**, nhấn **Ctrl + V**. Đặt ba tệp ngay trong đó.
3. Nếu không thấy đuôi `.csv`, bật **View → Show → File name extensions** trên Windows 11 hoặc **View → File name extensions** trên Windows 10. Xóa phần thừa như ` (1)` trong tên nếu có. Đừng thêm đuôi `.csv` lần thứ hai.
4. Nhấn **Alt + ↑** hai lần để trở về thư mục gốc.

**Kiểm tra phiên bản dữ liệu.** Các liên kết “last-5-years” có thể đổi nội dung khi DfT công bố năm mới. Để tái lập kết quả 2021–2025, hãy đối chiếu với [kích thước và mã SHA-256 của ba tệp gốc](data/raw/CACH_LAY_DU_LIEU.md). Nếu khác, hãy xin nhóm bản dữ liệu đúng kỳ trước khi đối chiếu kết quả.

<details>
<summary>Cách kiểm tra SHA-256 trên Windows</summary>

SHA-256 giống như dấu vân tay của tệp. Mở cửa sổ lệnh theo bước 3 rồi chạy dòng sau.

```bat
powershell -NoProfile -Command "Get-FileHash -Algorithm SHA256 -Path 'data/raw/*.csv' | Format-List Path,Hash"
```

Với từng tên tệp ở dòng `Path`, so sánh chuỗi `Hash` với mã trong bảng hướng dẫn. Chữ hoa và chữ thường có giá trị như nhau.

</details>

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

- Khi thấy `Kich thuoc truoc khi lam sach:`, chương trình đã đọc được cả ba bảng.
- Khi thấy `Dang thuc hien Bootstrap`, chương trình đang lặp lại phép tính nhiều lần để ước lượng độ bất định. Bước này có thể mất thời gian. Hãy để cửa sổ mở.
- Khi thấy cả ba dòng dưới đây và dấu `>` hiện lại, quá trình đã hoàn tất. Phần `...` sẽ được thay bằng đường dẫn hoặc thời gian thực tế.

```text
Da xuat thanh cong 8 bieu do PNG.
Da xuat bao cao tong hop: ...
Tong thoi gian thuc thi: ... giay
```

**Xem ảnh đầu tiên ngay** bằng cách chạy lệnh sau rồi nhấp đúp vào ảnh trong thư mục vừa mở.

```bat
explorer ket_qua\hinh\vi_tri_ngoi
```

Ảnh được lưu thành tệp, nên bạn sẽ không thấy cửa sổ biểu đồ tự bật lên. Bản tải về có thể đã chứa kết quả mẫu. Hãy xem **Date modified** (Ngày sửa đổi) của `ket_qua/tom_tat.json` để chắc chắn tệp vừa được cập nhật. Mở bằng Notepad và tìm `"trang_thai": "Thanh cong"`.

### Bước 7. Chạy kiểm thử bằng pytest

Quay lại cửa sổ có `(.venv)`. Lệnh sau chạy các bài kiểm tra tự động trong thư mục `tests`.

```bat
python -m pytest tests -q
```

Đọc dòng cuối. Ví dụ, `8 passed` nghĩa là có 8 bài kiểm tra đã đạt. Số thực tế có thể khác. Nếu có `failed` hoặc `error`, chạy lệnh sau để dừng tại lỗi đầu tiên và xem tên bài kiểm tra.

```bat
python -m pytest tests -x -v
```

Nếu chỉ muốn kiểm tra phần ghép bảng, dùng `python -m pytest tests/test_ghep_bang.py -v`.

<a id="chay-lai"></a>

## Lần sau mở lại đồ án

Mở thư mục chứa `chay.py`, nhấn **Alt + D**, gõ `cmd` và nhấn **Enter**. Nếu dữ liệu và thư viện vẫn còn nguyên, chỉ cần chạy hai dòng sau.

```bat
.venv\Scripts\activate.bat
python chay.py
```

Khi làm xong, gõ `deactivate` hoặc đóng cửa sổ.

<a id="ket-qua"></a>

## Đọc kết quả từ đâu?

### Thử đọc biểu đồ vị trí ngồi

![Ba cặp cột so sánh tỷ lệ KSI giữa ghế trước và ghế sau](ket_qua/hinh/vi_tri_ngoi/vi_tri_ngoi_ty_le_ksi.png)

Mỗi cặp cột so sánh ghế trước với ghế sau. Cột càng cao thì tỷ lệ KSI càng lớn. Đọc từ trái sang phải.

1. **Toàn mẫu hợp lệ** gồm tất cả hành khách đáp ứng điều kiện của phân tích vị trí ngồi.
2. **Thô trên mẫu chung** chỉ giữ những bối cảnh có đủ người để so sánh hai vị trí. Ví dụ, một bối cảnh gồm hành khách cùng nhóm tuổi, cùng loại xe, cùng giới hạn tốc độ và cùng năm.
3. **Chuẩn hóa trên mẫu chung** dùng lại những người ở bước 2, nhưng cho mỗi bối cảnh cùng một trọng số ở cả hai nhóm ghế. Nhờ vậy, một nhóm có nhiều hành khách đi trên đường giới hạn tốc độ cao hơn sẽ ít làm lệch phép so sánh hơn.

**Ví dụ từ [kết quả mẫu của nhóm](ket_qua/tom_tat.json)**

| Cách tính trên cùng mẫu | Ghế trước | Ghế sau | Ghế sau trừ ghế trước |
|---|---:|---:|---:|
| Thô | 16,34% | 17,09% | +0,75 điểm phần trăm |
| Chuẩn hóa | 15,56% | 19,09% | +3,53 điểm phần trăm |

Trong mẫu này, tỷ lệ KSI ở ghế sau cao hơn ghế trước và khoảng cách tăng sau chuẩn hóa. Đây là mối liên hệ quan sát được. Chỉ riêng kết quả này chưa đủ để kết luận vị trí ngồi gây ra khác biệt.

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
<summary>Tra cứu đầy đủ 20 bảng phân tích trong ba thư mục con</summary>

Mỗi tệp bắt đầu bằng tên thư mục của nó. Ví dụ, trong `vi_tri_ngoi`, phần đuôi `_tong_the.csv` ứng với `vi_tri_ngoi_tong_the.csv`.

**Tuổi phương tiện (5 bảng) và vị trí ngồi (6 bảng)**

| Phần đuôi tên tệp | Nội dung |
|---|---|
| `_tong_the.csv` | Số liệu theo nhóm trước khi giới hạn về các bối cảnh đủ mẫu |
| `_so_sanh.csv` | Tỷ lệ thô, tỷ lệ chuẩn hóa và chênh lệch giữa các nhóm |
| `_phan_tang.csv` | Kết quả chi tiết theo từng bối cảnh, còn gọi là từng tầng |
| `_chat_luong.csv` | Thông tin về dữ liệu dùng được và các giới hạn của mẫu |
| `_do_nhay.csv` | Kết quả thay đổi thế nào khi tăng hoặc giảm số người tối thiểu cần có để so sánh |
| `_bootstrap.csv` | Chỉ có ở vị trí ngồi. Ước lượng độ bất định bằng cách lấy mẫu lại nhiều lần |

**Tuổi nạn nhân (9 bảng)**

| Phần đuôi tên tệp | Nội dung |
|---|---|
| `_bang_11_nhom.csv`, `_bang_5_nhom.csv` | Thống kê theo 11 nhóm tuổi ban đầu và 5 nhóm sau khi gộp |
| `_bang_ket_qua_chinh.csv` | So sánh tỷ lệ KSI giữa các nhóm tuổi |
| `_bang_trong_so_chinh.csv` | Mức đóng góp của từng bối cảnh vào kết quả chuẩn hóa |
| `_bang_n.csv`, `_bang_ksi.csv` | Tổng số nạn nhân và số nạn nhân KSI theo bối cảnh và nhóm tuổi |
| `_bang_nhay_cam_tong_quan.csv`, `_bang_nhay_cam_theo_tuoi.csv` | Ảnh hưởng của việc thay đổi ngưỡng số mẫu, xét chung và theo tuổi |
| `_bang_bootstrap.csv` | Độ bất định của kết quả theo nhóm tuổi |

</details>

### Tìm 8 biểu đồ

Mở `ket_qua/hinh/`, chọn thư mục bên dưới rồi mở ảnh PNG. Các số 01–04 nằm trong tên ảnh.

| Thư mục | Ảnh | Cách đọc |
|---|---|---|
| `tuoi_phuong_tien` | 01 | So sánh tỷ lệ KSI của ba nhóm tuổi xe |
| `tuoi_phuong_tien` | 02 | Xem tỷ lệ từng nhóm thay đổi thế nào sau chuẩn hóa |
| `tuoi_phuong_tien` | 03 | So sánh các trường hợp có và thiếu thông tin tuổi xe |
| `vi_tri_ngoi` | `vi_tri_ngoi_ty_le_ksi.png` | Đọc ba cặp cột như ví dụ ở trên |
| `tuoi_nan_nhan` | 01 | Tìm nhóm tuổi có tỷ lệ KSI cao nhất trong năm nhóm |
| `tuoi_nan_nhan` | 02 | So sánh tỷ lệ thô và chuẩn hóa của từng nhóm tuổi |
| `tuoi_nan_nhan` | 03 | Xem còn giữ được bao nhiêu phần trăm mẫu khi đổi ngưỡng |
| `tuoi_nan_nhan` | 04 | Xem khoảng tin cậy 95%. Khoảng càng rộng thì ước lượng càng kém chính xác |

<a id="sua-loi"></a>

## Khi gặp lỗi

Đọc dòng cuối cùng của thông báo lỗi trước. Nếu cửa sổ đã đóng, hãy mở `ket_qua/nhat_ky.log` bằng Notepad nếu tệp đã được tạo. Kéo xuống cuối để xem lần chạy mới nhất.

| Dấu hiệu | Cách xử lý |
|---|---|
| `python is not recognized` hoặc mở Microsoft Store | Quay lại bước 3. Nếu `py --version` chạy được, dùng `py -m venv .venv` để tạo môi trường rồi bật nó như bước 4. |
| `can't open file` kèm `chay.py` | Mở đúng thư mục chứa `chay.py` rồi gõ `cmd` trên thanh địa chỉ. |
| Không thấy `(.venv)` hoặc PowerShell báo chặn chạy script | Mở **cmd** như bước 3 rồi chạy `.venv\Scripts\activate.bat`. |
| `ModuleNotFoundError` hoặc `No module named pytest` | Bật lại môi trường ở bước 4 và cài lại thư viện ở bước 5. |
| `No matching distribution found` | Kiểm tra tên gói báo lỗi, phiên bản Python và kết nối mạng. Thử lại bước 5 với Python 3.14 64-bit. Nếu vẫn lỗi, gửi nhóm dòng báo lỗi có tên và phiên bản gói. |
| Không tìm thấy CSV hoặc báo thiếu cột | Gõ `dir data\raw\*.csv`. Đối chiếu ba tên với bước 2, kiểm tra đuôi kép `.csv.csv` và phiên bản dữ liệu. |
| `Thieu khoa cau hinh` | Kiểm tra `chay.py`, `cau_hinh.yaml` và `src` có cùng phiên bản. Nếu đã trộn nhiều bản, tải lại ZIP vào thư mục mới và chép ba CSV vào đó. |
| `PermissionError` khi ghi kết quả | Đóng tệp đang mở trong Excel, kiểm tra quyền ghi vào thư mục rồi chạy lại. |
| Chưa thấy ảnh khi đang chạy Bootstrap | Chờ dòng `Tong thoi gian thuc thi`. Nếu xuất hiện `Traceback`, đọc dòng lỗi cuối cùng. |

<a id="thu-muc"></a>

## Bản đồ thư mục

| Tệp hoặc thư mục | Dùng để làm gì? |
|---|---|
| [chay.py](chay.py) | Điểm bắt đầu để chạy toàn bộ đồ án |
| [cau_hinh.yaml](cau_hinh.yaml) | Lưu đường dẫn, năm phân tích, nhóm tuổi và các ngưỡng so sánh |
| [requirements.txt](requirements.txt) | Danh sách thư viện và phiên bản cần cài |
| `data/raw/` | Nơi bạn đặt ba tệp CSV gốc |
| `data/external/` | Dữ liệu bổ sung nếu có |
| `data/interim/` | Nơi dành cho dữ liệu trung gian, có thể trống sau khi chạy |
| `data/processed/bang_gop.csv` | Bảng đã ghép, mỗi dòng ứng với một nạn nhân. Chương trình tự tạo tệp này |
| [src/tai_nan_giao_thong/](src/tai_nan_giao_thong/) | Mã đọc, làm sạch, ghép, phân tích dữ liệu và vẽ biểu đồ |
| [notebooks/](notebooks/) | Các sổ tay để xem từng bước khám phá và phân tích dữ liệu |
| [tests/](tests/) | Các bài kiểm tra tự động |
| `ket_qua/` | Chứa bảng trong `bang/`, ảnh trong `hinh/`, báo cáo `tom_tat.json` và nhật ký `nhat_ky.log` |

## Thành viên và phân công

| Thành viên | Công việc phụ trách |
|---|---|
| Đức Huy | Xây dựng lớp cơ sở dùng chung cho các bộ làm sạch và kiểm tra cách xử lý lỗi dữ liệu |
| Tuấn Đạt | Xây dựng bộ nhận diện bảng, tích hợp làm sạch tự động và viết hướng dẫn sử dụng |
| Gia Đạt | Thiết lập cấu hình, xây dựng lớp đọc cấu hình và xử lý dữ liệu phương tiện |

Cả ba thành viên cùng tham gia khám phá dữ liệu, kiểm thử và đối chiếu kết quả phân tích.
