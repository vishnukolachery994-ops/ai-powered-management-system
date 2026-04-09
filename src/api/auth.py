"""
Finalized Authentication and RBAC logic.
Fulfills Requirements 1, 2, 5, and 7.
Optimized for React JWT decoding and Admin Task Management.
"""

import bcrypt
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

# Internal Imports
from db.mysql_config import get_db
from models.sql_models import User, ActivityLog, Role
from models.schemas import UserLogin, Token

# Configuration - Requirement: Use environment variables in production
SECRET_KEY = "your_super_secret_key" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])

# --- PASSWORD UTILITIES ---

def get_password_hash(password: str) -> str:
    """Hashes a plain text password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain text password against a hashed one."""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'), 
            hashed_password.encode('utf-8')
        )
    except Exception:
        return False

def create_access_token(data: dict):
    """
    Generates a JWT access token.
    Requirement 1: Payload includes 'role' for Frontend logic.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# --- SIGNUP ROUTE ---

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Registers a new user. Defaults to 'User' role (ID 2).
    Requirement 7: Mandatory logging for registration.
    """
    # 1. Check if username already exists
    result = await db.execute(select(User).filter(User.username == payload.username))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Username already exists")

    # 2. Create new user with hashed password
    # Note: Ensure your 'roles' table has ID 1 as 'Admin' and ID 2 as 'User'
    new_user = User(
        username=payload.username,
        hashed_password=get_password_hash(payload.password),
        role_id=2  
    )
    
    db.add(new_user)
    
    try:
        await db.commit()
        await db.refresh(new_user)
        
        # 3. Log the registration (Mandatory Requirement 7)
        new_log = ActivityLog(
            user_id=new_user.id, 
            action="User Registered",
            details=f"Account created: {new_user.username}"
        )
        db.add(new_log)
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Database error during signup")

    return {"message": "User created successfully"}

# --- LOGIN ROUTE ---

@auth_router.post("/login", response_model=Token)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Handles user login and mandatory activity logging.
    Requirement 1: Injects role into JWT for React RBAC.
    """
    # Load user with role relationship joined
    result = await db.execute(
        select(User).options(selectinload(User.role)).filter(User.username == payload.username)
    )
    user = result.scalars().first()
    
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Requirement 7: Log every Login action
    new_log = ActivityLog(
        user_id=user.id, 
        action="Login",
        details=f"IP login recorded for {user.username}"
    )
    db.add(new_log)
    await db.commit()
    
    # Get role name for the JWT payload
    role_name = user.role.name if user.role else "User"
    
    access_token = create_access_token(data={
        "sub": user.username,
        "id": user.id,
        "role": role_name  # Frontend uses this to show/hide Admin Dashboard
    })
    
    return {"access_token": access_token, "token_type": "bearer"}

# --- SECURITY DEPENDENCIES ---

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    """Extracts user from JWT and validates identity."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None: raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    result = await db.execute(select(User).filter(User.username == username))
    user = result.scalars().first()
    if user is None: raise credentials_exception
    return user

async def check_admin_role(current_user: User = Depends(get_current_user)):
    """Requirement 1: RBAC Middleware to restrict routes to Admins."""
    if current_user.role_id != 1: 
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access denied: Admin privileges required"
        )
    return current_user

# --- ADMIN: USER MANAGEMENT ---

@auth_router.get("/users")
async def get_all_users(
    db: AsyncSession = Depends(get_db), 
    admin: User = Depends(check_admin_role)
):
    """
    Requirement 5: Returns users for the Admin's 'Assign Task' dropdown.
    """
    result = await db.execute(select(User.id, User.username))
    users_list = result.all()
    
    return [{"id": u.id, "username": u.username} for u in users_list]