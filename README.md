# Bruk Beton Service — E-Commerce Lite

A multi-tier web application for a paving tile shop.
**Theme B** — E-Commerce Lite: catalog + cart + orders + admin + payment simulation.

---

## What the System Does

| Role  | Can do |
|-------|--------|
| Guest | Browse products, view price list |
| User  | Register, add to cart, place orders, pay, view order history |
| Admin | Manage products (CRUD), manage all orders, view all users |

---

## How to Run (Local)

**Requirements:** Python 3.10+

```bash
# 1. Go to project folder
cd shop_v2

# 2. Create virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy env file and edit if needed
copy .env.example .env   # Windows
cp .env.example .env     # Mac/Linux

# 5. Run
python run.py
```

Open: **http://localhost:5000**
Default admin: `admin` / `admin`

---

## How to Run (Docker)

```bash
docker compose up --build

docker compose run --rm test
```

Open: **http://localhost:5000**

---

## Environment Variables

| Variable         | Default                          | Description                          |
|------------------|----------------------------------|--------------------------------------|
| `SECRET_KEY`     | `dev-secret-change-me`           | Flask session secret — change in prod |
| `ADMIN_PASSWORD` | `Admin1337!`                     | Default admin account password       |
| `DATABASE_URL`   | `sqlite:///instance/database.db` | Database connection string           |
| `FLASK_DEBUG`    | `false`                          | Set `true` for development only      |

---

## How to Test

```bash
pip install pytest
pytest
pytest -v                        # detailed output
pytest tests/test_auth.py -v    # single file
```

---

## Demo: Happy Path

1. Open **http://localhost:5000** → browse products
2. Click **Register** → create a user account
3. Click **+ Add to Cart** on any product
4. Go to **Cart** → fill in address → click **Place Order & Pay**
5. Select `Cash` as payment method → order placed with status `paid`
6. Check **My Orders** — see the order with a transaction ID

## Demo: Failure Paths

**401 — unauthenticated:**
```bash
curl http://localhost:5000/api/v1/cart
# → {"error": "Authentication required", "code": 401}
```

**403 — logged in as user, accessing admin endpoint:**
```bash
curl http://localhost:5000/api/v1/users
# → {"error": "Forbidden: admin access required", "code": 403}
```

**422 — validation error:**
```bash
curl -X POST http://localhost:5000/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"price": -50}'
# → {"errors": {"name": "Name is required"}}
```

**Empty cart checkout:**
```bash
curl -X POST http://localhost:5000/api/v1/orders \
  -H "Content-Type: application/json" -d '{}'
# → {"error": "Cart is empty"}
```

---

## External Libraries

- Flask — web framework
- Flask-SQLAlchemy — ORM
- Flask-Login — session-based authentication
- Werkzeug — password hashing, file handling
- python-dotenv — .env file support
- gunicorn — production WSGI server
- pytest — testing
