# Đo hiệu năng và kiểm tra lộ trình

[Chạy thực nghiệm](../backend/README.md#kiểm-thử-và-đo-hiệu-năng) · [Dữ liệu mẫu](../database/data/InsertData.sql) · [Tài liệu API](api-spec.md) · [Báo cáo LaTeX](report.tex)

## So sánh hai cách tìm đường

[benchmark.py](../backend/benchmark.py) kiểm tra 90 cặp có hướng giữa 10 điểm trung chuyển, loại các cặp có điểm đầu trùng điểm cuối. Dữ liệu có 10 chặng. Nếu nhiều chặng nối cùng hai điểm theo cùng chiều, thuật toán chọn chặng ngắn nhất.

| Kết quả | Số cặp |
| --- | ---: |
| Có đường đi | 19 |
| Không có đường đi | 71 |
| Dijkstra ngắn hơn tuyến ít chặng nhất được chọn | 0 |

Để kiểm tra trường hợp hai cách cho kết quả khác nhau, [bài kiểm thử riêng](../backend/tests/test_distances.py) tạo một chặng trực tiếp 760 km và hai chặng thay thế dài 350,25 km mỗi chặng. Dijkstra chọn tuyến 700,5 km, ngắn hơn 59,5 km. Đây là tình huống kiểm thử giả lập.

Khoảng cách trong bộ mẫu là ước tính. Dữ liệu hiện chưa có thời gian và chi phí vận hành riêng cho từng chặng. Phí vận chuyển tính theo [khối lượng và tổng quãng đường](../backend/app/services/cod.py). Danh sách xe chỉ xét trạng thái hoạt động và tải trọng, chưa xét lịch phân công.

## Thời gian trả lời API

Kết quả một lần chạy trên Windows, Python 3.13, FastAPI TestClient và SQLite trong bộ nhớ, với 20 đơn hàng. Mỗi API chạy khởi động một lần rồi đo 50 lần. Thời gian tính bằng mili giây, gồm xử lý yêu cầu và tạo phản hồi trong cùng tiến trình.

| API | Số truy vấn SQL mỗi lần | Trung vị | Phân vị 95 |
| --- | ---: | ---: | ---: |
| `GET /api/analytics/revenue` | 1 | 3,50 | 4,24 |
| `POST /api/optimize/route` | 3 | 4,39 | 7,63 |

Trước đây API tổng hợp theo tháng chạy một truy vấn lấy danh sách tháng, sau đó truy vấn riêng từng tháng. Với ba tháng mẫu, cách này cần bốn truy vấn. Phiên bản mới đọc các trường cần thiết trong một truy vấn rồi cộng phí từng đơn theo tháng lập hóa đơn.

Phép đo không bao gồm độ trễ mạng, tải đồng thời hay MySQL trên Railway. Các hình [tổng quan](overview.png) và [tìm đường](optimize.png) được chụp trên bản cục bộ dùng cùng dữ liệu mẫu.
