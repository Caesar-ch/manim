from manim import *

class SquareAndCircle(Scene):
    def construct(self):
        circle = Circle()  # create a circle
        circle.set_fill(PINK, opacity=0.5)  # set the color and transparency

        square = Square()  # create a square
        square.set_fill(BLUE, opacity=0.5)  # set the color and transparency

        # [一种定位方法next_to] 将正方形放在圆的右边，距离为0.5
        square.next_to(circle, RIGHT, buff=0.5)  # set the position
        self.play(Create(circle), Create(square))  # show the shapes on screenmanim -pql scene.py SquareAndCircle


class AnimatedSquareToCircle(Scene):
    def construct(self):
        circle = Circle()  # create a circle
        square = Square()  # create a square

        # 动画方法：先创建一个正方形，然后将其旋转45度，然后将其转换为圆，然后将其填充为粉色
        self.play(Create(square))  # show the square on screen
        self.play(square.animate.rotate(PI / 4))  # rotate the square
        self.play(Transform(square, circle))  # transform the square into a circle
        self.play(
            square.animate.set_fill(PINK, opacity=0.5)
        )  # color the circle on screen

class DifferentRotations(Scene):
    def construct(self):
        left_square = Square(color=BLUE, fill_opacity=0.7).shift(2 * LEFT)
        right_square = Square(color=GREEN, fill_opacity=0.7).shift(2 * RIGHT)

        # 增加字幕以解释行为，增加打字机效果
        subtitle = Text("Each square rotates 180 degrees", font_size=32).to_edge(LEFT)
        # 已经通过 Write(subtitle) 动画让字幕出现，不需要再次 FadeIn(subtitle)

        # 同时开始字幕打字和图形淡入效果（Write 和 FadeIn 并行动画），避免等待打字完成才旋转
        self.play(
            FadeIn(left_square), FadeIn(right_square), Write(subtitle), 
                lag_ratio=0
        )
        # lag_ratio=0：无延迟（同时开始）
        # lag_ratio=1：完全延迟（前一个完成后才开始下一个）
        # lag_ratio=0.5：部分延迟（前一个完成一半时开始下一个）
        # 让字幕未完全显示时，提前同时旋转方块；通过anim group并发
        self.play(
            AnimationGroup(
                left_square.animate.rotate(PI),
                Rotate(right_square, angle=PI),
                lag_ratio=0
            ),
            run_time=2
        )
        # AnimationGroup vs 直接 self.play()
        #   AnimationGroup：更便于控制一组动画的时序
        #   直接 self.play()：也能同时执行，但 AnimationGroup 更清晰
        self.wait()
        self.play(FadeOut(subtitle))

class TwoTransforms(Scene):
    def transform(self):
        a = Circle()
        b = Square()
        c = Triangle()
        self.play(Transform(a, b))
        self.play(Transform(a, c))
        self.play(FadeOut(a))

    def replacement_transform(self):
        a = Circle()
        b = Square()
        c = Triangle()
        self.play(ReplacementTransform(a, b))
        self.play(ReplacementTransform(b, c))
        self.play(FadeOut(c))

    def construct(self):
        self.transform()
        self.wait(0.5)  # wait for 0.5 seconds
        self.replacement_transform()

class SectionsCustom(Scene):


    def construct(self):
        # self.transform()
        # self.wait(0.5)  # wait for 0.5 seconds
        # # self.replacement_transform(）
        # # 网格组：Group of VGroup: 一个网格组包含多个子网格组
        # # 子网格组：VGroup: 一个子网格组包含多个元素
        # # 元素：Square, Circle, Triangle
        # # 动画：Transform, ReplacementTransform
        # # 动画组：AnimationGroup
        # # 动画组：AnimationGroup
        # # 动画组：AnimationGroup
        # # 动画组：AnimationGroup  
        # # 创建一个网格组，包含多个子网格组
        # grid = VGroup(
        #     VGroup(Square(), Circle(), Triangle()),
        #     VGroup(Square(), Circle(), Triangle())
        # )
        # self.play(Create(grid))
        # self.wait()
        # 进入第一个章节，添加标题文字和圆形
        # self.next_section(skip_animations=True)
        self.next_section("展示圆形")
        title = Text("这是一个圆形", font_size=36).to_edge(UP)
        circle = Circle().set_fill(PINK, 0.5).shift(DOWN)
        self.add(title, circle)
        self.play(circle.animate.shift(DOWN * 2))
        self.wait(0.5)
        self.play(circle.animate.scale(1.2), run_time=1)
        self.wait(0.5)

        # 进入第二个章节，替换为方形，并更换标题
        self.next_section(skip_animations=True) # 一直到下一个next_section()出现为止，不执行任何动画
        # self.next_section("圆变为方形")
        new_title = Text("现在是一个方形", font_size=36).to_edge(UP)
        square = Square().set_fill(BLUE, 0.5).move_to(circle)
        self.play(Transform(circle, square), FadeTransform(title, new_title))
        self.wait(1)