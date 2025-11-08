from manim import Scene
from .helper import LayoutHelper


class BaseLayoutScene(Scene):
    """带布局功能的场景基类"""
    
    # 布局配置常量
    TITLE_HEIGHT = 1.5
    TITLE_COLOR = None
    LEFT_COLOR = None
    RIGHT_COLOR = None
    REGION_OPACITY = 0.3
    
    def setup(self):
        """初始化布局区域"""
        self.title_region = self._create_title_region()
        self.left_region = self._create_left_region()
        self.right_region = self._create_right_region()
    
    def _create_title_region(self):
        """
        创建标题区域（可被子类重写）
        
        返回:
            Rectangle: 标题区域矩形对象
        """
        return LayoutHelper.create_title_region(
            height=self.TITLE_HEIGHT,
            color=self.TITLE_COLOR,
            opacity=self.REGION_OPACITY
        )
    
    def _create_left_region(self):
        """
        创建左侧区域（可被子类重写）
        
        返回:
            Rectangle: 左侧区域矩形对象
        """
        return LayoutHelper.create_left_region(
            color=self.LEFT_COLOR,
            opacity=self.REGION_OPACITY
        )
    
    def _create_right_region(self):
        """
        创建右侧区域（可被子类重写）
        
        返回:
            Rectangle: 右侧区域矩形对象
        """
        return LayoutHelper.create_right_region(
            color=self.RIGHT_COLOR,
            opacity=self.REGION_OPACITY
        )

