"""
配置文件 - 智能音箱系统配置
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent

# ========== 模块选择配置 ==========
# 唤醒词检测模块: "openwakeword" 或 "porcupine"
WAKE_WORD_ENGINE = "openwakeword"

# ASR模块: "faster_whisper" 或 "vosk"
ASR_ENGINE = "faster_whisper"

# LLM模块: "chatgpt" 或 "doubao"
LLM_ENGINE = "chatgpt"

# TTS模块: "edge_tts" 或 "piper"
TTS_ENGINE = "edge_tts"

# ========== 音频配置 ==========
# 音频参数
SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
CHANNELS = 1
FORMAT = "int16"

# VAD (语音活动检测) 参数
VAD_SILENCE_THRESHOLD = 500  # 静音阈值
VAD_SILENCE_DURATION = 2.0  # 静音持续时间（秒）后停止录音
VAD_SPEECH_DURATION = 0.3  # 最小语音持续时间（秒）

# ========== 唤醒词配置 ==========
# openWakeWord 配置
OPENWAKEWORD_MODEL = "alexa"  # 可选: "alexa", "hey_jarvis", "hey_mycroft" 等
OPENWAKEWORD_THRESHOLD = 0.5  # 唤醒阈值

# Porcupine 配置
PORCUPINE_ACCESS_KEY = os.getenv("PORCUPINE_ACCESS_KEY", "")  # 从环境变量获取
PORCUPINE_KEYWORD_PATH = None  # 自定义关键词路径，None则使用默认

# ========== ASR配置 ==========
# Faster-Whisper 配置
WHISPER_MODEL = "base"  # 可选: "tiny", "base", "small", "medium"
WHISPER_DEVICE = "cpu"  # "cpu" 或 "cuda"
WHISPER_COMPUTE_TYPE = "int8"  # "int8", "int8_float16", "float16", "float32"

# Vosk 配置
VOSK_MODEL_PATH = BASE_DIR / "vosk-model-cn-0.22"  # Vosk中文模型路径

# ========== LLM配置 ==========
# ChatGPT 配置
CHATGPT_API_KEY = os.getenv("OPENAI_API_KEY", "")
CHATGPT_BASE_URL = "https://api.openai.com/v1"
CHATGPT_MODEL = "gpt-3.5-turbo"  # 或 "gpt-4"
CHATGPT_TEMPERATURE = 0.7
CHATGPT_MAX_TOKENS = 1000

# 豆包 (字节跳动) 配置
DOUBAO_API_KEY = os.getenv("DOUBAO_API_KEY", "")
DOUBAO_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"  # 豆包API地址
DOUBAO_MODEL = "ep-20241205123456-abcde"  # 豆包模型ID，需要替换为实际值
DOUBAO_TEMPERATURE = 0.7
DOUBAO_MAX_TOKENS = 1000

# 对话历史管理
MAX_HISTORY_LENGTH = 10  # 保留最近N轮对话

# ========== TTS配置 ==========
# Edge-TTS 配置
EDGE_TTS_VOICE = "zh-CN-XiaoxiaoNeural"  # 推荐: zh-CN-XiaoxiaoNeural, zh-CN-YunxiNeural
EDGE_TTS_RATE = "+0%"
EDGE_TTS_PITCH = "+0Hz"

# Piper 配置
PIPER_MODEL_PATH = BASE_DIR / "piper_models" / "zh_CN-xiaoyan-medium.onnx"  # Piper模型路径
PIPER_CONFIG_PATH = BASE_DIR / "piper_models" / "zh_CN-xiaoyan-medium.onnx.json"

# ========== 系统配置 ==========
# 提示音文件路径
DING_SOUND_PATH = BASE_DIR / "sounds" / "ding.wav"

# 日志配置
LOG_LEVEL = "INFO"
LOG_FILE = BASE_DIR / "logs" / "speaker.log"

# 创建必要的目录
for dir_path in [BASE_DIR / "logs", BASE_DIR / "sounds"]:
    dir_path.mkdir(exist_ok=True)
