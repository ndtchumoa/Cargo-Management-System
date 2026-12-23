# Cơ sở dữ liệu vận chuyển

[Sơ đồ ERD](../docs/erd.png) · [Sơ đồ EERD](../docs/eerd.png) · [Lược đồ MySQL](schema/CreateTab.sql)

## Tạo cơ sở dữ liệu mẫu

Dùng MySQL 8.0.16 trở lên. Mở MySQL CLI từ thư mục gốc của dự án và chạy các lệnh sau trên môi trường mới. Tệp đầu tiên tạo và chọn `cargo_db`.

```sql
SOURCE database/schema/CreateTab.sql
SOURCE database/functions/Func_calCOD.sql
SOURCE database/data/InsertData.sql
SOURCE database/triggers/trigger1.sql
SOURCE database/triggers/trigger2.sql
```

Các bảng dữ liệu nghiệp vụ nằm trong [CreateTab.sql](schema/CreateTab.sql). FastAPI tạo thêm bảng tài khoản khi khởi động. Các tệp trong [functions](functions/) gồm cả tiện ích quản lý quyền và dọn dữ liệu. Chỉ chạy từng tệp khi cần.

## Cập nhật cơ sở dữ liệu cũ

Kiểm tra đúng cơ sở dữ liệu và sao lưu trước khi cập nhật. Nếu bảng `CHANG_DUONG` đã có `KHOANG_CACH_KM`, bỏ qua bước này. Với lược đồ cũ, chạy [migration 001](migrations/001_segment_distance.sql) một lần trước khi triển khai API mới.

```sql
USE cargo_db;
SHOW COLUMNS FROM CHANG_DUONG LIKE 'KHOANG_CACH_KM';
```

Nếu không có kết quả, chạy trong MySQL CLI từ thư mục gốc.

```sql
SOURCE database/migrations/001_segment_distance.sql
SELECT ID_CD, ID_DTC_BD, ID_DTC_KT FROM CHANG_DUONG WHERE KHOANG_CACH_KM IS NULL;
```

Migration dùng lại khoảng cách ước tính của phiên bản cũ khi cả mã chặng và hai đầu mút khớp với dữ liệu mẫu. Nếu dùng dữ liệu riêng, kiểm tra các giá trị này trước khi áp dụng. Chặng chưa có khoảng cách sẽ không tham gia tìm đường. Mỗi chặng chỉ có một chiều.

Các sơ đồ trong báo cáo mô tả thiết kế ban đầu. [Lược đồ SQL](schema/CreateTab.sql) có thêm khoảng cách từng chặng.
