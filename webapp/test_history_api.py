
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_history_api():
    # 首先登录获取token
    login_data = {
        "username": "testuser2_updated",
        "password": "newpassword123"
    }
    
    try:
        # 登录
        print("正在登录...")
        login_response = requests.post(f"{BASE_URL}/api/login", json=login_data)
        print(f"登录状态码: {login_response.status_code}")
        print(f"登录响应: {login_response.text}")
        
        if login_response.status_code != 200:
            print("登录失败")
            return False
        
        login_result = login_response.json()
        token = login_result.get("token")
        if not token:
            print("未获取到token")
            return False
        
        print(f"获取到token: {token[:20]}...")
        
        # 测试获取历史记录
        print("\n正在获取历史记录...")
        headers = {
            "Authorization": f"Bearer {token}"
        }
        
        history_response = requests.get(f"{BASE_URL}/api/history", headers=headers)
        print(f"历史记录状态码: {history_response.status_code}")
        print(f"历史记录响应: {json.dumps(history_response.json(), ensure_ascii=False, indent=2)}")
        
        if history_response.status_code == 200:
            history_data = history_response.json()
            print(f"\n✓ 成功获取历史记录")
            print(f"记录数量: {len(history_data.get('history', []))}")
            return True
        else:
            print(f"\n✗ 获取历史记录失败")
            return False
            
    except requests.exceptions.ConnectionError:
        print("连接服务器失败，服务器可能未运行")
        return False
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_history_api()
    print(f"\n测试{'成功' if success else '失败'}")
