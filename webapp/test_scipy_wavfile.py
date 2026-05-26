
import numpy as np
from scipy.io import wavfile
import os

test_audio = 'backend/uploads/test_simple.wav'

print("=== 测试 scipy.io.wavfile ===")
print(f"📁 测试音频: {test_audio}")

try:
    print("\n1️⃣ 读取音频...")
    sample_rate, data = wavfile.read(test_audio)
    print(f"✅ 音频读取成功")
    print(f"   采样率: {sample_rate} Hz")
    print(f"   样本数: {len(data)}")
    print(f"   数据类型: {data.dtype}")
    print(f"   形状: {data.shape if hasattr(data, 'shape') else 'N/A'}")
    
    # 转换为 float32
    if len(data.shape) > 1:
        data = np.mean(data, axis=1)
    data = data.astype(np.float32)
    print(f"\n2️⃣ 转换为 float32...")
    print(f"   转换成功: {data.shape}")
    
    # 归一化
    if np.max(np.abs(data)) > 0:
        data = data / np.max(np.abs(data))
    print(f"\n3️⃣ 归一化...")
    print(f"   归一化成功")
    print(f"   最大值: {np.max(data):.4f}")
    print(f"   最小值: {np.min(data):.4f}")
    
    print("\n✅ scipy.io.wavfile 测试成功！")
    
except Exception as e:
    print(f"\n❌ 测试失败: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")
