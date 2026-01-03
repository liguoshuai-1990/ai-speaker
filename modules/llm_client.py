"""
大语言模型 (LLM) 客户端模块 - 支持 ChatGPT 和 豆包两种实现
"""
from typing import AsyncIterator, List, Dict, Optional

import config


class LLMClient:
    """LLM客户端基类"""

    async def chat_stream(self, user_message: str, history: Optional[List[Dict]] = None) -> AsyncIterator[str]:
        """
        流式对话
        
        Args:
            user_message: 用户消息
            history: 对话历史，格式: [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
            
        Yields:
            生成的文本片段
        """
        raise NotImplementedError

    async def chat(self, user_message: str, history: Optional[List[Dict]] = None) -> str:
        """
        非流式对话
        
        Args:
            user_message: 用户消息
            history: 对话历史
            
        Returns:
            完整回复
        """
        full_response = ""
        async for chunk in self.chat_stream(user_message, history):
            full_response += chunk
        return full_response


class ChatGPTClient(LLMClient):
    """ChatGPT (OpenAI API) 实现"""

    def __init__(self):
        try:
            from openai import AsyncOpenAI

            api_key = config.CHATGPT_API_KEY
            if not api_key:
                raise ValueError("请设置 OPENAI_API_KEY 环境变量")

            self.client = AsyncOpenAI(
                api_key=api_key,
                base_url=config.CHATGPT_BASE_URL
            )
            self.model = config.CHATGPT_MODEL
            self.temperature = config.CHATGPT_TEMPERATURE
            self.max_tokens = config.CHATGPT_MAX_TOKENS

            print(f"ChatGPT 客户端初始化成功，模型: {self.model}")
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")
        except Exception as e:
            raise RuntimeError(f"ChatGPT 客户端初始化失败: {e}")

    async def chat_stream(self, user_message: str, history: Optional[List[Dict]] = None) -> AsyncIterator[str]:
        """流式对话"""
        try:
            # 构建消息列表
            messages = []

            # 添加历史对话（限制长度）
            if history:
                max_history = config.MAX_HISTORY_LENGTH * 2  # 每轮对话2条消息
                messages.extend(history[-max_history:])

            # 添加当前用户消息
            messages.append({"role": "user", "content": user_message})

            # 调用API
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )

            # 流式返回
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            print(f"ChatGPT 对话错误: {e}")
            yield f"错误: {str(e)}"


class DoubaoClient(LLMClient):
    """豆包 (字节跳动) 实现"""

    def __init__(self):
        try:
            import aiohttp

            self.api_key = config.DOUBAO_API_KEY
            if not self.api_key:
                raise ValueError("请设置 DOUBAO_API_KEY 环境变量")

            self.base_url = config.DOUBAO_BASE_URL
            self.model = config.DOUBAO_MODEL
            self.temperature = config.DOUBAO_TEMPERATURE
            self.max_tokens = config.DOUBAO_MAX_TOKENS

            print(f"豆包客户端初始化成功，模型: {self.model}")
        except ImportError:
            raise ImportError("请安装 aiohttp: pip install aiohttp")
        except Exception as e:
            raise RuntimeError(f"豆包客户端初始化失败: {e}")

    async def chat_stream(self, user_message: str, history: Optional[List[Dict]] = None) -> AsyncIterator[str]:
        """流式对话"""
        try:
            import aiohttp
            import json

            # 构建消息列表
            messages = []

            # 添加历史对话
            if history:
                max_history = config.MAX_HISTORY_LENGTH * 2
                messages.extend(history[-max_history:])

            # 添加当前用户消息
            messages.append({"role": "user", "content": user_message})

            # 构建请求数据
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
                "stream": True
            }

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            # 调用API
            async with aiohttp.ClientSession() as session:
                async with session.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        raise Exception(f"API请求失败: {response.status}, {error_text}")

                    async for line in response.content:
                        line = line.decode('utf-8').strip()

                        if line.startswith('data: '):
                            data_str = line[6:]  # 移除 'data: ' 前缀

                            if data_str == '[DONE]':
                                break

                            try:
                                data = json.loads(data_str)
                                if 'choices' in data and len(data['choices']) > 0:
                                    delta = data['choices'][0].get('delta', {})
                                    content = delta.get('content', '')
                                    if content:
                                        yield content
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            print(f"豆包对话错误: {e}")
            yield f"错误: {str(e)}"


def create_llm_client(engine: Optional[str] = None) -> LLMClient:
    """
    创建LLM客户端
    
    Args:
        engine: 引擎名称 ("chatgpt" 或 "doubao")，None则使用配置
        
    Returns:
        LLMClient 实例
    """
    if engine is None:
        engine = config.LLM_ENGINE

    engine = engine.lower()

    if engine == "chatgpt":
        return ChatGPTClient()
    elif engine == "doubao":
        return DoubaoClient()
    else:
        raise ValueError(f"不支持的LLM引擎: {engine}")
