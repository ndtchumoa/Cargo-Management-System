"""
Router: /api/analytics
Các endpoint phân tích doanh thu, vận hành.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.database import get_db
from app.models.all import DonHang, HoaDon, LoTrinh, PhuongTien, KhachHang
from app.models.all import PhanCong, ChiTietVanDon
from app.services.cod import tinh_cod

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/revenue", summary="Giá trị hàng và phí theo tháng lập hóa đơn")
def revenue_by_month(db: Session = Depends(get_db)):
    """Giá trị hàng và phí ước tính theo tháng lập hóa đơn."""
    orders = (db.query(HoaDon.THOI_GIAN_TAO, DonHang.KHOI_LUONG,
                       DonHang.QUANG_DUONG, DonHang.THANH_TIEN)
              .join(DonHang, HoaDon.ID_HD == DonHang.ID_HD)
              .order_by(HoaDon.THOI_GIAN_TAO).yield_per(500))
    months = {}
    for date, kg, km, amount in orders:
        row = months.setdefault((date.year, date.month), {
            "nam": date.year, "thang": date.month, "so_don": 0,
            "tong_cod": 0, "tong_gia_tri_hang": 0,
        })
        row["so_don"] += 1
        row["tong_cod"] += float(tinh_cod(kg, km))
        row["tong_gia_tri_hang"] += float(amount or 0)
    for row in months.values():
        # Preserve the original response field for existing clients.
        row["tong_doanh_thu"] = row["tong_cod"] + row["tong_gia_tri_hang"]
    return list(months.values())


@router.get("/workload", summary="Khối lượng công việc theo nhân viên và xe")
def workload(db: Session = Depends(get_db)):
    rows = (db.query(PhanCong.ID_NV, PhanCong.BIEN_SO,
                     func.count(func.distinct(PhanCong.ID_PC)),
                     func.count(ChiTietVanDon.ID_VD),
                     func.sum(case((ChiTietVanDon.TRANG_THAI == "Da giao", 1), else_=0)))
            .outerjoin(ChiTietVanDon, PhanCong.ID_PC == ChiTietVanDon.ID_PC)
            .group_by(PhanCong.ID_NV, PhanCong.BIEN_SO)
            .order_by(PhanCong.ID_NV, PhanCong.BIEN_SO).all())
    return [dict(id_nv=staff, bien_so=vehicle, phan_cong=count,
                 van_don=total, da_giao=int(done))
            for staff, vehicle, count, total, done in rows]


@router.get("/return-rate", summary="Tỉ lệ hoàn trả theo lộ trình")
def return_rate_by_route(db: Session = Depends(get_db)):
    rows = (
        db.query(
            LoTrinh.ID_LT,
            LoTrinh.TEN_LT,
            func.count(DonHang.ID_DH).label("tong_don"),
            func.sum(
                case((DonHang.TRANG_THAI == "Hoan tra", 1), else_=0)
            ).label("so_hoan_tra"),
        )
        .join(DonHang, LoTrinh.ID_LT == DonHang.ID_LT)
        .group_by(LoTrinh.ID_LT, LoTrinh.TEN_LT)
        .order_by(LoTrinh.ID_LT)
        .all()
    )

    return [
        {
            "id_lt":       r.ID_LT,
            "ten_lt":      r.TEN_LT,
            "tong_don":    r.tong_don,
            "so_hoan_tra": int(r.so_hoan_tra or 0),
            "ti_le_pct":   round(int(r.so_hoan_tra or 0) / r.tong_don * 100, 1),
        }
        for r in rows
    ]


@router.get("/top-routes", summary="Top lộ trình nhiều đơn nhất")
def top_routes(limit: int = 5, db: Session = Depends(get_db)):
    rows = (
        db.query(
            LoTrinh.ID_LT,
            LoTrinh.TEN_LT,
            func.count(DonHang.ID_DH).label("so_don"),
            func.sum(DonHang.THANH_TIEN).label("tong_gia_tri"),
        )
        .join(DonHang, LoTrinh.ID_LT == DonHang.ID_LT)
        .group_by(LoTrinh.ID_LT, LoTrinh.TEN_LT)
        .order_by(func.count(DonHang.ID_DH).desc(), LoTrinh.ID_LT)
        .limit(limit)
        .all()
    )

    return [
        {
            "id_lt":       r.ID_LT,
            "ten_lt":      r.TEN_LT,
            "so_don":      r.so_don,
            "tong_gia_tri": float(r.tong_gia_tri or 0),
        }
        for r in rows
    ]


@router.get("/vehicle-status", summary="Trạng thái phương tiện")
def vehicle_status(db: Session = Depends(get_db)):
    rows = (
        db.query(
            PhuongTien.TRANG_THAI,
            PhuongTien.LOAI_PT,
            func.count(PhuongTien.BIEN_SO).label("so_luong"),
        )
        .group_by(PhuongTien.TRANG_THAI, PhuongTien.LOAI_PT)
        .order_by(PhuongTien.TRANG_THAI, PhuongTien.LOAI_PT)
        .all()
    )

    return [
        {
            "trang_thai": r.TRANG_THAI,
            "loai_pt":    r.LOAI_PT,
            "so_luong":   r.so_luong,
        }
        for r in rows
    ]


@router.get("/top-customers", summary="Top khách hàng gửi nhiều nhất")
def top_customers(limit: int = 5, db: Session = Depends(get_db)):
    rows = (
        db.query(
            KhachHang.ID_KH,
            KhachHang.TEN_KH,
            func.count(DonHang.ID_DH).label("so_don"),
            func.sum(DonHang.THANH_TIEN).label("tong_gia_tri"),
        )
        .join(DonHang, KhachHang.ID_KH == DonHang.ID_KH_GUI)
        .group_by(KhachHang.ID_KH, KhachHang.TEN_KH)
        .order_by(func.count(DonHang.ID_DH).desc(), KhachHang.ID_KH)
        .limit(limit)
        .all()
    )

    return [
        {
            "id_kh":       r.ID_KH,
            "ten_kh":      r.TEN_KH,
            "so_don":      r.so_don,
            "tong_gia_tri": float(r.tong_gia_tri or 0),
        }
        for r in rows
    ]


@router.get("/order-status-summary", summary="Tổng hợp đơn hàng theo trạng thái")
def order_status_summary(db: Session = Depends(get_db)):
    rows = (
        db.query(
            DonHang.TRANG_THAI,
            func.count(DonHang.ID_DH).label("so_luong"),
        )
        .group_by(DonHang.TRANG_THAI)
        .all()
    )

    return [{"trang_thai": r.TRANG_THAI, "so_luong": r.so_luong} for r in rows]
