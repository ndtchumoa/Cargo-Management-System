# Giao diện Cargo Management System

[Mở bản trực tuyến](https://cargo-management-system-iz5o.vercel.app) · [Xem ảnh dashboard](../docs/overview.png)

Giao diện dùng React 19, Vite, Axios, React Router và Recharts. Sau khi [khởi động backend](../backend/README.md), mở terminal thứ hai và chạy từ thư mục gốc với Node.js 22.12 trở lên.

```bash
cd frontend
npm ci
npm run dev
```

Mở [localhost:5173](http://localhost:5173). Mặc định [Axios](src/api/client.js) gửi yêu cầu đến `http://localhost:8000`. Khi đổi địa chỉ, đặt `VITE_API_URL` trong `frontend/.env.local` và khởi động lại Vite. Đảm bảo backend cho phép địa chỉ giao diện trong `ALLOWED_ORIGINS`.

## Kiểm tra dữ liệu mẫu

- **Tổng quan** hiển thị 20 đơn, gồm 11 đã giao, 6 đang vận chuyển, 2 chờ xử lý và 1 hoàn trả.
- **Hóa đơn** và **Vận hành** hỗ trợ tìm kiếm trong bảng. Thử mã `HD001` hoặc `PC001`.
- **Phân tích** đếm vận đơn theo từng cặp nhân viên và xe. Một đơn có thể có nhiều vận đơn khi đi qua nhiều chặng.
- **Tối ưu lộ trình** nhận kho đi, kho đến và khối lượng. Thử Hà Nội – Cần Thơ với 5 kg và [đối chiếu kết quả](../docs/optimize.png).

Chạy `npm run lint` để kiểm tra mã và `npm run build` để tạo bản triển khai trong `dist/`.
