# simplecrosshair

Lightweight Windows crosshair overlay. System tray only, no main window, no extra dependencies.

Built with **Python + Win32 API (ctypes)** only.

![In-game crosshair](screenshots/ingame.png)

## Download

Download the latest **`simplecrosshair.exe`** from the [**Releases**](https://github.com/adelasia/simplecrosshair/releases/latest) page.

No install required, run the `.exe` and look for the tray icon.

## Features

- Transparent, click-through overlay (always on top)
- Hidden from Alt+Tab and the taskbar
- Game-only hotkey toggle (default: **F2**) and optional auto-show
- Customizable crosshair from the tray menu:
  - **Dot** — on/off, size, color
  - **Ring** — on/off, diameter, thickness, color
  - **Cross** — on/off, gap, thickness, length, color
- Settings saved to `%APPDATA%\simplecrosshair\config.json`
- Low CPU and memory usage (~0% CPU)

![Tray menu](screenshots/tray.png)

## Compatibility

Works on any application that's not fullscreen exclusive. You must use **windowed** or **borderless windowed** mode on your game. This is intentional, as rendering into a fullscreen might not be anti cheat compatible.

## Usage

1. Run `simplecrosshair.exe`
2. Find the green crosshair icon in the system tray
3. Right-click the tray icon and use **Choose .exe…** to open the scrollable list of running executables. Start the game first
4. Press **F2** (or your configured hotkey) while that game is in front to show or hide the crosshair

Check **Auto-show in selected game** to show the crosshair when the game gains focus and hide it when you switch away. F2 can hide it until you return to the game. With auto-show off, you can also toggle it manually from the tray using **Enabled**. Manual visibility is not saved between sessions.

### Start with Windows

To run simplecrosshair automatically when Windows starts:

Move `simplecrosshair.exe` into the Startup folder:

```
C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup
```

Paste that path into File Explorer's address bar, or press **Win + R**, type `shell:common startup`, and press Enter.

The app starts in the tray at sign-in. Auto-show controls only the crosshair and does not launch your game.

## Requirements

- Windows

## Run from source

```bash
git clone https://github.com/adelasia/simplecrosshair.git
cd simplecrosshair
python main.py
```

## Build executable

```bash
pip install pyinstaller
python -m PyInstaller --onefile --noconsole --name simplecrosshair --icon resources/icon.ico --add-data "resources/icon.ico;resources" main.py
```

Output: `dist/simplecrosshair.exe`

## Configuration

Settings are stored at:

```
%APPDATA%\simplecrosshair\config.json
```

Example:

```json
{
  "hotkey": "F2",
  "crosshair": {
    "dot": { "enabled": true, "size": 2, "color": "#00FF00" },
    "ring": { "enabled": false, "diameter": 20, "thickness": 2, "color": "#00FF00" },
    "cross": { "enabled": true, "gap": 6, "thickness": 2, "length": 18, "color": "#00FF00" }
  }
}
```

Use **Open config folder** in the tray menu to edit the file directly.

## Feedback

If you have bugs to report, please let me know by [opening an issue](https://github.com/adelasia/simplecrosshair/issues).

For suggestions, questions, or even just to say hey, feel free to [start a discussion](https://github.com/adelasia/simplecrosshair/discussions).

## License

MIT — see [LICENSE](LICENSE).
