import random
from datetime import timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db, User, RandomNumberRequest, create_tables
from auth import (
    authenticate_user, 
    create_access_token, 
    get_password_hash, 
    get_current_active_user,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    get_user_by_email
)
from schemas import (
    UserCreate, 
    UserLogin, 
    Token, 
    RandomNumberResponse, 
    UserCreateResponse,
    User as UserSchema
)

# Initialize FastAPI app
app = FastAPI(
    title="Random Number Generator API with Authentication",
    description="A secure API that generates random numbers between 1 and 100 with user authentication",
    version="2.0.0"
)

# Startup event to create tables
@app.on_event("startup")
async def startup_event():
    await create_tables()

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Welcome to the Random Number Generator API with Authentication!",
        "endpoints": {
            "register": "/register - Create a new user account",
            "login": "/login - Login and get access token",
            "random": "/random - Get a random number (requires authentication)",
            "me": "/me - Get current user info (requires authentication)",
            "docs": "/docs - API documentation"
        }
    }

# User registration endpoint
@app.post("/register", response_model=UserCreateResponse)
async def register_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Register a new user.
    
    Args:
        user: User registration data (email and password)
        db: Database session
    
    Returns:
        UserCreateResponse: User info and access token
    """
    # Check if user already exists
    existing_user = await get_user_by_email(db, user.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    
    return UserCreateResponse(
        user=UserSchema.from_orm(db_user),
        access_token=access_token,
        token_type="bearer"
    )

# User login endpoint
@app.post("/login", response_model=Token)
async def login_user(user_credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Login user and return access token.
    
    Args:
        user_credentials: User login credentials (email and password)
        db: Database session
    
    Returns:
        Token: Access token and token type
    """
    user = await authenticate_user(db, user_credentials.email, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

# Get current user endpoint
@app.get("/me", response_model=UserSchema)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """
    Get current authenticated user information.
    
    Args:
        current_user: Current authenticated user
    
    Returns:
        UserSchema: Current user information
    """
    return UserSchema.from_orm(current_user)

# Random number endpoint (now requires authentication and logs to database)
@app.get("/random", response_model=RandomNumberResponse)
async def get_random_number(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a random number between 1 and 100 (inclusive).
    Requires authentication and logs the request to the database.
    
    Args:
        current_user: Current authenticated user
        db: Database session
    
    Returns:
        RandomNumberResponse: Contains the random number, message, and user email
    """
    # Generate random number
    number = random.randint(1, 100)
    
    # Save request to database
    db_request = RandomNumberRequest(
        user_id=current_user.id,
        random_number=number
    )
    db.add(db_request)
    await db.commit()
    await db.refresh(db_request)
    
    return RandomNumberResponse(
        number=number,
        message=f"Generated random number: {number}",
        user_email=current_user.email
    )

# Health check endpoint (public)
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Random Number Generator API with Authentication"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
