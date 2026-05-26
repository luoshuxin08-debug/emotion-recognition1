
import requests
import json

print("=== 最终测试 ===")

# 登录 testuser2（已有的用户）
login_data = {
    "username": "testuser2",
    "password": "test123456"
}
login_response = requests.post("http://127.0.0.1:5000/api/login", json=login_data)

if login_response.status_code != 200:
    print(f"登录 testuser2 失败: {login_response.text}")
else:
    login_result = login_response.json()
    token = login_result.get("access_token")
    
    # 获取历史记录
    headers = {"Authorization": f"Bearer {token}"}
    history_response = requests.get("http://127.0.0.1:5000/api/history", headers=headers)
    
    print(f"\n用户 testuser2 的历史记录:")
    print(f"状态码: {history_response.status_code}")
    history_data = history_response.json()
    print(f"历史记录数量: {len(history_data.get('history', []))}")
    for record in history_data.get('history', []):
        print(f"  - {record['filename']}: {record['emotion']} ({record['confidence']})")

print("\n=== 测试完成 ===")
