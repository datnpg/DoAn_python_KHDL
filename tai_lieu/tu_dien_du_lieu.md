# Bảng vụ tai nạn và quy ước thống kê làm sạch

## Bảng Collisions

Mỗi dòng là một vụ. Bảng nguồn 2021–2025 có 513.801 dòng và 44 cột.
Quy trình ghép nạp 18 cột theo `nap.collisions.cot` và chọn 13 cột theo
`lam_sach.collisions.cot_phan_tich`. Notebook đọc cả 44 cột để kiểm tra tọa độ.
Mã phân loại trong CSV là các số nguyên. Bảng dưới ghi cách dùng chúng cho phân tích độ tuổi.
Miền bối cảnh trong YAML chỉ áp dụng khi cột đó được chọn để phân tầng.
Nguồn đối chiếu là trang hướng dẫn và bảng mã dành cho tệp công khai năm 2025 của DfT.
[DfT Road safety open data](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data#guidance-and-documentation)

| Cột | Ý nghĩa, kiểu và cách xử lý |
|---|---|
| `collision_index` | Khóa vụ dạng chuỗi. Bỏ khoảng trắng đầu cuối, bảo toàn số 0 đầu. Báo lỗi khi thiếu hoặc trùng sau chuẩn hóa. |
| `collision_ref_no` | Mã tham chiếu dạng chuỗi. Cùng quy tắc với mã vụ, cho phép thiếu theo cấu hình khóa mặc định. |
| `date`, `time`, `collision_year` | Ngày nguồn theo ngày/tháng/năm chuyển sang datetime. Giờ chuyển sang chuỗi HH:MM. Năm là Int64 và phải khớp năm của ngày khi có ngày. |
| `speed_limit` | Giới hạn tốc độ (mph), chuyển sang Int64. Mã -1 và 99 thành NA. Miền dùng để phân tầng là 20, 30, 40, 50, 60, 70. |
| `road_type` | Loại đường. 1 vòng xuyến, 2 một chiều, 3 đường đôi, 6 đường đơn, 7 nhánh nối, 12 nhóm một chiều/nhánh nối. Mã 9 là chưa rõ. |
| `first_road_class` | Cấp đường chính. Các mã 1–6 tương ứng motorway, A(M), A, B, C và đường chưa xếp hạng. Mã 6 có ý nghĩa nghiệp vụ. |
| `light_conditions` | 1 ban ngày. Các mã 4–7 đều là trời tối, lần lượt có đèn bật, đèn tắt, không có đèn, chưa biết tình trạng đèn. |
| `weather_conditions` | 1–3 trời quang, mưa, tuyết khi không có gió mạnh. 4–6 tương ứng khi có gió mạnh. 7 sương mù, 8 thời tiết khác, 9 chưa rõ. |
| `road_surface_conditions` | Mã 1–7 ứng với khô, ướt, tuyết, băng, ngập, dầu và bùn. Mã 9 là người tự khai chưa biết. |
| `urban_or_rural_area` | 1 đô thị, 2 nông thôn, 3 chưa phân vùng. Chỉ 1 và 2 xác định bối cảnh đô thị/nông thôn. |
| `police_force` | Mã đơn vị cảnh sát. Danh sách cho kỳ nghiên cứu nằm trong YAML. Theo DfT, các mã Scotland 91–98 ngừng sử dụng năm 2019, cùng năm bắt đầu dùng 99 cho Police Scotland. |
| `collision_injury_based` | 0 ghi nhận theo mức độ nghiêm trọng, 1 theo mã thương tích. Cả hai mã đều hợp lệ. |
| `collision_severity`, `day_of_week`, `number_of_vehicles`, `number_of_casualties` | Mức nghiêm trọng của vụ, ngày trong tuần, số xe và số nạn nhân. Nạp để đối chiếu, giữ giá trị nguồn. KSI tính từ mức thương tích của từng nạn nhân. |
| `latitude`, `longitude`, `location_easting_osgr`, `location_northing_osgr` | Tọa độ địa lý (độ) và tọa độ lưới (mét). Giữ nguyên trong bảng đầy đủ, bỏ khi chọn cột ghép. |

Mã -1 trong các trường đường, ánh sáng, thời tiết và khu vực biểu thị thiếu hoặc ngoài miền.
Các cột bổ sung giữ mã gốc trong bảng sạch. Khi phân tầng, chỉ các mã trong miền có nghĩa
được giữ lại. Quy tắc này cũng áp dụng cho `casualty_class` của bảng nạn nhân
(1 người điều khiển, 2 hành khách, 3 người đi bộ). Năm lấy theo khoảng nghiên cứu trong YAML.

## Quyết định dựa trên tệp nguồn

| Khuyết tật hoặc tình huống | Xử lý | Căn cứ |
|---|---|---|
| Tọa độ thiếu hoặc bằng 0 | Giữ bản ghi và loại tọa độ khỏi biến phân tích. | Cả bốn cột tọa độ đều thiếu 53 ô mỗi cột, mỗi cột có 0 giá trị bằng 0. Câu hỏi nghiên cứu dùng bối cảnh đường và nạn nhân. |
| Mã tốc độ đặc biệt | Ba ô -1 thành NA. | Cả ba xuất hiện năm 2024. Tệp nguồn không có mã 99 ở cột này. |
| Khác biệt giữa các năm | Dùng danh mục đối chiếu theo kỳ nghiên cứu. | Ví dụ -1 ở cấp đường xuất hiện năm 2025, -1 ở khu vực xuất hiện năm 2023. Sự xuất hiện của mã thiếu chưa chứng minh định nghĩa mã thay đổi. |
| Bối cảnh thiếu hoặc ngoài miền | Giữ nạn nhân đủ điều kiện trong tỷ lệ thô toàn mẫu. Loại khỏi phân tầng khi thiếu một thành phần bối cảnh. | Một mã thời tiết chưa rõ không mô tả được điều kiện thời tiết. Không áp dụng cùng một danh sách mã thiếu cho mọi cột. |
| Trùng bản ghi hoặc xung đột khóa | Loại các bản sao trùng toàn bộ cột đầu vào, giữ dòng đầu tiên; báo lỗi nếu cùng khóa nhưng nội dung khác nhau sau chuẩn hóa khóa. | Tệp vụ có 0 dòng lặp hoàn toàn và 0 khóa vụ lặp. Nhiều xe hoặc nạn nhân cùng một vụ là quan hệ hợp lệ. |
| Mô tả tự do | Không trích xuất văn bản trong phân tích này. | Trong 44 cột, tám cột đọc ra dạng văn bản là hai mã vụ, ngày, giờ và bốn mã địa lý/hành chính. Không có trường tường thuật vụ tai nạn. |

## Quy ước đối chiếu trước và sau

`thong_ke_lam_sach(truoc, sau)` dùng cấu hình mặc định. Khi điều phối bằng YAML riêng,
dùng `ThongKeLamSach(cau_hinh, ten_bang).dem(truoc, sau)` với chính cấu hình đã làm sạch.
Khóa mặc định là mã vụ, mã vụ + số thứ tự xe, hoặc mã vụ + số thứ tự nạn nhân.
Căn chỉnh theo giá trị khóa đã chuẩn hóa, kể cả khi kết quả đổi thứ tự hoặc đặt lại index.
Chỉ đối chiếu các cột có ở cả hai bảng.

| Chỉ số | Đơn vị và quy ước |
|---|---|
| `gia_tri_thieu` | Số ô có mã thiếu hoặc giá trị bất thường được cấu hình chuyển thành NA trên các dòng khớp. Hai ô vốn cùng thiếu đóng góp 0; chuyển giá trị hợp lệ thành NA hoặc tự điền NA gây lỗi. |
| `ban_ghi_trung` | Số bản sao ngoài dòng đầu trùng toàn bộ cột nguồn đã được bỏ, với khóa còn đúng một dòng ở bảng sau. Nếu cả khóa bị lọc thì không quy nguyên nhân cho trùng. |
| `kieu_sai` | Số ô được sửa biểu diễn hoặc kiểu theo quy tắc đã biết, ví dụ bỏ khoảng trắng ở mã, chuyển chuỗi số thành số nguyên hoặc sửa 7:05 thành 07:05. Hai số bằng nhau dù dtype khác và ngày CSV vốn đúng định dạng đều đóng góp 0. |
| `danh_muc_chuan_hoa` | Số ô có nhãn thương tích được chuẩn hóa về mã số hoặc mã số đổi sang nhãn chuẩn theo giao diện tùy chọn. Việc chỉ đổi dtype mà giữ giá trị đóng góp 0. |

Mỗi ô khớp chỉ thuộc tối đa một nhóm. Dòng bị lọc và cột bị bỏ không tạo sự kiện sửa ô.
Hai bảng chỉ cho biết thay đổi cuối cùng. Khi khóa mâu thuẫn, phát sinh khóa mới hoặc
thay đổi giá trị không đối chiếu được theo quy tắc, hàm báo `DuLieuError`.
Tệp mẫu tổng hợp `tests/du_lieu_mau/nan_nhan_4_loi.csv` có ba dòng, gồm một bản sao
hoàn toàn giống nhau, một mã thiếu -1, một mã vụ có khoảng trắng, hai số thứ tự
nạn nhân được nạp dưới dạng chuỗi và hai nhãn thương tích khác kiểu chữ.
Kiểm thử gọi trực tiếp `sau = lam_sach(truoc)` rồi `thong_ke_lam_sach(truoc, sau)`.
Đáp số lần lượt là 1 ô thiếu, 1 dòng trùng, 3 ô sửa biểu diễn và 2 ô chuẩn hóa danh mục.
Tệp này là minh chứng tổng hợp để kiểm thử tình huống có lỗi, không phải dữ liệu nguồn DfT.
Giữ mã thương tích 1/2/3 cho phân tích KSI; nhãn Fatal/Serious/Slight không phân biệt
chữ hoa, chữ thường và khoảng trắng được ánh xạ về đúng mã. Nhãn ngoài bảng mã gây lỗi.

Miền danh mục kiểm tra trong YAML: loại xe và vị trí va chạm đầu tiên; giới tính,
vị trí hành khách, loại nạn nhân và cách ghi nhận thương tích. Giữ mã 9/99 chưa biết
khi là mã hợp lệ; không gộp tất cả mã này thành -1. Không loại dòng chỉ vì thuộc
loại xe ngoài nhóm ô tô/taxi. Mã giới tính 3 (không rõ) và 9 (mã lịch sử) được giữ
riêng. Đối chiếu [STATS20 2024](https://assets.publishing.service.gov.uk/media/6925a35433d088f6d5da2cf0/STATS20_2024_specification.pdf)
và mã quan sát được trong notebook; cấu hình cho phép cập nhật khi lược đồ nguồn thay đổi.
Các miền bối cảnh phân tầng vẫn là quy tắc riêng, không xóa bản ghi chỉ vì không đủ
điều kiện phân tầng.

## Bảng Vehicles – Phương tiện

Mỗi dòng đại diện cho một phương tiện liên quan đến một vụ tai nạn giao thông.

- **Nguồn:** Department for Transport (DfT), Road Safety Open Data, 2021–2025.
- **Tệp:** `data/raw/dft-road-casualty-statistics-vehicle-last-5-years.csv`.
- **Số dòng:** 937.265 theo báo cáo ghép bảng đã lưu.
- **Số cột nạp và chọn để ghép:** 7.
- **Khóa chính:** (`collision_index`, `vehicle_reference`).
- **Khóa ngoại:** `collision_index` tham chiếu đến bảng Collisions.

### Từ điển các thuộc tính

| Tên cột | Kiểu sau làm sạch | Ý nghĩa và đơn vị | Quy tắc xử lý |
|---|---|---|---|
| `collision_index` | string | Mã vụ tai nạn. | Loại bỏ khoảng trắng thừa, giữ số 0 đầu; không được thiếu. |
| `vehicle_reference` | Int64 | Số thứ tự xe trong vụ tai nạn. | Số nguyên dương, không được thiếu; kết hợp với mã vụ tạo khóa duy nhất. |
| `age_of_vehicle` | Int64 | Tuổi phương tiện, tính bằng năm. | Chuẩn hóa mã thiếu; tuổi phải là số nguyên không âm; giá trị bất thường 2023 chuyển thành NA. |
| `vehicle_type` | Int64 | Mã loại phương tiện. | Chuẩn hóa mã thiếu, chuyển sang số nguyên. Mã 8 và 9 dùng trong phân tích tuổi xe và vị trí ngồi. |
| `first_point_of_impact` | Int64 | Vị trí va chạm đầu tiên. | Chuẩn hóa mã thiếu và chuyển sang số nguyên; giữ mã 0 vì có ý nghĩa nghiệp vụ. |
| `age_of_driver` | Int64 | Tuổi người điều khiển, tính bằng năm. | Chuẩn hóa mã thiếu; tuổi phải là số nguyên không âm. |
| `collision_year` | Int64 | Năm xảy ra tai nạn. | Không được thiếu; phải trùng với bốn ký tự đầu của collision_index. |

`Int64` là kiểu số nguyên nullable của pandas, hỗ trợ giá trị thiếu.

### Mã phân loại phục vụ nghiên cứu

| Thuộc tính | Mã | Ý nghĩa |
|---|---:|---|
| `vehicle_type` | 8 | Taxi hoặc xe thuê có lái |
| `vehicle_type` | 9 | Ô tô con |
| `first_point_of_impact` | 0 | Không va chạm |
| `first_point_of_impact` | 1 | Phía trước |
| `first_point_of_impact` | 2 | Phía sau |
| `first_point_of_impact` | 3 | Phía ngoài, xa lề đường (offside) |
| `first_point_of_impact` | 4 | Phía sát lề đường (nearside) |

Các mã khác tra cứu trong Open dataset data guide của DfT. Bộ làm sạch chuẩn hóa kiểu mã phân loại, không giới hạn toàn bộ bảng Vehicles chỉ còn mã xe 8 và 9.

### Quy tắc xử lý dữ liệu thiếu và kiểm tra chất lượng

- Các mã thiếu chung: -1, "-1.0", chuỗi rỗng, NONE, NA, NAN, NULL. Nhận diện không phân biệt chữ hoa/thường và bỏ khoảng trắng thừa.
- Tuổi xe bằng 2023 được chuyển thành NA theo cấu hình dự án. Điều này không có nghĩa là loại các vụ xảy ra năm 2023.
- Tuổi phương tiện bằng 0 là hợp lệ; không thay thế giá trị thiếu bằng 0 hoặc trung bình.
- Khóa chính phải đầy đủ và duy nhất sau khi bỏ bản sao. Cùng khóa nhưng dữ liệu khác nhau, giá trị sai kiểu, khóa không hợp lệ và năm không nhất quán gây `DuLieuError`.
- Bộ làm sạch giữ thứ tự các dòng, chỉ bỏ bản sao trùng hoàn toàn nếu có và không sửa bảng gốc.

### Phân nhóm tuổi phương tiện

| Nhóm | Khoảng tuổi (năm) |
|---|---|
| 0–5 | Từ 0 đến 5 |
| 6–10 | Từ 6 đến 10 |
| 11+ | Từ 11 trở lên |

Nhóm 0–5 là nhóm tham chiếu. Phân tích sử dụng nạn nhân là người điều khiển hoặc hành khách (casualty_class 1, 2) trên ô tô/taxi (vehicle_type 8, 9), có mức thương tích hợp lệ. Tuổi xe hợp lệ là số nguyên hữu hạn, không âm và khác 2023. Tỷ lệ KSI được tính ở cấp nạn nhân, không phải cấp xe.

### Hạn chế dữ liệu

- Tuổi phương tiện bị thiếu; những nạn nhân liên quan đến xe thiếu tuổi có thể khác nhóm đủ thông tin. Theo báo cáo ghép đã lưu, tỷ lệ thiếu tuổi xe ở cấp nạn nhân là 23,5143%, không phải tỷ lệ trên số xe.
- Dữ liệu không cung cấp đầy đủ quãng đường di chuyển, tình trạng bảo dưỡng và tần suất sử dụng xe để đánh giá rủi ro trên mỗi đơn vị phơi nhiễm.
- Chỉ kết luận về mối liên hệ mô tả giữa tuổi xe và mức độ thương tích; không khẳng định quan hệ nhân quả.

### Tài liệu tham chiếu

- [DfT – Road safety open data và Open dataset data guide](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data#guidance-and-documentation).
- [Cấu hình dự án](../cau_hinh.yaml), [bộ làm sạch Vehicles](../src/tai_nan_giao_thong/lam_sach_vehicles.py), [phân tích tuổi phương tiện](../src/tai_nan_giao_thong/phan_tich_tuoi_phuong_tien.py).
- [Báo cáo chất lượng ghép bảng](../ket_qua/bang/bao_cao_chat_luong_ghep_bang.json).

## Bảng Casualties

Mỗi dòng ghi nhận một người bị thương hoặc tử vong trong một vụ tai nạn. Tệp `data/raw/dft-road-casualty-statistics-casualty-last-5-years.csv` của nhóm có **652.821 nạn nhân thuộc 513.801 vụ** trong giai đoạn 2021–2025.

### Kích thước và khóa liên kết

| Bước | Số dòng | Số cột | Phạm vi |
|---|---:|---:|---|
| Đọc CSV trong notebook 01 và 02 | 652.821 | 24 | Toàn bộ thuộc tính nguồn |
| Nạp theo `nap.casualties.cot` và làm sạch | 652.821 | 13 | Các cột được cấu hình để nạp. Bộ làm sạch giữ các cột đầu vào. |
| Chọn theo `lam_sach.casualties.cot_phan_tich` | 652.821 | 12 | Bỏ `bus_or_coach_passenger` vì so sánh vị trí ngồi chỉ xét ô tô con và taxi. |

- **Khóa chính** là cặp `(collision_index, casualty_reference)`. Số thứ tự nạn nhân chỉ có ý nghĩa trong từng vụ.
- **Ghép với Collisions** bằng `collision_index` để lấy bối cảnh của vụ tai nạn.
- **Ghép với Vehicles** bằng `(collision_index, vehicle_reference)` để lấy thông tin phương tiện. Nhiều nạn nhân có thể cùng liên quan đến một xe nên cặp này có thể lặp.

### Từ điển các thuộc tính

Kiểu dữ liệu dưới đây là kiểu pandas sau khi chạy `BoLamSachCasualty.lam_sach()`. Kiểu `Int64` hỗ trợ giá trị thiếu `pd.NA`. Một số cột vẫn bắt buộc có giá trị theo quy tắc kiểm tra bên dưới.

| Thuộc tính | Kiểu | Ý nghĩa và mã phân loại |
|---|---|---|
| `collision_index` | `string` | Mã vụ tai nạn. Bốn ký tự đầu biểu thị năm. |
| `vehicle_reference` | `Int64` | Số thứ tự phương tiện liên quan đến nạn nhân trong vụ, nguyên dương. |
| `casualty_reference` | `Int64` | Số thứ tự nạn nhân trong vụ, nguyên dương. |
| `casualty_severity` | `Int64` | 1 tử vong (Fatal), 2 bị thương nặng (Serious), 3 bị thương nhẹ (Slight). Nhóm KSI gồm mã 1 và 2. |
| `age_of_casualty` | `Int64` | Tuổi tính theo năm tại thời điểm xảy ra vụ tai nạn, từ 0 đến 120 khi có dữ liệu. |
| `age_band_of_casualty` | `Int64` | Mã nhóm tuổi từ 1 đến 11, dùng để đối chiếu với tuổi và phân tầng khi so sánh. |
| `car_passenger` | `Int64` | 0 không thuộc diện hành khách, 1 ghế trước, 2 ghế sau, 3 người ngồi sau trên xe hai bánh, 9 không rõ. So sánh ghế trước và sau chỉ dùng 1 và 2. |
| `casualty_type` | `Int64` | Loại người tham gia giao thông theo phương tiện của nạn nhân. Người đi bộ mang mã 0. Xem bảng mã bên dưới. |
| `casualty_class` | `Int64` | Vai trò của nạn nhân. 1 người điều khiển, 2 hành khách, 3 người đi bộ. |
| `sex_of_casualty` | `Int64` | 1 nam, 2 nữ, 3 không rõ theo STATS20 2024, 9 không rõ trong dữ liệu lịch sử. |
| `collision_year` | `Int64` | Năm xảy ra vụ tai nạn, dùng để kiểm tra mã vụ và so sánh theo năm. |
| `casualty_injury_based` | `Int64` | Cách ghi nhận mức độ thương tích. 0 ghi trực tiếp mức độ, 1 suy ra từ mã thương tích. |
| `bus_or_coach_passenger` | `Int64` | Chỉ nạp và làm sạch. 0 không phải hành khách xe buýt/xe khách, 1 đang lên, 2 đang xuống, 3 đang đứng, 4 đang ngồi, 9 không rõ. |

### Mã nhóm tuổi và loại người tham gia giao thông

Các khoảng tuổi trong `lam_sach.casualties.nhom_tuoi` bao gồm cả hai đầu mút.

| Mã | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Tuổi | 0–5 | 6–10 | 11–15 | 16–20 | 21–25 | 26–35 | 36–45 | 46–55 | 56–65 | 66–75 | 76–120 |

Các mã `casualty_type` xuất hiện trong notebook 01 được diễn giải dưới đây. Ví dụ, một hành khách trên ô tô con có `casualty_class = 2` và `casualty_type = 9`.

| Mã | Ý nghĩa |
|---|---|
| 0, 1 | 0 người đi bộ, 1 người đi xe đạp |
| 2–5 | Xe máy theo dung tích xi-lanh (cm³). 2 đến 50, 3 trên 50 đến 125, 4 trên 125 đến 500, 5 trên 500 |
| 8, 9 | 8 taxi hoặc xe thuê có lái, 9 ô tô con |
| 10, 11 | 10 xe buýt nhỏ có 8–16 chỗ hành khách, 11 xe buýt hoặc xe khách có ít nhất 17 chỗ hành khách |
| 16–18 | 16 người cưỡi ngựa, 17 xe nông nghiệp, 18 tàu điện hoặc đường sắt nhẹ |
| 19–21 | Xe chở hàng theo khối lượng toàn bộ tối đa. 19 đến 3,5 tấn, 20 trên 3,5 và dưới 7,5 tấn, 21 từ 7,5 tấn |
| 22, 23, 33 | 22 xe hỗ trợ người hạn chế vận động, 23 xe máy điện, 33 phương tiện cá nhân có động cơ như xe scooter điện |
| 90, 97, 98, 99 | 90 phương tiện khác, 97 xe máy chưa rõ dung tích, 98 xe chở hàng chưa rõ khối lượng, 99 chưa rõ loại |
| -1 | Thiếu hoặc ngoài miền theo nguồn. Chương trình giữ nguyên mã này ở `casualty_type`. |

### Quy tắc làm sạch và lý do lựa chọn

1. **Kiểm tra cấu trúc và bản ghi trùng.** Kiểm tra 9 cột bắt buộc trước khi làm sạch và đủ 12 cột khi chọn thuộc tính. Chỉ bỏ bản sao trùng toàn bộ dòng đầu vào. Hai người cùng tuổi, cùng xe và cùng mức thương tích vẫn có thể là hai nạn nhân khác nhau.
2. **Kiểm tra khóa.** Bỏ khoảng trắng ở hai đầu mã vụ và giữ kiểu chuỗi để bảo toàn định danh. Hai số tham chiếu phải là số nguyên dương và đầy đủ. Khóa chính thiếu hoặc còn trùng sau khi loại bản sao gây `DuLieuError`, tránh đếm lặp khi ghép.
3. **Xử lý thiếu theo cột.** Nhận diện `-1`, `"-1.0"`, chuỗi rỗng, `NONE`, `NA`, `NAN`, `NULL` sau khi bỏ khoảng trắng và chuẩn hóa chữ hoa. Với tuổi, nhóm tuổi, giới tính và vị trí hành khách, thay bằng `pd.NA` và giữ dòng để dùng cho các phân tích khác. Với khóa và năm, báo lỗi nếu thiếu. Không điền 0 vì tuổi 0 và vị trí 0 đều có nghĩa riêng.
4. **Đối chiếu tuổi.** Tuổi và nhóm tuổi phải cùng thiếu hoặc cùng có dữ liệu. Khi có dữ liệu, tuổi phải nằm trong khoảng ứng với mã nhóm. Ví dụ, 25 tuổi thuộc nhóm 5, còn 26 tuổi thuộc nhóm 6. Báo lỗi khi lệch để tránh phân loại sai.
5. **Kiểm tra mã.** Từ chối số không nguyên. Kiểm tra các mã có dữ liệu của giới tính, vị trí hành khách, vai trò và cách ghi nhận thương tích theo `mien_danh_muc`. Giữ các mã không rõ hợp lệ. Với `casualty_type` và `bus_or_coach_passenger`, chương trình chỉ chuyển sang số nguyên, không tự đổi `-1` thành `pd.NA` hay kiểm tra toàn bộ bảng mã.
6. **Kiểm tra thương tích và năm.** Chuyển nhãn Fatal, Serious, Slight về mã tương ứng, không phân biệt hoa thường. Báo lỗi nếu thiếu hoặc ngoài ba mức để xác định đúng KSI. Năm phải khớp bốn ký tự đầu của mã vụ để tránh gán sai năm phân tích.

### Kết quả đối chiếu với notebook

Notebook 02 ghi nhận **0 dòng trùng hoàn toàn, 0 dòng sai năm và 0 dòng có tuổi lệch nhóm**. Số ô thiếu sau khi đổi mã `-1` như sau.

| Thuộc tính | Số ô thiếu |
|---|---:|
| `age_of_casualty` | 14.106 |
| `age_band_of_casualty` | 14.106 |
| `sex_of_casualty` | 6.304 |
| `car_passenger` | 2.926 |

Tuổi và nhóm tuổi cùng thiếu trên 14.106 dòng. Mỗi dòng này chỉ tương ứng với một nạn nhân. Notebook 01 còn ghi nhận 61 dòng có `casualty_type = -1`, được giữ riêng theo quy tắc ở trên.

### Tài liệu đối chiếu

- [Cấu hình nạp, làm sạch và phân tích](../cau_hinh.yaml), [bộ làm sạch Casualties](../src/tai_nan_giao_thong/lam_sach_casualties.py) và [hàm kiểm tra dùng chung](../src/tai_nan_giao_thong/tien_ich.py).
- [Notebook 01 – Khám phá Casualties](../notebooks/01_explore_casualties.ipynb) và [Notebook 02 – Làm sạch Casualties](../notebooks/02_clean_casualties.ipynb).
- [DfT – Dữ liệu mở và bảng mã](https://www.gov.uk/government/statistical-data-sets/road-safety-open-data#guidance-and-documentation) và [STATS20 2024 – mục 2.5, 3.6, 3.7, 3.15 và 3.16](https://assets.publishing.service.gov.uk/media/6925a35433d088f6d5da2cf0/STATS20_2024_specification.pdf).
