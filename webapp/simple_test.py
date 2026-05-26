
import requests
import json

print("正在测试服务器连接...")

try:
    # 简单的测试请求
    response = requests.get("http://127.0.0.1:5000/", timeout=5)
    print(f"服务器响应: {response.status_code}")
    
    # 测试注册一个新用户（或者使用已有的用户）
    print("\n尝试注册测试用户...")
    register_data = {
        "username": "testuser123",
        "password": "test123456",
        "email": "test123@example.com"
    }
    register_response = requests.post("http://127.0.0.1:5000/api/register", json=register_data, timeout=5)
    print(f"注册状态码: {register_response.status_code}")
    print(f"注册响应: {register_response.text}")
    
    # 测试登录端点
    print("\n测试登录端点...")
    login_data = {
        "username": "testuser123",
        "password": "test123456"
    }
    login_response = requests.post("http://127.0.0.1:5000/api/login", json=login_data, timeout=5)
    print(f"登录状态码: {login_response.status_code}")
    print(f"登录响应: {login_response.text}")
    
    if login_response.status_code == 200:
        login_result = login_response.json()
        token = login_result.get("access_token")
        print(f"\n获取到token成功")
        
        # 测试历史记录
        print("\n测试历史记录端点...")
        headers = {
            "Authorization": f"Bearer {token}"
        }
        history_response = requests.get("http://127.0.0.1:5000/api/history", headers=headers, timeout=5)
        print(f"历史记录状态码: {history_response.status_code}")
        print(f"历史记录响应: {json.dumps(history_response.json(), ensure_ascii=False, indent=2)}")
    
except Exception as e:
    print(f"错误: {type(e).__name__}: {str(e)}")
    import traceback
    traceback.print_exc()
