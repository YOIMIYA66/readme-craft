<!-- Template: guide-runbook (English) | Best for setup playbooks, migration guides, and troubleshooting runbooks -->
<!-- Replace <owner>/<repo>, <project-name>, and placeholder paths before publishing. -->

<p align="right">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

# <guide-title>: Setup & Troubleshooting Runbook

## Problem Statement

Describe the exact symptom, environment constraint, or migration task this runbook resolves (for example: *"Installing and verifying `<tool>` on restricted corporate or dual-stack networks without breaking existing system packages"*).

## Quick Option Comparison

| Method | Best When | Privilege Needed | Reversible? | Recommended |
| :--- | :--- | :--- | :--- | :--- |
| **Method A: User-Scoped Package** | Standard workstation with package manager | User-level only | Yes (`uninstall`) | **Yes (Default)** |
| **Method B: Offline Archive** | Air-gapped or proxy-restricted host | User-level only | Yes (delete dir) | Fallback |
| **Method C: System Service** | Shared server requiring background daemon | Elevated (`sudo` / Admin) | Requires service stop | Only if required |

> [!IMPORTANT]
> **Safety & Scope Notice**
> - Always inspect commands and run the read-only preflight check before modifying shell profiles, system PATH, or service definitions.
> - Do **not** run elevated (`sudo` / Administrator) commands unless Method C is explicitly required for your host.
> - Back up existing configuration files before overwriting them.

## Decision & Troubleshooting Flowchart

<!-- Dual-theme Archify flowchart helping users pick the right method or isolate failures -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/flowchart-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/flowchart-light.svg" />
  <img src="docs/assets/flowchart-light.svg" width="100%" alt="<guide-title> decision and troubleshooting flowchart" />
</picture>

## Step-by-Step Methods

### Method A: User-Scoped Install (Recommended)

1. **Preflight check (read-only):**

   ```bash
   command -v <tool> || echo "not installed"
   <package-manager> --version
   ```

2. **Install into user scope:**

   ```bash
   <package-manager> install <package-name>
   ```

3. **Configure environment (if binary is not on `PATH`):**

   ```bash
   export PATH="$HOME/.local/bin:$PATH"
   ```

### Method B: Offline / Fallback Archive

1. **Download and verify checksum:**

   ```bash
   curl -fsSLO https://github.com/<owner>/<repo>/releases/download/vX.Y.Z/<archive>.tar.gz
   curl -fsSLO https://github.com/<owner>/<repo>/releases/download/vX.Y.Z/SHA256SUMS
   sha256sum -c SHA256SUMS --ignore-missing
   ```

2. **Extract into user bin directory:**

   ```bash
   mkdir -p "$HOME/.local/bin"
   tar -xzf <archive>.tar.gz -C "$HOME/.local/bin"
   ```

## Verification & Updates

Run these commands after any install or upgrade to confirm healthy state:

```bash
# 1. Confirm resolved binary path and version
which <tool> && <tool> --version

# 2. Run built-in self-check (read-only)
<tool> doctor --read-only
```

To upgrade later using Method A:

```bash
<package-manager> upgrade <package-name>
```

## FAQ & Error Codes

| Code / Symptom | Likely Cause | Fix |
| :--- | :--- | :--- |
| `E_NOT_FOUND` / `command not found` | User bin directory missing from `PATH` | Add `$HOME/.local/bin` to shell profile and open a new terminal |
| `E_TLS_HANDSHAKE` / Timeout | Corporate proxy or expired CA bundle | Set `HTTPS_PROXY` / `SSL_CERT_FILE` or use Method B |
| `E_PERMISSION_DENIED` | Previous global install owned by `root` | Remove stale global binary or install strictly under `$HOME` |

## Local AI Assistant Prompt

<details>
<summary>Copy-paste safety-first prompt for a local AI coding assistant</summary>

```text
Follow the runbook in https://github.com/<owner>/<repo> to help me set up `<tool>`.
Strict rules:
1. Start with read-only diagnostics (`uname -a`, `which <tool>`, package manager availability) and summarize what you found.
2. Recommend the lowest-privilege option (prefer Method A user-scoped install over elevated/system changes).
3. Before running ANY command that installs packages, edits shell profiles, or changes system configuration, show me the exact command, target path, and rollback step, and wait for my explicit confirmation.
4. Never print or exfiltrate tokens, environment secrets, or unrelated local files.
5. Finish by running the Verification commands and reporting the exact output.
```

</details>

## Verification Reference & Disclaimer

- **Tested baseline**: Verified on macOS (arm64), Ubuntu 24.04 (x86_64), and Windows 11 (`pwsh`) against release `vX.Y.Z`.
- **Disclaimer**: Commands are provided as-is; always review scripts and checksums before execution in production environments.
