# Product Inventory API

A RESTful CRUD API for managing product inventory built with FastAPI, SQLAlchemy 2.0, Pydantic v2, and PostgreSQL.

## Project Structure

```text
inventory-api/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── dependencies.py
│   ├── crud.py
│   └── routers/
│       └── products.py
├── .env
├── .env.example
├── requirements.txt
├── README.md
└── ANSWERS.md
```

## Setup Instructions

### 1. Create PostgreSQL Database

Open pgAdmin Query Tool or PostgreSQL terminal and run:

```sql
CREATE DATABASE inventory_db;
```

### 2. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd inventory-api
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Mac/Linux:**

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Copy `.env.example` to `.env`.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Mac/Linux:**

```bash
cp .env.example .env
```

Update `.env` with your PostgreSQL credentials and API key:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/inventory_db
API_KEY=your-secret-api-key
```

Keep `.env` private. Do not upload it to GitHub.

### 6. Run the Application

```bash
uvicorn app.main:app --reload
```

The application will run at:

- API Base URL: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Endpoints

All protected endpoints require the `X-API-Key` header.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/products` | Create a product |
| GET | `/products` | List products with filters and pagination |
| GET | `/products/{product_id}` | Get one product |
| PUT | `/products/{product_id}` | Replace a product |
| PATCH | `/products/{product_id}` | Partially update a product |
| PATCH | `/products/{product_id}/stock` | Increase or decrease stock |
| DELETE | `/products/{product_id}` | Soft delete a product |

## Example curl Commands

Replace `YOUR_API_KEY` with the API key configured in your `.env` file.

### 1. Create Product

```bash
curl -X POST "http://127.0.0.1:8000/products" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{
    "name": "Wireless Mouse",
    "sku": "ELC-1001",
    "description": "Bluetooth optical mouse",
    "price": 25.50,
    "quantity": 50,
    "category": "electronics"
  }'
```

### 2. List Products with Filters and Pagination

```bash
curl -X GET "http://127.0.0.1:8000/products?skip=0&limit=10"
```

Example with filters:

```bash
curl -X GET "http://127.0.0.1:8000/products?skip=0&limit=10&category=electronics&is_active=true&min_price=10&max_price=100"
```

### 3. Get Single Product

```bash
curl -X GET "http://127.0.0.1:8000/products/1"
```

### 4. Full Replace Product (PUT)

```bash
curl -X PUT "http://127.0.0.1:8000/products/1" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{
    "name": "Gaming Mouse Pro",
    "sku": "ELC-1001",
    "description": "RGB gaming mouse",
    "price": 45.00,
    "quantity": 30,
    "category": "electronics"
  }'
```

### 5. Partial Update Product (PATCH)

```bash
curl -X PATCH "http://127.0.0.1:8000/products/1" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{
    "price": 999
  }'
```

### 6. Adjust Product Stock

Increase stock by 5:

```bash
curl -X PATCH "http://127.0.0.1:8000/products/1/stock" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{
    "change": 5
  }'
```

Decrease stock by 5:

```bash
curl -X PATCH "http://127.0.0.1:8000/products/1/stock" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{
    "change": -5
  }'
```

### 7. Soft Delete Product

```bash
curl -X DELETE "http://127.0.0.1:8000/products/1" \
  -H "X-API-Key: YOUR_API_KEY"
```

The product will be marked as inactive (`is_active = false`) instead of being permanently deleted.

## Authentication

Protected endpoints require an API key in the request header:

```text
X-API-Key: YOUR_API_KEY
```

Requests with a missing or incorrect API key receive `401 Unauthorized`.

## Validation and Error Responses

- `400 Bad Request`: Invalid business operation, such as insufficient stock.
- `401 Unauthorized`: Missing or incorrect API key.
- `404 Not Found`: Product does not exist.
- `409 Conflict`: Duplicate product name or SKU.
- `422 Unprocessable Content`: Invalid request data, such as an incorrect SKU format.

## Notes

- Product tables are created automatically when the application starts.
- Products are soft-deleted using `is_active = false`.
- Pagination uses `skip` and `limit`.
- The `.env` file must not be committed to GitHub.
- See `ANSWERS.md` for the written theory questions and answers.