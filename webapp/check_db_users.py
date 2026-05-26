
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from database import db

print("数据库中的用户:")
with db._get_cursor() as cursor:
    cursor.execute("SELECT id, username, email FROM users")
    users = cursor.fetchall()
    for user in users:
        print(f"ID: {user[0]}, 用户名: {user[1]}, 邮箱: {user[2]}")
