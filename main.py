from __future__ import annotations

import os
import sys
from ctypes import byref, c_void_p
from typing import Any

from config import Config
from hotkeys import HotkeyManager
from overlay import OverlayWindow
from tray import TrayIcon
from win32 import (
    EVENT_SYSTEM_FOREGROUND,
    HWND_MESSAGE,
    MSG,
    WINEVENT_OUTOFCONTEXT,
    WINEVENTPROC,
    WM_DESTROY,
    WM_FOREGROUND_CHANGED,
    WM_HOTKEY,
    WM_TRAYICON,
    WNDCLASSW,
    WNDPROC,
    foreground_executable,
    get_module_handle,
    kernel32,
    user32,
)


class Application:
    CLASS_NAME = "simplecrosshairHost"

    def __init__(self) -> None:
        self.config = Config()
        self.overlay = OverlayWindow(self.config)
        self.hotkeys = HotkeyManager(self.config)
        self.tray = TrayIcon(self)
        self._hwnd: c_void_p | None = None
        self._wndproc: Any = None
        self._foreground_callback = WINEVENTPROC(self._foreground_changed)
        self._foreground_hook = None
        self._target_focused = False
        self._auto_hidden = False

    def run(self) -> int:
        self._create_host_window()
        hwnd = self._hwnd
        if hwnd is None:
            raise RuntimeError("Host window not created")
        self.tray.create(hwnd)
        self._foreground_hook = user32.SetWinEventHook(
            EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, None,
            self._foreground_callback, 0, 0, WINEVENT_OUTOFCONTEXT,
        )
        self._sync_foreground()

        message = MSG()
        while user32.GetMessageW(byref(message), None, 0, 0) > 0:
            if self.tray.handle_picker_key(message):
                continue
            user32.TranslateMessage(byref(message))
            user32.DispatchMessageW(byref(message))

        return int(message.wParam)

    def _create_host_window(self) -> None:
        wndproc = WNDPROC(self._window_proc)
        self._wndproc = wndproc

        wc = WNDCLASSW()
        wc.style = 0
        wc.lpfnWndProc = wndproc
        wc.hInstance = get_module_handle()
        wc.lpszClassName = self.CLASS_NAME

        if not user32.RegisterClassW(byref(wc)):
            if kernel32.GetLastError() != 1410:
                raise RuntimeError("Failed to register host window class")

        self._hwnd = user32.CreateWindowExW(
            0,
            self.CLASS_NAME,
            "simplecrosshair",
            0,
            0,
            0,
            0,
            0,
            HWND_MESSAGE,
            None,
            get_module_handle(),
            None,
        )
        if not self._hwnd:
            raise RuntimeError("Failed to create host window")

    def _window_proc(self, hwnd, msg, wparam, lparam) -> int:
        if msg == WM_FOREGROUND_CHANGED:
            self._sync_foreground()
            return 0
        if msg == WM_HOTKEY:
            self._sync_foreground()
            if self._target_focused and self.hotkeys.matches(int(wparam)):
                self.toggle_enabled()
            return 0
        if msg == WM_TRAYICON:
            self.tray.handle_message(int(lparam))
            return 0
        if msg == WM_DESTROY:
            self.shutdown()
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _foreground_changed(self, *_args) -> None:
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_FOREGROUND_CHANGED, 0, 0)

    def _sync_foreground(self) -> None:
        target = self.config.target_exe
        focused = bool(
            self._foreground_hook and target
            and os.path.normcase(os.path.normpath(target))
            == os.path.normcase(os.path.normpath(foreground_executable()))
        )
        if not focused:
            self.hotkeys.unregister()
            self._auto_hidden = False
        elif not self._target_focused:
            self.hotkeys.register(self._hwnd)
        self._target_focused = focused
        self._sync_overlay()

    def choose_executable(self, path: str) -> None:
        try:
            self.config.set_target_exe(path)
        except OSError as exc:
            user32.MessageBoxW(self._hwnd, str(exc), "SimpleCrosshair", 0x10)
            return
        self._auto_hidden = False
        self._sync_foreground()

    def toggle_auto_show(self) -> None:
        if not self.config.target_exe:
            return
        try:
            self.config.toggle_auto_show()
        except OSError as exc:
            user32.MessageBoxW(self._hwnd, str(exc), "SimpleCrosshair", 0x10)
            return
        self.config.enabled = False
        self._auto_hidden = False
        self._sync_foreground()

    def toggle_enabled(self) -> None:
        if self.config.auto_show:
            self._auto_hidden = not self._auto_hidden
        else:
            self.config.enabled = not self.config.enabled
        self._sync_overlay()

    def refresh_overlay(self) -> None:
        if self.overlay.visible:
            self.overlay.show()

    def exit_app(self) -> None:
        if self._hwnd:
            user32.DestroyWindow(self._hwnd)

    def _sync_overlay(self) -> None:
        visible = self.config.enabled
        if self.config.auto_show:
            visible = self._target_focused and not self._auto_hidden
        if visible and not self.overlay.visible:
            self.overlay.show()
        elif not visible and self.overlay.visible:
            self.overlay.hide()

    def shutdown(self) -> None:
        if self._foreground_hook:
            user32.UnhookWinEvent(self._foreground_hook)
            self._foreground_hook = None
        self.hotkeys.unregister()
        self.tray.destroy()
        self.overlay.destroy()


def main() -> None:
    app = Application()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
