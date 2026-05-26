import os
from typing import Optional
from abc import ABC, abstractmethod
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential, model_from_json
from tensorflow.keras.layers import InputLayer, Conv1D, BatchNormalization, Activation, Dropout, Flatten, Dense, LSTM
from ..base import BaseModel
from utils import curve

class DNN(BaseModel, ABC):
    """
    所有基于 Keras 的深度学习模型的基类

    Args:
        n_classes (int): 标签种类数量
        lr (float): 学习率
    """
    def __init__(self, model: Sequential, trained: bool = False) -> None:
        super(DNN, self).__init__(model, trained)
        print(self.model.summary())

    def save(self, path: str, name: str) -> None:
        """
        保存模型

        Args:
            path (str): 模型路径
            name (str): 模型文件名
        """
        h5_save_path = os.path.join(path, name + ".h5")
        self.model.save_weights(h5_save_path)

        save_json_path = os.path.join(path, name + ".json")
        with open(save_json_path, "w") as json_file:
            json_file.write(self.model.to_json())

    @classmethod
    def load(cls, path: str, name: str):
        """
        加载模型

        Args:
            path (str): 模型路径
            name (str): 模型文件名
        """
        try:
            # 尝试使用新的方式加载
            model_path = os.path.abspath(os.path.join(path, name))
            if os.path.exists(model_path + ".h5"):
                # 尝试直接加载完整模型
                try:
                    model = tf.keras.models.load_model(model_path + ".h5")
                    return cls(model, True)
                except Exception as e:
                    print(f"尝试直接加载完整模型失败: {e}")
                    pass
            
            # 使用旧的方式加载
            model_json_path = os.path.abspath(os.path.join(path, name + ".json"))
            with open(model_json_path, "r") as json_file:
                loaded_model_json = json_file.read()
            
            # --- 修复 Keras 3 兼容性：剔除不受支持的参数 ---
            import json
            model_dict = json.loads(loaded_model_json)
            
            # 递归清理 LSTM 层的配置
            def clean_config(obj):
                if isinstance(obj, dict):
                    if obj.get('class_name') == 'LSTM' and 'config' in obj:
                        # 移除 Keras 3 不支持的参数
                        unsupported_keys = ['time_major', 'ragged']
                        for key in unsupported_keys:
                            if key in obj['config']:
                                del obj['config'][key]
                    for v in obj.values():
                        clean_config(v)
                elif isinstance(obj, list):
                    for item in obj:
                        clean_config(item)
            
            clean_config(model_dict)
            loaded_model_json = json.dumps(model_dict)
            # ----------------------------------------------

            # 注册自定义对象
            custom_objects = {
                'Sequential': tf.keras.models.Sequential,
                'InputLayer': tf.keras.layers.InputLayer,
                'Conv1D': tf.keras.layers.Conv1D,
                'BatchNormalization': tf.keras.layers.BatchNormalization,
                'Activation': tf.keras.layers.Activation,
                'Dropout': tf.keras.layers.Dropout,
                'Flatten': tf.keras.layers.Flatten,
                'Dense': tf.keras.layers.Dense,
                'LSTM': tf.keras.layers.LSTM,
                'GlorotUniform': tf.keras.initializers.GlorotUniform,
                'Zeros': tf.keras.initializers.Zeros,
                'Ones': tf.keras.initializers.Ones
            }
            
            model = model_from_json(loaded_model_json, custom_objects=custom_objects)

            # 加载权重
            model_h5_path = os.path.abspath(os.path.join(path, name + ".h5"))
            model.load_weights(model_h5_path)

            return cls(model, True)
        except Exception as e:
            print(f"模型加载失败: {str(e)}")
            raise

    def train(
        self,
        x_train: np.ndarray,
        y_train: np.ndarray,
        x_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
        batch_size: int = 32,
        n_epochs: int = 20
    ) -> None:
        """
        训练模型

        Args:
            x_train (np.ndarray): 训练集样本
            y_train (np.ndarray): 训练集标签
            x_val (np.ndarray, optional): 测试集样本
            y_val (np.ndarray, optional): 测试集标签
            batch_size (int): 批大小
            n_epochs (int): epoch 数
        """
        if x_val is None or y_val is None:
            x_val, y_val = x_train, y_train

        x_train, x_val = self.reshape_input(x_train), self.reshape_input(x_val)

        history = self.model.fit(
            x_train, y_train,
            batch_size = batch_size,
            epochs = n_epochs,
            shuffle = True,  # 每个 epoch 开始前随机排列训练数据
            validation_data = (x_val, y_val)
        )

        # 训练集上的损失和准确率
        acc = history.history["accuracy"]
        loss = history.history["loss"]
        # 验证集上的损失和准确率
        val_acc = history.history["val_accuracy"]
        val_loss = history.history["val_loss"]

        curve(acc, val_acc, "Accuracy", "acc")
        curve(loss, val_loss, "Loss", "loss")

        self.trained = True

    def predict(self, samples: np.ndarray) -> np.ndarray:
        """
        预测音频的情感

        Args:
            samples (np.ndarray): 需要识别的音频特征

        Returns:
            results (np.ndarray): 识别结果
        """
        # 没有训练和加载过模型
        if not self.trained:
            raise RuntimeError("There is no trained model.")

        samples = self.reshape_input(samples)
        return np.argmax(self.model.predict(samples), axis=1)

    def predict_proba(self, samples: np.ndarray) -> np.ndarray:
        """
        预测音频的情感的置信概率

        Args:
            samples (np.ndarray): 需要识别的音频特征

        Returns:
            results (np.ndarray): 每种情感的概率
        """
        if not self.trained:
            raise RuntimeError('There is no trained model.')

        if hasattr(self, 'reshape_input'):
            samples = self.reshape_input(samples)
        return self.model.predict(samples)[0]

    @abstractmethod
    def reshape_input(self):
        pass
