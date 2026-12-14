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

