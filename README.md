# TillCloud POS – Multi-Store Backend API

A **production-grade, multi-tenant Point-of-Sale backend** built with **Python Flask** and **MongoDB**.  
Each store manages its own menu and orders in complete isolation. A **smart combo deal** is automatically applied by the service layer when the qualifying basket is detected.

---

## ✨ Features

| Feature | Details |
|---|---|
| **Multi-Tenant Architecture** | Every resource is scoped by `store_id` |
| **Store Management** | Register and manage multiple stores |
| **Menu Management** | Per-store CRUD with soft-delete |
| **Order Creation** | Auto-calculates totals per order |
| **Smart Deal (Combo)** | Auto-applies $25 deal in the **service layer** only |
| **JWT Authentication** | Stores log in; protected routes need a Bearer token |
| **Clean Architecture** | Controllers → Services → Models, strict separation |
| **Docker Ready** | One command to run API + MongoDB |

---

## 🗂️ Project Structure

```
task-1/
├── run.py                        # Entry point
├── config.py                     # Environment/config loader
├── database.py                   # MongoDB init + indexes
├── requirements.txt
├── .env                          # Local env vars (not committed)
├── .env.example                  # Template for CI/CD
├── Dockerfile
├── docker-compose.yml
├── TillCloud_POS.postman_collection.json
└── app/
    ├── __init__.py               # App factory
    ├── routes.py                 # Blueprint registration
    ├── middleware.py             # JWT, validators, response helpers
    ├── models/
    │   ├── store_model.py        # Store document + CRUD
    │   ├── menu_item_model.py    # MenuItem document + CRUD
    │   └── order_model.py        # Order document + CRUD
    ├── services/
    │   ├── deal_service.py       # ★ Combo deal detection logic
    │   ├── order_service.py      # Order pipeline (calls DealService)
    │   ├── store_service.py      # Store CRUD helpers
    │   └── menu_service.py       # Menu CRUD helpers
    └── controllers/
        ├── auth_controller.py    # POST /api/auth/register|login
        ├── store_controller.py   # GET  /api/stores
        ├── menu_controller.py    # CRUD /api/stores/:id/menu
        └── order_controller.py   # CRUD /api/stores/:id/orders
```

---

## ⚡ Quick Start (Local)

### Prerequisites
- Python 3.11+
- MongoDB running locally on port `27017`

```bash
# 1 – Clone and enter the project
cd task-1

# 2 – Create a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

# 3 – Install dependencies
pip install -r requirements.txt

# 4 – Configure environment
copy .env.example .env         # Windows
# cp .env.example .env         # Mac/Linux
# Edit .env with your MONGO_URI and JWT_SECRET_KEY

# 5 – Start the server
python run.py
```

Server runs at **http://localhost:5000**

---

## 🐳 Quick Start (Docker)

```bash
docker-compose up --build
```

This starts:
- `tillcloud_api` on port **5000**
- `tillcloud_mongo` on port **27017** (data persisted in a volume)

---

## 🔑 Authentication

Most write endpoints require a **JWT Bearer token**.

1. Register a store → receive `token`  
2. Add `Authorization: Bearer <token>` header to protected requests

---

## 📡 API Reference

### Auth

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register` | ✗ | Register a new store |
| POST | `/api/auth/login` | ✗ | Login and receive JWT |

**Register body:**
```json
{
  "name": "Pizza Store Chennai",
  "location": "Chennai",
  "owner_email": "chennai@pizza.com",
  "password": "secret123"
}
```

---

### Stores

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/stores` | ✗ | List all active stores |
| GET | `/api/stores/:store_id` | ✗ | Get a store by ID |

---

### Menu

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/stores/:store_id/menu` | ✗ | List menu items for a store |
| POST | `/api/stores/:store_id/menu` | ✔ | Add a menu item |
| PUT | `/api/stores/:store_id/menu/:item_id` | ✔ | Update a menu item |
| DELETE | `/api/stores/:store_id/menu/:item_id` | ✔ | Remove a menu item |

**Add item body:**
```json
{
  "name": "Large Pizza",
  "price": 12.00,
  "category": "Pizza",
  "description": "12-inch pizza"
}
```

---

### Orders

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/stores/:store_id/orders` | ✔ | Place an order |
| GET | `/api/stores/:store_id/orders` | ✔ | List all orders |
| GET | `/api/stores/:store_id/orders/:order_id` | ✔ | Get a single order |

**Place order body:**
```json
{
  "items": [
    { "item_id": "<large_pizza_id>",  "quantity": 1 },
    { "item_id": "<garlic_bread_id>", "quantity": 1 },
    { "item_id": "<drink_id>",        "quantity": 1 }
  ]
}
```

---

## ⭐ Smart Combo Deal

When an order contains **all three** of:

| Item | Normal Price |
|------|-------------|
| Large Pizza | $12 |
| Garlic Bread | $6 |
| 1.25L Drink | $5 |

The total is automatically set to **$25.00** (vs $23 normal — or more if extra items added).

> 🏗️ The deal logic lives **exclusively** in `app/services/deal_service.py`.  
> Controllers never touch pricing decisions — this is clean architecture.

**Order response with deal:**
```json
{
  "success": true,
  "data": {
    "id": "...",
    "subtotal": 23.00,
    "total": 25.00,
    "deal_applied": true,
    "deal_name": "Combo Deal",
    "savings": 0.0,
    "items": [ ... ]
  }
}
```

---

## 🧪 Testing with Postman

1. Import `TillCloud_POS.postman_collection.json` into Postman
2. The collection uses variables: `base_url`, `token`, `store_id`, `item_id`, `order_id`
3. Suggested flow:
   - **Register** → token auto-saved
   - **Add 3 menu items** (Large Pizza, Garlic Bread, 1.25L Drink)
   - **Place Combo Deal order** → verify `total = 25.00` and `deal_applied = true`

---

## 🔒 Multi-Tenant Isolation & Security
- **Store-Scoped Routes**: All resource APIs are scoped under `/api/stores/<store_id>/` to enforce clear ownership.
- **Authorization Validation**: Every request validates that the `store_id` in the JWT token matches the `store_id` in the URL. If a store tries to access data from another store, the API returns a **403 Forbidden** response.
- **Data Isolation**: All database queries filter by `store_id`, ensuring no data leakage between tenants.
- **Clean Prefixes**: Route prefixes are standardized (e.g., `/api/auth`, `/api/stores`) to avoid URL issues like double slashes.

---

## 🛠️ Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGO_URI` | `mongodb://localhost:27017/tillcloud_pos` | MongoDB connection string |
| `JWT_SECRET_KEY` | *(required)* | Secret for signing JWT tokens |
| `JWT_EXPIRY_HOURS` | `24` | Token expiry in hours |
| `FLASK_DEBUG` | `0` | Set `1` for debug mode |
| `PORT` | `5000` | Server port |

---

## 📦 Tech Stack

- **Runtime**: Python 3.11
- **Framework**: Flask 3.0
- **Database**: MongoDB (via PyMongo)
- **Auth**: PyJWT + bcrypt
- **Containers**: Docker + Docker Compose
