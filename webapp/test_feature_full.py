
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from extract_feats import librosa_fixed

test_audio = 'backend/uploads/test_simple.wav'
checkpoint_path = 'checkpoints'

print("=== 测试完整特征提取流程 ===")
print(f"📁 测试音频: {test_audio}")
print(f"📂 Checkpoint路径: {checkpoint_path}")

try:
    print("\n⏳ 开始特征提取...")
    start_time = time.time()
    
    features = librosa_fixed.extract_and_normalize(test_audio, checkpoint_path)
    
    elapsed = time.time() - start_time
    
    if features is not None:
        print(f"\n✅ 特征提取成功！")
        print(f"⏱️ 耗时: {elapsed:.2f} 秒")
        print(f"📊 特征形状: {features.shape}")
        print(f"📊 特征样本: {features[0][:10]}")  # 显示前10个特征
    else:
        print(f"\n❌ 特征提取失败")
        
except Exception as e:
    elapsed = time.time() - start_time
    print(f"\n❌ 特征提取失败: {str(e)}")
    print(f"⏱️ 耗时: {elapsed:.2f} 秒")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")
