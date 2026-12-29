<!-- Optional Block: Desktop Binary Direct-Download Table + OS Permission Preflight -->
<!-- Replace <owner>/<repo>, <project-name>, exact file sizes, and mirror URLs before publishing. -->

## Direct Downloads

| Platform | Architecture | Direct Download | Binary Size | Mirror |
| :--- | :--- | :--- | :---: | :---: |
| **macOS** | Apple Silicon (`arm64`) | [`<project-name>-macos-arm64.dmg`](https://github.com/<owner>/<repo>/releases/latest/download/<project-name>-macos-arm64.dmg) | `0.51 MB` | [Mirror](https://dl.<project-name>.dev/latest/<project-name>-macos-arm64.dmg) |
| **macOS** | Intel (`x86_64`) | [`<project-name>-macos-x64.dmg`](https://github.com/<owner>/<repo>/releases/latest/download/<project-name>-macos-x64.dmg) | `0.54 MB` | [Mirror](https://dl.<project-name>.dev/latest/<project-name>-macos-x64.dmg) |
| **Windows** | `x64` Installer | [`<project-name>-win-x64.exe`](https://github.com/<owner>/<repo>/releases/latest/download/<project-name>-win-x64.exe) | `0.62 MB` | [Mirror](https://dl.<project-name>.dev/latest/<project-name>-win-x64.exe) |
| **Windows** | `arm64` Portable | [`<project-name>-win-arm64.zip`](https://github.com/<owner>/<repo>/releases/latest/download/<project-name>-win-arm64.zip) | `0.58 MB` | [Mirror](https://dl.<project-name>.dev/latest/<project-name>-win-arm64.zip) |
| **Linux** | `x86_64` AppImage | [`<project-name>-linux-x64.AppImage`](https://github.com/<owner>/<repo>/releases/latest/download/<project-name>-linux-x64.AppImage) | `0.66 MB` | [Mirror](https://dl.<project-name>.dev/latest/<project-name>-linux-x64.AppImage) |

Every release publishes [`SHA256SUMS`](https://github.com/<owner>/<repo>/releases/latest/download/SHA256SUMS) and a detached [`SHA256SUMS.minisig`](https://github.com/<owner>/<repo>/releases/latest/download/SHA256SUMS.minisig) signature verified with `minisign -Vm SHA256SUMS -P <PUBLIC_KEY>`.

> [!IMPORTANT]
> **OS Permissions &amp; Conflicting Apps Preflight:**
> - **macOS:** Grant **Accessibility** and **Input Monitoring** under *System Settings → Privacy &amp; Security* so global hotkeys and window hooks work reliably.
> - **Conflicting utilities:** Pause or exclude overlapping hotkey managers (e.g., Karabiner-Elements, BetterTouchTool, or AutoHotkey scripts bound to the same shortcut) during first-run setup.
