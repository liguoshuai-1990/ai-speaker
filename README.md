这是一个基于**树莓派5 (4GB)** 的全链路 AI 智能音箱设计文档。本方案采用 **Python + Ollama** 的极客开发流，侧重于**高自由度
**、**低延迟**以及**中文优化**。

---

# 树莓派 5 智能音箱项目设计文档 (Project: Pi-Voice-Core)

## 1. 项目概述

本项目旨在利用树莓派 5 的 CPU 性能，构建一个具备唤醒、语音交互、大模型思考能力的智能音箱。系统将尽量采用**本地化部署**（Local
Deployment），以保护隐私并降低对网络的依赖（TTS 除外）。

### 硬件环境

* **计算平台**: Raspberry Pi 5 (4GB RAM)
* **操作系统**: Raspberry Pi OS (Bookworm) 64-bit **Lite版本** (推荐无桌面环境以节省显存/内存)
* **输入**: USB 麦克风 / ReSpeaker HAT / 会议全向麦
* **输出**: 3.5mm 音箱 / USB 音箱

---

## 2. 软件架构图

系统采用模块化设计，通过 Python 主程序串联各个环节。

```mermaid
graph TD
    Mic["麦克风输入"] --> VAD["静音/人声检测"]
    VAD --> Wake["唤醒词检测 (Wake Word)"]
    Wake -->|触发| Rec["录音截取"]
    Rec --> ASR["语音转文字 (STT)"]
    ASR --> History["对话历史管理"]
    History --> LLM["大语言模型 (Ollama)"]
    LLM -->|流式输出| Buffer["文本缓冲处理"]
    Buffer --> TTS["文字转语音"]
    TTS --> Speaker["扬声器播放"]
```

---

## 3. 详细技术选型与对比表

针对 4GB 内存的限制，我们需要精打细算。以下是各模块的备选方案，**加粗项为推荐方案**。

### 3.1 唤醒词检测 (Wake Word Detection)

*目标：低功耗待机，只在听到特定词（如“嘿，Siri”）时启动高耗能模块。*

| 方案    | 引擎                    | 优点                                | 缺点                     | 推荐指数  |
|:------|:----------------------|:----------------------------------|:-----------------------|:------|
| **A** | **openWakeWord**      | **完全免费、开源、可在 Pi5 上流畅运行、支持自定义唤醒词** | 需要安装 tflite-runtime    | ⭐⭐⭐⭐⭐ |
| B     | Porcupine (Picovoice) | 识别率极高，几乎无误触，安装极简                  | **免费版每月有次数限制**，需联网鉴权   | ⭐⭐⭐⭐  |
| C     | Snowboy               | 老牌开源                              | 项目已停止维护，Python 高版本兼容性差 | ⭐     |

### 3.2 语音转文字 (ASR / STT)

*目标：将录音文件快速转换为中文文本。*

| 方案    | 引擎/库               | 模型建议             | 优点                                | 缺点                        | 推荐指数  |
|:------|:-------------------|:-----------------|:----------------------------------|:--------------------------|:------|
| **A** | **Faster-Whisper** | **small / base** | **OpenAI 模型的优化版，比原版快 4 倍，中文准确度高** | 4GB 内存跑 medium 模型较吃力      | ⭐⭐⭐⭐⭐ |
| B     | FunASR (阿里)        | Paraformer       | 阿里达摩院出品，**中文识别最强**，甚至支持方言         | 部署环境依赖较复杂                 | ⭐⭐⭐⭐  |
| C     | Sherpa-onnx        | zipformer        | 极快，专为嵌入式优化，资源占用极低                 | 社区文档相对较少                  | ⭐⭐⭐⭐  |
| D     | Vosk               | vosk-model-cn    | 离线极快，极省内存                         | 识别准确率不如 Whisper，对自然语言支持一般 | ⭐⭐    |

### 3.3 大脑/推理 (LLM)

*目标：理解用户意图并生成回复。限制：显存/内存 < 3GB（预留 1GB 给系统和 STT）。*

| 方案    | 平台         | 模型建议             | 优点                                 | 缺点                               | 推荐指数  |
|:------|:-----------|:-----------------|:-----------------------------------|:---------------------------------|:------|
| **A** | **Ollama** | **Qwen2.5-1.5B** | **通义千问 1.5B 在中文逻辑和指令遵循上表现惊人，速度极快** | 需要安装 Ollama 服务进程                 | ⭐⭐⭐⭐⭐ |
| B     | Ollama     | Llama-3.2-3B     | Meta 最新小模型，知识面广                    | 4GB 内存跑 3B 量化版稍微有点极限，可能挤占 STT 内存 | ⭐⭐⭐⭐  |
| C     | Ollama     | Gemma-2b         | 谷歌的小模型                             | 中文能力弱于 Qwen                      | ⭐⭐    |
| D     | API 调用     | DeepSeek/ChatGPT | 不占本地内存，极度聪明                        | **需要联网**，有延迟，且花钱                 | ⭐⭐⭐   |
### 3.4 文字转语音 (TTS)

