"""
智能音箱主程序
"""
import asyncio
import signal
import sys
from typing import List, Dict

import config
from modules.asr import create_asr_engine
from modules.audio_input import get_audio_input
from modules.llm_client import create_llm_client
from modules.tts import create_tts_engine
from modules.wake_word import create_detector


class SmartSpeaker:
    """智能音箱主类"""

    def __init__(self):
        self.audio_input = None
        self.wake_detector = None
        self.asr_engine = None
        self.llm_client = None
        self.tts_engine = None
        self.conversation_history: List[Dict] = []
        self.is_running = False

    async def initialize(self):
        """初始化所有模块"""
        print("=" * 50)
        print("智能音箱系统初始化中...")
        print("=" * 50)

        try:
            # 1. 初始化音频输入
            print("\n[1/5] 初始化音频输入...")
            self.audio_input = get_audio_input()
            self.audio_input.start_stream()
            print("✓ 音频输入就绪")

            # 2. 初始化唤醒词检测
            print(f"\n[2/5] 初始化唤醒词检测 ({config.WAKE_WORD_ENGINE})...")
            self.wake_detector = create_detector()
            print("✓ 唤醒词检测就绪")

            # 3. 初始化ASR
            print(f"\n[3/5] 初始化ASR引擎 ({config.ASR_ENGINE})...")
            self.asr_engine = create_asr_engine()
            print("✓ ASR引擎就绪")

            # 4. 初始化LLM客户端
            print(f"\n[4/5] 初始化LLM客户端 ({config.LLM_ENGINE})...")
            self.llm_client = create_llm_client()
            print("✓ LLM客户端就绪")

            # 5. 初始化TTS
            print(f"\n[5/5] 初始化TTS引擎 ({config.TTS_ENGINE})...")
            self.tts_engine = create_tts_engine()
            print("✓ TTS引擎就绪")

            print("\n" + "=" * 50)
            print("系统初始化完成！")
            print("=" * 50)
            print(f"唤醒词引擎: {config.WAKE_WORD_ENGINE}")
            print(f"ASR引擎: {config.ASR_ENGINE}")
            print(f"LLM引擎: {config.LLM_ENGINE}")
            print(f"TTS引擎: {config.TTS_ENGINE}")
            print("=" * 50)
            print("\n系统就绪，等待唤醒词...")
            print("(按 Ctrl+C 退出)\n")

        except Exception as e:
            print(f"\n❌ 初始化失败: {e}")
            await self.cleanup()
            raise

    async def process_user_input(self, user_text: str):
        """处理用户输入"""
        if not user_text.strip():
            return

        print(f"\n👤 用户: {user_text}")

        # 添加到对话历史
        self.conversation_history.append({"role": "user", "content": user_text})

        # 限制历史长度
        max_history = config.MAX_HISTORY_LENGTH * 2
        if len(self.conversation_history) > max_history:
            self.conversation_history = self.conversation_history[-max_history:]

        # 获取LLM回复（流式）
        print("🤖 AI: ", end="", flush=True)
        full_response = ""

        try:
            async for chunk in self.llm_client.chat_stream(user_text, self.conversation_history):
                print(chunk, end="", flush=True)
                full_response += chunk
            print()  # 换行

            # 添加到对话历史
            if full_response:
                self.conversation_history.append({"role": "assistant", "content": full_response})

            # 流式播放TTS（按句子分割）
            if full_response:
                await self._speak_response(full_response)

        except Exception as e:
            print(f"\n❌ 处理用户输入时出错: {e}")

    async def _speak_response(self, text: str):
        """分段朗读回复"""
        # 简单的句子分割（按句号、问号、感叹号）
        import re
        sentences = re.split(r'([。！？\n])', text)

        current_sentence = ""
        for part in sentences:
            current_sentence += part
            # 如果遇到结束符，朗读当前句子
            if part in ['。', '！', '？', '\n'] and current_sentence.strip():
                await self.tts_engine.speak(current_sentence.strip())
                current_sentence = ""

        # 朗读剩余部分
        if current_sentence.strip():
            await self.tts_engine.speak(current_sentence.strip())

    async def main_loop(self):
        """主循环"""
        self.is_running = True

        while self.is_running:
            try:
                # 读取音频块
                audio_chunk = self.audio_input.read_chunk()

                if audio_chunk is None:
                    await asyncio.sleep(0.01)  # 避免CPU占用过高
                    continue

                # 检测唤醒词
                if self.wake_detector.detect(audio_chunk):
                    print("\n🔔 唤醒成功！")

                    # 播放提示音
                    if config.DING_SOUND_PATH.exists():
                        self.tts_engine.play_sound(str(config.DING_SOUND_PATH))

                    # 录音（直到静音）
                    user_audio = self.audio_input.record_until_silence()

                    if len(user_audio) == 0:
                        print("未检测到语音，继续等待唤醒...")
                        continue

                    # 语音转文字
                    print("正在识别语音...")
                    user_text = self.asr_engine.transcribe(user_audio)

                    if not user_text.strip():
                        print("未能识别语音，继续等待唤醒...")
                        continue

                    # 处理用户输入
                    await self.process_user_input(user_text)

                    print("\n继续等待唤醒词...")

            except KeyboardInterrupt:
                print("\n\n收到退出信号...")
                break
            except Exception as e:
                print(f"\n❌ 主循环错误: {e}")
                await asyncio.sleep(1)  # 避免错误循环

    async def cleanup(self):
        """清理资源"""
        print("\n正在清理资源...")

        if self.audio_input:
            self.audio_input.close()

        if self.wake_detector:
            self.wake_detector.cleanup()

        if self.asr_engine:
            self.asr_engine.cleanup()

        print("资源清理完成")


async def main():
    """主函数"""
    speaker = SmartSpeaker()

    # 注册信号处理
    def signal_handler(sig, frame):
        print("\n\n收到退出信号...")
        speaker.is_running = False

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        # 初始化
        await speaker.initialize()

        # 运行主循环
        await speaker.main_loop()

    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n❌ 程序异常: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理资源
        await speaker.cleanup()
        print("\n程序退出")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n程序退出")
        sys.exit(0)
