from __future__ import annotations

from config import Config
from win32 import (
    MOD_NOREPEAT,
    parse_hotkey,
    user32,
)


class HotkeyManager:
    def __init__(self, config: Config) -> None:
        self._config = config
        self._hwnd = None
        self._id = 0

    def register(self, hwnd) -> None:
        if self._hwnd:
            return
        try:
            vk = parse_hotkey(self._config.hotkey)
        except ValueError:
            return
        self._id = self._id % 0xBFFF + 1
        if user32.RegisterHotKey(hwnd, self._id, MOD_NOREPEAT, vk):
            self._hwnd = hwnd

    def matches(self, hotkey_id: int) -> bool:
        return bool(self._hwnd) and hotkey_id == self._id

    def unregister(self) -> None:
        if self._hwnd:
            user32.UnregisterHotKey(self._hwnd, self._id)
            self._hwnd = None
