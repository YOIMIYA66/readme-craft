<!-- Optional Block: One-Click Copy Prompts for AI Coding Agents (3 Safety Tiers) -->
<!-- Pick the tier that matches the privilege level of your tool. -->

## Tier A: Standard CLI / Library (User-Scoped, Reversible)

Use for normal packages installed via `brew`, `uv`, `pipx`, `npm`, or `cargo`.

```text
Inspect my workspace and OS, then install `<project-name>` from https://github.com/<owner>/<repo> using a user-scoped package manager (prefer `uv`, `pipx`, `brew`, or local project dependencies; avoid `sudo`).
Before running any command that writes files outside this repository, show me the exact command and wait for confirmation.
Verify the installation with `<project-name> --version` and `<project-name> --help`.
```

---

## Tier B: Elevated / System-Modifying Tools (Preflight + Confirmation Gate + Rollback)

Use when setup may touch system services, drivers, global `PATH`, firewalls, or privileged directories.

```text
Help me install and configure `<project-name>` from https://github.com/<owner>/<repo>.
Mandatory safety protocol:
1. READ-ONLY PREFLIGHT FIRST: Run only read-only checks (`uname -a`, `command -v <project-name>`, disk/permission checks) and summarize current state. Do not modify any files yet.
2. EXPLICIT CONFIRMATION GATE: Before running any elevated (`sudo`/Admin) or system-wide command, print:
   - Exact command(s) to execute
   - Every file, service, or PATH entry that will be modified
   - Exact rollback/uninstall command
   Then STOP and wait for my explicit approval.
3. VERIFY & REPORT: After approval and execution, run read-only verification (`<project-name> doctor --read-only`) and confirm rollback instructions still apply.
```

---

## Tier C: Collapsible Troubleshooting / Guide Assistant

Embed inside guide or runbook READMEs without cluttering the main flow.

<details>
<summary>🤖 Copy-paste prompt for your local AI troubleshooting assistant</summary>

```text
Read the troubleshooting runbook at https://github.com/<owner>/<repo> and diagnose my `<project-name>` setup step by step.
Rules:
- Start with read-only diagnostic commands only; never print secrets, tokens, or unrelated local files.
- Match any observed error code against the FAQ table before proposing changes.
- Ask for explicit confirmation before modifying configuration files, shell profiles, or system settings, and include a backup/rollback step.
```

</details>
