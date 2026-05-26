
import requests
import json

print("=== 测试分析功能（新音频）===")

test_audio = 'backend/uploads/test_simple.wav'
print(f"📁 测试音频: {test_audio}")

try:
    # 测试分析
    print("\n⏳ 正在分析音频...")
    with open(test_audio, 'rb') as f:
        files = {'audio': f}
        data = {'model': 'cnn1d_librosa'}
        
        response = requests.post('http://127.0.0.1:5000/api/predict', files=files, data=data, timeout=30)
    
    print(f"✅ 响应状态码: {response.status_code}")
    result = response.json()
    print(f"📋 响应内容: {json.dumps(result, ensure_ascii=False, indent=2)}")
    
    if result.get('success'):
        print(f"\n🎉 分析成功！")
        print(f"   情感: {result.get('emotion')}")
        print(f"   置信度: {result.get('confidence')}")
    else:
        print(f"\n❌ 分析失败: {result.get('error')}")
        
except requests.exceptions.Timeout:
    print("❌ 请求超时（30秒）")
except Exception as e:
    print(f"❌ 请求失败: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")
