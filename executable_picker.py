from __future__ import annotations

import os
from collections import Counter
from collections.abc import Callable
from ctypes import addressof, byref, create_unicode_buffer
from pathlib import Path

from win32 import (
    MSG, SW_SHOWNORMAL, WM_COMMAND, WM_DESTROY, WNDCLASSW, WNDPROC,
    gdi32, get_module_handle, running_executables, user32,
)

WM_CLOSE = 0x0010
WM_SETFONT = 0x0030
WM_KEYDOWN = 0x0100
VK_RETURN = 0x0D
VK_ESCAPE = 0x1B
WS_CHILD = 0x40000000
WS_VISIBLE = 0x10000000
WS_VSCROLL = 0x00200000
WS_TABSTOP = 0x00010000
WS_EX_CLIENTEDGE = 0x00000200
WS_EX_TOOLWINDOW = 0x00000080
PICKER_STYLE = 0x00C80000  # Caption and system menu
LBS_NOTIFY = 1
LBN_SELCHANGE = 1
LBN_DBLCLK = 2
LB_ADDSTRING = 0x0180
LB_SETCURSEL = 0x0186
LB_GETCURSEL = 0x0188
DEFAULT_GUI_FONT = 17


class ExecutablePicker:
    CLASS_NAME = "simplecrosshairExecutablePicker"
    SELECT = 1
    CANCEL = 2
    LIST = 3

    def __init__(self, choose: Callable[[str], None]) -> None:
        self._choose = choose
        self._hwnd = None
        self._list = None
        self._select = None
        self._paths: list[str] = []
        self._wndproc = WNDPROC(self._window_proc)
        self._registered = False

    def open(self, target: str) -> None:
        if self._hwnd:
            user32.SetForegroundWindow(self._hwnd)
            user32.SetFocus(self._list)
            return

        paths = {os.path.normcase(path): path for path in running_executables()
                 if Path(path).suffix.lower() == ".exe"}
        names = Counter(Path(path).name.casefold() for path in paths.values())
        if not self._registered:
            wc = WNDCLASSW()
            wc.lpfnWndProc = self._wndproc
            wc.hInstance = get_module_handle()
            wc.hbrBackground = 16  # COLOR_BTNFACE + 1
            wc.lpszClassName = self.CLASS_NAME
            self._registered = bool(user32.RegisterClassW(byref(wc)))
        if not self._registered:
            return

        width, height = 560, 390
        x = max(0, (user32.GetSystemMetrics(0) - width) // 2)
        y = max(0, (user32.GetSystemMetrics(1) - height) // 2)
        self._hwnd = user32.CreateWindowExW(
            WS_EX_TOOLWINDOW, self.CLASS_NAME, "Choose a running executable",
            PICKER_STYLE, x, y, width, height, None, None, get_module_handle(), None,
        )
        if not self._hwnd:
            return

        self._list = self._control("LISTBOX", "", LBS_NOTIFY | WS_VSCROLL,
                                   12, 12, 520, 292, self.LIST, WS_EX_CLIENTEDGE)
        self._select = self._control("BUTTON", "Select", 1, 352, 312, 84, 28, self.SELECT)
        cancel = self._control("BUTTON", "Cancel", 0, 448, 312, 84, 28, self.CANCEL)
        if not (self._list and self._select and cancel):
            self.close()
            return

        target = os.path.normcase(target)
        for path in sorted(paths.values(), key=lambda p: (Path(p).name.casefold(), p.casefold())):
            name = Path(path).name
            label = path if names[name.casefold()] > 1 else name
            row = self._add_row(label)
            if row >= 0:
                self._paths.insert(row, path)
                if os.path.normcase(path) == target:
                    user32.SendMessageW(self._list, LB_SETCURSEL, row, 0)
        if not self._paths:
            self._add_row("No accessible executables")
        self._update_select()
        user32.ShowWindow(self._hwnd, SW_SHOWNORMAL)
        user32.SetForegroundWindow(self._hwnd)
        user32.SetFocus(self._list)

    def _control(self, cls, text, style, x, y, width, height, control_id, ex_style=0):
        hwnd = user32.CreateWindowExW(
            ex_style, cls, text, WS_CHILD | WS_VISIBLE | WS_TABSTOP | style,
            x, y, width, height, self._hwnd, control_id, get_module_handle(), None,
        )
        if hwnd:
            user32.SendMessageW(hwnd, WM_SETFONT, gdi32.GetStockObject(DEFAULT_GUI_FONT), 1)
        return hwnd

    def _add_row(self, text: str) -> int:
        buffer = create_unicode_buffer(text)
        return user32.SendMessageW(self._list, LB_ADDSTRING, 0, addressof(buffer))

    def _current_path(self) -> str:
        row = user32.SendMessageW(self._list, LB_GETCURSEL, 0, 0)
        return self._paths[row] if 0 <= row < len(self._paths) else ""

    def _update_select(self) -> None:
        user32.EnableWindow(self._select, bool(self._current_path()))

    def _confirm(self) -> None:
        path = self._current_path()
        if path:
            self.close()
            self._choose(path)

    def handle_key(self, message: MSG) -> bool:
        hwnd = self._hwnd
        if not hwnd or not (message.hwnd == hwnd or user32.IsChild(hwnd, message.hwnd)):
            return False
        if message.message == WM_KEYDOWN:
            if message.wParam == VK_ESCAPE:
                self.close()
                return True
            if message.wParam == VK_RETURN and message.hwnd == self._list:
                self._confirm()
                return True
        return bool(user32.IsDialogMessageW(hwnd, byref(message)))

    def close(self) -> None:
        if self._hwnd:
            user32.DestroyWindow(self._hwnd)

    def _window_proc(self, hwnd, msg, wparam, lparam) -> int:
        if msg == WM_COMMAND:
            control_id = wparam & 0xFFFF
            notification = (wparam >> 16) & 0xFFFF
            if control_id == self.SELECT or (control_id == self.LIST and notification == LBN_DBLCLK):
                self._confirm()
                return 0
            if control_id == self.CANCEL:
                self.close()
                return 0
            if control_id == self.LIST and notification == LBN_SELCHANGE:
                self._update_select()
                return 0
        if msg == WM_CLOSE:
            self.close()
            return 0
        if msg == WM_DESTROY:
            self._hwnd = self._list = self._select = None
            self._paths.clear()
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)
