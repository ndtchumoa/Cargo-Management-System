"""Tìm tuyến ngắn nhất theo khoảng cách đã lưu cho từng chặng."""

from __future__ import annotations
import networkx as nx
from decimal import Decimal
from sqlalchemy.orm import Session

from app.models.all import ChangDuong, DiemTrungChuyen, PhuongTien
from app.services.cod import tinh_cod


def build_graph(db: Session) -> nx.DiGraph:
    graph = nx.DiGraph()
    for leg in db.query(ChangDuong).order_by(ChangDuong.ID_CD):
        start, end = leg.ID_DTC_BD, leg.ID_DTC_KT
        graph.add_nodes_from((start, end))
        km = leg.KHOANG_CACH_KM
        if km is None or km <= 0:
            continue
        # Parallel segments can belong to different routes. Keep the shortest.
        if not graph.has_edge(start, end) or km < graph[start][end]["weight"]:
            graph.add_edge(start, end, weight=km, id_cd=leg.ID_CD, id_lt=leg.ID_LT)
    return graph


def find_optimal_route(
    from_dtc:   str,
    to_dtc:     str,
    weight_kg:  Decimal,
    db:         Session,
) -> dict:
    """
    Tìm lộ trình ngắn nhất giữa 2 điểm trung chuyển.
    Trả về path, tổng km, COD ước tính, và xe còn khả dụng.
    """
    G = build_graph(db)

    # Lấy tên điểm trung chuyển
    dtc_map   = {d.ID_DTC: d.TEN_DTC for d in db.query(DiemTrungChuyen).all()}
    G.add_nodes_from(dtc_map)
    if from_dtc not in G.nodes:
        raise ValueError(f"Điểm xuất phát '{from_dtc}' không có trong đồ thị")
    if to_dtc not in G.nodes:
        raise ValueError(f"Điểm đích '{to_dtc}' không có trong đồ thị")

    try:
        total_km, path = nx.single_source_dijkstra(G, from_dtc, to_dtc, weight="weight")
        direct = nx.shortest_path(G, from_dtc, to_dtc)
        direct_km = nx.path_weight(G, direct, weight="weight")
    except nx.NetworkXNoPath:
        raise ValueError("Không có tuyến nối hai kho với đầy đủ khoảng cách từng chặng.")

    path_names = [dtc_map.get(p, p) for p in path]

    # Tính COD ước tính
    cod = tinh_cod(weight_kg, Decimal(str(total_km)))

    # Tìm xe đang hoạt động và đủ tải trọng
    available_vehicles = (
        db.query(PhuongTien)
        .filter(
            PhuongTien.TRANG_THAI == "Hoat dong",
            PhuongTien.TRONG_TAI  >= float(weight_kg),
        )
        .order_by(PhuongTien.TRONG_TAI)
        .all()
    )

    return {
        "path":       path,
        "path_names": path_names,
        "total_km": float(total_km),
        "segments": [
            {"id": G[a][b]["id_cd"], "km": float(G[a][b]["weight"])}
            for a, b in zip(path, path[1:])
        ],
        "fewest_hops": {"path": direct, "total_km": float(direct_km)},
        "saved_km": float(direct_km - total_km),
        "estimated_cod": float(cod),
        "available_vehicles": [
            {
                "bien_so":   v.BIEN_SO,
                "loai_pt":   v.LOAI_PT,
                "trong_tai": float(v.TRONG_TAI),
            }
            for v in available_vehicles
        ],
    }
