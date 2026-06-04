"""番茄钟计时器逻辑"""

from enum import Enum


class TimerState(Enum):
    IDLE = "idle"
    WORKING = "working"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class PomodoroTimer:
    """番茄钟状态机和计时逻辑"""

    def __init__(self, work_min=25, short_break_min=5, long_break_min=15):
        self.work_duration = work_min * 60
        self.short_break_duration = short_break_min * 60
        self.long_break_duration = long_break_min * 60

        self.state = TimerState.IDLE
        self.remaining_seconds = self.work_duration
        self.completed_pomodoros = 0
        self.is_running = False

        # 回调
        self.on_tick = None          # (remaining_seconds, total_seconds) -> None
        self.on_state_change = None  # (new_state) -> None
        self.on_complete = None      # (completed_state) -> None

    @property
    def total_seconds(self):
        """当前阶段的总时长"""
        if self.state in (TimerState.IDLE, TimerState.WORKING):
            return self.work_duration
        elif self.state == TimerState.SHORT_BREAK:
            return self.short_break_duration
        else:
            return self.long_break_duration

    @property
    def progress(self):
        """当前进度 0.0 ~ 1.0"""
        total = self.total_seconds
        if total == 0:
            return 0.0
        return 1.0 - (self.remaining_seconds / total)

    def start(self):
        """开始或恢复计时"""
        if self.state == TimerState.IDLE:
            self.state = TimerState.WORKING
            self.remaining_seconds = self.work_duration
            if self.on_state_change:
                self.on_state_change(self.state)
        self.is_running = True

    def pause(self):
        """暂停计时"""
        self.is_running = False

    def reset(self):
        """重置到初始状态"""
        self.state = TimerState.IDLE
        self.remaining_seconds = self.work_duration
        self.completed_pomodoros = 0
        self.is_running = False
        if self.on_state_change:
            self.on_state_change(self.state)

    def skip(self):
        """跳过当前阶段"""
        self._advance_state()

    def tick(self):
        """每秒调用一次，返回是否仍在运行"""
        if not self.is_running:
            return False

        self.remaining_seconds -= 1

        if self.on_tick:
            self.on_tick(self.remaining_seconds, self.total_seconds)

        if self.remaining_seconds <= 0:
            self._advance_state()

        return self.is_running

    def _advance_state(self):
        """切换到下一个状态"""
        completed_state = self.state

        if self.state == TimerState.WORKING:
            self.completed_pomodoros += 1
            # 每4个番茄后长休息
            if self.completed_pomodoros % 4 == 0:
                self.state = TimerState.LONG_BREAK
                self.remaining_seconds = self.long_break_duration
            else:
                self.state = TimerState.SHORT_BREAK
                self.remaining_seconds = self.short_break_duration
        else:
            # 休息结束，回到工作状态
            self.state = TimerState.WORKING
            self.remaining_seconds = self.work_duration

        self.is_running = False

        if self.on_complete:
            self.on_complete(completed_state)
        if self.on_state_change:
            self.on_state_change(self.state)

    def update_durations(self, work_min=None, short_break_min=None, long_break_min=None):
        """更新时长设置（只在 IDLE 状态生效）"""
        if work_min is not None:
            self.work_duration = work_min * 60
        if short_break_min is not None:
            self.short_break_duration = short_break_min * 60
        if long_break_min is not None:
            self.long_break_duration = long_break_min * 60

        if self.state == TimerState.IDLE:
            self.remaining_seconds = self.work_duration

    def format_time(self):
        """格式化剩余时间为 MM:SS"""
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        return f"{minutes:02d}:{seconds:02d}"
