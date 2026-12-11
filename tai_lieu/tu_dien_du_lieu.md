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
| Trùng bản ghi hoặc xung đột khóa | Bộ làm sạch báo lỗi khi khóa trùng. | Tệp vụ có 0 dòng lặp hoàn toàn và 0 khóa vụ lặp. Nhiều xe hoặc nạn nhân cùng một vụ là quan hệ hợp lệ. |
| Mô tả tự do | Không trích xuất văn bản trong phân tích này. | Trong 44 cột, tám cột đọc ra dạng văn bản là hai mã vụ, ngày, giờ và bốn mã địa lý/hành chính. Không có trường tường thuật vụ tai nạn. |

## Quy ước đối chiếu trước và sau

`thong_ke_lam_sach(truoc, sau)` dùng cấu hình mặc định. Khi điều phối bằng YAML riêng,
dùng `ThongKeLamSach(cau_hinh, ten_bang).dem(truoc, sau)` với chính cấu hình đã làm sạch.
Khóa mặc định là mã vụ, mã vụ + số thứ tự xe, hoặc mã vụ + số thứ tự nạn nhân.
Căn chỉnh theo giá trị khóa đã chuẩn hóa, kể cả khi kết quả đổi thứ tự hoặc đặt lại index.
Chỉ đối chiếu các cột có ở cả hai bảng.

| Chỉ số | Đơn vị và quy ước |
|---|---|
| `gia_tri_thieu` | Số ô chuyển giữa có giá trị và NA trên các dòng khớp. Bao gồm mã quy ước thành NA. Hai ô vốn cùng thiếu đóng góp 0. |
| `ban_ghi_trung` | Số bản sao ngoài dòng đầu trùng toàn bộ cột nguồn đã được bỏ, với khóa còn đúng một dòng ở bảng sau. Nếu cả khóa bị lọc thì không quy nguyên nhân cho trùng. |
| `kieu_sai` | Số ô được sửa biểu diễn hoặc kiểu theo quy tắc đã biết, ví dụ bỏ khoảng trắng ở mã, chuyển chuỗi số thành số nguyên hoặc sửa 7:05 thành 07:05. Hai số bằng nhau dù dtype khác và ngày CSV vốn đúng định dạng đều đóng góp 0. |
| `danh_muc_chuan_hoa` | Số ô có mã thương tích được đổi sang đúng nhãn cấu hình. Việc chỉ đổi dtype sang category mà giữ giá trị đóng góp 0. |

Mỗi ô khớp chỉ thuộc tối đa một nhóm. Dòng bị lọc và cột bị bỏ không tạo sự kiện sửa ô.
Hai bảng chỉ cho biết thay đổi cuối cùng. Khi khóa mâu thuẫn, phát sinh khóa mới hoặc
thay đổi giá trị không đối chiếu được theo quy tắc, hàm báo `DuLieuError`.
Tệp mẫu `tests/du_lieu_mau/nan_nhan_lap.csv` có ba dòng. Kiểm thử minh họa loại một
bản sao đã xác minh trước khi gọi bộ làm sạch, rồi dịch nhãn thương tích. Đáp số lần lượt
là 1 ô thiếu, 1 dòng trùng, 3 ô sửa biểu diễn và 2 ô đổi nhãn.
