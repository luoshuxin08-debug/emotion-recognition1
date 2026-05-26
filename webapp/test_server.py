
import requests
import json

print("=== 测试后端服务 ===")

# 测试根路径
print("\n1️⃣ 测试根路径...")
try:
    response = requests.get('http://127.0.0.1:5000/', timeout=5)
    print(f"✅ 状态码: {response.status_code}")
except Exception as e:
    print(f"❌ 失败: {str(e)}")

# 测试models端点
print("\n2️⃣ 测试 /api/models...")
try:
    response = requests.get('http://127.0.0.1:5000/api/models', timeout=5)
    print(f"✅ 状态码: {response.status_code}")
    print(f"   响应: {response.text[:200]}")
except Exception as e:
    print(f"❌ 失败: {str(e)}")

# 测试health端点
print("\n3️⃣ 测试 /api/health...")
try:
    response = requests.get('http://127.0.0.1:5000/api/health', timeout=5)
    print(f"✅ 状态码: {response.status_code}")
    print(f"   响应: {response.text}")
except Exception as e:
    print(f"❌ 失败: {str(e)}")

print("\n=== 测试完成 ===")
