# OrderFlow

A small order-management module of the kind an ERP web app needs: create orders, move them through `new -> packed -> shipped`, and read a live summary of counts and order value.

React front end (served from the Flask app), Flask REST API, SQLite storage.

## API

- `GET /api/health`
- `GET /api/orders` (optional `?status=new|packed|shipped`)
- `POST /api/orders` - `{"customer","item","qty","unit_price"}`
- `POST /api/orders/<id>/status` - `{"status":"packed"}`; only the next step is allowed, anything else returns 409
- `GET /api/summary` - counts per status, total orders, total value

## Run locally

```
pip install flask pytest
python -m pytest -q      # 7 tests
python app.py
```

Validation covers required fields, whole-number quantities and non-negative prices, plus the status transition rule and 404s. Synthetic demo data only, no accounts. AI-assisted project.
