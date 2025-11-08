from manim import *
# 添加项目根目录到 Python 路径 用于导入 utils 包
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 导入 BaseLayoutScene 类
from utils.layout import BaseLayoutScene


class ColorLayoutScene(BaseLayoutScene):
    """带彩色布局的场景：标题红色，左侧绿色，右侧蓝色"""
    
    def construct(self):
        """显示三个区域"""
        self.add(self.title_region)
        self.add(self.left_region)
        self.add(self.right_region)

        # 在右侧区域添加一个矩形
        extra_rect = Rectangle(
            width=1,
            height=1,
            color=YELLOW,
            fill_opacity=0.5
        ).move_to(self.right_region.get_center())
        self.add(extra_rect)
        # 创建一个圆形，初始与 extra_rect 同中心
        circle = Circle(
            radius=0.5,
            color=YELLOW,
            fill_opacity=0.5
        ).move_to(extra_rect.get_center())
        # 在左侧区域显示一首诗（逐字打字机动画）
        poem_lines = [
            "The bright moon shines between the pines,",
            "Clear spring flows over the stones.",
            "Bamboo noise returns with the washerwomen,",
            "Lotus stirs as the fishing boat moves down."
        ]
        # 每一行都放在左侧区域中心上下依次排列
        left_center = self.left_region.get_center()
        font_size = 32
        line_spacing = 0.9  # 控制诗句间的竖直间隔
        
        # 计算适配宽度（留出10%边距）
        max_width = self.left_region.width * 0.9

        # 创建文本对象，并按行竖直居中排列
        poem_texts = []
        # 先创建一个参考文本获取原始高度（用于计算间距）
        reference_text = Text("测试", font_size=font_size, color=WHITE)
        original_text_height = reference_text.height
        
        for i, line in enumerate(poem_lines):
            poem_text = Text(line, font_size=font_size, color=WHITE)
            # 自动缩放文本以适应区域宽度
            poem_text.scale_to_fit_width(max_width)
            # 每一行在左侧区域中心按竖直方向排列
            # 使用原始文本高度计算垂直间距，避免缩放后间距变小
            y_shift = (len(poem_lines) - 1) / 2 - i
            poem_text.move_to(left_center + UP * y_shift * original_text_height * line_spacing)
            poem_texts.append(poem_text)

        # 第一句诗句与矩形变形同时开始
        self.play(
            Transform(extra_rect, circle),
            Write(poem_texts[0]),
            lag_ratio=0
        )
        self.wait(0.2)
        
        # 后续诗句逐句显示
        for text in poem_texts[1:]:
            self.play(Write(text))
            self.wait(0.2)
