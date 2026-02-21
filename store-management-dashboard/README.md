# Store Management Dashboard

A **store management dashboard** that interlinks **Python**, **SQL**, **AWS**, and **SOC (Security Operations Center)** tools.

## Stack

| Layer   | Technology |
|--------|------------|
| Backend | **Python** (FastAPI) |
| Data    | **SQL** (SQLAlchemy + SQLite dev / PostgreSQL or AWS RDS prod) |
| Cloud   | **AWS** (S3, CloudWatch Logs, CloudWatch Metrics) |
| Security| **SOC** (audit logs, security alerts, CloudWatch integration) |

## Features

- **Store**: Products (CRUD), sales recording, inventory
- **Dashboard**: KPIs (products, sales count, revenue, open alerts, audit count)
- **SOC**: Audit log (every create/update/delete), security alerts, optional CloudWatch logging and metrics

## Quick start

```bash
cd store-management-dashboard
python -m venv venv
venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** for the dashboard. API docs: **http://127.0.0.1:8000/docs**.

## AWS & SOC

- **SQLite** is used by default (no DB setup). For production, set `DATABASE_URL` to PostgreSQL (e.g. AWS RDS). Install: `pip install asyncpg`.
- **S3**: Set `S3_BUCKET` and AWS credentials to upload reports/assets via `app.aws_client.s3_upload()`.
- **CloudWatch**: Set `CLOUDWATCH_LOG_GROUP` and `AUDIT_LOG_TO_CLOUDWATCH=true` to send audit events to a log group for SOC visibility.
- **Metrics**: Security alerts can push custom metrics to CloudWatch (`StoreDashboard` namespace) for SOC dashboards.

## Project layout

```
store-management-dashboard/
├── app/
│   ├── config.py       # Settings (DB, AWS, SOC flags)
│   ├── database.py     # SQLAlchemy async engine & session
│   ├── models.py       # SQL models (Product, Sale, User, AuditLog, SecurityAlert)
│   ├── schemas.py      # Pydantic request/response
│   ├── aws_client.py   # S3, CloudWatch Logs, CloudWatch Metrics
│   ├── soc.py         # Audit logging, security alerts, SOC queries
│   ├── main.py        # FastAPI app, routes, static serve
│   └── routers/
│       ├── products.py # /api/products
│       ├── sales.py    # /api/sales
│       └── soc.py      # /api/soc/audit, /api/soc/alerts, /api/soc/dashboard
├── frontend/
│   ├── index.html     # Dashboard UI
│   └── app.js         # API calls and navigation
├── requirements.txt
├── .env.example
└── README.md
```

## API summary

- `GET/POST /api/products` — List / create products  
- `GET/PUT/DELETE /api/products/{id}` — Get / update / delete product  
- `GET/POST /api/sales` — List / record sales  
- `GET /api/soc/dashboard` — Dashboard stats (store + SOC)  
- `GET /api/soc/audit` — Audit log (SOC)  
- `GET /api/soc/alerts` — Security alerts (SOC)  
- `POST /api/soc/alerts` — Create alert (e.g. from external SOC tool)
