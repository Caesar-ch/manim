"""
文本转语音（TTS）工具模块

提供调用 TTS API 生成音频文件的功能
"""
import os
import json
from pathlib import Path
from typing import Optional, Literal
import requests


# API 配置常量
TTS_API_URL = "https://xfe-api.100tal.com/glm/voice/tts"
DEFAULT_VOICE = "azure:zh-CN-XiaoshuangNeural"
DEFAULT_TEXT_TYPE = "plain"
DEFAULT_FORMAT = "wav"
DEFAULT_SAMPLE_RATE = 16000
DEFAULT_VOLUME = 40
DEFAULT_SERVICE_PROVIDER = "minimax"


def generate_tts_audio(
    text: str,
    token: str = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcHBfaWQiOiIyMDAwMDAxMTgiLCJub25jZSI6IlQxY0JJUk5mIiwiaXNzIjoiZ28tdHVyYm8iLCJleHAiOjE3NjIyNDg3Mjl9.-q4oZoYK0RrmJ24oDtSw34Q-Y4eGyUBsvcWpzgh_FP8",
    output_path: Optional[str] = None,
    voice: str = DEFAULT_VOICE,
    text_type: str = DEFAULT_TEXT_TYPE,
    audio_format: str = DEFAULT_FORMAT,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    volume: int = DEFAULT_VOLUME,
    service_provider: str = DEFAULT_SERVICE_PROVIDER
) -> str:
    """
    生成文本转语音音频文件
    
    参数:
        text: 要转换为语音的文本内容
        token: API 认证令牌（X-NLS-Token）
        output_path: 输出音频文件路径，如果为 None 则自动生成
        voice: 语音类型，默认 azure:zh-CN-XiaoxiaoMultilingualNeural
        text_type: 文本类型，默认 "plain"
        audio_format: 音频格式，默认 "mp3"
        sample_rate: 采样率，默认 16000
        volume: 音量（0-100），默认 50
        service_provider: 服务提供商，默认 "minimax"
        
    返回:
        str: 生成的音频文件路径
        
    异常:
        requests.RequestException: 当 API 请求失败时抛出
        IOError: 当文件保存失败时抛出
    """
    # 构建请求 URL
    url = f"{TTS_API_URL}?service_provider={service_provider}"
    
    # 构建请求头
    headers = {
        "X-NLS-Token": token,
        "Content-Type": "application/json"
    }
    
    # 构建请求体
    payload = {
        "voice": voice,
        "text": text,
        "text_type": text_type,
        "format": audio_format,
        "sample_rate": sample_rate,
        "volume": volume
    }
    
    # 发送 POST 请求
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()  # 如果状态码不是 200，抛出异常
    except requests.RequestException as e:
        raise requests.RequestException(f"TTS API 请求失败: {str(e)}")
    
    # 确定输出路径
    if output_path is None:
        # 自动生成文件名：基于文本内容的前几个字符
        safe_text = "".join(c for c in text[:20] if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_text = safe_text.replace(' ', '_')
        if not safe_text:
            safe_text = "tts_audio"
        output_path = f"media/audio/{safe_text}.{audio_format}"
    
    # 确保输出目录存在
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 处理响应：检查是返回URL还是直接返回音频数据
    try:
        # 尝试解析为JSON（如果返回的是URL）
        content_type = response.headers.get('Content-Type', '').lower()
        if 'application/json' in content_type or response.text.strip().startswith('{'):
            response_data = response.json()
            # 查找可能的URL字段（常见字段名：url, audio_url, download_url, data等）
            audio_url = None
            for key in ['url', 'audio_url', 'download_url', 'data', 'audioUrl', 'downloadUrl']:
                if key in response_data:
                    audio_url = response_data[key]
                    break
            
            if audio_url:
                # 从URL下载音频文件
                audio_response = requests.get(audio_url, timeout=30)
                audio_response.raise_for_status()
                audio_content = audio_response.content
            else:
                # 如果没有找到URL字段，尝试直接使用响应内容
                audio_content = response.content
        else:
            # 直接返回音频二进制数据
            audio_content = response.content
        
        # 保存音频文件
        with open(output_file, 'wb') as f:
            f.write(audio_content)
    except (json.JSONDecodeError, KeyError) as e:
        # 如果JSON解析失败，尝试直接保存响应内容
        try:
            with open(output_file, 'wb') as f:
                f.write(response.content)
        except IOError as io_e:
            raise IOError(f"保存音频文件失败: {str(io_e)}")
    except requests.RequestException as e:
        raise requests.RequestException(f"下载音频文件失败: {str(e)}")
    except IOError as e:
        raise IOError(f"保存音频文件失败: {str(e)}")
    
    return str(output_file.absolute())


def generate_tts_audio_batch(
    texts: list[str],
    token: str,
    output_dir: Optional[str] = None,
    voice: str = DEFAULT_VOICE,
    text_type: str = DEFAULT_TEXT_TYPE,
    audio_format: str = DEFAULT_FORMAT,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    volume: int = DEFAULT_VOLUME,
    service_provider: str = DEFAULT_SERVICE_PROVIDER,
    prefix: str = "tts_"
) -> list[str]:
    """
    批量生成文本转语音音频文件
    
    参数:
        texts: 要转换为语音的文本内容列表
        token: API 认证令牌（X-NLS-Token）
        output_dir: 输出目录，如果为 None 则使用 media/audio
        voice: 语音类型，默认 azure:zh-CN-XiaoxiaoMultilingualNeural
        text_type: 文本类型，默认 "plain"
        audio_format: 音频格式，默认 "mp3"
        sample_rate: 采样率，默认 16000
        volume: 音量（0-100），默认 50
        service_provider: 服务提供商，默认 "minimax"
        prefix: 文件名前缀，默认 "tts_"
        
    返回:
        list[str]: 生成的音频文件路径列表
        
    异常:
        requests.RequestException: 当 API 请求失败时抛出
        IOError: 当文件保存失败时抛出
    """
    if output_dir is None:
        output_dir = "media/audio"
    
    output_paths = []
    
    for index, text in enumerate(texts):
        # 生成文件名
        safe_text = "".join(c for c in text[:20] if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_text = safe_text.replace(' ', '_')
        if not safe_text:
            safe_text = f"{prefix}{index:04d}"
        else:
            safe_text = f"{prefix}{index:04d}_{safe_text}"
        
        output_path = os.path.join(output_dir, f"{safe_text}.{audio_format}")
        
        # 生成音频
        audio_path = generate_tts_audio(
            text=text,
            token=token,
            output_path=output_path,
            voice=voice,
            text_type=text_type,
            audio_format=audio_format,
            sample_rate=sample_rate,
            volume=volume,
            service_provider=service_provider
        )
        
        output_paths.append(audio_path)
    
    return output_paths

