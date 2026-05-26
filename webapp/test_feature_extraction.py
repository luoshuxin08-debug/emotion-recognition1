
import time
import os

# 添加项目根目录到路径
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from extract_feats import librosa_fixed

# 查找测试音频文件
audio_dir = os.path.join(os.path.dirname(__file__), 'backend', 'uploads')
audio_files = [f for f in os.listdir(audio_dir) if f.endswith('.wav')]

if not audio_files:
    print("❌ 没有找到测试音频文件")
    exit(1)

test_audio = os.path.join(audio_dir, audio_files[0])
print(f"📁 测试音频: {audio_files[0]}")

try:
    # 测试特征提取
    print("\n⏳ 正在提取特征...")
    start_time = time.time()
    
    features = librosa_fixed.extract_features(test_audio)
    
    end_time = time.time()
    print(f"✅ 特征提取完成")
    print(f"⏱️ 耗时: {end_time - start_time:.2f} 秒")
    print(f"📊 特征维度: {features.shape if hasattr(features, 'shape') else 'N/A'}")
    
except Exception as e:
    print(f"❌ 特征提取失败: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")
