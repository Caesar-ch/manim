from manim import *
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 导入 BaseLayoutScene 类
from utils.layout import BaseLayoutScene
# 导入 TTS 工具
from utils.voice import generate_tts_audio
import os

# 尝试导入音频处理库
try:
    from mutagen.mp3 import MP3  # type: ignore
    HAS_MUTAGEN = True
except ImportError:
    HAS_MUTAGEN = False
    try:
        from pydub import AudioSegment  # type: ignore
        HAS_PYDUB = True
    except ImportError:
        HAS_PYDUB = False


# 创建支持中文的 LaTeX 模板
# 注意：使用此模板需要：
# 1. 安装 ctex 宏包：tlmgr install ctex（如果使用 TeX Live）
# 2. 确保系统已安装 LuaLaTeX 编译器（通常随 LaTeX 发行版一起安装）
CHINESE_TEX_TEMPLATE = TexTemplate()
CHINESE_TEX_TEMPLATE.add_to_preamble(r"\usepackage{ctex}")
CHINESE_TEX_TEMPLATE.tex_compiler = "lualatex"  # 使用 LuaLaTeX 编译器支持中文和 Unicode
CHINESE_TEX_TEMPLATE.output_format = ".pdf"  # LuaLaTeX 的输出格式是 .pdf


