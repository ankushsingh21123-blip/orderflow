import pytest

from app import create_app


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def mk(c, **kw):
    body = {"customer": "Acme", "item": "Bolt", "qty": 10, "unit_price": 2.5}
    body.update(kw)
    return c.post("/api/orders", json=body)


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "orderflow"
    assert b"OrderFlow" in c.get("/").data


def test_create_order_defaults_to_new(c):
    r = mk(c)
    assert r.status_code == 201
    assert r.json["status"] == "new" and r.json["total"] == 25.0 and r.json["next_status"] == "packed"


def test_validation(c):
    assert mk(c, customer="").status_code == 400
    assert mk(c, qty=0).status_code == 400
    assert mk(c, qty="10").status_code == 400
    assert mk(c, unit_price=-1).status_code == 400


def test_status_flow(c):
    oid = mk(c).json["id"]
    assert c.post("/api/orders/%d/status" % oid, json={"status": "packed"}).json["status"] == "packed"
    assert c.post("/api/orders/%d/status" % oid, json={"status": "shipped"}).json["next_status"] is None
    assert c.post("/api/orders/%d/status" % oid, json={"status": "shipped"}).status_code == 409


def test_invalid_status_and_missing_order(c):
    oid = mk(c).json["id"]
    assert c.post("/api/orders/%d/status" % oid, json={"status": "shipped"}).status_code == 409
    assert c.post("/api/orders/%d/status" % oid, json={"status": "lost"}).status_code == 400
    assert c.post("/api/orders/999/status", json={"status": "packed"}).status_code == 404


def test_filter_and_summary(c):
    a = mk(c).json["id"]
    mk(c, customer="Beta", qty=4, unit_price=5)
    c.post("/api/orders/%d/status" % a, json={"status": "packed"})
    assert len(c.get("/api/orders?status=packed").json["orders"]) == 1
    assert c.get("/api/orders?status=bogus").status_code == 400
    s = c.get("/api/summary").json
    assert s["orders"] == 2 and s["counts"]["new"] == 1 and s["counts"]["packed"] == 1
    assert s["revenue"] == pytest.approx(45.0)


def test_orders_newest_first(c):
    mk(c, customer="First")
    mk(c, customer="Second")
    rows = c.get("/api/orders").json["orders"]
    assert [r["customer"] for r in rows] == ["Second", "First"]
