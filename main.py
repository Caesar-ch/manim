from manim import * 
# 导入所有包 Scene, Circle, PINK and Create， 这些是常用的包


class CreateCircle(Scene):
    def construct(self):
        circle = Circle()  # create a circle
        circle.set_fill(PINK, opacity=0.5)  # set the color and transparency
        self.play(Create(circle))  # show the circle on screen

class SquareToCircle(Scene):
    def construct(self):
        circle = Circle()  # create a circle
        circle.set_fill(PINK, opacity=0.5)  # set color and transparency

        square = Square()  # create a square 定义
        # square.rotate(PI / 4)  # rotate a certain amount
        square.scale(2)  # scale the square 出现方式：先创建一个正方形，然后将其缩放为原来的两倍

        self.play(Create(square))  # animate the creation of the square
        self.play(Transform(square, circle))  # interpolate the square into the circle
        self.play(FadeOut(square))  # fade out animation