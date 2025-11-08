from manim import *


class LayoutScene(Scene):
    """展示标题区域、左侧区域和右侧区域的布局场景"""
    
    # 布局常量
    TITLE_HEIGHT = 1.5 # 标题高度
    TITLE_COLOR = BLUE # 标题颜色
    LEFT_COLOR = GREEN # 左侧颜色
    RIGHT_COLOR = ORANGE # 右侧颜色
    REGION_OPACITY = 0.3 # 区域透明度
    
    def construct(self):
        # 获取场景尺寸
        frame_width = config.frame_width # 获取场景宽度
        frame_height = config.frame_height # 获取场景高度
        
        # 创建标题区域（顶部矩形）
        title_region = Rectangle(
            width=frame_width * 0.9, # 标题区域宽度
            height=self.TITLE_HEIGHT, # 标题区域高度
            color=self.TITLE_COLOR, # 标题颜色
            fill_opacity=self.REGION_OPACITY # 区域透明度
        ).to_edge(UP, buff=0.2) # 将标题区域放置在顶部，距离为0.2
        
        # 创建左侧区域（左侧矩形）
        left_region = Rectangle(
            width=frame_width * 0.4,
            height=frame_height * 0.6,
            color=self.LEFT_COLOR,
            fill_opacity=self.REGION_OPACITY
        ).shift(LEFT * frame_width * 0.25 + DOWN * 0.5) # 将左侧区域放置在左侧，距离为0.25，距离底部为0.5
        
        # 创建右侧区域（右侧矩形）
        right_region = Rectangle(
            width=frame_width * 0.4,
            height=frame_height * 0.6,
            color=self.RIGHT_COLOR,
            fill_opacity=self.REGION_OPACITY
        ).shift(RIGHT * frame_width * 0.25 + DOWN * 0.5) # 将右侧区域放置在右侧，距离为0.25，距离底部为0.5
        
        # 添加标题标签
        title_label = Text("标题区域", font_size=24, color=WHITE).move_to(title_region.get_center()) # 将标题区域标签放置在标题区域中心
        
        # 创建左侧区域文案
        left_text = Text(
            "这是一个示例文案\n展示左侧区域的内容\n可以包含多行文字",
            font_size=32,
            color=WHITE
        ).move_to(left_region.get_center()) # 将文案放置在左侧区域中心
        
        # 创建右侧区域的三角形和圆形
        triangle = Triangle(
            color=YELLOW,
            fill_opacity=0.5
        ).move_to(right_region.get_center()) # 将三角形放置在右侧区域中心
        
        circle = Circle(
            color=PINK,
            fill_opacity=0.5
        ).move_to(right_region.get_center()) # 将圆形放置在右侧区域中心（与三角形同位置）
        
        # 依次展示各个区域
        self.play(Create(title_region), Write(title_label))
        self.wait(0.5)
        
        self.play(Create(left_region))
        self.wait(0.3)
        
        # 在左侧区域显示文案（打字机效果）
        self.play(Write(left_text))
        self.wait(0.5)
        
        self.play(Create(right_region))
        self.wait(0.3)
        
        # 在右侧区域显示三角形
        self.play(Create(triangle))
        self.wait(0.5)
        
        # 旋转三角形
        self.play(triangle.animate.rotate(PI / 4))
        self.wait(0.3)
        
        # 将三角形转换为圆形
        self.play(Transform(triangle, circle))
        self.wait(1)
