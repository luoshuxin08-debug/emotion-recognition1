
import numpy as np
import scipy.io.wavfile as wav

# 生成一个简单的测试音频（1秒，440Hz正弦波）
sample_rate = 16000
duration = 1.0
frequency = 440  # A4音符

t = np.linspace(0, duration, int(sample_rate * duration), False)
audio = np.sin(2 * np.pi * frequency * t)

# 添加一些白噪声
noise = np.random.normal(0, 0.05, audio.shape)
audio = audio + noise

# 归一化
audio = audio / np.max(np.abs(audio))

# 转换为16位整数
audio_int16 = (audio * 32767).astype(np.int16)

# 保存为WAV文件
output_path = 'backend/uploads/test_simple.wav'
wav.write(output_path, sample_rate, audio_int16)

print(f"✅ 测试音频已创建: {output_path}")
print(f"   采样率: {sample_rate} Hz")
print(f"   时长: {duration} 秒")
print(f"   频率: {frequency} Hz")
