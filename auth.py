import json
import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from config import settings
from models import UserInDB, TokenData, User
import uuid


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def load_users() -> dict:
    """Load users from JSON file"""
    if not os.path.exists(settings.USERS_DB_FILE):
        # Create default admin user
        default_users = {
            "admin": {
                "id": str(uuid.uuid4()),
                "username": "admin",
                "email": "admin@company.com",
                "role": "admin",
                "hashed_password": get_password_hash("admin123"),
                "created_at": datetime.now().isoformat()
            }
        }
        save_users(default_users)
        return default_users
    
    with open(settings.USERS_DB_FILE, 'r') as f:
        return json.load(f)


def save_users(users: dict):
    """Save users to JSON file"""
    with open(settings.USERS_DB_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def get_user(username: str) -> Optional[UserInDB]:
    users = load_users()
    if username in users:
        user_data = users[username]
        return UserInDB(**user_data)
    return None


def authenticate_user(username: str, password: str) -> Optional[UserInDB]:
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username, role=role)
    except JWTError:
        raise credentials_exception
    
    user = get_user(username=token_data.username)
    if user is None:
        raise credentials_exception
    return User(
        id=user.id,
        username=user.username,
        email=user.email,
        role=user.role,
        created_at=user.created_at
    )


async def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


def create_user(username: str, email: str, password: str, role: str = "user") -> User:
    users = load_users()
    
    if username in users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(password)
    
    user_data = {
        "id": user_id,
        "username": username,
        "email": email,
        "role": role,
        "hashed_password": hashed_password,
        "created_at": datetime.now().isoformat()
    }
    
    users[username] = user_data
    save_users(users)
    
    return User(
        id=user_id,
        username=username,
        email=email,
        role=role,
        created_at=datetime.now()
    )
