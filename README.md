# Random Number Generator API with Authentication

A secure FastAPI application that generates random numbers between 1 and 100 with user authentication and PostgreSQL database logging.

## Features

- 🔐 **User Authentication**: JWT-based authentication with registration and login
- 🎲 **Random Number Generation**: Generate random numbers between 1 and 100
- 🗄️ **Database Logging**: All random number requests are logged to PostgreSQL
- 🔒 **Secure**: Password hashing with bcrypt, protected endpoints
- 📚 **Auto Documentation**: Automatic OpenAPI/Swagger documentation
- ✅ **Health Check**: Endpoint for monitoring service health

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Git (optional)

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd random-number-api
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Database Setup

1. **Install and start PostgreSQL:**
   ```bash
   # macOS with Homebrew
   brew install postgresql
   brew services start postgresql
   
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib
   sudo systemctl start postgresql
   ```

2. **Create the database:**
   ```bash
   psql -c 'CREATE DATABASE random_number_api;'
   # Or if you need to specify user:
   psql -U postgres -c 'CREATE DATABASE random_number_api;'
   ```

3. **Set environment variables (optional):**
   ```bash
   export DATABASE_URL="postgresql+asyncpg://postgres:yourpassword@localhost:5432/random_number_api"
   export SECRET_KEY="your-super-secret-key-change-this-in-production"
   ```

4. **Initialize the database tables:**
   ```bash
   python3 init_db.py
   ```

## Running the Application

### Method 1: Using uvicorn directly
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Method 2: Running the Python file directly
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Public Endpoints

#### GET `/`
Returns a welcome message with information about available endpoints.

**Response:**
```json
{
  "message": "Welcome to the Random Number Generator API with Authentication!",
  "endpoints": {
    "register": "/register - Create a new user account",
    "login": "/login - Login and get access token",
    "random": "/random - Get a random number (requires authentication)",
    "me": "/me - Get current user info (requires authentication)",
    "docs": "/docs - API documentation"
  }
}
```

#### POST `/register`
Register a new user account.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "your_password"
}
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  },
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### POST `/login`
Login with email and password to get an access token.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "your_password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### GET `/health`
Health check endpoint to verify the service is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "Random Number Generator API with Authentication"
}
```

### Protected Endpoints (Require Authentication)

#### GET `/me`
Get information about the current authenticated user.

**Headers:**
```
Authorization: Bearer <your_access_token>
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### GET `/random`
Generates a random number between 1 and 100. **Requires authentication**.
Each request is logged to the database with the user and timestamp.

**Headers:**
```
Authorization: Bearer <your_access_token>
```

**Response:**
```json
{
  "number": 42,
  "message": "Generated random number: 42",
  "user_email": "user@example.com"
}
```

## API Documentation

Once the server is running, you can access:

- **Interactive API docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative API docs (ReDoc)**: http://localhost:8000/redoc
- **OpenAPI schema**: http://localhost:8000/openapi.json

## Example Usage

### 1. Register a new user
```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "mypassword"}'
```

### 2. Login to get access token
```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "mypassword"}'
```

### 3. Use the token to get a random number
```bash
# Replace <token> with the actual token from login response
curl -H "Authorization: Bearer <token>" \
  "http://localhost:8000/random"
```

### 4. Check your user info
```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:8000/me"
```

### 5. Health check (no authentication required)
```bash
curl http://localhost:8000/health
```

### Using Python requests
```python
import requests

base_url = "http://localhost:8000"

# Register a new user
register_data = {
    "email": "user@example.com",
    "password": "mypassword"
}
response = requests.post(f"{base_url}/register", json=register_data)
user_data = response.json()
token = user_data["access_token"]

# Use the token to get a random number
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(f"{base_url}/random", headers=headers)
random_data = response.json()
print(f"Random number: {random_data['number']} for user: {random_data['user_email']}")
```

## Project Structure

```
random-number-api/
├── main.py           # Main FastAPI application
├── database.py       # Database models and connection
├── auth.py          # Authentication utilities
├── schemas.py       # Pydantic schemas
├── init_db.py       # Database initialization script
├── requirements.txt # Python dependencies
└── README.md       # This documentation
```

## Database Schema

### Users Table
- `id` (Primary Key)
- `email` (Unique)
- `hashed_password`
- `is_active`
- `created_at`
- `updated_at`

### Random Number Requests Table
- `id` (Primary Key)
- `user_id` (Foreign Key to users.id)
- `random_number`
- `created_at`

## Development

To run the application in development mode with auto-reload:

```bash
uvicorn main:app --reload
```

This will automatically restart the server when you make changes to the code.
