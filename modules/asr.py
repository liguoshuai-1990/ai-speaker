"""
语音转文字 (ASR/STT) 模块 - 支持 Faster-Whisper 和 Vosk 两种实现
"""
import os
import tempfile
import wave
from typing import Optional

import config


class ASREngine:
    """ASR引擎基类"""

    def transcribe(self, audio_data: bytes) -> str:
        """
        将音频数据转换为文字
        
        Args:
            audio_data: 音频数据（字节）
            
        Returns:
            识别的文字
        """
        raise NotImplementedError

    def cleanup(self):
        """清理资源"""
        pass


class FasterWhisperEngine(ASREngine):
    """Faster-Whisper 实现"""

    def __init__(self):
        try:
            from faster_whisper import WhisperModel

            model_size = config.WHISPER_MODEL
            device = config.WHISPER_DEVICE
            compute_type = config.WHISPER_COMPUTE_TYPE

            print(f"正在加载 Faster-Whisper 模型: {model_size} (设备: {device}, 计算类型: {compute_type})...")

            self.model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type
            )

            print("Faster-Whisper 模型加载完成")
        except ImportError:
            raise ImportError("请安装 faster-whisper: pip install faster-whisper")
        except Exception as e:
            raise RuntimeError(f"Faster-Whisper 初始化失败: {e}")

    def transcribe(self, audio_data: bytes) -> str:
        """转录音频"""
        try:
            # 将音频数据保存到临时文件
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_path = tmp_file.name

                # 写入WAV文件
                with wave.open(tmp_path, 'wb') as wav_file:
                    wav_file.setnchannels(config.CHANNELS)
                    wav_file.setsampwidth(2)  # 16-bit = 2 bytes
                    wav_file.setframerate(config.SAMPLE_RATE)
                    wav_file.writeframes(audio_data)

                try:
                    # 使用Faster-Whisper转录
                    segments, info = self.model.transcribe(
                        tmp_path,
                        language="zh",  # 中文
                        beam_size=5
                    )

                    # 合并所有片段
                    text = "".join([segment.text for segment in segments])
                    return text.strip()
                finally:
                    # 删除临时文件
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)
        except Exception as e:
            print(f"Faster-Whisper 转录错误: {e}")
            return ""

    def cleanup(self):
        """清理资源"""
        if hasattr(self, 'model'):
            del self.model


class VoskEngine(ASREngine):
    """Vosk 实现"""

    def __init__(self):
        try:
            import vosk
            import json

            model_path = str(config.VOSK_MODEL_PATH)

            if not os.path.exists(model_path):
                raise FileNotFoundError(f"Vosk模型路径不存在: {model_path}")

            print(f"正在加载 Vosk 模型: {model_path}...")

            self.model = vosk.Model(model_path)
            self.rec = vosk.KaldiRecognizer(self.model, config.SAMPLE_RATE)
            self.rec.SetWords(True)

            print("Vosk 模型加载完成")
        except ImportError:
            raise ImportError("请安装 vosk: pip install vosk")
        except Exception as e:
            raise RuntimeError(f"Vosk 初始化失败: {e}")

    def transcribe(self, audio_data: bytes) -> str:
        """转录音频"""
        try:
            import json

            # Vosk需要分块处理
            chunk_size = 4000  # 每次处理4KB
            full_text = ""

            for i in range(0, len(audio_data), chunk_size):
                chunk = audio_data[i:i + chunk_size]

                if self.rec.AcceptWaveform(chunk):
                    result = json.loads(self.rec.Result())
                    if 'text' in result and result['text']:
                        full_text += result['text'] + " "

            # 获取最后一部分结果
            final_result = json.loads(self.rec.FinalResult())
            if 'text' in final_result and final_result['text']:
                full_text += final_result['text']

            # 重置识别器以准备下次使用
            import vosk
            self.rec = vosk.KaldiRecognizer(self.model, config.SAMPLE_RATE)
            self.rec.SetWords(True)

            return full_text.strip()
        except Exception as e:
            print(f"Vosk 转录错误: {e}")
            return ""

    def cleanup(self):
        """清理资源"""
        if hasattr(self, 'rec'):
            del self.rec
        if hasattr(self, 'model'):
            del self.model


def create_asr_engine(engine: Optional[str] = None) -> ASREngine:
    """
    创建ASR引擎
    
    Args:
        engine: 引擎名称 ("faster_whisper" 或 "vosk")，None则使用配置
        
    Returns:
        ASREngine 实例
    """
    if engine is None:
        engine = config.ASR_ENGINE

    engine = engine.lower()

    if engine == "faster_whisper":
        return FasterWhisperEngine()
    elif engine == "vosk":
        return VoskEngine()
    else:
        raise ValueError(f"不支持的ASR引擎: {engine}")