class LinearSystemIntersection(BaseLayoutScene):
    """二元一次方程组求解场景：通过图像法找到两条直线的交点"""
    
    # 布局配置
    TITLE_COLOR = BLACK
    LEFT_COLOR = None  # 左侧区域不显示背景
    RIGHT_COLOR = None  # 右侧区域不显示背景
    
    # 方程配置
    EQUATION_1_SLOPE = 2  # 第一条直线的斜率
    EQUATION_1_INTERCEPT = 1  # 第一条直线的截距
    EQUATION_2_SLOPE = -1  # 第二条直线的斜率
    EQUATION_2_INTERCEPT = 7  # 第二条直线的截距
    
    # 颜色配置
    LINE_1_COLOR = ORANGE  # 第一条直线颜色
    LINE_2_COLOR = TEAL  # 第二条直线颜色
    INTERSECTION_COLOR = "#FFA500"  # 交点颜色（暗黄色，提高可见度）
    
    # TTS 配置
    TTS_TOKEN = os.getenv("TTS_TOKEN", "")  # 从环境变量获取 token，如果没有则使用空字符串
    
    def __init__(self, **kwargs):
        """初始化场景，设置音频队列管理"""
        super().__init__(**kwargs)
        # 音频队列管理：记录当前音频播放结束的时间点（相对于场景开始的时间）
        self.current_audio_end_time = 0.0  # 当前音频播放结束的时间（秒）
        self._last_audio_start_time = 0.0  # 上一个音频开始播放的时间（秒）
        self._accumulated_wait_time = 0.0  # 累计的等待时间（用于估算场景时间）
        self._accumulated_play_time = 0.0  # 累计的动画播放时间（用于估算场景时间）
    
    def _tracked_wait(self, duration):
        """
        带时间跟踪的等待方法，自动更新累计等待时间
        
        参数:
            duration: 等待时长（秒）
        """
        if duration > 0:
            self.wait(duration)
            self._accumulated_wait_time += duration
    
    def _tracked_play(self, *animations, **kwargs):
        """
        带时间跟踪的播放方法，自动更新累计播放时间
        
        参数:
            *animations: 要播放的动画
            **kwargs: 其他参数（如 run_time）
        """
        run_time = kwargs.get('run_time', 1.0)  # 默认 run_time 为 1.0 秒
        self.play(*animations, **kwargs)
        self._accumulated_play_time += run_time
    
    def _get_audio_duration(self, audio_path):
        """
        获取音频文件的时长（秒）
        
        参数:
            audio_path: 音频文件路径
            
        返回:
            float: 音频时长（秒），如果无法获取则返回 0
        """
        try:
            if HAS_MUTAGEN:
                audio = MP3(audio_path)
                return audio.info.length
            elif HAS_PYDUB:
                audio = AudioSegment.from_file(audio_path)
                return len(audio) / 1000.0  # pydub 返回毫秒，转换为秒
            else:
                # 如果没有音频处理库，尝试使用 ffprobe（如果系统有 ffmpeg）
                import subprocess
                try:
                    result = subprocess.run(
                        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', 
                         '-of', 'default=noprint_wrappers=1:nokey=1', audio_path],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        return float(result.stdout.strip())
                except (subprocess.TimeoutExpired, subprocess.SubprocessError, ValueError, FileNotFoundError):
                    pass
                # 如果都失败了，返回 0（表示无法获取时长）
                return 0.0
        except Exception as e:
            print(f"警告：无法获取音频时长 '{audio_path}': {e}")
            return 0.0
    
    def construct(self):
        """构建完整的教学动画"""
        # 设置背景为白色
        self.camera.background_color = WHITE
        
        # 初始化左侧文本元素列表（用于跟踪和清除）
        self.left_texts = []
        
        # 初始化音频队列管理（用于避免音频重叠）
        self.current_audio_end_time = 0.0
        self._last_audio_start_time = 0.0
        self._accumulated_wait_time = 0.0
        self._accumulated_play_time = 0.0
        
        # 开场语音：你好，同学
        # self._play_opening_greeting()
        
        # 创建标题和页码
        self._create_title_and_page_number()
        
        # 第一部分：引入问题
        self._show_problem_intro()
        self._introduce_problem()
        
        # 第二部分：创建坐标系
        self._create_coordinate_system()
        
        # 第三部分：绘制第一条直线
        self._draw_first_line()
        
        # 第四部分：绘制第二条直线
        self._draw_second_line()
        
        # 第五部分：找到交点
        self._find_intersection()
        
        # 第六部分：验证解
        self._verify_solution()
        
        # 最终总结
        self._final_summary()
        
        # 结尾文案
        self._show_final_message()
        
        self.wait(2)
    
    def _play_audio(self, text, audio_filename=None, token=None, wait=False):
        """
        通用的音频播放方法（带队列管理，避免音频重叠）
        
        参数:
            text: 要转换为语音的文本
            audio_filename: 音频文件名（可选，如果不提供则根据文本自动生成）
            token: TTS token（可选，如果不提供则使用类属性中的token）
            wait: 是否等待音频播放完成（默认False，用于与动画同步）
        
        返回:
            audio_duration: 音频时长（秒），如果播放失败则返回0
        """
        try:
            if token is None:
                token = self.TTS_TOKEN
            
            # 如果没有提供文件名，根据文本生成
            if audio_filename is None:
                # 使用文本的前20个字符作为文件名（去除特殊字符）
                safe_text = "".join(c for c in text[:20] if c.isalnum() or c in (' ', '-', '_')).strip()
                safe_text = safe_text.replace(' ', '_')
                audio_filename = f"media/audio/{safe_text}.mp3"
            
            # 转换为绝对路径
            audio_path = Path(audio_filename)
            if not audio_path.is_absolute():
                # 如果是相对路径，基于项目根目录
                project_root = Path(__file__).parent.parent.parent.parent
                audio_path = project_root / audio_filename
            
            # 检查音频文件是否已存在
            if audio_path.exists() and audio_path.is_file():
                # 文件已存在，直接使用
                print(f"提示：使用已存在的音频文件: {audio_path}")
            else:
                # 文件不存在，生成音频文件
                print(f"提示：音频文件不存在，正在生成: {audio_path}")
                try:
                    generated_path = generate_tts_audio(
                        text=text,
                        token=token,
                        output_path=str(audio_path)
                    )
                    audio_path = Path(generated_path)
                except Exception as e:
                    # 如果生成失败，检查文件是否在生成过程中被创建
                    if not audio_path.exists():
                        raise FileNotFoundError(f"无法生成音频文件: {e}")
            
            # 确保文件存在
            if not audio_path.exists():
                raise FileNotFoundError(f"音频文件不存在: {audio_path}")
            
            # 转换为绝对路径字符串
            audio_path_str = str(audio_path.absolute())
            
            # 获取音频时长（使用字符串路径）
            audio_duration = self._get_audio_duration(audio_path_str)
            
            # 如果无法获取时长，使用文本长度估算（中文语音速度）
            if audio_duration <= 0:
                # 估算：中文字符大约每字符0.15秒（考虑停顿和语调）
                estimated_duration = len(text) * 0.15
                audio_duration = estimated_duration
                print(f"提示：无法获取音频时长，使用估算值 {estimated_duration:.2f} 秒")
            
            # 估算当前场景时间（基于累计等待时间和动画播放时间）
            # 注意：这是一个估算值，主要用于判断是否有音频正在播放
            estimated_current_time = self._accumulated_wait_time + self._accumulated_play_time
            
            # 检查是否有音频正在播放（避免音频重叠）
            if estimated_current_time < self.current_audio_end_time:
                # 有音频正在播放，计算需要等待的时间
                wait_time = self.current_audio_end_time - estimated_current_time
                if wait_time > 0:
                    # 等待当前音频播放完成，确保音频不重叠
                    # 这样可以保持音频和动画之间的高度一致性
                    self.wait(wait_time)
                    self._accumulated_wait_time += wait_time
                    print(f"提示：等待前一个音频播放完成，等待时间 {wait_time:.2f} 秒")
            
            # 记录当前音频开始播放的时间（使用更准确的时间估算）
            self._last_audio_start_time = self._accumulated_wait_time + self._accumulated_play_time
            
            # 在 Manim 中播放音频（使用字符串路径）
            self.add_sound(audio_path_str)
            
            # 更新音频播放结束时间（当前时间 + 音频时长）
            self.current_audio_end_time = self._last_audio_start_time + audio_duration
            
            # 只有在明确要求时才等待音频播放完成
            if wait:
                self.wait(audio_duration)
                self._accumulated_wait_time += audio_duration
                print(f"提示：等待音频播放完成，等待时间 {audio_duration:.2f} 秒")
            else:
                print(f"提示：开始播放音频（时长 {audio_duration:.2f} 秒），不等待完成，用于与动画同步")
            
            return audio_duration
            
        except Exception as e:
            # 如果生成或播放音频失败，静默跳过（不影响主流程）
            print(f"警告：无法播放音频 '{text[:20]}...': {e}")
            return 0
    
    def _play_audio_and_sync(self, text, audio_filename=None, *animations, run_time=None, **kwargs):
        """
        同步播放音频和执行动画的辅助方法
        
        参数:
            text: 要转换为语音的文本
            audio_filename: 音频文件名（可选）
            *animations: 要执行的动画
            run_time: 动画时长（如果为None，则使用音频时长）
            **kwargs: 其他动画参数
        
        说明:
            - 音频和动画会同时开始
            - 如果动画时间短于音频时间，等待音频完成
            - 如果动画时间长于音频时间，动画继续
        """
        # 先开始播放音频（不等待）
        audio_duration = self._play_audio(text, audio_filename)
        
        # 如果没有提供 run_time，使用音频时长
        if run_time is None:
            run_time = audio_duration if audio_duration > 0 else 1.0
        
        # 执行动画（与音频同时进行）
        if animations:
            self._tracked_play(*animations, run_time=run_time, **kwargs)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and run_time < audio_duration:
            remaining_time = audio_duration - run_time
            self._tracked_wait(remaining_time)
            print(f"提示：动画已完成，等待音频播放完成，剩余时间 {remaining_time:.2f} 秒")
    
    def _play_opening_greeting(self):
        """播放开场问候语音：你好，同学"""
        self._play_audio("你好，同学", "media/audio/greeting_你好同学.mp3")
    
    def _create_title_and_page_number(self):
        """创建标题和页码"""
        # 标题
        title_text = Text(
            "图像法解二元一次方程组",
            font_size=38,
            color=BLACK
        ).to_edge(UP, buff=0.3)
        
        # 同步播放标题音频和显示标题动画
        self._play_audio_and_sync(
            "图像法解二元一次方程组", 
            "media/audio/title.mp3",
            Write(title_text),
            run_time=1
        )
        self._tracked_wait(0.5)
    
    def _clear_left_texts(self):
        """清除左侧区域的旧文本"""
        if self.left_texts:
            self.play(*[FadeOut(text) for text in self.left_texts], run_time=0.5)
            self.left_texts.clear()
    
    # ========== 简化的布局方法 ==========
    
    def _calculate_simple_start_position(self, num_lines):
        """
        计算多行文本的起始位置（靠近上中区域，固定0.5行间距）
        
        参数:
            num_lines: 行数
        
        返回:
            float: 起始位置的y偏移量（相对于左侧区域中心）
        """
        LINE_SPACING = 0.5  # 固定行间距
        
        # 计算总高度
        total_height = (num_lines - 1) * LINE_SPACING
        
        # 从中心向上偏移，使文本靠近上中区域
        # 使用总高度的0.7倍作为基础偏移，再加上固定偏移1.0，使位置更靠上
        base_offset = total_height * 0.7
        fixed_offset = 1.0  # 固定向上偏移，使文本更靠近上中区域
        start_y_offset = base_offset + fixed_offset
        
        # 确保不超出区域边界
        max_offset = self.left_region.height / 2 - 0.3
        start_y_offset = min(start_y_offset, max_offset)
        
        return start_y_offset
    
    def _check_overlap(self, new_obj, existing_objs, threshold=0.3):
        """
        检查新对象是否与现有对象位置重叠
        
        参数:
            new_obj: 新对象（Mobject）
            existing_objs: 现有对象列表
            threshold: 重叠阈值（单位：Manim单位），默认0.3
        
        返回:
            list: 需要移除的重叠对象列表
        """
        overlapping_objs = []
        new_center = new_obj.get_center()
        
        for existing_obj in existing_objs:
            existing_center = existing_obj.get_center()
            # 计算两个对象中心之间的距离（使用欧几里得距离）
            diff = new_center - existing_center
            # 计算距离：sqrt((x1-x2)^2 + (y1-y2)^2 + (z1-z2)^2)
            distance = (diff[0]**2 + diff[1]**2 + diff[2]**2) ** 0.5
            
            # 如果距离小于阈值，认为重叠
            if distance < threshold:
                overlapping_objs.append(existing_obj)
        
        return overlapping_objs
    
    def _smart_clear_overlapping(self, new_objs, threshold=0.3):
        """
        智能清理重叠的旧对象
        只移除与新对象位置重叠的旧对象，保留不重叠的对象
        
        参数:
            new_objs: 新对象列表（可以是单个对象或列表）
            threshold: 重叠阈值（单位：Manim单位），默认0.3
        """
        if not isinstance(new_objs, list):
            new_objs = [new_objs]
        
        # 找出所有需要移除的重叠对象
        objects_to_remove = []
        for new_obj in new_objs:
            overlapping = self._check_overlap(new_obj, self.left_texts, threshold)
            objects_to_remove.extend(overlapping)
        
        # 去重（同一个对象可能被多个新对象检测到重叠）
        objects_to_remove = list(set(objects_to_remove))
        
        # 如果有重叠对象，先移除它们
        if objects_to_remove:
            # 从 left_texts 中移除
            for obj in objects_to_remove:
                if obj in self.left_texts:
                    self.left_texts.remove(obj)
            
            # 播放淡出动画
            if objects_to_remove:
                self.play(*[FadeOut(obj) for obj in objects_to_remove], run_time=0.3)
    
    def _add_left_texts(self, new_texts, auto_clear_overlap=True, overlap_threshold=0.3):
        """
        添加左侧文本，自动处理重叠
        
        参数:
            new_texts: 新文本对象（单个或列表）
            auto_clear_overlap: 是否自动清理重叠，默认True
            overlap_threshold: 重叠阈值，默认0.3
        """
        if not isinstance(new_texts, list):
            new_texts = [new_texts]
        
        # 如果启用自动清理重叠，先清理重叠的对象
        if auto_clear_overlap:
            self._smart_clear_overlapping(new_texts, overlap_threshold)
        
        # 添加新文本到列表
        self.left_texts.extend(new_texts)
    
    def _calculate_line_boundaries(self, slope, intercept, x_min=0, x_max=8, y_min=0, y_max=8):
        """计算直线在坐标轴范围内的起点和终点"""
        # 计算直线在x边界处的y值
        y_at_x_min = slope * x_min + intercept
        y_at_x_max = slope * x_max + intercept
        
        # 计算直线在y边界处的x值
        if slope != 0:
            x_at_y_min = (y_min - intercept) / slope
            x_at_y_max = (y_max - intercept) / slope
        else:
            # 斜率为0，水平线
            x_at_y_min = x_min
            x_at_y_max = x_max
        
        # 收集所有可能的边界点（去重）
        boundary_points = []
        seen_points = set()
        
        # x边界上的点
        if y_min <= y_at_x_min <= y_max:
            point = (x_min, y_at_x_min)
            if point not in seen_points:
                boundary_points.append(point)
                seen_points.add(point)
        if y_min <= y_at_x_max <= y_max:
            point = (x_max, y_at_x_max)
            if point not in seen_points:
                boundary_points.append(point)
                seen_points.add(point)
        
        # y边界上的点
        if x_min <= x_at_y_min <= x_max:
            point = (x_at_y_min, y_min)
            if point not in seen_points:
                boundary_points.append(point)
                seen_points.add(point)
        if x_min <= x_at_y_max <= x_max:
            point = (x_at_y_max, y_max)
            if point not in seen_points:
                boundary_points.append(point)
                seen_points.add(point)
        
        # 确保至少有两个点
        if len(boundary_points) < 2:
            # 如果只有一个或没有有效边界点，使用x边界
            if y_at_x_min < y_min:
                boundary_points.append((x_at_y_min, y_min))
            elif y_at_x_min > y_max:
                boundary_points.append((x_at_y_max, y_max))
            else:
                boundary_points.append((x_min, y_at_x_min))
            
            if y_at_x_max < y_min:
                boundary_points.append((x_at_y_min, y_min))
            elif y_at_x_max > y_max:
                boundary_points.append((x_at_y_max, y_max))
            else:
                boundary_points.append((x_max, y_at_x_max))
        
        # 去重并排序
        boundary_points = list(set(boundary_points))
        boundary_points.sort(key=lambda p: p[0])
        
        # 选择最左和最右的点作为起点和终点
        start_point = boundary_points[0]
        end_point = boundary_points[-1]
        
        return start_point, end_point
    
    def _show_slope_triangle(self, start_x, start_y, slope, color, run=1):
        """显示斜率三角形（rise over run的可视化）"""
        # 计算终点
        end_x = start_x + run
        end_y = start_y + slope * run
        
        # 转换为屏幕坐标
        start_point = self.axes.coords_to_point(start_x, start_y)
        end_point = self.axes.coords_to_point(end_x, end_y)
        mid_point = self.axes.coords_to_point(end_x, start_y)  # 水平线的终点
        
        # 创建三角形的三条边
        # 水平边（run）
        horizontal_line = Line(
            start_point,
            mid_point,
            color=color,
            stroke_width=2
        )
        
        # 垂直边（rise）
        vertical_line = Line(
            mid_point,
            end_point,
            color=color,
            stroke_width=2
        )
        
        # 斜边（实际直线的一部分）
        hypotenuse = Line(
            start_point,
            end_point,
            color=color,
            stroke_width=2,
            stroke_opacity=0.5  # 稍微透明，表示这是辅助线
        )
        
        # 显示三角形（不包含标注文本）
        triangle_group = VGroup(
            horizontal_line,
            vertical_line,
            hypotenuse
        )
        
        # 先显示水平边
        self._tracked_play(Create(horizontal_line), run_time=0.8)
        self._tracked_wait(0.3)
        
        # 再显示垂直边
        self._tracked_play(Create(vertical_line), run_time=0.8)
        self._tracked_wait(0.3)
        
        # 最后显示斜边
        self._tracked_play(Create(hypotenuse), run_time=0.6)
        self._tracked_wait(0.5)
        
        # 淡出三角形（保留斜边作为初始线段）
        self._tracked_play(
            FadeOut(horizontal_line),
            FadeOut(vertical_line),
            run_time=0.5
        )
        
        return hypotenuse
    
    def _show_problem_intro(self):
        # """显示问题引入文本（简单布局：上中区域，左对齐）"""
        # left_center = self.left_region.get_center()
        # left_edge = self.left_region.get_left()
        # LEFT_PADDING = 1.5  # 左侧内边距
        
        # intro_text = Text(
        #     "问题是",
        #     font_size=18,
        #     color=BLACK
        # )
        # # 放在上中区域，左对齐（向上偏移1.0，使位置更靠上，添加左侧内边距）
        # intro_text.move_to(left_center + UP * 1.0)
        # intro_text.align_to(left_edge + RIGHT * LEFT_PADDING, LEFT)
        
        # self._add_left_texts(intro_text, auto_clear_overlap=True)
        
        # 播放问题引入音频（只有音频，没有动画，等待完成）
        self._play_audio("今天我们要学习如何用图像法解二元一次方程组", "media/audio/problem_intro.mp3", wait=True)
        # self.play(Write(intro_text), run_time=0.8)
        # self.wait(0.5)
    
    def _introduce_problem(self):
        """引入问题：显示方程组（简单布局：中间区域，左对齐，层级缩进）"""
        # 清除旧的左侧文本（包括"问题是"文本）
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        LINE_SPACING = 0.5  # 固定行间距
        
        problem_texts = []
        
        # 组织所有内容
        content_lines = [
            ("方程组：", 20, BLACK, 0, False),  # (文本, 字号, 颜色, 缩进, 是否使用LaTeX)
            ("方程1：", "y = 2x + 1", 20, self.LINE_1_COLOR, 0.5, True),  # (中文前缀, 数学表达式, 字号, 颜色, 缩进, 特殊标记)
            ("方程2：y = -x + 7", 20, self.LINE_2_COLOR, 0.5, False),
            ("让我们画出这两条直线", 16, BLACK, 0, False),
            ("找到它们的交点！", 16, BLACK, 0, False),
        ]
        
        # 计算起始位置（尽量居中）
        num_lines = len(content_lines)
        start_y_offset = self._calculate_simple_start_position(num_lines)
        
        LEFT_PADDING = 1.5  # 左侧内边距
        y_offset = start_y_offset
        for line_data in content_lines:
            if len(line_data) == 6 and line_data[5] is True:
                # 特殊处理：分离中文和数学表达式
                chinese_prefix, math_expr, font_size, color, indent, _ = line_data
                chinese_text = Text(chinese_prefix, font_size=font_size, color=color)
                math_text = MathTex(math_expr, font_size=font_size, color=color)
                # 将数学表达式放在中文文本右侧
                math_text.next_to(chinese_text, RIGHT, buff=0.1)
                # 创建组合对象
                text = VGroup(chinese_text, math_text)
            elif len(line_data) == 5:
                line_text, font_size, color, indent, use_latex = line_data
                if use_latex:
                    # 使用支持中文的 LaTeX 模板
                    text = Tex(line_text, font_size=font_size, color=color, tex_template=CHINESE_TEX_TEMPLATE)
                else:
                    text = Text(line_text, font_size=font_size, color=color)
            else:
                # 兼容旧格式
                line_text, font_size, color, indent, use_latex = line_data
                text = Text(line_text, font_size=font_size, color=color)
            
            text.move_to(left_center + UP * y_offset)
            text.align_to(left_edge + RIGHT * (LEFT_PADDING + indent), LEFT)
            problem_texts.append(text)
            y_offset -= LINE_SPACING
        
        # 添加新的文本
        self._add_left_texts(problem_texts, auto_clear_overlap=True)
        
        # 播放问题介绍音频，与文本显示同步
        audio_duration = self._play_audio("我们有一个二元一次方程组，第一个方程是 y 等于 2x 加 1，第二个方程是 y 等于负 x 加 7。我们的目标是画出这两条直线，找到它们的交点", "media/audio/introduce_problem.mp3")
        
        # 逐行显示问题说明，与音频同步
        total_animation_time = 0
        for i, text in enumerate(problem_texts):
            # 在显示方程时添加简短说明
            # if i == 1:  # 方程1
            #     self._play_audio("第一个方程是 y 等于 2x 加 1", "media/audio/equation_1.mp3")
            # elif i == 2:  # 方程2
            #     self._play_audio("第二个方程是 y 等于负 x 加 7", "media/audio/equation_2.mp3")
            # self.wait(0.3)
            self._tracked_play(Write(text), run_time=0.8)
            total_animation_time += 0.8
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and total_animation_time < audio_duration:
            remaining_time = audio_duration - total_animation_time
            self._tracked_wait(remaining_time)
        
        # self.wait(1)
    
    def _create_coordinate_system(self):
        """创建坐标系"""
        right_center = self.right_region.get_center()
        
        # 创建坐标轴，范围从0到8（确保直线不超出范围）
        axes = Axes(
            x_range=[0, 8, 1],
            y_range=[0, 8, 1],
            x_length=self.right_region.width * 0.85,
            y_length=self.right_region.height * 0.85,
            x_axis_config={
                "color": BLACK,
                "stroke_width": 2,
                "include_numbers": True,
                "numbers_to_include": np.arange(0, 9, 1),  # 使用 np.arange 确保数字显示
            },
            y_axis_config={
                "color": BLACK,
                "stroke_width": 2,
                "include_numbers": True,
                "numbers_to_include": np.arange(0, 9, 1),  # 使用 np.arange 确保数字显示
            },
            tips=False,
        ).move_to(right_center)
        
        # 手动添加数字标签（确保显示）
        x_numbers = VGroup()
        y_numbers = VGroup()
        
        for i in range(0, 9):
            # x轴数字
            x_num = Text(str(i), font_size=18, color=BLACK)
            x_num.next_to(axes.coords_to_point(i, 0), DOWN, buff=0.15)
            x_numbers.add(x_num)
            
            # y轴数字
            y_num = Text(str(i), font_size=18, color=BLACK)
            y_num.next_to(axes.coords_to_point(0, i), LEFT, buff=0.15)
            y_numbers.add(y_num)
        
        # 将数字标签添加到 axes
        axes.add(x_numbers, y_numbers)
        
        # 获取坐标轴的原点位置（0,0点）
        origin_point = axes.coords_to_point(0, 0)
        
        # 创建网格，确保原点与坐标轴严格对齐
        grid = NumberPlane(
            x_range=[0, 8, 1],
            y_range=[0, 8, 1],
            x_length=axes.x_length,
            y_length=axes.y_length,
            background_line_style={
                "stroke_color": GREY_C,
                "stroke_width": 1,
                "stroke_opacity": 0.3,
            },
        )
        # 将网格的原点移动到与坐标轴原点相同的位置
        grid_origin = grid.coords_to_point(0, 0)
        grid.shift(origin_point - grid_origin)
        
        # 添加坐标轴标签（板书风格：图表元素适中）
        x_label = Text("x", font_size=22, color=BLACK).next_to(
            axes.x_axis.get_end(), RIGHT, buff=0.1
        )
        y_label = Text("y", font_size=22, color=BLACK).next_to(
            axes.y_axis.get_end(), UP, buff=0.1
        )
        
        # 同步播放创建坐标系音频和显示网格动画
        audio_duration = self._play_audio("首先，我们需要建立一个坐标系，x 轴和 y 轴的范围都是从 0 到 8", "media/audio/create_coordinate_system.mp3")
        self._tracked_play(Create(grid), run_time=1)
        self._tracked_wait(0.3)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.3 < audio_duration:
            remaining_time = audio_duration - 1.3
            self._tracked_wait(remaining_time)
        
        # 同步播放坐标轴音频和显示坐标轴动画
        audio_duration = self._play_audio("这是 x 轴和 y 轴", "media/audio/axes_labels.mp3")
        self._tracked_play(Create(axes), run_time=1)
        self._tracked_wait(0.3)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.3 < audio_duration:
            remaining_time = audio_duration - 1.3
            self._tracked_wait(remaining_time)
        
        # 显示标签
        self._tracked_play(Write(x_label), Write(y_label), run_time=0.5)
        
        # 保存坐标系供后续使用
        self.axes = axes
        self.grid = grid
        
        self._tracked_wait(1)
    
    def _draw_first_line(self):
        """绘制第一条直线 y = 2x + 1（简单布局：中间区域，左对齐，层级缩进）"""
        # 清除旧的左侧文本
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        LINE_SPACING = 0.5  # 固定行间距
        
        # 组织内容
        content_lines = [
            ("步骤1：绘制直线 y = 2x + 1", 22, self.LINE_1_COLOR, 0),
            (f"斜率 k = {self.EQUATION_1_SLOPE}", 18, self.LINE_1_COLOR, 0.5),
        ]
        
        # 计算起始位置（尽量居中）
        num_lines = len(content_lines)
        start_y_offset = self._calculate_simple_start_position(num_lines)
        
        LEFT_PADDING = 1.5  # 左侧内边距
        texts = []
        y_offset = start_y_offset
        for line_text, font_size, color, indent in content_lines:
            text = Text(line_text, font_size=font_size, color=color)
            text.move_to(left_center + UP * y_offset)
            text.align_to(left_edge + RIGHT * (LEFT_PADDING + indent), LEFT)
            texts.append(text)
            y_offset -= LINE_SPACING
        
        self._add_left_texts(texts, auto_clear_overlap=True)
        
        # 播放绘制第一条直线音频，与文本显示同步
        audio_duration = self._play_audio("现在我们来画第一条直线 y 等于 2x 加 1。这条直线的斜率是 2，y 轴截距是 1", "media/audio/draw_first_line_intro.mp3")
        
        # 逐行显示文本
        total_animation_time = 0
        for i, text in enumerate(texts):
            self._tracked_play(Write(text), run_time=0.6)
            total_animation_time += 0.6
            if i == 1:  # 显示斜率时
                self._play_audio("斜率是 2", "media/audio/slope_1_value.mp3")
            self._tracked_wait(0.3)
            total_animation_time += 0.3
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and total_animation_time < audio_duration:
            remaining_time = audio_duration - total_animation_time
            self._tracked_wait(remaining_time)
        
        # 计算直线上的点
        # 使用截距点 (0, 1) 作为起点
        x1, y1 = 0, self.EQUATION_1_INTERCEPT
        point1_coords = self.axes.coords_to_point(x1, y1)
        
        # 标注截距点
        intercept_point = Dot(
            point1_coords,
            radius=0.08,
            color=self.LINE_1_COLOR
        )
        intercept_label = Text(
            "(0, 1)",
            font_size=18,  # 坐标标注，适中字号，不抢夺主要注意力
            color=self.LINE_1_COLOR
        ).next_to(intercept_point, DOWN + RIGHT, buff=0.1)
        
        # 同步播放音频和显示截距点
        audio_duration = self._play_audio("当 x 等于 0 时，y 等于 1，所以截距点是 0 逗号 1", "media/audio/intercept_point_1.mp3")
        self._tracked_play(Create(intercept_point), run_time=0.5)
        self._tracked_play(Write(intercept_label), run_time=0.5)
        self._tracked_wait(0.3)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.3 < audio_duration:
            remaining_time = audio_duration - 1.3
            self._tracked_wait(remaining_time)
        
        # 同步播放斜率说明音频和显示斜率三角形
        audio_duration = self._play_audio("斜率 2 表示，当 x 增加 1 个单位时，y 增加 2 个单位。我们从这个截距点开始，向右移动 1 个单位，向上移动 2 个单位，就能找到直线上的另一个点", "media/audio/slope_explanation_1.mp3")
        self._tracked_wait(0.5)
        
        # 显示斜率三角形（从截距点开始，run=1）
        initial_segment = self._show_slope_triangle(
            x1, y1, 
            self.EQUATION_1_SLOPE, 
            self.LINE_1_COLOR,
            run=1
        )
        
        # 将斜边转换为实线（不透明）
        initial_segment.set_stroke(opacity=1.0, width=3)
        
        # 延长线段到坐标轴边界（不超出范围）
        start_point, end_point = self._calculate_line_boundaries(
            self.EQUATION_1_SLOPE, 
            self.EQUATION_1_INTERCEPT
        )
        
        # 创建完整的直线（限制在坐标轴范围内）
        line1 = Line(
            self.axes.coords_to_point(start_point[0], start_point[1]),
            self.axes.coords_to_point(end_point[0], end_point[1]),
            color=self.LINE_1_COLOR,
            stroke_width=3
        )
        
        # 同步播放音频和延长线段
        audio_duration = self._play_audio("现在我们把这条线段延长，就得到了完整的直线", "media/audio/extend_line_1.mp3")
        self._tracked_play(Transform(initial_segment, line1), run_time=1)
        self.remove(initial_segment)
        self.add(line1)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.0 < audio_duration:
            remaining_time = audio_duration - 1.0
            self._tracked_wait(remaining_time)
        
        # 保存第一条直线
        self.line1 = line1
        self.intercept_point1 = intercept_point
        self.intercept_label1 = intercept_label
        
        # self.wait(1)
    
    def _draw_second_line(self):
        """绘制第二条直线 y = -x + 7（简单布局：中间区域，左对齐，层级缩进）"""
        # 清除旧的左侧文本
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        LINE_SPACING = 0.5  # 固定行间距
        
        # 组织内容
        content_lines = [
            ("步骤2：绘制直线 y = -x + 7", 22, self.LINE_2_COLOR, 0),
            (f"斜率 k = {self.EQUATION_2_SLOPE}", 18, self.LINE_2_COLOR, 0.5),
        ]
        
        # 计算起始位置（尽量居中）
        num_lines = len(content_lines)
        start_y_offset = self._calculate_simple_start_position(num_lines)
        
        LEFT_PADDING = 1.5  # 左侧内边距
        texts = []
        y_offset = start_y_offset
        for line_text, font_size, color, indent in content_lines:
            text = Text(line_text, font_size=font_size, color=color)
            text.move_to(left_center + UP * y_offset)
            text.align_to(left_edge + RIGHT * (LEFT_PADDING + indent), LEFT)
            texts.append(text)
            y_offset -= LINE_SPACING
        
        self._add_left_texts(texts, auto_clear_overlap=True)
        
        # 播放绘制第二条直线音频，与文本显示同步
        audio_duration = self._play_audio("接下来我们画第二条直线 y 等于负 x 加 7。这条直线的斜率是负 1，y 轴截距是 7", "media/audio/draw_second_line_intro.mp3")
        
        # 逐行显示文本
        total_animation_time = 0
        for i, text in enumerate(texts):
            self._tracked_play(Write(text), run_time=0.6)
            total_animation_time += 0.6
            if i == 1:  # 显示斜率时
                self._play_audio("斜率是负 1", "media/audio/slope_2_value.mp3")
            self._tracked_wait(0.3)
            total_animation_time += 0.3
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and total_animation_time < audio_duration:
            remaining_time = audio_duration - total_animation_time
            self._tracked_wait(remaining_time)
        
        # 计算直线上的点
        # 使用截距点 (0, 7) 作为起点
        x1, y1 = 0, self.EQUATION_2_INTERCEPT
        point1_coords = self.axes.coords_to_point(x1, y1)
        
        # 标注截距点
        intercept_point = Dot(
            point1_coords,
            radius=0.08,
            color=self.LINE_2_COLOR
        )
        intercept_label = Text(
            "(0, 7)",
            font_size=18,  # 坐标标注，适中字号，不抢夺主要注意力
            color=self.LINE_2_COLOR
        ).next_to(intercept_point, UP + RIGHT, buff=0.1)
        
        # 同步播放音频和显示截距点
        audio_duration = self._play_audio("当 x 等于 0 时，y 等于 7，所以截距点是 0 逗号 7", "media/audio/intercept_point_2.mp3")
        self._tracked_play(Create(intercept_point), run_time=0.5)
        self._tracked_play(Write(intercept_label), run_time=0.5)
        self._tracked_wait(0.3)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.3 < audio_duration:
            remaining_time = audio_duration - 1.3
            self._tracked_wait(remaining_time)
        
        # 同步播放斜率说明音频和显示斜率三角形
        audio_path = "media/audio/slope_explanation_2.mp3"
        audio_duration = self._play_audio("斜率负 1 表示，当 x 增加 1 个单位时，y 减少 1 个单位。我们从这个截距点开始，向右移动 1 个单位，向下移动 1 个单位，就能找到直线上的另一个点", audio_path)
        
        # 显示斜率三角形（从截距点开始，run=1）
        initial_segment = self._show_slope_triangle(
            x1, y1, 
            self.EQUATION_2_SLOPE, 
            self.LINE_2_COLOR,
            run=1
        )
        
        # 将斜边转换为实线（不透明）
        initial_segment.set_stroke(opacity=1.0, width=3)
        
        # 延长线段到坐标轴边界（不超出范围）
        start_point, end_point = self._calculate_line_boundaries(
            self.EQUATION_2_SLOPE, 
            self.EQUATION_2_INTERCEPT
        )
        
        # 创建完整的直线（限制在坐标轴范围内）
        line2 = Line(
            self.axes.coords_to_point(start_point[0], start_point[1]),
            self.axes.coords_to_point(end_point[0], end_point[1]),
            color=self.LINE_2_COLOR,
            stroke_width=3
        )
        
        # 同步播放音频和延长线段
        audio_duration = self._play_audio("同样，我们把这条线段延长，就得到了第二条完整的直线", "media/audio/extend_line_2.mp3")
        self._tracked_play(Transform(initial_segment, line2), run_time=1)
        self.remove(initial_segment)
        self.add(line2)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.0 < audio_duration:
            remaining_time = audio_duration - 1.0
            self._tracked_wait(remaining_time)
        
        # 保存第二条直线
        self.line2 = line2
        self.intercept_point2 = intercept_point
        self.intercept_label2 = intercept_label
        
        self._tracked_wait(1)
    
    def _find_intersection(self):
        """找到并标注交点（简单布局：中间区域，左对齐）"""
        # 计算交点坐标
        # 解方程组：y = 2x + 1 和 y = -x + 7
        # 2x + 1 = -x + 7
        # 3x = 6
        # x = 2
        # y = 2*2 + 1 = 5
        intersection_x = 2
        intersection_y = 5
        
        intersection_point_coords = self.axes.coords_to_point(intersection_x, intersection_y)
        
        # 清除旧的左侧文本
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        
        # 步骤标题
        step_text = Text(
            "步骤3：找到交点",
            font_size=22,
            color=BLACK
        )
        LEFT_PADDING = 1.5  # 左侧内边距
        # 放在上中区域（向上偏移1.0，使位置更靠上，添加左侧内边距）
        step_text.move_to(left_center + UP * 1.0)
        step_text.align_to(left_edge + RIGHT * LEFT_PADDING, LEFT)
        
        self._add_left_texts(step_text, auto_clear_overlap=True)
        
        # 同步播放音频和显示文本
        audio_duration = self._play_audio("现在我们可以看到两条直线相交了。交点的坐标就是方程组的解。让我们来找到这个交点的具体坐标", "media/audio/find_intersection_intro.mp3")
        self._tracked_play(Write(step_text), run_time=0.8)
        self._tracked_wait(0.5)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.3 < audio_duration:
            remaining_time = audio_duration - 1.3
            self._tracked_wait(remaining_time)
        
        # 创建交点
        intersection_dot = Dot(
            intersection_point_coords,
            radius=0.12,
            color=self.INTERSECTION_COLOR
        )
        
        # 交点坐标标注
        intersection_label = Text(
            f"({intersection_x}, {intersection_y})",
            font_size=20,  # 交点坐标，稍大以突出重要性，但不过于抢夺注意力
            color=self.INTERSECTION_COLOR
        ).next_to(intersection_dot, UP + RIGHT, buff=0.15)
        
        # 从交点到x轴的虚线
        x_axis_point = self.axes.coords_to_point(intersection_x, 0)
        vertical_line = DashedLine(
            intersection_point_coords,
            x_axis_point,
            color=self.INTERSECTION_COLOR,
            stroke_width=2
        )
        
        # 从交点到y轴的虚线
        y_axis_point = self.axes.coords_to_point(0, intersection_y)
        horizontal_line = DashedLine(
            intersection_point_coords,
            y_axis_point,
            color=self.INTERSECTION_COLOR,
            stroke_width=2
        )
        
        # x轴标注
        x_axis_label = Text(
            f"x = {intersection_x}",
            font_size=18,  # 坐标轴标注，适中字号
            color=self.INTERSECTION_COLOR
        ).next_to(x_axis_point, DOWN, buff=0.1)
        
        # y轴标注
        y_axis_label = Text(
            f"y = {intersection_y}",
            font_size=18,  # 坐标轴标注，适中字号
            color=self.INTERSECTION_COLOR
        ).next_to(y_axis_point, LEFT, buff=0.1)
        
        # 显示交点和标注，分步骤添加音频
        # self._play_audio("现在我们可以看到两条直线相交了", "media/audio/intersection_found.mp3")
        self._tracked_play(Create(intersection_dot), run_time=0.8)
        # self.wait(0.3)
        
        # 同步播放音频和显示交点坐标
        audio_duration = self._play_audio("从图中可以看到，交点的坐标是 2 逗号 5", "media/audio/intersection_coordinates.mp3")
        self._tracked_play(Write(intersection_label), run_time=0.6)
        self._tracked_wait(0.3)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 0.9 < audio_duration:
            remaining_time = audio_duration - 0.9
            self._tracked_wait(remaining_time)
        
        # 同步播放音频和显示辅助线
        audio_duration = self._play_audio("也就是说 x 等于 2，y 等于 5", "media/audio/intersection_xy_values.mp3")
        self._tracked_play(Create(vertical_line), Create(horizontal_line), run_time=0.8)
        self._tracked_wait(0.3)
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.1 < audio_duration:
            remaining_time = audio_duration - 1.1
            self._tracked_wait(remaining_time)
        self._tracked_play(Write(x_axis_label), Write(y_axis_label), run_time=0.6)
        
        # 保存交点相关元素
        self.intersection_dot = intersection_dot
        self.intersection_label = intersection_label
        self.vertical_line = vertical_line
        self.horizontal_line = horizontal_line
        self.x_axis_label = x_axis_label
        self.y_axis_label = y_axis_label
        
        self._tracked_wait(1)
    
    def _verify_solution(self):
        """验证解（简单布局：中间区域，左对齐，层级缩进）"""
        # 清除旧的左侧文本
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        LINE_SPACING = 0.5  # 固定行间距
        
        # 组织验证内容
        verification_content = [
            ("步骤4：验证解", 22, BLACK, 0),
            ("检查 x = 2, y = 5：", 18, BLACK, 0),
            ("方程1：y = 2x + 1", 18, BLACK, 0),
            ("5 = 2(2) + 1", 16, self.INTERSECTION_COLOR, 0.5),
            ("5 = 4 + 1", 16, self.INTERSECTION_COLOR, 0.5),
            ("5 = 5 ✓", 16, self.INTERSECTION_COLOR, 0.5),
            ("方程2：y = -x + 7", 18, BLACK, 0),
            ("5 = -(2) + 7", 16, self.INTERSECTION_COLOR, 0.5),
            ("5 = -2 + 7", 16, self.INTERSECTION_COLOR, 0.5),
            ("5 = 5 ✓", 16, self.INTERSECTION_COLOR, 0.5),
        ]
        
        # 计算起始位置（尽量居中）
        num_lines = len(verification_content)
        start_y_offset = self._calculate_simple_start_position(num_lines)
        
        LEFT_PADDING = 1.5  # 左侧内边距
        verification_texts = []
        y_offset = start_y_offset
        
        for line, font_size, color, indent in verification_content:
            verification_text = Text(
                line,
                font_size=font_size,
                color=color
            )
            verification_text.move_to(left_center + UP * y_offset)
            verification_text.align_to(left_edge + RIGHT * (LEFT_PADDING + indent), LEFT)
            verification_texts.append(verification_text)
            y_offset -= LINE_SPACING
        
        # 使用智能添加，自动清理重叠
        self._add_left_texts(verification_texts, auto_clear_overlap=True)
        
        # 播放验证解音频，与文本显示同步
        audio_duration = self._play_audio("现在让我们验证一下这个解是否正确。我们把 x 等于 2，y 等于 5 代入两个方程中，看看是否都成立", "media/audio/verify_solution_intro.mp3")
        
        # 逐行显示验证内容，添加对应的音频说明
        total_animation_time = 0
        for i, text in enumerate(verification_texts):
            self._tracked_play(Write(text), run_time=0.6)
            total_animation_time += 0.6
            
            # 为关键步骤添加音频说明
            if i == 2:  # "方程1："
                self._play_audio("先验证第一个方程", "media/audio/verify_equation_1.mp3")
            elif i == 5:  # "5 = 5 ✓"
                self._play_audio("第一个方程成立", "media/audio/equation_1_verified.mp3")
            elif i == 6:  # "方程2："
                self._play_audio("再验证第二个方程", "media/audio/verify_equation_2.mp3")
            elif i == 9:  # "5 = 5 ✓"
                self._play_audio("第二个方程也成立", "media/audio/equation_2_verified.mp3")
            
            self._tracked_wait(0.2)
            total_animation_time += 0.2
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and total_animation_time < audio_duration:
            remaining_time = audio_duration - total_animation_time
            self._tracked_wait(remaining_time)
        
        # 播放验证结果音频（只有音频，等待完成）
        self._play_audio("验证完成，两个方程都成立，所以解是正确的", "media/audio/verification_result.mp3", wait=True)
        self._tracked_wait(1)
    
    def _show_final_message(self):
        """显示结尾文案（简单布局：中间区域，左对齐）"""
        # 清除旧的左侧文本
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        
        final_text = Text(
            "你学会了吗？",
            font_size=22,
            color=BLACK
        )
        LEFT_PADDING = 1.5  # 左侧内边距
        # 放在上中区域（向上偏移1.0，使位置更靠上，添加左侧内边距）
        final_text.move_to(left_center + UP * 1.0)
        final_text.align_to(left_edge + RIGHT * LEFT_PADDING, LEFT)
        
        self._add_left_texts(final_text, auto_clear_overlap=True)
        
        # 同步播放音频和显示文本
        self._play_audio_and_sync(
            "你学会了吗？这就是用图像法解二元一次方程组的方法", 
            "media/audio/final_message.mp3",
            Write(final_text),
            run_time=1
        )
        self._tracked_wait(1)
    
    def _final_summary(self):
        """最终总结（简单布局：中间区域，左对齐）"""
        # 清除旧的左侧文本
        self._clear_left_texts()
        
        left_center = self.left_region.get_center()
        left_edge = self.left_region.get_left()
        
        summary_text = Text(
            "解：x = 2, y = 5",
            font_size=24,
            color=self.INTERSECTION_COLOR
        )
        LEFT_PADDING = 1.5  # 左侧内边距
        # 放在上中区域（向上偏移1.0，使位置更靠上，添加左侧内边距）
        summary_text.move_to(left_center + UP * 1.0)
        summary_text.align_to(left_edge + RIGHT * LEFT_PADDING, LEFT)
        
        self._add_left_texts(summary_text, auto_clear_overlap=True)
        
        # 同步播放音频和显示总结
        self._play_audio_and_sync(
            "所以，这个二元一次方程组的解是 x 等于 2，y 等于 5，也就是坐标 2 逗号 5。这就是两条直线的交点", 
            "media/audio/final_summary.mp3",
            Write(summary_text),
            run_time=1
        )
        self._tracked_wait(0.5)
        
        # 同步播放音频和高亮交点
        audio_duration = self._play_audio("这就是我们找到的交点", "media/audio/highlight_intersection.mp3")
        self._tracked_play(
            self.intersection_dot.animate.scale(1.5),
            run_time=0.8
        )
        self._tracked_play(
            self.intersection_dot.animate.scale(1/1.5),
            run_time=0.8
        )
        
        # 如果动画时间短于音频时间，等待剩余时间
        if audio_duration > 0 and 1.6 < audio_duration:
            remaining_time = audio_duration - 1.6
            self._tracked_wait(remaining_time)
        
        self._tracked_wait(1)