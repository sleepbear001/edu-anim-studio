"""Editable examples for CPU rendering without TeX."""


def example_code(scene, ledger, seconds):
    colors = {s["symbol_id"]: s["color_hex"] for s in ledger}
    header = f"""from manim import *
class Lesson(Scene):
    def construct(self):
        self.camera.background_color = "#0B172C"
        duration = {float(seconds)}
        title = Text({scene['title']!r}, font="Microsoft YaHei", font_size=35)
        self.add(title.to_edge(UP))
"""
    if "pivot" in colors:
        first = scene["index"] == 1
        return header + f"""
        values = {[8,3,5,1,7] if first else [3,1,5,8,7]}
        positions = {[3,0,2,1,4] if first else [1,0,2,4,3]}
        items = []
        for i, n in enumerate(values):
            color = {colors['pivot']!r} if n == 5 else ("#38BDF8" if n < 5 else "#4ADE80")
            box = RoundedRectangle(width=1.42, height=1.42, corner_radius=0.2, color=color, fill_opacity=0.15)
            item = VGroup(box, Text(str(n), color=color)).move_to([(i-2)*2, 1, 0])
            self.add(item)
            items.append(item)
        self.wait(duration * 0.18)
        for i in [2,1,3,0,4]:
            self.play(items[i].animate.move_to([(positions[i]-2)*2,-1,0]), run_time=duration*0.12)
        self.wait(duration * 0.22)
"""
    if "sym_loss" not in colors:
        raise ValueError("未知案例，请配置模型或提供代码")
    body = header + f"""
        axes = Axes(x_range=[-3,3,1], y_range=[0,5,1], x_length=9, y_length=4, tips=False).shift(DOWN*0.68)
        curve = axes.plot(lambda x: x*x/2, color={colors['sym_loss']!r})
        text = Text("L(θ) = θ² / 2      θ ← θ − ηθ", font_size=30).shift(UP*2)
        self.add(axes, text)
        self.play(Create(curve), run_time=duration*0.12)
        gold = {colors['sym_theta']!r}
        green = {colors['sym_lr']!r}
"""
    if scene["index"] == 1:
        return body + f"""
        for x in [2.2,-2.2]:
            dot = Dot(axes.c2p(x,x*x/2), color=gold, radius=0.12)
            tangent = Line(axes.c2p(x-0.7,x*x/2-0.7*x), axes.c2p(x+0.7,x*x/2+0.7*x), color={colors['sym_grad']!r})
            arrow = Arrow(axes.c2p(x,0),axes.c2p(x*0.35,0),buff=0,color=green)
            self.play(FadeIn(dot), Create(tangent), run_time=duration*0.14)
            self.play(GrowArrow(arrow), run_time=duration*0.12)
            self.wait(duration*0.18)
"""
    return body + """
        x = 2.8
        dot = Dot(axes.c2p(x,x*x/2), color=gold, radius=0.11)
        self.add(dot)
        for i in range(7):
            y = x*0.65
            step = Line(axes.c2p(x,x*x/2), axes.c2p(y,y*y/2), color=green)
            label = Text(f"η = 0.35    k = {i+1}    L = {y*y/2:.3f}",font_size=22).shift(LEFT*3+UP*1.48)
            self.play(Create(step), dot.animate.move_to(axes.c2p(y,y*y/2)), run_time=duration*0.09)
            self.add(label)
            self.wait(duration*0.03)
            if i < 6:
                self.remove(label)
            x = y
        self.wait(duration*0.04)
"""