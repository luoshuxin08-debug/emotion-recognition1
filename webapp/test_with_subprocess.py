
import subprocess
import sys

print("=== 使用 curl 测试 POST 请求 ===")

# 使用 subprocess 调用 curl
try:
    cmd = [
        'curl',
        '-X', 'POST',
        'http://127.0.0.1:5000/api/predict',
        '-F', 'audio=@backend/uploads/test_simple.wav',
        '-F', 'model=cnn1d_librosa',
        '--max-time', '30'
    ]
    
    print("执行命令:", ' '.join(cmd))
    print("\n⏳ 正在分析音频（最多30秒）...\n")
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=35)
    
    if result.returncode == 0:
        print("✅ 分析成功！")
        print("响应:", result.stdout)
    else:
        print("❌ curl 执行失败")
        print("错误:", result.stderr)
        
except subprocess.TimeoutExpired:
    print("❌ 请求超时（35秒）")
except Exception as e:
    print(f"❌ 执行失败: {str(e)}")

print("\n=== 测试完成 ===")
