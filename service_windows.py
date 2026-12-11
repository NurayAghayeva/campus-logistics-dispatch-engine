"""Greedy service-window selection for one vehicle.

Times are integer minutes (or another consistent integer time unit).
Intervals are half-open [start, finish): a window beginning exactly when
another finishes is compatible. Ties use earlier start, then lexical ID.
"""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class ServiceWindow:
    window_id: str
    start: int
    finish: int

    def __post_init__(self):
        if not isinstance(self.window_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", self.window_id):
            raise ValueError("Window ID must contain only letters, digits, '.', '_' or '-'.")
        if type(self.start) is not int or type(self.finish) is not int:
            raise ValueError("Window start and finish must be integers.")
        if self.start < 0 or self.finish <= self.start:
            raise ValueError("A service window must have start >= 0 and finish > start.")


class GreedyServiceScheduler:
    """Stores candidate windows and selects a maximum-size compatible subset."""

    def __init__(self):
        self._windows = {}

    def add_window(self, window_id, start, finish):
        window = ServiceWindow(window_id, start, finish)
        if window_id in self._windows:
            raise ValueError(f"Duplicate service window ID: {window_id}")
        self._windows[window_id] = window
        return window

    def remove_window(self, window_id):
        return self._windows.pop(window_id, None)

    def get_windows(self):
        return sorted(self._windows.values(), key=lambda w: (w.start, w.finish, w.window_id))

    def select_maximum(self):
        """Return a maximum-cardinality set using earliest-finish-time greedy."""
        ordered = sorted(
            self._windows.values(),
            key=lambda w: (w.finish, w.start, w.window_id)
        )
        selected = []
        last_finish = None
        for window in ordered:
            if last_finish is None or window.start >= last_finish:
                selected.append(window)
                last_finish = window.finish
        return selected
