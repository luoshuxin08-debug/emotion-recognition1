
import requests
import json

print("=== 测试分析功能 ===")

# 查找测试音频文件
import os
audio_dir = os.path.join(os.path.dirname(__file__), 'backend', 'uploads')
audio_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]

if not audio_files:
    print("❌ 没有找到测试音频文件")
    exit(1)

test_audio = os.path.join(audio_dir, audio_files[0])
print(f"📁 测试音频: {audio_files[0]}")

try:
    # 测试分析
    print("\n⏳ 正在分析音频...")
    with open(test_audio, 'rb') as f:
        files = {'audio': f}
        data = {'model': 'cnn1d_librosa'}
        
        response = requests.post('http://127.0.0.1:5000/api/predict', files=files, data=data, timeout=120)
    
    print(f"✅ 响应状态码: {response.status_code}")
    print(f"📋 响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    
except requests.exceptions.Timeout:
    print("❌ 请求超时")
except Exception as e:
    print(f"❌ 请求失败: {str(e)}")

print("\n=== 测试完成 ===")
