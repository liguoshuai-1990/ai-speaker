# 智能音箱使用说明

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

根据你选择的引擎，设置相应的API密钥：

**ChatGPT:**
```bash
export OPENAI_API_KEY="your-openai-api-key"
```

**豆包:**
```bash
export DOUBAO_API_KEY="your-doubao-api-key"
```

**Porcupine (如果使用):**
```bash
export PORCUPINE_ACCESS_KEY="your-porcupine-access-key"
```

### 3. 修改配置文件

编辑 `config.py` 文件，选择你想要的引擎：

```python
# 唤醒词检测: "openwakeword" 或 "porcupine"
WAKE_WORD_ENGINE = "openwakeword"

# ASR: "faster_whisper" 或 "vosk"
ASR_ENGINE = "faster_whisper"

# LLM: "chatgpt" 或 "doubao"
LLM_ENGINE = "chatgpt"

# TTS: "edge_tts" 或 "piper"
TTS_ENGINE = "edge_tts"
```

### 4. 运行程序

```bash
python main.py
```

## 模块说明

### 唤醒词检测模块

- **openWakeWord**: 完全免费开源，支持自定义唤醒词
  - 默认模型: `alexa`
  - 可在 `config.py` 中修改 `OPENWAKEWORD_MODEL`

- **Porcupine**: 识别率高，但需要API密钥
  - 需要设置 `PORCUPINE_ACCESS_KEY` 环境变量

### ASR模块

- **Faster-Whisper**: 推荐使用，速度快，准确率高
  - 模型选择: `tiny`, `base`, `small`, `medium`
  - 在 `config.py` 中修改 `WHISPER_MODEL`

- **Vosk**: 离线快速，但准确率略低
  - 需要下载中文模型到 `vosk-model-cn-0.22` 目录
  - 已在项目中包含

### LLM模块

- **ChatGPT**: OpenAI API
  - 需要设置 `OPENAI_API_KEY`
  - 默认模型: `gpt-3.5-turbo`

- **豆包**: 字节跳动API
  - 需要设置 `DOUBAO_API_KEY`
  - 需要配置正确的API地址和模型ID

### TTS模块

- **Edge-TTS**: 微软免费TTS，声音自然
  - 需要联网
  - 推荐语音: `zh-CN-XiaoxiaoNeural`

- **Piper**: 完全离线，速度快
  - 需要下载模型文件
  - 配置 `PIPER_MODEL_PATH` 和 `PIPER_CONFIG_PATH`

## 注意事项

1. **音频设备**: 确保系统能识别麦克风设备
2. **网络连接**: Edge-TTS 和 ChatGPT/豆包 需要联网
3. **模型文件**: Vosk 和 Piper 需要下载对应的模型文件
4. **内存占用**: 根据硬件配置选择合适的模型大小

## 故障排除

### 音频输入问题
- 检查麦克风是否被其他程序占用
- 在Linux上可能需要安装 `portaudio19-dev`

### 模型加载失败
- 检查模型文件路径是否正确
- 确保有足够的内存/显存

### API调用失败
- 检查API密钥是否正确设置
- 检查网络连接
- 查看错误日志获取详细信息

