# 😁 ByteSmile v1.1
**The modular intelligence behind every great clinic.**



## Installation

Run this command. Now it will cause an error running bytesmile_backend in the first run because the database is not yet ready.

```bash
docker-compose up --build
```

Run this to create the database:

```bash
docker run --rm --network bytesmile_bytesmile_network -v ${PWD}:/app  -w /app  python:3.11-slim  bash -c "pip install SQLAlchemy psycopg2-binary && python init_db.py"
```

Then run this:

```bash
docker-compose up backend
```

## Utilities

### safe_import

Importing

```
from core.utils.safe_import import safe_import
```

#### Usages

Importing a model:

```
AccessMatrix = safe_import("model_access_matrix", "models", "AccessMatrix")
if AccessMatrix:
    db.query(AccessMatrix).all()
```

Importing a route file:

```
mod_routes = safe_import("appointments", "routes")
if mod_routes and hasattr(mod_routes, "router"):
    app.include_router(mod_routes.router)
```

Importing a util class or function:

```
utils = safe_import("billing", "utils", "calculate_total")
if utils:
    utils()
```

### SMTP Requirements
To get the SMTP APP Password
1. Enable 2-factor authentication
2. Search App Password in your google security page or go directly at [App Password](https://myaccount.google.com/u/1/apppasswords?continue=https://myaccount.google.com/u/1/security?rapt%3DAEjHL4O5XQ9jNfhJ9PJSsjp75RI7sgDBjyxfBTwAwveJPvt_OyRLGGx6KN8Ku_gK5sZRc4ifX42Nv8Rz0hfSUxGVJY0ERrVoLeCyYdGdiqa9iZntcZlwhck&pli=1&rapt=AEjHL4MbYCfX2R0qtSBvC72nTO3i1mXZqWKFQNKPYFwF2oxtauRi0tp7n5axd1WQP2_tr2xwreo3e2H-s-FHHbBmRGkz-DDSMt5JCt7Y-dqzPnw2fLudmyg)


ByteSmile is a Dockerized, modular dental management backend built on **FastAPI** + **PostgreSQL**.

## ✨ What's New (v1.1)
- Added **Core Referral Program** — monetization-related module linked to billing and license engine.
- Added **Core Data Migration** — import data from legacy sources like Excel, CSV, or JSON.
- Ready for multi-instance deployment via `deploy_instance.sh`.

## 🧩 Core Modules (v1.1)
1. Core Auth — User authentication & role-based access  
2. Core Clinic Info — Clinic branding and info  
3. Core Patients — Demographics & records  
4. Core Appointments — Scheduling & calendar  
5. Core Dashboard — Overview and metrics  
6. Core Billing — Core billing foundation  
7. Core Audit Logs — User activity logs  
8. Core Notifications — Email/SMS engine  
9. Core Settings — Configuration management  
10. Core Licensing — License validation system  
11. Core Data Migration — Data import from files and external sources  
12. Core Referral Program — Referral discounts (up to 5%) per active clinic referrals  

## 🧾 Installable Modules
Inventory Management, Advanced Billing & Insurance, Treatment Plans, Digital Records & Imaging, Reports & Analytics, Online Booking Portal, Loyalty & Membership Plans, SMS & WhatsApp Messaging, Supplier Integration, Multi-Branch Management.

## 🚀 Deployment
For multi-instance support, use the **deploy_instance.sh** script to easily deploy new clinics:

```bash
./deploy_instance.sh brightdental 8010
```

Each clinic runs independently with its own database and modules.

## 🔐 Licensing & Monetization
- **Core Referral Program** is now integrated as a monetization module.  
- Each clinic can earn up to **5% discount** through active referrals.  
- Monthly evaluation automatically applies discounts to billing.

## 🧭 Roadmap
- [ ] Implement referral reward engine (cron-based)  
- [ ] Add data migration wizard with file parser utilities  
- [ ] Add admin UI for referral tracking  
- [ ] Add module store with license activation  
- [ ] Secure HTTPS setup with Nginx proxy  
