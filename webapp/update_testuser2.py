
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from database import db
from auth import hash_password

new_hash = hash_password("test123456")
with db._get_cursor(commit=True) as cursor:
    cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (new_hash, "testuser2"))
print("密码已更新")
