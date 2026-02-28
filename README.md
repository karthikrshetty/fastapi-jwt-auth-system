# 🚀 fastapi-jwt-auth-system

A production-style FastAPI backend implementing secure API Key → JWT authentication with refresh token lifecycle, Redis-backed validation, async PostgreSQL, Dockerized infrastructure, and full async test coverage.

---

## 🧱 Features

- 🔐 API Key authentication
- 🎟 JWT Access Tokens
- 🔄 Refresh Token flow (Redis-backed)
- 🗄 Async SQLAlchemy (PostgreSQL)
- ⚡ Redis integration
- 🐳 Dockerized setup
- 🧪 Full async integration tests (pytest)
- 🧩 Clean layered architecture

---

## 🏗 Architecture

```
Client (API Key)
↓
POST /auth/token
↓
Access Token + Refresh Token
↓
Protected Endpoints (Bearer Access Token)
↓
Refresh Flow (Redis validated)
```

---

## 📁 Project Structure

```
fastapi-jwt-auth-system/
│
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py
│   │       └── projects.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── db/
│   │   ├── session.py
│   │   └── models/
│   │       ├── role.py
│   │       ├── client.py
│   │       └── project.py
│   │
│   ├── services/
│   │   ├── token_service.py
│   │   └── project_service.py
│   │
│   ├── cache/
│   │   └── redis.py
│   │
│   └── main.py
│
├── docker/
│   └── Dockerfile
│
├── tests/
│   ├── conftest.py
│   └── test_auth.py
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## ⚙️ Environment Variables

Create a `.env` file:

```
SECRET_KEY=supersecret
DATABASE_URL=postgresql+asyncpg://postgres:postgres@postgres:5432/appdb
REDIS_HOST=redis
REDIS_PORT=6379
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
````

---

## 🐳 Running with Docker

### Build

```bash
docker compose build
````

### Start

```bash
docker compose up -d
```

### View logs

```bash
docker compose logs -f
```

API available at:

```
http://localhost:8000
```

Swagger UI:

```
http://localhost:8000/docs
```

---

## 🗄 Database Setup (If Empty)

```bash
docker compose exec postgres psql -U postgres -d appdb
```

Run:

```sql
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL
);

CREATE TABLE clients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    api_key VARCHAR(255) UNIQUE NOT NULL,
    role_id INTEGER REFERENCES roles(id)
);

CREATE TABLE projects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    client_id INTEGER REFERENCES clients(id)
);

INSERT INTO roles (name)
VALUES ('admin')
ON CONFLICT (name) DO NOTHING;

INSERT INTO clients (name, api_key, role_id)
VALUES (
    'test-client',
    'super-secret-api-key',
    (SELECT id FROM roles WHERE name = 'admin')
)
ON CONFLICT (name) DO NOTHING;

INSERT INTO projects (name, client_id)
VALUES
(
    'Project Alpha',
    (SELECT id FROM clients WHERE name = 'test-client')
),
(
    'Project Beta',
    (SELECT id FROM clients WHERE name = 'test-client')
);
```

---

## 🔐 Authentication Flow

### 1️⃣ Login (API Key → Tokens)

```bash
curl -X POST http://localhost:8000/api/v1/auth/token \
  -H "X-API-Key: super-secret-api-key"
```

Response:

```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer"
}
```

---

### 2️⃣ Access Protected Endpoint

```bash
curl -X GET http://localhost:8000/api/v1/projects/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

---

### 3️⃣ Refresh Access Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token":"<REFRESH_TOKEN>"}'
```

---

## 🧪 Running Tests

Install dependencies:

```bash
pip install -r requirements.txt
```

Run:

```bash
pytest -v
```

Expected:

```
6 passed
```

---

## 🔄 Token Strategy

* Access tokens are short-lived
* Refresh tokens are long-lived
* Refresh tokens are stored in Redis
* Access tokens are stateless (JWT)
* Refresh tokens are stateful and revocable

---

## 🛡 Security Highlights

* API Key-based authentication
* JWT expiration validation
* Token type enforcement
* Redis-backed refresh validation
* Async DB sessions
* Dependency injection
* Isolated async test DB
* Dockerized infrastructure

---

## 🧠 Tech Stack

* FastAPI
* SQLAlchemy 2.0 (async)
* PostgreSQL
* Redis
* python-jose (JWT)
* Pytest (async)
* Docker

