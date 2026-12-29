<!-- Optional Block: Cross-Platform Package Manager Install + Repology Packaging Badge -->
<!-- Replace {{PKG}}, <owner>/<repo>, and <project-name> before publishing. -->

## Cross-Platform Installation

```bash
# macOS / Linux (Homebrew)
brew install <project-name>

# Windows (WinGet)
winget install --id <owner>.<project-name> -e

# Windows (Scoop)
scoop install <project-name>

# Rust prebuilt binary (cargo-binstall)
cargo binstall <project-name>

# Arch Linux (AUR via paru)
paru -S <project-name>

# Nix (flakes)
nix profile install github:<owner>/<repo>
```

<details>
<summary><strong>Signed APT repository, Flatpak, and Nix Home Manager</strong></summary>

```bash
# Debian / Ubuntu (signed APT repository)
curl -fsSL https://packages.<project-name>.dev/gpg.key | sudo gpg --dearmor -o /usr/share/keyrings/<project-name>.gpg
echo "deb [signed-by=/usr/share/keyrings/<project-name>.gpg] https://packages.<project-name>.dev/apt stable main" \
  | sudo tee /etc/apt/sources.list.d/<project-name>.list
sudo apt-get update && sudo apt-get install -y <project-name>

# Linux Desktop (Flatpak)
flatpak install flathub dev.<owner>.<project-name>
```

```nix
# Nix Home Manager (home.nix)
{ pkgs, ... }: {
  home.packages = [ pkgs.<project-name> ];
}
```

</details>

> [!NOTE]
> **Distro binary-name caveat:** Some Linux distributions rename binaries that collide with existing system packages (for example, `bat` → `batcat` or `fd` → `fdfind` on Debian/Ubuntu). Check `which <project-name>` or create a user shell alias if your distro uses a prefixed command name.

<a href="https://repology.org/project/{{PKG}}/versions">
  <img src="https://repology.org/badge/vertical-allrepos/{{PKG}}.svg?columns=3&exclude_unsupported=1" alt="Packaging status for {{PKG}}" />
</a>
