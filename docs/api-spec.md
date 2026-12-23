# API Specification — Cargo Management System

Base URL: `http://localhost:8000/api`

---

## Orders `/orders`

### GET /orders
Lấy danh sách đơn hàng, có thể lọc theo trạng thái.

**Query params:**
| Param | Type | Mô tả |
|---|---|---|
| `status` | string | `Cho xu ly` · `Dang van chuyen` · `Da giao` · `Hoan tra` |
| `page` | int | Trang hiện tại (default: 1) |
| `limit` | int | Số bản ghi mỗi trang (default: 20) |

**Response 200:**
```json
{
  "data": [
    {
      "id_dh": "DH001",
      "khoi_luong": 5.0,
      "quang_duong": 760.0,
      "trang_thai": "Da giao",
      "thanh_tien": 2000000,
      "cod": 881000,
      "nguoi_gui": "Nguyen Van An",
      "nguoi_nhan": "Tran Thi Binh",
      "lo_trinh": "Ha Noi - Da Nang"
    }
  ],
  "total": 20,
  "page": 1,
  "limit": 20
}
```

---

### POST /orders
Tạo đơn hàng mới. COD được tính tự động bằng `fn_TinhCOD`.

**Request body:**
```json
{
  "khoi_luong": 5.0,
  "quang_duong": 760.0,
  "thanh_tien": 2000000,
  "id_kh_gui": "KH001",
  "id_kh_nhan": "KH002",
  "id_lt": "LT004"
}
```

**Response 201:**
```json
{
  "id_dh": "DH021",
  "trang_thai": "Cho xu ly",
  "cod": 881000
}
```

---

### GET /orders/{id}
Chi tiết 1 đơn hàng.

---

### PATCH /orders/{id}/status
Cập nhật trạng thái đơn hàng.

**Request body:**
```json
{ "trang_thai": "Dang van chuyen" }
```

---

### GET /orders/{id}/tracking
Lịch sử vận chuyển của đơn hàng, dùng view `vw_DonHang_NhanVien`.

**Response 200:**
```json
{
  "id_dh": "DH001",
  "lo_trinh": "Ha Noi - Da Nang",
  "history": [
    {
      "id_vd": "VD001",
      "trang_thai": "Da giao",
      "thoi_gian_nhan": "2024-01-10T07:30:00",
      "thoi_gian_giao": "2024-01-12T16:00:00",
      "chang_duong": "Ha Noi → Da Nang"
    }
  ]
}
```

---

## Invoices `/invoices`

### GET /invoices
Danh sách hóa đơn, dùng view `vw_HoaDon_KeToan`.

### POST /invoices
Tạo hóa đơn mới và gộp các đơn hàng vào.

**Request body:**
```json
{
  "order_ids": ["DH005", "DH007", "DH010"]
}
```

---

## Assignments `/assignments`

### POST /assignments
Phân công nhân viên + phương tiện vào chặng đường.  
MySQL trigger `trg_KiemTraPhuongTien` tự validate xe phải đang `Hoat dong`.  
MySQL trigger `trg_KiemTraHanhTrinh` tự validate chặng phải thuộc lộ trình của đơn.

**Request body:**
```json
{
  "ca_lam": "Ca sang 06:00-14:00",
  "id_cd": "CD005",
  "id_nv": "NV001",
  "bien_so": "29A-12345"
}
```

---

## Analytics `/analytics`

### GET /analytics/revenue
Trả về danh sách theo tháng lập hóa đơn. Mỗi dòng gồm `nam`, `thang`, `so_don`, `tong_gia_tri_hang`, `tong_cod` (phí ước tính) và `tong_doanh_thu` (tổng giá trị hàng và phí, giữ tên cũ để tương thích). Các khoản này chưa phản ánh số tiền đã thu.

### GET /analytics/workload
Mỗi dòng gồm `id_nv`, `bien_so`, `phan_cong`, `van_don` và `da_giao`. Số lượt phân công được đếm theo mã phân công riêng biệt.

### GET /analytics/return-rate
Tỉ lệ hoàn trả theo lộ trình.

### GET /analytics/top-routes
Top lộ trình có nhiều đơn hàng nhất.

### GET /analytics/vehicle-status
Số lượng xe đang hoạt động / bảo trì.

---

## Optimize `/optimize`

### POST /optimize/route
Tìm lộ trình ngắn nhất giữa 2 điểm trung chuyển bằng Dijkstra.

**Request body:**
```json
{
  "from_dtc": "DTC001",
  "to_dtc": "DTC005",
  "weight_kg": 5.0
}
```

**Response 200:**
```json
{
  "path": ["DTC001", "DTC002", "DTC003", "DTC005"],
  "path_names": ["Kho Ha Noi", "Kho Da Nang", "Kho TP. HCM", "Kho Can Tho"],
  "total_km": 1900,
  "estimated_cod": 1245000,
  "segments": [
    {"id": "CD001", "km": 760},
    {"id": "CD002", "km": 970},
    {"id": "CD004", "km": 170}
  ],
  "fewest_hops": {"path": ["DTC001", "DTC002", "DTC003", "DTC005"], "total_km": 1900},
  "saved_km": 0
}
```

Ví dụ lược bỏ `available_vehicles`, danh sách xe đang hoạt động và đủ tải trọng. API chưa kiểm tra lịch xe. Chặng thiếu khoảng cách bị bỏ qua. Khi không còn đường nối, API trả HTTP 400.

## Error Responses

| Status | Mô tả |
|---|---|
| `400` | Request không hợp lệ |
| `404` | Không tìm thấy resource |
| `422` | Validation error (Pydantic) |
| `500` | Lỗi server / trigger MySQL bắn lỗi |
