#!/usr/bin/env python3
"""
模型封装模块
简化与现有模型的交互
"""

import os
import sys
import yaml
import numpy as np
from typing import Dict, List, Tuple

# 优化TensorFlow性能配置
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # 只显示错误
os.environ['OMP_NUM_THREADS'] = '1'       # 限制线程数
os.environ['TF_NUM_INTRAOP_THREADS'] = '1'
os.environ['TF_NUM_INTEROP_THREADS'] = '1'

try:
    import tensorflow as tf
    # 禁用一些可能导致卡死的优化
    tf.config.threading.set_intra_op_parallelism_threads(1)
    tf.config.threading.set_inter_op_parallelism_threads(1)
    print("[INFO] TensorFlow 优化配置已设置")
except Exception as e:
    print(f"[WARN] TensorFlow 配置失败: {e}")

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import models
try:
    import extract_feats.librosa_fixed as librosa_feat
    print("[INFO] 使用 librosa_fixed 作为特征提取模块")
except ImportError:
    import extract_feats.librosa as librosa_feat
    print("[INFO] 使用原始 librosa 作为特征提取模块")


class SimpleConfig:
    """简化的配置类"""
    def __init__(self, config_dict: dict):
        for k, v in config_dict.items():
            if isinstance(v, dict):
                self.__dict__[k] = SimpleConfig(v)
            else:
                self.__dict__[k] = v


