
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from database import db

# 为 user_id=2 添加测试历史记录
test_records = [
    ("测试音频1.wav", "happy", 0.85, "confident", '{"happy": 0.85, "sad": 0.05, "angry": 0.03, "fear": 0.02, "neutral": 0.05}', "cnn1d_librosa"),
    ("测试音频2.wav", "sad", 0.72, "confident", '{"sad": 0.72, "happy": 0.1, "neutral": 0.1, "fear": 0.05, "angry": 0.03}', "cnn1d_librosa"),
    ("测试音频3.wav", "neutral", 0.91, "confident", '{"neutral": 0.91, "happy": 0.03, "sad": 0.03, "angry": 0.02, "fear": 0.01}', "cnn1d_librosa"),
]

for filename, emotion, confidence, result_type, probabilities, model_id in test_records:
    db.add_analysis_record(
        user_id=2,
        filename=filename,
        emotion=emotion,
        confidence=confidence,
        result_type=result_type,
        probabilities=probabilities,
        model_id=model_id
    )
print(f"成功为用户ID=2添加了 {len(test_records)} 条历史记录")

# 查看添加的记录
history = db.get_user_history(2, limit=20)
print("\n当前用户的历史记录:")
for record in history:
    print(f"ID: {record['id']}, 文件: {record['filename']}, 情感: {record['emotion']}, 置信度: {record['confidence']}, 时间: {record['created_at']}")
