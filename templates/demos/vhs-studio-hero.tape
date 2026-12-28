# Studio Hero VHS Tape (3-Act Narrative Flow)
# Usage: vhs templates/demos/vhs-studio-hero.tape
# Replace <project-name> with your binary name and adjust Sleep timings to match real output.

Output docs/assets/demo.gif

Require echo

Set Shell "bash"
Set Theme "Catppuccin Mocha"
Set WindowBar Colorful
Set BorderRadius 12
Set Margin 24
Set MarginFill "#0f172a"
Set FontFamily "JetBrains Mono"
Set FontSize 18
Set LineHeight 1.25
Set Width 1040
Set Height 540
Set Framerate 24
Set TypingSpeed 45ms

# Quietly prepare a clean prompt before recording starts
Hide
Type "export PS1='\[\e[38;5;75m\]❯ \[\e[0m\]'"
Enter
Type "clear"
Enter
Show

Sleep 500ms

# --- Act 1: Zero-config workspace preflight ---
Type "# 1. Inspect workspace safely with --dry-run"
Enter
Sleep 400ms
Type "<project-name> init --dry-run"
Enter
Sleep 1800ms

# --- Act 2: Deterministic execution ---
Type "# 2. Execute pipeline and generate artifacts"
Enter
Sleep 400ms
Type "<project-name> run --verify"
Enter
Sleep 2200ms

# --- Act 3: Structured status & ready-to-ship check ---
Type "# 3. Confirm reproducible output"
Enter
Sleep 400ms
Type "<project-name> status --format compact"
Enter
Sleep 2500ms
