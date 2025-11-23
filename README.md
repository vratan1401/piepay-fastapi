# PiePay Backend API

FastAPI service for managing Flipkart payment offers and calculating optimal discounts.

## 🚀 Setup

### Prerequisites
- Python 3.9+
- PostgreSQL 14+

### Installation
```bash
# 1. Install dependencies
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure database
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# 3. Setup database
createdb piepay_db
alembic upgrade head

# 4. Run server
uvicorn app.main:app --reload
```

API runs at: `http://localhost:8000`  
Docs at: `http://localhost:8000/docs`

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/offer` | Store Flipkart offers |
| GET | `/highest-discount` | Calculate best discount |
| GET | `/offers` | List all offers |
| DELETE | `/offers` | Delete all offers |

## 🧪 Quick Test
```bash
# Add offers
curl -X POST http://localhost:8000/offer \
  -H "Content-Type: application/json" \
  -d @sample_offers.json

# Calculate discount
curl "http://localhost:8000/highest-discount?amountToPay=10000&bankName=AXIS"

# View all offers
curl http://localhost:8000/offers
```

## 🗄️ Database Schema
```sql
offers (
    id, offer_id, title, bank_name,
    discount_type, discount_value,
    min_order_value, max_discount,
    payment_instrument, terms, created_at
)
```

## ⚙️ Configuration

Edit `.env`:
```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/piepay_db
DATABASE_URL_SYNC=postgresql://username:password@localhost:5432/piepay_db
PORT=8000
DEBUG=True
```

## 📁 Project Structure
```
app/
├── main.py              # FastAPI app
├── models.py            # Database models
├── schemas.py           # Request/response models
├── api/routes.py        # API endpoints
├── services/            # Business logic
├── repositories/        # Database operations
└── utils/               # Helpers (parser, etc)
```

## 🔧 Useful Commands
```bash
# Create migration
alembic revision -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Run tests
python test_api.py
```

## 📝 Tech Stack

- **Framework**: FastAPI (async)
- **Database**: PostgreSQL + SQLAlchemy
- **Migrations**: Alembic
- **Validation**: Pydantic

---

**Built with FastAPI + PostgreSQL**