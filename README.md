# Cargo Management System

**Thiết kế hệ thống vận chuyển hàng hóa cho công ty vận tải và tối ưu lộ trình bằng thuật toán Dijkstra**

[Mở demo trực tuyến](https://cargo-management-system-iz5o.vercel.app) · [Chạy trên máy](#chạy-trên-máy) · [Kết quả](#kết-quả-thực-nghiệm) · [Tài liệu API](https://cargo-management-system-production-4399.up.railway.app/docs) · [Sơ đồ ERD](docs/erd.png)

Cargo Management System giúp theo dõi đơn hàng qua từng chặng, tra cứu hóa đơn và phân công vận chuyển. Hệ thống dùng thuật toán Dijkstra để tìm tuyến ngắn nhất trên mạng lưới **10 kho** và **10 chặng** trong bộ dữ liệu mẫu.

Trong **20 đơn hàng mẫu**, tuyến Hà Nội – Đà Nẵng có nhiều đơn nhất với **5 đơn**, tổng giá trị hàng **6,2 triệu đồng**. Tuyến Hà Nội – Đà Nẵng – TP.HCM chỉ có **3 đơn** nhưng tổng giá trị hàng đạt **15,5 triệu đồng**.

[![Tổng quan 20 đơn hàng mẫu, giá trị hàng và phí vận chuyển theo tháng](docs/overview.png)](https://cargo-management-system-iz5o.vercel.app)

## Chức năng

| Trang | Nội dung |
| --- | --- |
| Tổng quan | Trạng thái đơn hàng, các tuyến nhiều đơn và biểu đồ tách riêng giá trị hàng với phí vận chuyển ước tính |
| Đơn hàng | Tìm theo mã đơn, tên người gửi hoặc người nhận và xem lịch sử vận chuyển |
| Hóa đơn | Tra cứu số đơn, giá trị hàng, phí và tổng số tiền phải thu |
| Vận hành | Tìm ca làm, nhân viên, chặng đường và phương tiện theo từng lượt phân công |
| Phân tích | So sánh tỷ lệ hoàn trả, tình trạng xe và số vận đơn của từng cặp nhân viên – xe |
| Tối ưu lộ trình | Tìm tuyến ngắn nhất giữa hai kho và xem các xe đang hoạt động có đủ tải trọng |

## Kết quả thực nghiệm

### So sánh lộ trình

Với kiện hàng **5 kg** từ Hà Nội đến Cần Thơ, tuyến đề xuất đi qua Đà Nẵng và TP.HCM. Ba chặng dài lần lượt 760, 970 và 170 km. Tổng quãng đường ước tính là **1.900 km**, phí theo công thức của đồ án là **1.245.000 đồng**.

![Lộ trình Hà Nội – Cần Thơ và các xe đủ tải](docs/optimize.png)

Hệ thống dùng Dijkstra để tìm tuyến có tổng quãng đường ngắn nhất. Để đối chiếu, chương trình cũng tìm một tuyến có ít chặng nhất giữa cùng hai kho.

Trong 90 cặp điểm đi và đến có hướng giữa 10 kho mẫu, **19 cặp có đường đi**. Với cả 19 cặp, hai cách chọn tuyến cho cùng tổng quãng đường. Mạng mẫu có ít nhánh thay thế nên chưa cho thấy mức tiết kiệm quãng đường khi áp dụng Dijkstra.

### Hiệu năng API

Trên bộ dữ liệu mẫu gồm ba tháng, số truy vấn SQL để tổng hợp giá trị hàng và phí vận chuyển giảm từ **4 xuống 1**. Bảng dưới đây ghi lại thời gian phản hồi của phiên bản mới trong 50 lần chạy cục bộ với FastAPI và SQLite.

| API | Số truy vấn SQL mỗi lần | Trung vị | Phân vị 95 |
| --- | ---: | ---: | ---: |
| Tổng hợp theo tháng | 1 | 3,50 ms | 4,24 ms |
| Tìm lộ trình | 3 | 4,39 ms | 7,63 ms |

[Xem cách đo](docs/README.md) · [Chạy lại thực nghiệm](backend/README.md#kiểm-thử-và-đo-hiệu-năng)

## Chạy trên máy

```bash
git clone https://github.com/ndtchumoa/Cargo-Management-System.git
cd Cargo-Management-System
```

1. [Khởi tạo MySQL 8](database/README.md) và nạp dữ liệu mẫu. Nếu đã có cơ sở dữ liệu cũ, cập nhật cột khoảng cách trước khi chạy backend mới.
2. [Khởi động FastAPI](backend/README.md) trên cổng 8000.
3. [Chạy giao diện React](frontend/README.md) trên cổng 5173.

Bạn cũng có thể [chạy riêng thực nghiệm](backend/README.md#kiểm-thử-và-đo-hiệu-năng) với SQLite mà không cần cài MySQL.

## Tài liệu và mã nguồn

| Thư mục | Nội dung |
| --- | --- |
| [database](database/README.md) | Lược đồ MySQL, dữ liệu mẫu, trigger và hướng dẫn cập nhật cơ sở dữ liệu |
| [backend](backend/README.md) | API FastAPI, thuật toán Dijkstra, kiểm thử và đo hiệu năng |
| [frontend](frontend/README.md) | Giao diện React, biểu đồ Recharts và hướng dẫn chạy trên máy |
| [docs](docs/README.md) | Báo cáo, sơ đồ dữ liệu, ảnh giao diện và kết quả thực nghiệm |

## Thiết kế cơ sở dữ liệu

[![Sơ đồ thực thể và quan hệ của bài tập lớn](docs/erd.png)](docs/erd.png)

Mười bảng nghiệp vụ liên kết khách hàng, đơn hàng và hóa đơn với mạng lưới vận chuyển. Bảng phân công gắn nhân viên và phương tiện với từng chặng. Chi tiết vận đơn ghi nhận quá trình giao hàng của từng đơn trên chặng đó.

[Sơ đồ mở rộng](docs/eerd.png) · [Lược đồ SQL hiện tại](database/schema/CreateTab.sql) · [Tài liệu API](docs/api-spec.md)

## Quá trình phát triển

Nhóm 60 xây dựng mô hình dữ liệu MySQL trong bài tập lớn môn Cơ sở dữ liệu (MI3090). Sau môn học, [ndtchumoa](https://github.com/ndtchumoa) phát triển thêm API FastAPI, phân quyền bằng JWT, dashboard React, thuật toán tìm đường và triển khai ứng dụng trên Railway và Vercel.

[Giấy phép MIT](LICENSE)
