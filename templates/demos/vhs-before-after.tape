# Before-vs-After Speed & Ergonomics VHS Tape
# Usage: vhs templates/demos/vhs-before-after.tape
# Ideal for high-speed CLIs (uv / atuin / ripgrep style) proving cold/warm latency wins.

Output docs/assets/before-after.gif

Require echo

Set Shell "bash"
Set Theme "Catppuccin Mocha"
Set WindowBar Colorful
Set BorderRadius 12
Set Margin 20
Set MarginFill "#0f172a"
Set FontFamily "JetBrains Mono"
Set FontSize 17
Set LineHeight 1.25
Set Width 980
Set Height 480
Set Framerate 20
Set TypingSpeed 40ms

Hide
Type "export PS1='\[\e[38;5;75m\]❯ \[\e[0m\]'"
Enter
Type "clear"
Enter
Show

Sleep 400ms

# --- Before: Legacy multi-step toolchain ---
Type "# Before: Legacy workflow (slow sequential resolution)"
Enter
Sleep 400ms
Type "time legacy-tool install --all"
Enter
Sleep 2600ms

# --- After: Single deterministic fast command ---
Type ""
Enter
Type "# After: <project-name> (parallel + content-addressed cache)"
Enter
Sleep 400ms
Type "time <project-name> sync --frozen"
Enter
Sleep 2400ms
