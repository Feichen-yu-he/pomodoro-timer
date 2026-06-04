"""番茄钟 - 桌面应用主程序"""

import tkinter as tk
import subprocess
import platform
from timer import PomodoroTimer, TimerState
from ui import (
    COLORS,
    CircularProgress,
    PomodoroIndicator,
    StyledButton,
    SettingsBar,
)


STATE_LABELS = {
    TimerState.IDLE: "准备开始",
    TimerState.WORKING: "🎯 专注工作中",
    TimerState.SHORT_BREAK: "☕ 短休息",
    TimerState.LONG_BREAK: "🌿 长休息",
}

STATE_COLORS = {
    TimerState.IDLE: COLORS["idle"],
    TimerState.WORKING: COLORS["work"],
    TimerState.SHORT_BREAK: COLORS["short_break"],
    TimerState.LONG_BREAK: COLORS["long_break"],
}


class PomodoroApp:
    """番茄钟主应用"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🍅 番茄钟")
        self.root.geometry("400x520")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS["bg"])

        # macOS 特殊设置
        if platform.system() == "Darwin":
            self.root.createcommand("tk::mac::Quit", self.root.destroy)

        self.timer = PomodoroTimer()
        self.timer.on_tick = self._on_tick
        self.timer.on_state_change = self._on_state_change
        self.timer.on_complete = self._on_complete

        self._after_id = None
        self._build_ui()
        self._update_display()

    def _build_ui(self):
        # 标题
        title = tk.Label(
            self.root,
            text="🍅 番茄钟",
            font=("SF Pro Display", 20, "bold"),
            bg=COLORS["bg"],
            fg=COLORS["fg"],
        )
        title.pack(pady=(24, 16))

        # 圆形进度环
        self.progress = CircularProgress(self.root, size=260)
        self.progress.pack(pady=(0, 16))

        # 状态标签
        self.state_label = tk.Label(
            self.root,
            text="准备开始",
            font=("SF Pro Text", 15),
            bg=COLORS["bg"],
            fg=COLORS["text_secondary"],
        )
        self.state_label.pack(pady=(0, 8))

        # 番茄指示器
        self.indicator = PomodoroIndicator(self.root)
        self.indicator.pack(pady=(0, 20))

        # 按钮区
        btn_frame = tk.Frame(self.root, bg=COLORS["bg"])
        btn_frame.pack(pady=(0, 20))

        self.start_btn = StyledButton(
            btn_frame, text="▶ 开始", command=self._toggle_start
        )
        self.start_btn.pack(side="left", padx=8)

        self.skip_btn = StyledButton(
            btn_frame, text="⏭ 跳过", command=self._skip
        )
        self.skip_btn.pack(side="left", padx=8)

        self.reset_btn = StyledButton(
            btn_frame, text="↺ 重置", command=self._reset
        )
        self.reset_btn.pack(side="left", padx=8)

        # 设置栏
        self.settings = SettingsBar(self.root, on_change=self._on_settings_change)
        self.settings.pack(pady=(0, 16))

    def _toggle_start(self):
        if self.timer.is_running:
            self.timer.pause()
            self.start_btn.config(text="▶ 继续")
            self._stop_tick()
        else:
            self.timer.start()
            self.start_btn.config(text="⏸ 暂停")
            self._start_tick()

    def _skip(self):
        self._stop_tick()
        self.timer.skip()
        self.start_btn.config(text="▶ 开始")
        self._update_display()

    def _reset(self):
        self._stop_tick()
        self.timer.reset()
        self.start_btn.config(text="▶ 开始")
        self._update_display()

    def _on_settings_change(self, values):
        self.timer.update_durations(
            work_min=values.get("work"),
            short_break_min=values.get("short_break"),
            long_break_min=values.get("long_break"),
        )
        if not self.timer.is_running:
            self._update_display()

    def _start_tick(self):
        """启动每秒更新"""
        self._tick()

    def _stop_tick(self):
        """停止更新"""
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None

    def _tick(self):
        """每秒执行"""
        if self.timer.is_running:
            self.timer.tick()
            self._update_display()
            self._after_id = self.root.after(1000, self._tick)

    def _on_tick(self, remaining, total):
        """计时器 tick 回调"""
        pass  # 显示更新在 _tick 中统一处理

    def _on_state_change(self, new_state):
        """状态切换回调"""
        self._update_display()
        if not self.timer.is_running:
            self.start_btn.config(text="▶ 开始")

    def _on_complete(self, completed_state):
        """阶段完成回调"""
        self._play_notification()
        self.indicator.set_count(self.timer.completed_pomodoros)

    def _update_display(self):
        """更新所有显示元素"""
        color = STATE_COLORS.get(self.timer.state, COLORS["idle"])

        self.progress.set_time(self.timer.format_time())
        self.progress.set_progress(self.timer.progress, color)
        self.state_label.config(
            text=STATE_LABELS.get(self.timer.state, ""),
            fg=color,
        )
        self.indicator.set_count(self.timer.completed_pomodoros)

    def _play_notification(self):
        """播放提示音"""
        try:
            if platform.system() == "Darwin":
                # macOS 系统提示音
                subprocess.Popen(
                    ["afplay", "/System/Library/Sounds/Glass.aiff"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            elif platform.system() == "Linux":
                subprocess.Popen(
                    ["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        except (FileNotFoundError, OSError):
            # 静默失败，不影响程序运行
            pass

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PomodoroApp()
    app.run()