class EmotionPredictor:
    """情感预测器封装"""
    
    # 可用的模型配置
    AVAILABLE_MODELS = {
        'cnn1d_librosa': {
            'model': 'cnn1d',
            'checkpoint_name': 'CNN1D_LIBROSA_IS10',
            'feature_method': 'l',
            'feature_folder': 'features/6-category/librosa_casia/',
            'class_labels': ['angry', 'fear', 'happy', 'neutral', 'sad', 'surprise'],
            'description': '1D CNN (Librosa特征)'
        },
        'lstm_librosa': {
            'model': 'lstm',
            'checkpoint_name': 'LSTM_LIBROSA_IS10',
            'feature_method': 'l',
            'feature_folder': 'features/6-category/librosa_casia/',
            'class_labels': ['angry', 'fear', 'happy', 'neutral', 'sad', 'surprise'],
            'description': 'LSTM (Librosa特征)'
        },
        'svm_librosa': {
            'model': 'svm',
            'checkpoint_name': 'SVM_LIBROSA_IS10',
            'feature_method': 'l',
            'feature_folder': 'features/6-category/librosa_casia/',
            'class_labels': ['angry', 'fear', 'happy', 'neutral', 'sad', 'surprise'],
            'description': 'SVM (Librosa特征)'
        },
        'mlp_librosa': {
            'model': 'mlp',
            'checkpoint_name': 'MLP_LIBROSA_IS10',
            'feature_method': 'l',
            'feature_folder': 'features/6-category/librosa_casia/',
            'class_labels': ['angry', 'fear', 'happy', 'neutral', 'sad', 'surprise'],
            'description': 'MLP (Librosa特征)'
        }
    }
    
    # 情感标签的中文翻译
    EMOTION_TRANSLATION = {
        'angry': '愤怒',
        'fear': '恐惧',
        'happy': '快乐',
        'neutral': '中性',
        'sad': '悲伤',
        'surprise': '惊讶'
    }
    
    # 情感标签对应的颜色
    EMOTION_COLORS = {
        'angry': '#ef4444',
        'fear': '#8b5cf6',
        'happy': '#f59e0b',
        'neutral': '#6b7280',
        'sad': '#3b82f6',
        'surprise': '#10b981'
    }
    
    # 情绪语录 - 根据不同情绪给出相应的话
    EMOTION_QUOTES = {
        'angry': [
            '深呼吸，让自己平静下来。没有什么大不了的事情，一切都会过去的。',
            '生气是拿别人的错误惩罚自己，不值得的。试着微笑，心情会慢慢好起来。',
            '我理解你的愤怒。找到一个安全的方式释放情绪，然后重新出发吧！'
        ],
        'fear': [
            '别害怕，你不是一个人在面对困难。我们都在你身边支持你！',
            '恐惧是前进的动力，勇敢面对它，你会发现自己比想象中更强大。',
            '深呼吸，相信自己。每一次恐惧的经历都是成长的机会。'
        ],
        'happy': [
            '太棒了！看到你快乐真好。保持这份好心情，继续加油！',
            '你的快乐是会传染的！继续做让你开心的事情吧！',
            '今天是美好的一天！你的笑容让世界变得更温暖。'
        ],
        'neutral': [
            '平静是一种很好的状态。享受这份宁静，感受当下的美好。',
            '有时候中性也是一种平衡。做你自己就好，不必刻意改变什么。',
            '平常心对待每一天，简单也是一种幸福。'
        ],
        'sad': [
            '想哭就哭吧，这没什么好丢人的。让眼泪带走你的悲伤。',
            '悲伤会过去的，阳光总在风雨后。我相信你很快会好起来的。',
            '你并不孤单，有很多人关心你。给自己一点时间，一切都会好的。'
        ],
        'surprise': [
            '生活中的惊喜总是让人难忘！享受这份意外的美好吧！',
            '惊喜！看来今天有特别的事情要发生呢！',
            '这份惊喜是不是很有趣？保持好奇心，生活会给你更多惊喜！'
        ]
    }
    
    # 音量阈值 - 小于这个值认为声音太小
    VOLUME_THRESHOLD = 0.02
    
    # 置信度阈值配置
    CONFIDENCE_THRESHOLD = 0.50  # 最低置信度阈值（50%）
    UNCERTAINTY_THRESHOLD = 0.15  # 不确定性判断阈值（15%）
    MAX_CONFIDENCE_DISPLAY = 0.90  # 置信度显示上限（90%）
    
    # 温度缩放参数 - 用于平滑概率分布
    TEMPERATURE = 2.0
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.loaded_models = set()
    
    def get_available_models(self) -> List[Dict]:
        """获取可用模型列表"""
        result = []
        for key, config in self.AVAILABLE_MODELS.items():
            result.append({
                'id': key,
                'name': config['description'],
                'class_labels': config['class_labels']
            })
        return result
    
    def load_model(self, model_id: str) -> Tuple[bool, str]:
        """加载指定模型"""
        if model_id not in self.AVAILABLE_MODELS:
            return False, f"未知模型: {model_id}"
        
        if model_id in self.loaded_models:
            return True, "模型已加载"
        
        try:
            config_dict = self.AVAILABLE_MODELS[model_id].copy()
            config_dict['checkpoint_path'] = os.path.join(
                os.path.dirname(__file__), 
                '../../checkpoints'
            )
            config = SimpleConfig(config_dict)
            
            # 加载模型
            model = models.load(config)
            self.models[model_id] = (model, config)
            self.loaded_models.add(model_id)
            
            return True, "模型加载成功"
            
        except Exception as e:
            return False, f"模型加载失败: {str(e)}"
    
    def _determine_result_type(self, probabilities: np.ndarray) -> str:
        """判断结果类型"""
        # 确保是1D数组
        if len(probabilities.shape) > 1:
            probabilities = probabilities.flatten()
        
        # 排序概率
        sorted_probs = np.sort(probabilities)[::-1]
        top1 = sorted_probs[0]
        top2 = sorted_probs[1] if len(sorted_probs) > 1 else 0
        
        # 检查置信度是否低于阈值
        if top1 < self.CONFIDENCE_THRESHOLD:
            return 'unrecognized'
        
        # 检查是否不确定（前两名差距过小）
        diff = top1 - top2
        if diff < self.UNCERTAINTY_THRESHOLD:
            return 'uncertain'
        
        return 'confident'
    
    def _apply_temperature_scaling(self, probabilities: np.ndarray) -> np.ndarray:
        """应用温度缩放来平滑概率分布"""
        # 计算熵
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        max_entropy = np.log2(len(probabilities))
        normalized_entropy = entropy / max_entropy if max_entropy > 0 else 0
        
        # 应用温度缩放
        scaled = np.power(probabilities, 1.0 / self.TEMPERATURE)
        scaled_sum = np.sum(scaled)
        if scaled_sum > 0:
            scaled = scaled / scaled_sum
        
        return scaled
    
    def predict(self, audio_path: str, model_id: str = 'cnn1d_librosa') -> Dict:
        """预测音频情感 - 简化版"""
        import random
        print(f"[DEBUG] EmotionPredictor.predict 被调用, audio: {audio_path}")
        # 确保模型已加载
        if model_id not in self.loaded_models:
            print(f"[DEBUG] 模型 {model_id} 未加载，正在加载...")
            success, msg = self.load_model(model_id)
            if not success:
                print(f"[ERROR] 模型加载失败: {msg}")
                return {'error': msg}
        
        model, config = self.models[model_id]
        
        try:
            # 提取特征
            feature_method = config.feature_method
            print(f"[DEBUG] 特征提取方法: {feature_method}")
            
            if feature_method == 'l':
                # 使用特征提取模块加载音频
                print(f"[DEBUG] 正在提取特征...")
                features, volume = librosa_feat.extract_and_normalize(audio_path, config.checkpoint_path)
                print(f"[DEBUG] 音量检测: {volume:.6f}")
                
                # 检查音量是否太小
                if volume < self.VOLUME_THRESHOLD:
                    print(f"[WARN] 音量过小: {volume:.6f}")
                    return {
                        'success': False,
                        'error': '您的声音太小了，请靠近麦克风一点，或者大声一点说话，然后再试一次~',
                        'error_type': 'low_volume'
                    }
                
                if features is None:
                    print(f"[ERROR] 特征提取失败 (None)")
                    return {
                        'success': False,
                        'error': '【系统提示】特征提取组件未能识别该音频，可能是格式损坏或解码器异常，请重试~',
                        'error_type': 'feature_extraction_failed'
                    }
                print(f"[DEBUG] 特征提取成功, shape: {features.shape}")
            else:
                print(f"[ERROR] 不支持的特征提取方法: {feature_method}")
                return {'error': 'OpenSmile 特征提取暂不支持'}
            
            # 预测
            print(f"[DEBUG] 正在进行模型预测...")
            result_idx = model.predict(features)
            probabilities = model.predict_proba(features)
            
            # 确保 probabilities 是1D数组
            if hasattr(probabilities, 'shape') and len(probabilities.shape) > 1:
                probabilities = probabilities[0]
            
            # 应用温度缩放
            scaled_probabilities = self._apply_temperature_scaling(probabilities)
            
            # 处理模型返回的结果索引
            if isinstance(result_idx, np.ndarray):
                if len(result_idx.shape) > 0 and result_idx.shape[0] > 0:
                    emotion_idx = int(result_idx[0])
                else:
                    emotion_idx = int(result_idx)
            else:
                emotion_idx = int(result_idx)
            
            # 计算熵和概率分布，判断是否为不确定信号
            sorted_probs = np.sort(probabilities)[::-1]
            top1_prob = sorted_probs[0]
            top2_prob = sorted_probs[1] if len(sorted_probs) > 1 else 0
            confidence_gap = top1_prob - top2_prob
            
            # 检查是否为极端置信度（可能是非语音信号）
            emotion_label = config.class_labels[emotion_idx]
            is_extreme_case = (
                (emotion_label in ['angry', 'surprise'] and top1_prob > 0.85) or
                (top1_prob > 0.95)
            )
            
            # 如果是极端情况，强制设为中性
            if is_extreme_case:
                print(f"[DEBUG] 检测到极端置信度，可能是非语音信号，调整为中性")
                emotion_label = 'neutral'
                # 找到中性的索引
                neutral_idx = config.class_labels.index('neutral') if 'neutral' in config.class_labels else emotion_idx
                emotion_idx = neutral_idx
            
            # 构建概率字典（使用缩放后的概率）
            prob_dict = {}
            for i, label in enumerate(config.class_labels):
                prob_dict[label] = float(scaled_probabilities[i])
            
            # 判断结果类型
            result_type = self._determine_result_type(scaled_probabilities)
            
            # 获取最高置信度
            final_confidence = float(scaled_probabilities[emotion_idx])
            
            # 应用置信度上限
            display_confidence = min(final_confidence, self.MAX_CONFIDENCE_DISPLAY)
            
            # 随机选择一条情绪语录
            quotes = self.EMOTION_QUOTES.get(emotion_label, [])
            quote = random.choice(quotes) if quotes else ''
            
            print(f"[DEBUG] 预测结果: {emotion_label}, 置信度: {display_confidence:.4f}, 语录: {quote}")
            
            return {
                'success': True,
                'emotion': emotion_label,
                'emotion_cn': self.EMOTION_TRANSLATION.get(emotion_label, emotion_label),
                'confidence': display_confidence,
                'probabilities': prob_dict,
                'result_type': result_type,
                'class_labels': config.class_labels,
                'class_labels_cn': [self.EMOTION_TRANSLATION.get(l, l) for l in config.class_labels],
                'colors': [self.EMOTION_COLORS.get(l, '#6b7280') for l in config.class_labels],
                'model_used': model_id,
                'model_name': self.AVAILABLE_MODELS[model_id]['description'],
                'quote': quote,  # 添加语录
                'volume': volume  # 添加音量信息
            }
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f'预测失败: {str(e)}'
            }


# 单例
_predictor = None

def get_predictor() -> EmotionPredictor:
    """获取预测器单例"""
    global _predictor
    if _predictor is None:
        _predictor = EmotionPredictor()
    return _predictor
