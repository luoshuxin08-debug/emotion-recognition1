
import time
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

audio_dir = os.path.join(os.path.dirname(__file__), 'backend', 'uploads')
audio_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]

if not audio_files:
    print("❌ 没有找到测试音频文件")
    exit(1)

test_audio = os.path.join(audio_dir, audio_files[0])
print(f"📁 测试音频: {audio_files[0]}")

# 测试 librosa.load
print("\n1️⃣ 测试 librosa.load...")
start_time = time.time()
try:
    import librosa
    data, sr = librosa.load(test_audio, sr=None)
    elapsed = time.time() - start_time
    print(f"✅ librosa.load 完成，耗时: {elapsed:.2f} 秒")
    print(f"   采样率: {sr}, 样本数: {len(data)}")
except Exception as e:
    print(f"❌ librosa.load 失败: {str(e)}")
    import traceback
    traceback.print_exc()

# 测试 numpy 基本操作
print("\n2️⃣ 测试 numpy 操作...")
import numpy as np
start_time = time.time()
try:
    test_array = np.random.rand(1000)
    result = np.fft.fft(test_array)
    elapsed = time.time() - start_time
    print(f"✅ numpy 操作完成，耗时: {elapsed:.2f} 秒")
except Exception as e:
    print(f"❌ numpy 操作失败: {str(e)}")

print("\n=== 测试完成 ===")
