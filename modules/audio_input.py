"""
音频输入模块 - 处理麦克风输入和VAD (语音活动检测)
"""
import queue
from typing import Optional, List

import numpy as np
import pyaudio

import config


class AudioInput:
    """音频输入处理类，支持实时音频流和VAD"""

    def __init__(self):
        self.sample_rate = config.SAMPLE_RATE
        self.chunk_size = config.CHUNK_SIZE
        self.channels = config.CHANNELS
        self.format = pyaudio.paInt16
        self.audio = pyaudio.PyAudio()
        self.stream: Optional[pyaudio.Stream] = None
        self.is_recording = False
        self.audio_queue = queue.Queue()

    def start_stream(self):
        """启动音频流"""
        if self.stream is not None:
            return

        self.stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size,
            stream_callback=self._audio_callback
        )
        self.stream.start_stream()

    def _audio_callback(self, in_data, frame_count, time_info, status):
        """音频流回调函数"""
        if status:
            print(f"音频流状态: {status}")
        self.audio_queue.put(in_data)
        return (None, pyaudio.paContinue)

    def read_chunk(self) -> Optional[bytes]:
        """读取一个音频块"""
        try:
            return self.audio_queue.get(timeout=0.1)
        except queue.Empty:
            return None

    def get_audio_level(self, audio_data: bytes) -> float:
        """计算音频音量级别"""
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        return np.abs(audio_array).mean()

    def is_silence(self, audio_data: bytes) -> bool:
        """检测是否为静音"""
        level = self.get_audio_level(audio_data)
        return level < config.VAD_SILENCE_THRESHOLD

    def record_until_silence(self, max_duration: float = 10.0) -> bytes:
        """
        录音直到检测到静音
        
        Args:
            max_duration: 最大录音时长（秒）
            
        Returns:
            录音数据（字节）
        """
        if self.stream is None:
            self.start_stream()

        audio_chunks: List[bytes] = []
        silence_start = None
        speech_detected = False
        max_chunks = int(max_duration * self.sample_rate / self.chunk_size)
        chunk_count = 0

        print("开始录音...")

        while chunk_count < max_chunks:
            chunk = self.read_chunk()
            if chunk is None:
                continue

            audio_chunks.append(chunk)
            chunk_count += 1

            # 检测语音
            if not self.is_silence(chunk):
                if not speech_detected:
                    speech_detected = True
                    print("检测到语音")
                silence_start = None
            else:
                # 检测到静音
                if speech_detected:
                    if silence_start is None:
                        silence_start = chunk_count
                    else:
                        # 计算静音持续时间
                        silence_duration = (chunk_count - silence_start) * self.chunk_size / self.sample_rate
                        if silence_duration >= config.VAD_SILENCE_DURATION:
                            print(f"检测到静音，停止录音 (静音时长: {silence_duration:.2f}秒)")
                            break

        if not speech_detected:
            print("未检测到语音")
            return b""

        # 合并所有音频块
        audio_data = b"".join(audio_chunks)
        print(f"录音完成，总时长: {len(audio_data) / self.sample_rate / 2:.2f}秒")
        return audio_data

    def record_duration(self, duration: float) -> bytes:
        """
        录音指定时长
        
        Args:
            duration: 录音时长（秒）
            
        Returns:
            录音数据（字节）
        """
        if self.stream is None:
            self.start_stream()

        audio_chunks: List[bytes] = []
        num_chunks = int(duration * self.sample_rate / self.chunk_size)

        print(f"开始录音 {duration} 秒...")

        for _ in range(num_chunks):
            chunk = self.read_chunk()
            if chunk is not None:
                audio_chunks.append(chunk)

        audio_data = b"".join(audio_chunks)
        print(f"录音完成")
        return audio_data

    def stop_stream(self):
        """停止音频流"""
        if self.stream is not None:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None

    def close(self):
        """关闭音频设备"""
        self.stop_stream()
        self.audio.terminate()


# 全局音频输入实例
_audio_input: Optional[AudioInput] = None


def get_audio_input() -> AudioInput:
    """获取全局音频输入实例（单例模式）"""
    global _audio_input
    if _audio_input is None:
        _audio_input = AudioInput()
    return _audio_input
