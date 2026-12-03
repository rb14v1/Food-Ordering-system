# CraveDash — Full-Stack Food Ordering System

Production-ready Food Ordering System built with **React.js**, **Tailwind CSS**, **Python FastAPI**, **MongoDB**, and **JWT**.

## Architecture

- **Frontend (`frontend/`)**: React 19 + Vite + Tailwind CSS v4 + Redux Toolkit + React Router + React Hook Form + Axios.
- **Backend (`backend/`)**: Python 3.12+ FastAPI + Motor (async MongoDB) + Pydantic v2 + PyJWT + pwdlib (Argon2).
- **Roles**: `customer`, `restaurant_admin`, `super_admin`.

## Local Development

### 1. Backend
```powershell
cd backend
cp .env.example .env
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
- Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`
- Set `MONGODB_BACKEND="mongomock"` in `backend/.env` to run locally without a MongoDB daemon, or `MONGODB_BACKEND="motor"` with a running MongoDB instance.

### 2. Frontend
```powershell
cd frontend
cp .env.example .env
npm install
npm run dev
```
- App URL: `http://localhost:5173`

## Running Tests

### Backend (Pytest)
```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

### Frontend (Vitest + ESLint + Build)
```powershell
cd frontend
npm run lint
npm run test
npm run build
```

## Production Deployment (Docker Compose)

1. Set a strong `JWT_SECRET_KEY` (minimum 32 characters) in your environment.
2. Build and start MongoDB, FastAPI, and Nginx/React:
   ```bash
   docker compose up --build -d
   ```
3. Access the application at `http://localhost:3000` (API proxied at `/api/v1`).

## Security & Performance Highlights

- Argon2 password hashing (`pwdlib`) and short-lived JWT access + refresh tokens.
- Role-based access control (`require_roles`) and restaurant ownership verification.
- Sliding-window rate limiting middleware (`RateLimitMiddleware`), strict CORS allowlist, and security response headers.
- Regex escaping (`re.escape`) on search/filter queries to prevent ReDoS/regex injection.
- Magic-byte and 5 MB size validation on image uploads (`POST /api/v1/uploads/image`).
- MongoDB compound/unique/text indexes, API pagination, and lazy-loaded frontend images.
