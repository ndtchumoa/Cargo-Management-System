from sqlalchemy import event

from app.models.all import ChangDuong, DiemTrungChuyen, PhanCong, ChiTietVanDon


def route(client):
    return client.post("/api/optimize/route", json={
        "from_dtc": "DTC001", "to_dtc": "DTC002", "weight_kg": 5})


def test_missing_distance_is_not_assumed(client, db, seed_data):
    seed_data["cd1"].KHOANG_CACH_KM = None
    db.flush()
    assert route(client).status_code == 400


def test_parallel_segments(client, db, seed_data):
    db.add(ChangDuong(ID_CD="Z", ID_LT="LT001", STT=2, ID_DTC_BD="DTC001",
                      ID_DTC_KT="DTC002", KHOANG_CACH_KM=900))
    db.flush()
    assert route(client).json()["segments"] == [{"id": "CD001", "km": 760}]


def test_two_short_legs_beat_one_long_leg(client, db, seed_data):
    db.add(DiemTrungChuyen(ID_DTC="X", TEN_DTC="X", DIA_CHI="X", THOI_GIAN_LAY_HANG="08:00"))
    for n, (a, b) in enumerate([("DTC001", "X"), ("X", "DTC002")], start=2):
        db.add(ChangDuong(ID_CD=f"CD{n}", ID_LT="LT001", STT=n,
                          ID_DTC_BD=a, ID_DTC_KT=b, KHOANG_CACH_KM=350.25))
    db.flush()
    data = route(client).json()
    assert data["path"] == ["DTC001", "X", "DTC002"]
    assert data["total_km"] == 700.5
    assert data["fewest_hops"]["total_km"] == 760
    assert data["saved_km"] == 59.5


def test_workload_counts_each_assignment_once(client, db, seed_data):
    db.add(PhanCong(ID_PC="P", ID_CD="CD001", CA_LAM="Sang",
                    ID_NV="NV001", BIEN_SO="29A-12345"))
    for n, status in enumerate(["Da giao", "Hoan tra"], start=1):
        db.add(ChiTietVanDon(ID_VD=str(n), ID_DH=seed_data[f"dh{n}"].ID_DH,
                             ID_PC="P", TRANG_THAI=status))
    db.flush()
    assert client.get("/api/analytics/workload").json() == [
        dict(id_nv="NV001", bien_so="29A-12345", phan_cong=1, van_don=2, da_giao=1)]


def test_monthly_summary_single_query(client, db, seed_data):
    statements = []
    def count(*args):
        statements.append(1)
    event.listen(db.bind, "before_cursor_execute", count)
    try:
        assert client.get("/api/analytics/revenue").json()
        assert len(statements) == 1
    finally:
        event.remove(db.bind, "before_cursor_execute", count)


def test_sample_route_and_fee():
    from decimal import Decimal
    from sqlalchemy.orm import Session
    from benchmark import sample_engine
    from app.services.route_optimizer import find_optimal_route

    engine = sample_engine()
    with Session(engine) as session:
        result = find_optimal_route("DTC001", "DTC005", Decimal("5"), session)
        assert result["path"] == ["DTC001", "DTC002", "DTC003", "DTC005"]
        assert result["total_km"] == sum(s["km"] for s in result["segments"]) == 1900
        assert result["estimated_cod"] == 1245000
        assert result["saved_km"] == 0
    engine.dispose()
