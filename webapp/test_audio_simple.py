
import os
import sys

audio_dir = os.path.join(os.path.dirname(__file__), 'backend', 'uploads')
audio_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]

if not audio_files:
    print("❌ 没有找到测试音频文件")
    exit(1)

test_audio = os.path.join(audio_dir, audio_files[0])
print(f"📁 测试音频: {audio_files[0]}")
print(f"📐 文件大小: {os.path.getsize(test_audio)} 字节")

# 测试简单的文件读取
print("\n1️⃣ 测试简单文件读取...")
try:
    with open(test_audio, 'rb') as f:
        data = f.read(100)
    print(f"✅ 文件读取成功，前100字节: {data[:20]}...")
except Exception as e:
    print(f"❌ 文件读取失败: {str(e)}")

# 测试 soundfile
print("\n2️⃣ 测试 soundfile...")
try:
    import soundfile as sf
    data, sr = sf.read(test_audio)
    print(f"✅ soundfile 加载成功")
    print(f"   采样率: {sr}, 样本数: {len(data)}, 形状: {data.shape}")
except Exception as e:
    print(f"❌ soundfile 失败: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")
