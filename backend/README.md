# Backend FastAPI

[Ứng dụng](../README.md) · [Mã API](app/routers/) · [Thuật toán tìm đường](app/services/route_optimizer.py)

## Cài đặt

Dùng Python 3.13. Chạy trong PowerShell từ thư mục gốc.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
Set-Location backend
python -m pip install -r requirements.txt
```

## Kiểm thử và đo hiệu năng

Từ thư mục `backend`, chạy hai lệnh sau trong môi trường vừa tạo.

```bash
python -m pytest
python benchmark.py
```

Bộ kiểm thử dùng SQLite trong bộ nhớ. [benchmark.py](benchmark.py) nạp dữ liệu mẫu từ SQL, kiểm tra các cặp kho và đo thời gian trả lời của hai API. [Xem kết quả](../docs/README.md).

## Chạy máy chủ

Sau khi [chuẩn bị MySQL](../database/README.md), sao chép [.env.example](.env.example) thành `.env` nếu chưa có. Điền `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` và đặt `SECRET_KEY` riêng. Không đưa `.env` vào Git.

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Mở [Swagger UI](http://127.0.0.1:8000/docs). Kiểm tra [health](http://127.0.0.1:8000/health) để xác nhận cả API và cơ sở dữ liệu đều sẵn sàng.

Mã đang chạy nằm trong [app](app/). Các tệp Python trùng tên ở cấp ngoài là phiên bản cũ. Khi sửa nghiệp vụ, cập nhật các mô-đun được [app/main.py](app/main.py) sử dụng.
