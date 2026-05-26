
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from database import db

print("数据库中的表:")
with db._get_cursor() as cursor:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for table in tables:
        print(f"- {table[0]}")
        
print("\n查看 users 表结构:")
with db._get_cursor() as cursor:
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
