
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from extract_feats import librosa_fixed
from backend.model_wrapper import get_predictor

test_audio = 'backend/uploads/test_simple.wav'

print("=== 测试模型预测 ===")
print(f"📁 测试音频: {test_audio}")

try:
    # 1. 提取特征
    print("\n1️⃣ 提取特征...")
    start_time = time.time()
    features = librosa_fixed.extract_and_normalize(test_audio, 'checkpoints')
    elapsed1 = time.time() - start_time
    print(f"   ✅ 特征提取成功，耗时: {elapsed1:.2f} 秒")
    print(f"   📊 特征形状: {features.shape}")
    
    # 2. 获取预测器
    print("\n2️⃣ 获取预测器...")
    start_time = time.time()
    predictor = get_predictor()
    elapsed2 = time.time() - start_time
    print(f"   ✅ 预测器获取成功，耗时: {elapsed2:.2f} 秒")
    
    # 3. 模型预测
    print("\n3️⃣ 模型预测...")
    print(f"   ⏳ 正在进行预测...")
    start_time = time.time()
    result = predictor.predict(test_audio, 'cnn1d_librosa')
    elapsed3 = time.time() - start_time
    print(f"   ⏱️ 预测耗时: {elapsed3:.2f} 秒")
    
    if result.get('success'):
        print(f"\n✅ 预测成功！")
        print(f"   情感: {result.get('emotion')}")
        print(f"   置信度: {result.get('confidence')}")
        print(f"   情感中文名: {result.get('emotion_cn')}")
    else:
        print(f"\n❌ 预测失败: {result.get('error')}")
        
    print(f"\n📊 总耗时: {elapsed1 + elapsed2 + elapsed3:.2f} 秒")
    
except Exception as e:
    print(f"\n❌ 测试失败: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")
