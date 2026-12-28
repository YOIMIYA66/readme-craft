# Micro-Feature VHS Tape (5-second single-command GIF, target < 400 KB)
# Usage: vhs templates/demos/vhs-micro-feature.tape
# Designed for inline feature tables and 2-column or 3-column command showcases.

Output docs/assets/cmd-feature.gif

Require echo

Set Shell "bash"
Set Theme "Catppuccin Mocha"
Set WindowBar Colorful
Set BorderRadius 10
Set Margin 16
Set MarginFill "#0f172a"
Set FontFamily "JetBrains Mono"
Set FontSize 16
Set LineHeight 1.2
Set Width 760
Set Height 360
Set Framerate 15
Set TypingSpeed 40ms

Hide
Type "export PS1='\[\e[38;5;75m\]❯ \[\e[0m\]'"
Enter
Type "clear"
Enter
Show

Sleep 350ms
Type "<project-name> watch --filter changed"
Enter
Sleep 3200ms