*目标：将生成的文字读出来。*

| 方案    | 引擎              | 优点                                     | 缺点                  | 推荐指数  |
|:------|:----------------|:---------------------------------------|:--------------------|:------|
| **A** | **Edge-TTS**    | **微软免费接口，声音极其自然（推荐 `zh-CN-Xiaoxiao`）** | **必须联网**            | ⭐⭐⭐⭐⭐ |
| B     | Piper           | 运行极快，完全离线，资源占用忽略不计                     | 声音略显机械，情感不如 Edge    | ⭐⭐⭐⭐  |
| C     | Sherpa-onnx TTS | VITS 模型，离线且音质不错                        | 配置稍繁琐               | ⭐⭐⭐   |
| D     | ChatTTS         | 音质最好，支持笑声/停顿                           | **太慢了**，Pi5 跑不动实时推流 | ⭐     |

---

## 4. 推荐方案配置清单 (The Golden Path)

基于上述对比，针对 **树莓派5 (4GB)** 的最佳平衡配置如下：

* **唤醒**: `openWakeWord` (预训练模型: `alexa` 或 `hey_jarvis`)
* **听**: `Faster-Whisper` (模型: `small-int8` 或 `base`)
* **想**: `Ollama` 运行 `qwen2.5:1.5b` (Int4 量化)
* **说**: `Edge-TTS` (如果联网) 或 `Piper` (如果离线)
* **胶水语言**: Python 3.11+

---

## 5. 核心代码逻辑设计

你需要创建一个 Python 项目，文件结构建议如下：

```text
PiSmartSpeaker/
├── main.py              # 主程序循环
├── modules/
│   ├── audio_input.py   # 处理麦克风流和VAD
│   ├── wake_word.py     # 封装 openWakeWord
│   ├── asr.py           # 封装 Faster-Whisper
│   ├── llm_client.py    # 封装 Ollama API 交互
│   └── tts.py           # 封装 Edge-TTS/Piper播放
├── config.py            # 配置文件（模型路径、API地址等）
└── requirements.txt     # 依赖库
```

### 关键逻辑伪代码 (main.py)

```python
import asyncio
from modules import wake_word, audio_input, asr, llm_client, tts


async def main():
    print("系统初始化中...")
    # 1. 加载模型（最耗时）
    wake_engine = wake_word.load_model()
    asr_engine = asr.load_model("base")

    print("系统就绪，请说话...")

    while True:
        # 2. 监听唤醒词
        audio_chunk = audio_input.stream.read()
        if wake_engine.detect(audio_chunk):
            print("唤醒成功！")
            tts.play_sound("ding.wav")  # 提示音

            # 3. 录音（直到检测到静音）
            user_audio = audio_input.record_until_silence()

            # 4. 语音转文字
            text = asr_engine.transcribe(user_audio)
            print(f"用户说: {text}")

            if not text: continue

            # 5. 发送给 LLM 并流式播放
            # 这里需要并行处理：一边接收文字，一边生成语音，一边播放
            full_response = ""
            async for sentence in llm_client.chat_stream(text):
                print(f"AI: {sentence}")
                await tts.speak(sentence)  # 这是一个异步调用
                full_response += sentence


if __name__ == "__main__":
    asyncio.run(main())
```

---

## 6. 树莓派 5 特别优化建议

由于只有 4GB 内存，必须进行系统级优化：

1. **Headless 模式**: 不要使用桌面版系统。使用 `Raspberry Pi OS Lite`，通过 SSH 开发。桌面环境会吃掉 200MB-500MB 内存。
2. **ZRAM (内存压缩)**: 务必开启 ZRAM。
   ```bash
   # 编辑启动配置
   sudo nano /boot/firmware/cmdline.txt
   # 在行尾添加 zram.enabled=1
   ```
   或者安装 `zram-tools` 将部分 RAM 模拟为压缩交换分区，防止模型加载时爆内存。
3. **模型量化**:
    * Whisper 使用 `int8` 量化版本。
    * Ollama 默认就是 4-bit 量化，不要尝试加载 fp16 模型。
4. **散热**: Pi 5 全速运行 LLM 时 CPU 会满载，务必配备主动散热风扇（官方外壳带风扇即可）。

## 7. 下一步实施步骤

1. **环境准备**: 刷入 Raspberry Pi OS Lite，配置网络，SSH 连接。
2. **安装 Ollama**:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama run qwen2.5:1.5b
   ```
3. **Python 环境**:
   ```bash
   sudo apt install python3-pyaudio portaudio19-dev
   pip install openwakeword faster-whisper edge-tts ollama pyaudio
   ```
4. **Hello World 测试**: 编写脚本，分别测试麦克风录音、Whisper 识别、Ollama 对话、TTS 播放是否正常。
5. **整合**: 将模块串联起来。