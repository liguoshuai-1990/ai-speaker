"""
文字转语音 (TTS) 模块 - 支持 Edge-TTS 和 Piper 两种实现
"""
import asyncio
import os
import subprocess
import tempfile
from typing import Optional

import config


class TTSEngine:
    """TTS引擎基类"""

    async def speak(self, text: str) -> None:
        """
        朗读文本
        
        Args:
            text: 要朗读的文本
        """
        raise NotImplementedError

    def play_sound(self, sound_path: str) -> None:
        """
        播放提示音
        
        Args:
            sound_path: 音频文件路径
        """
        # 默认使用系统命令播放
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{sound_path}").PlaySync()'],
                               check=False)
            else:  # Linux/Mac
                subprocess.run(['aplay', sound_path], check=False)
        except Exception as e:
            print(f"播放提示音失败: {e}")


class EdgeTTSEngine(TTSEngine):
    """Edge-TTS 实现"""

    def __init__(self):
        try:
            import edge_tts

            self.voice = config.EDGE_TTS_VOICE
            self.rate = config.EDGE_TTS_RATE
            self.pitch = config.EDGE_TTS_PITCH

            print(f"Edge-TTS 初始化成功，语音: {self.voice}")
        except ImportError:
            raise ImportError("请安装 edge-tts: pip install edge-tts")
        except Exception as e:
            raise RuntimeError(f"Edge-TTS 初始化失败: {e}")

    async def speak(self, text: str) -> None:
        """朗读文本"""
        try:
            import edge_tts
            import subprocess

            if not text.strip():
                return

            # 生成语音
            communicate = edge_tts.Communicate(
                text=text,
                voice=self.voice,
                rate=self.rate,
                pitch=self.pitch
            )

            # 保存到临时文件
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_file:
                tmp_path = tmp_file.name

            try:
                # 生成音频文件
                await communicate.save(tmp_path)

                # 播放音频
                await self._play_audio(tmp_path)
            finally:
                # 删除临时文件
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        except Exception as e:
            print(f"Edge-TTS 朗读错误: {e}")

    async def _play_audio(self, audio_path: str) -> None:
        """播放音频文件"""
        try:
            if os.name == 'nt':  # Windows
                # 使用Windows Media Player
                subprocess.run(['powershell', '-c',
                                f'(New-Object Media.SoundPlayer "{audio_path}").PlaySync()'],
                               check=False)
            else:  # Linux
                # 使用aplay或mpg123
                subprocess.run(['mpg123', '-q', audio_path], check=False)
        except Exception as e:
            print(f"播放音频失败: {e}")


class PiperTTSEngine(TTSEngine):
    """Piper 实现"""

    def __init__(self):
        try:
            self.model_path = str(config.PIPER_MODEL_PATH)
            self.config_path = str(config.PIPER_CONFIG_PATH)

            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Piper模型文件不存在: {self.model_path}")
            if not os.path.exists(self.config_path):
                raise FileNotFoundError(f"Piper配置文件不存在: {self.config_path}")

            print(f"Piper 初始化成功，模型: {self.model_path}")
        except Exception as e:
            raise RuntimeError(f"Piper 初始化失败: {e}")

    async def speak(self, text: str) -> None:
        """朗读文本"""
        try:
            if not text.strip():
                return

            # 使用piper命令行工具
            # 注意：需要先安装piper-tts并确保piper命令可用
            cmd = [
                'piper',
                '--model', self.model_path,
                '--config', self.config_path,
                '--output_file', '-'  # 输出到stdout
            ]

            # 通过stdin输入文本
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            # 发送文本并获取音频
            stdout, stderr = await process.communicate(input=text.encode('utf-8'))

            if process.returncode != 0:
                error_msg = stderr.decode('utf-8') if stderr else "未知错误"
                raise Exception(f"Piper执行失败: {error_msg}")

            # 保存音频到临时文件并播放
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_path = tmp_file.name
                tmp_file.write(stdout)

            try:
                await self._play_audio(tmp_path)
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        except FileNotFoundError:
            # 如果piper命令不存在，尝试使用Python API
            await self._speak_with_python_api(text)
        except Exception as e:
            print(f"Piper 朗读错误: {e}")

    async def _speak_with_python_api(self, text: str) -> None:
        """使用Piper Python API"""
        try:
            from piper import PiperVoice
            from piper.download import ensure_voice_exists, find_voice

            # 加载模型
            model_path, config_path = find_voice(self.model_path, [os.path.dirname(self.model_path)])
            voice = PiperVoice.load(model_path, config_path=config_path)

            # 生成音频
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_path = tmp_file.name

            try:
                with open(tmp_path, 'wb') as f:
                    voice.synthesize(text, f)

                await self._play_audio(tmp_path)
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
        except Exception as e:
            print(f"Piper Python API 错误: {e}")

    async def _play_audio(self, audio_path: str) -> None:
        """播放音频文件"""
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['powershell', '-c',
                                f'(New-Object Media.SoundPlayer "{audio_path}").PlaySync()'],
                               check=False)
            else:  # Linux
                subprocess.run(['aplay', audio_path], check=False)
        except Exception as e:
            print(f"播放音频失败: {e}")


def create_tts_engine(engine: Optional[str] = None) -> TTSEngine:
    """
    创建TTS引擎
    
    Args:
        engine: 引擎名称 ("edge_tts" 或 "piper")，None则使用配置
        
    Returns:
        TTSEngine 实例
    """
    if engine is None:
        engine = config.TTS_ENGINE

    engine = engine.lower()

    if engine == "edge_tts":
        return EdgeTTSEngine()
    elif engine == "piper":
        return PiperTTSEngine()
    else:
        raise ValueError(f"不支持的TTS引擎: {engine}")
