"""番茄钟 UI 组件"""

import tkinter as tk
import math


# 配色方案
COLORS = {
    "bg": "#2D2D2D",
    "fg": "#FFFFFF",
    "work": "#E74C3C",
    "work_bg": "#3D1F1F",
    "short_break": "#27AE60",
    "short_break_bg": "#1F3D2A",
    "long_break": "#2980B9",
    "long_break_bg": "#1F2D3D",
    "idle": "#95A5A6",
    "button_bg": "#404040",
    "button_hover": "#505050",
    "text_secondary": "#BDC3C7",
}


class CircularProgress(tk.Canvas):
    """圆形进度环组件"""

    def __init__(self, parent, size=240, line_width=12, **kwargs):
        super().__init__(
            parent,
            width=size,
            height=size,
            bg=COLORS["bg"],
            highlightthickness=0,
            **kwargs,
        )
        self.size = size
        self.line_width = line_width
        self.center = size // 2
        self.radius = (size - line_width * 2) // 2
        self.progress = 0.0
        self.color = COLORS["idle"]
        self.time_text = "25:00"

        self._draw()

    def set_progress(self, progress, color=None):
        """更新进度 (0.0 ~ 1.0)"""
        self.progress = max(0.0, min(1.0, progress))
        if color:
            self.color = color
        self._draw()

    def set_time(self, time_text):
        """更新时间显示"""
        self.time_text = time_text
        self._draw()

    def _draw(self):
        self.delete("all")

        padding = self.line_width
        bbox = (padding, padding, self.size - padding, self.size - padding)

        # 背景圆环
        self.create_oval(
            *bbox,
            outline=COLORS["button_bg"],
            width=self.line_width,
        )

        # 进度圆弧
        if self.progress > 0:
            # Tkinter 角度：从12点方向顺时针
            start_angle = 90
            extent = -self.progress * 360
            self.create_arc(
                *bbox,
                start=start_angle,
                extent=extent,
                outline=self.color,
                width=self.line_width,
                style="arc",
            )

        # 时间文字
        self.create_text(
            self.center,
            self.center,
            text=self.time_text,
            font=("SF Pro Display", 42, "bold"),
            fill=COLORS["fg"],
        )


class PomodoroIndicator(tk.Frame):
    """番茄完成数指示器"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg"], **kwargs)
        self.count = 0
        self.labels = []
        self._build()

    def _build(self):
        for i in range(4):
            label = tk.Label(
                self,
                text="⚪",
                font=("Apple Color Emoji", 14),
                bg=COLORS["bg"],
            )
            label.pack(side="left", padx=4)
            self.labels.append(label)

    def set_count(self, count):
        """更新已完成番茄数"""
        self.count = count
        current_set = count % 4
        for i, label in enumerate(self.labels):
            if i < current_set:
                label.config(text="🍅")
            else:
                label.config(text="⚪")


class StyledButton(tk.Label):
    """自定义样式按钮（用 Label 模拟，避免 macOS Tkinter 按钮样式问题）"""

    def __init__(self, parent, text, command=None, width=80, **kwargs):
        super().__init__(
            parent,
            text=text,
            font=("SF Pro Text", 13),
            bg=COLORS["button_bg"],
            fg=COLORS["fg"],
            width=8,
            height=1,
            cursor="hand2",
            **kwargs,
        )
        self.command = command

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, event):
        self.config(bg=COLORS["button_hover"])

    def _on_leave(self, event):
        self.config(bg=COLORS["button_bg"])

    def _on_click(self, event):
        if self.command:
            self.command()


class SettingsBar(tk.Frame):
    """底部时间设置栏"""

    def __init__(self, parent, on_change=None, **kwargs):
        super().__init__(parent, bg=COLORS["bg"], **kwargs)
        self.on_change = on_change
        self.vars = {}
        self._build()

    def _build(self):
        settings = [
            ("工作", "work", 25),
            ("短休", "short_break", 5),
            ("长休", "long_break", 15),
        ]

        for label_text, key, default in settings:
            frame = tk.Frame(self, bg=COLORS["bg"])
            frame.pack(side="left", padx=12)

            label = tk.Label(
                frame,
                text=label_text,
                font=("SF Pro Text", 11),
                bg=COLORS["bg"],
                fg=COLORS["text_secondary"],
            )
            label.pack(side="left")

            var = tk.StringVar(value=str(default))
            self.vars[key] = var

            spinbox = tk.Spinbox(
                frame,
                from_=1,
                to=60,
                width=3,
                textvariable=var,
                font=("SF Pro Text", 11),
                command=self._on_value_change,
                bg=COLORS["button_bg"],
                fg=COLORS["fg"],
                buttonbackground=COLORS["button_bg"],
                insertbackground=COLORS["fg"],
            )
            spinbox.pack(side="left", padx=4)
            spinbox.bind("<Return>", lambda e: self._on_value_change())

            unit = tk.Label(
                frame,
                text="分",
                font=("SF Pro Text", 11),
                bg=COLORS["bg"],
                fg=COLORS["text_secondary"],
            )
            unit.pack(side="left")

    def _on_value_change(self):
        if self.on_change:
            try:
                values = {k: int(v.get()) for k, v in self.vars.items()}
                self.on_change(values)
            except ValueError:
                pass

    def get_values(self):
        try:
            return {k: int(v.get()) for k, v in self.vars.items()}
        except ValueError:
            return {"work": 25, "short_break": 5, "long_break": 15}
