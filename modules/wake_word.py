"""
唤醒词检测模块 - 支持 openWakeWord 和 Porcupine 两种实现
"""
from typing import Optional

import numpy as np

import config


class WakeWordDetector:
    """唤醒词检测基类"""

    def detect(self, audio_data: bytes) -> bool:
        """
        检测唤醒词
        
        Args:
            audio_data: 音频数据（字节）
            
        Returns:
            是否检测到唤醒词
        """
        raise NotImplementedError

    def cleanup(self):
        """清理资源"""
        pass


class OpenWakeWordDetector(WakeWordDetector):
    """openWakeWord 实现"""

    def __init__(self):
        try:
            from openwakeword import Model
            self.model = Model(wakeword_models=[config.OPENWAKEWORD_MODEL])
            self.threshold = config.OPENWAKEWORD_THRESHOLD
            print(f"openWakeWord 初始化成功，使用模型: {config.OPENWAKEWORD_MODEL}")
        except ImportError:
            raise ImportError("请安装 openwakeword: pip install openwakeword")
        except Exception as e:
            raise RuntimeError(f"openWakeWord 初始化失败: {e}")

    def detect(self, audio_data: bytes) -> bool:
        """检测唤醒词"""
        try:
            # 将字节数据转换为numpy数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0

            # 预测
            prediction = self.model.predict(audio_array)

            # 检查是否有唤醒词被检测到
            for model_name, scores in prediction.items():
                if scores[config.OPENWAKEWORD_MODEL] > self.threshold:
                    return True

            return False
        except Exception as e:
            print(f"openWakeWord 检测错误: {e}")
            return False

    def cleanup(self):
        """清理资源"""
        if hasattr(self, 'model'):
            del self.model


class PorcupineDetector(WakeWordDetector):
    """Porcupine (Picovoice) 实现"""

    def __init__(self):
        try:
            import pvporcupine

            access_key = config.PORCUPINE_ACCESS_KEY
            if not access_key:
                raise ValueError("请设置 PORCUPINE_ACCESS_KEY 环境变量")

            keyword_path = config.PORCUPINE_KEYWORD_PATH

            if keyword_path:
                self.porcupine = pvporcupine.create(
                    access_key=access_key,
                    keyword_paths=[keyword_path]
                )
            else:
                # 使用默认关键词（需要根据实际可用的关键词调整）
                self.porcupine = pvporcupine.create(
                    access_key=access_key,
                    keywords=['hey pico']  # 默认关键词，可替换
                )

            self.frame_length = self.porcupine.frame_length
            print("Porcupine 初始化成功")
        except ImportError:
            raise ImportError("请安装 pvporcupine: pip install pvporcupine")
        except Exception as e:
            raise RuntimeError(f"Porcupine 初始化失败: {e}")

    def detect(self, audio_data: bytes) -> bool:
        """检测唤醒词"""
        try:
            # 将字节数据转换为numpy数组
            audio_array = np.frombuffer(audio_data, dtype=np.int16)

            # Porcupine需要特定长度的帧
            if len(audio_array) != self.frame_length:
                # 如果长度不匹配，尝试截取或填充
                if len(audio_array) > self.frame_length:
                    audio_array = audio_array[:self.frame_length]
                else:
                    padding = np.zeros(self.frame_length - len(audio_array), dtype=np.int16)
                    audio_array = np.concatenate([audio_array, padding])

            # 检测
            keyword_index = self.porcupine.process(audio_array)

            return keyword_index >= 0
        except Exception as e:
            print(f"Porcupine 检测错误: {e}")
            return False

    def cleanup(self):
        """清理资源"""
        if hasattr(self, 'porcupine'):
            self.porcupine.delete()


def create_detector(engine: Optional[str] = None) -> WakeWordDetector:
    """
    创建唤醒词检测器
    
    Args:
        engine: 引擎名称 ("openwakeword" 或 "porcupine")，None则使用配置
        
    Returns:
        WakeWordDetector 实例
    """
    if engine is None:
        engine = config.WAKE_WORD_ENGINE

    engine = engine.lower()

    if engine == "openwakeword":
        return OpenWakeWordDetector()
    elif engine == "porcupine":
        return PorcupineDetector()
    else:
        raise ValueError(f"不支持的唤醒词引擎: {engine}")
