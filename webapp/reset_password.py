
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from database import db
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 重置 testuser2 的密码
new_password = "test123456"
hashed_password = pwd_context.hash(new_password)

with db._get_cursor(commit=True) as cursor:
    cursor.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_password, "testuser2"))
    print(f"用户 testuser2 的密码已重置为: {new_password}")
