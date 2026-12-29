<!-- Optional Block: Supply-Chain Trust, Release Verification & Data Boundary -->
<!-- Replace <owner>/<repo>, <project-name>, and release artifact filenames before publishing. -->

## Security, Provenance & Data Boundary

> [!WARNING]
> **Official distribution channels only:** Download `<project-name>` exclusively from [GitHub Releases](https://github.com/<owner>/<repo>/releases) or our documented package managers. We never distribute binaries via third-party download portals or direct messages.

<details>
<summary><strong>Verify Release Checksums, GitHub Attestations &amp; Cosign Signatures</strong></summary>

### 1. SHA-256 Checksum Verification

```bash
curl -fsSLO https://github.com/<owner>/<repo>/releases/latest/download/SHA256SUMS
sha256sum --ignore-missing --check SHA256SUMS
```

### 2. GitHub Artifact Attestation (Pinned Repo &amp; Signer Workflow)

```bash
gh attestation verify <project-name>-linux-x86_64.tar.gz \
  --repo <owner>/<repo> \
  --signer-workflow <owner>/<repo>/.github/workflows/release.yml
```

### 3. Sigstore Cosign Verification

```bash
cosign verify-blob-attestation <project-name>-linux-x86_64.tar.gz \
  --bundle <project-name>-linux-x86_64.tar.gz.sigstore.json \
  --certificate-identity-regexp "^https://github\.com/<owner>/<repo>/\.github/workflows/release\.yml@" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com"
```

### Unsigned Binary Notice (macOS &amp; Windows)

If a prebuilt release is not yet notarized with a paid Apple/Microsoft certificate:

- **macOS Gatekeeper:** Verify the checksum above first, then remove the quarantine attribute with `xattr -d com.apple.quarantine /path/to/<project-name>`.
- **Windows SmartScreen:** Verify the checksum above first, then choose **More info → Run anyway** (or build from source).

</details>

### Data Boundary

| Capability / Flow | Leaves your machine? | Destination | Control |
| :--- | :---: | :--- | :--- |
| **Core CLI / Local Processing** | No | Local filesystem only | Offline by default |
| **Update &amp; Version Check** | Optional | `api.github.com` | Disable via `<PROJECT_NAME>_NO_UPDATE_CHECK=1` |
| **Telemetry / Analytics** | No | None | Zero telemetry collected (`DO_NOT_TRACK=1` honored) |
| **External API Integrations** | Opt-in only | User-configured endpoint | Explicit API key + `--dry-run` preview |
