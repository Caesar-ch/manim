"""
TTS 工具使用示例

演示如何使用文本转语音功能生成音频文件
"""
from utils.voice import generate_tts_audio, generate_tts_audio_batch


# 示例 1: 生成单个音频文件
def example_single_audio():
    """生成单个音频文件示例"""
    token = "your_token_here"  # 替换为实际的 token
    text = "x^2+a^2=C^2"
    
    # 使用默认参数生成音频
    audio_path = generate_tts_audio(
        text=text,
        token=token
    )
    
    print(f"音频文件已生成: {audio_path}")
    return audio_path


# 示例 2: 自定义参数生成音频
def example_custom_audio():
    """使用自定义参数生成音频"""
    token = "your_token_here"  # 替换为实际的 token
    text = "这是测试文本"
    
    audio_path = generate_tts_audio(
        text=text,
        token=token,
        output_path="media/audio/custom_test.mp3",
        voice="azure:zh-CN-XiaoxiaoMultilingualNeural",
        volume=70,  # 提高音量
        sample_rate=22050  # 使用更高的采样率
    )
    
    print(f"自定义音频文件已生成: {audio_path}")
    return audio_path


# 示例 3: 批量生成音频
def example_batch_audio():
    """批量生成音频文件示例"""
    token = "your_token_here"  # 替换为实际的 token
    texts = [
        "第一个文本",
        "第二个文本",
        "第三个文本"
    ]
    
    audio_paths = generate_tts_audio_batch(
        texts=texts,
        token=token,
        output_dir="media/audio/batch",
        prefix="lesson_"
    )
    
    print(f"批量音频文件已生成:")
    for path in audio_paths:
        print(f"  - {path}")
    
    return audio_paths


if __name__ == "__main__":
    # 运行示例（需要先设置 token）
    # example_single_audio()
    # example_custom_audio()
    # example_batch_audio()
    pass

