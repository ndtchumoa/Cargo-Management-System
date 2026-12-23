# Cargo Management System

**Quản lý vận chuyển hàng hóa · Cơ sở dữ liệu (MI3090)**

[Mở ứng dụng](https://cargo-management-system-iz5o.vercel.app) · [Swagger UI](https://cargo-management-system-production-4399.up.railway.app/docs) · [Chạy trên máy](#chạy-trên-máy) · [Sơ đồ dữ liệu](database/README.md)

Cargo Management System giúp theo dõi đơn hàng từ lúc tiếp nhận đến khi giao hoặc hoàn trả. Mỗi đơn có thể đi qua nhiều kho. Trên từng chặng, người điều phối có thể tra cứu nhân viên phụ trách, xe được phân công và trạng thái vận đơn.

[![Tổng quan 20 đơn hàng mẫu, giá trị hàng và phí vận chuyển theo tháng](docs/overview.png)](https://cargo-management-system-iz5o.vercel.app)

## Đọc số liệu trên dashboard

Trong [bộ dữ liệu mẫu](database/data/InsertData.sql), tuyến Hà Nội – Đà Nẵng có nhiều đơn nhất với **5 đơn**, tổng giá trị hàng **6,2 triệu đồng**. Tuyến Hà Nội – Đà Nẵng – TP.HCM chỉ có **3 đơn** nhưng tổng giá trị hàng lên tới **15,5 triệu đồng**.

| Trang | Nội dung |
| --- | --- |
| Tổng quan | Trạng thái đơn hàng, các tuyến nhiều đơn và biểu đồ tách riêng giá trị hàng với phí vận chuyển ước tính |
| Đơn hàng | Tìm theo mã đơn, tên người gửi hoặc người nhận và xem lịch sử vận chuyển |
| Hóa đơn | Tra cứu số đơn, giá trị hàng, phí và tổng số tiền phải thu |
| Vận hành | Tìm ca làm, nhân viên, chặng đường và phương tiện theo từng lượt phân công |
| Phân tích | So sánh tỷ lệ hoàn trả, tình trạng xe và số vận đơn của từng cặp nhân viên – xe |
| Tối ưu lộ trình | Tìm tuyến ngắn nhất giữa hai kho và xem các xe đang hoạt động có đủ tải trọng |

## Tìm đường giữa hai kho

Với kiện hàng **5 kg** từ Hà Nội đến Cần Thơ, tuyến đề xuất đi qua Đà Nẵng và TP.HCM. Ba chặng dài lần lượt 760, 970 và 170 km. Tổng quãng đường ước tính là **1.900 km**, phí theo công thức của đồ án là **1.245.000 đồng**.

![Lộ trình Hà Nội – Cần Thơ và các xe đủ tải](docs/optimize.png)

Hệ thống dùng Dijkstra để tìm tuyến có tổng quãng đường ngắn nhất. Để đối chiếu, chương trình cũng tìm một tuyến có ít chặng nhất giữa cùng hai kho.

Trong 90 cặp điểm đi và đến có hướng giữa 10 kho mẫu, **19 cặp có đường đi**. Với cả 19 cặp, hai cách chọn tuyến cho cùng tổng quãng đường. Mạng mẫu có ít nhánh thay thế nên chưa cho thấy mức tiết kiệm quãng đường khi áp dụng Dijkstra.

[Xem cách đo và kết quả kiểm thử](docs/README.md)

## Chạy trên máy

```bash
git clone https://github.com/ndtchumoa/Cargo-Management-System.git
cd Cargo-Management-System
```

1. [Khởi tạo MySQL 8](database/README.md) và nạp dữ liệu mẫu. Nếu đã có cơ sở dữ liệu cũ, cập nhật cột khoảng cách trước khi chạy backend mới.
2. [Khởi động FastAPI](backend/README.md) trên cổng 8000.
3. [Chạy giao diện React](frontend/README.md) trên cổng 5173.

Bạn cũng có thể [chạy riêng thực nghiệm](backend/README.md#kiểm-thử-và-đo-hiệu-năng) với SQLite mà không cần cài MySQL.

## Thiết kế cơ sở dữ liệu

[![Sơ đồ thực thể và quan hệ của bài tập lớn](docs/erd.png)](docs/erd.png)

Mười bảng nghiệp vụ liên kết khách hàng, đơn hàng và hóa đơn với mạng lưới vận chuyển. Bảng phân công gắn nhân viên và phương tiện với từng chặng. Chi tiết vận đơn ghi nhận quá trình giao hàng của từng đơn trên chặng đó.

[Sơ đồ mở rộng](docs/eerd.png) · [Lược đồ SQL hiện tại](database/schema/CreateTab.sql) · [Tài liệu API](docs/api-spec.md)

## Quá trình phát triển

Nhóm 60 xây dựng mô hình dữ liệu MySQL trong bài tập lớn môn Cơ sở dữ liệu (MI3090). Sau môn học, [ndtchumoa](https://github.com/ndtchumoa) phát triển thêm API FastAPI, phân quyền bằng JWT, dashboard React, thuật toán tìm đường và triển khai ứng dụng trên Railway và Vercel.

[Giấy phép MIT](LICENSE)
