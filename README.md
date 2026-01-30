# Noir Grove - Unit 1: Authentication & User Management

Instagram-like REST API platform for Naturium artists.

## Setup

1. Install dependencies with UV:
```bash
uv sync
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Update `.env` with your credentials (JWT secret, AWS keys, S3 bucket)

4. Start MySQL with Docker:
```bash
docker-compose up -d mysql
```

5. Run the application:
```bash
uv run uvicorn app.main:app --reload
```

6. API available at: http://localhost:8000
7. API docs: http://localhost:8000/docs

## Development

### Run with UV
```bash
uv run uvicorn app.main:app --reload
```

### Run with Docker (full stack)
```bash
docker-compose up -d
```

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `POST /auth/refresh` - Refresh access token

### Users
- `GET /users/{user_id}` - Get user profile
- `PUT /users/{user_id}` - Update user profile
- `DELETE /users/{user_id}` - Delete user account
- `GET /users/search` - Search users
- `GET /users/{user_id}/followers` - Get followers
- `GET /users/{user_id}/following` - Get following

## Tech Stack

- Python 3.12
- UV (dependency management)
- FastAPI
- MySQL 8.0
- SQLAlchemy
- JWT Authentication
- AWS S3
- Docker
