# Charmbracelet VHS tape template for a crisp 10-15s README demo GIF
# Install VHS: https://github.com/charmbracelet/vhs
# Run: vhs templates/blocks/demo.tape

Output docs/assets/demo.gif

Require <project-name>

Set Shell "bash"
Set FontSize 16
Set Width 1000
Set Height 560
Set Framerate 15
Set Padding 20
Set Theme "Catppuccin Mocha"
Set TypingSpeed 45ms

# Optional: hide setup steps before recording begins
Hide
Type "clear"
Enter
Sleep 300ms
Show

# 1. Show version / quick help
Type "<project-name> --version"
Enter
Sleep 1s

# 2. Run safe dry-run preflight
Type "<project-name> init --dry-run"
Enter
Sleep 2s

# 3. Execute main workflow and pause on final output
Type "<project-name> run --verify"
Enter
Sleep 3.5s
