from manim import (
    Rectangle,
    config,
    BLUE,
    GREEN,
    ORANGE,
    UP,
    LEFT,
    RIGHT
)


class LayoutHelper:
    """布局辅助工具类"""
    
    @staticmethod
    def create_title_region(
        width: float = None,
        height: float = 1.5,
        color = BLUE,
        opacity: float = 0.3,
        buff: float = 0.2
    ) -> Rectangle:
        """
        创建标题区域
        
        参数:
            width: 宽度，默认 frame_width * 0.9
            height: 高度，默认 1.5
            color: 颜色，默认 BLUE
            opacity: 透明度，默认 0.3
            buff: 顶部边距，默认 0.2
            
        返回:
            Rectangle: 标题区域矩形对象
        """
        if width is None:
            width = config.frame_width * 0.9
        
        return Rectangle(
            width=width,
            height=height,
            color=color,
            fill_opacity=opacity
        ).to_edge(UP, buff=buff)
    
    @staticmethod
    def create_left_region(
        width: float = None,
        height: float = None,
        color = GREEN,
        opacity: float = 0.3,
        horizontal_offset: float = None,
        vertical_offset: float = -0.5
    ) -> Rectangle:
        """
        创建左侧区域
        
        参数:
            width: 宽度，默认 frame_width * 0.4
            height: 高度，默认 frame_height * 0.6
            color: 颜色，默认 GREEN
            opacity: 透明度，默认 0.3
            horizontal_offset: 水平偏移，默认 frame_width * 0.25
            vertical_offset: 垂直偏移，默认 -0.5
            
        返回:
            Rectangle: 左侧区域矩形对象
        """
        if width is None:
            width = config.frame_width * 0.4
        if height is None:
            height = config.frame_height * 0.6
        if horizontal_offset is None:
            horizontal_offset = config.frame_width * 0.25
        
        return Rectangle(
            width=width,
            height=height,
            color=color,
            fill_opacity=opacity
        ).shift(LEFT * horizontal_offset + UP * vertical_offset)
    
    @staticmethod
    def create_right_region(
        width: float = None,
        height: float = None,
        color = ORANGE,
        opacity: float = 0.3,
        horizontal_offset: float = None,
        vertical_offset: float = -0.5
    ) -> Rectangle:
        """
        创建右侧区域
        
        参数:
            width: 宽度，默认 frame_width * 0.4
            height: 高度，默认 frame_height * 0.6
            color: 颜色，默认 ORANGE
            opacity: 透明度，默认 0.3
            horizontal_offset: 水平偏移，默认 frame_width * 0.25
            vertical_offset: 垂直偏移，默认 -0.5
            
        返回:
            Rectangle: 右侧区域矩形对象
        """
        if width is None:
            width = config.frame_width * 0.4
        if height is None:
            height = config.frame_height * 0.6
        if horizontal_offset is None:
            horizontal_offset = config.frame_width * 0.25
        
        return Rectangle(
            width=width,
            height=height,
            color=color,
            fill_opacity=opacity
        ).shift(RIGHT * horizontal_offset + UP * vertical_offset)
    
    @staticmethod
    def create_all_regions(**config_dict):
        """
        创建所有区域（标题、左侧、右侧）
        
        参数:
            **config_dict: 可选的配置字典，支持以下键：
                - title_width, title_height, title_color, title_opacity, title_buff
                - left_width, left_height, left_color, left_opacity, left_horizontal_offset, left_vertical_offset
                - right_width, right_height, right_color, right_opacity, right_horizontal_offset, right_vertical_offset
                
        返回:
            dict: 包含 'title', 'left', 'right' 键的字典，值为对应的 Rectangle 对象
        """
        # 提取标题区域配置
        title_config = {}
        if 'title_width' in config_dict:
            title_config['width'] = config_dict.pop('title_width')
        if 'title_height' in config_dict:
            title_config['height'] = config_dict.pop('title_height')
        if 'title_color' in config_dict:
            title_config['color'] = config_dict.pop('title_color')
        if 'title_opacity' in config_dict:
            title_config['opacity'] = config_dict.pop('title_opacity')
        if 'title_buff' in config_dict:
            title_config['buff'] = config_dict.pop('title_buff')
        
        # 提取左侧区域配置
        left_config = {}
        if 'left_width' in config_dict:
            left_config['width'] = config_dict.pop('left_width')
        if 'left_height' in config_dict:
            left_config['height'] = config_dict.pop('left_height')
        if 'left_color' in config_dict:
            left_config['color'] = config_dict.pop('left_color')
        if 'left_opacity' in config_dict:
            left_config['opacity'] = config_dict.pop('left_opacity')
        if 'left_horizontal_offset' in config_dict:
            left_config['horizontal_offset'] = config_dict.pop('left_horizontal_offset')
        if 'left_vertical_offset' in config_dict:
            left_config['vertical_offset'] = config_dict.pop('left_vertical_offset')
        
        # 提取右侧区域配置
        right_config = {}
        if 'right_width' in config_dict:
            right_config['width'] = config_dict.pop('right_width')
        if 'right_height' in config_dict:
            right_config['height'] = config_dict.pop('right_height')
        if 'right_color' in config_dict:
            right_config['color'] = config_dict.pop('right_color')
        if 'right_opacity' in config_dict:
            right_config['opacity'] = config_dict.pop('right_opacity')
        if 'right_horizontal_offset' in config_dict:
            right_config['horizontal_offset'] = config_dict.pop('right_horizontal_offset')
        if 'right_vertical_offset' in config_dict:
            right_config['vertical_offset'] = config_dict.pop('right_vertical_offset')
        
        return {
            'title': LayoutHelper.create_title_region(**title_config),
            'left': LayoutHelper.create_left_region(**left_config),
            'right': LayoutHelper.create_right_region(**right_config)
        }

