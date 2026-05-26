#!/usr/bin/env python3
"""
认证模块 - JWT + bcrypt
"""

import os
import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext
from database import db

# JWT 配置
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-here-must-be-changed-in-production')
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 密码上下文 - 使用 pbkdf2_sha256 以获得更好的兼容性
pwd_context = CryptContext(schemes=['pbkdf2_sha256'], deprecated='auto')

def hash_password(password: str) -> str:
    """对密码进行哈希处理"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    """创建 JWT 访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp': expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> dict:
    """解码 JWT 令牌"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None

def authenticate_user(username: str, password: str):
    """验证用户登录"""
    user = db.get_user_by_username(username)
    if not user:
        return None
    if not verify_password(password, user['password_hash']):
        return None
    return user

def register_user(username: str, password: str, email: str = None) -> bool:
    """注册新用户"""
    password_hash = hash_password(password)
    return db.create_user(username, password_hash, email)