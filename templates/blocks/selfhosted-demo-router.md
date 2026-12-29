<!-- Optional Block: Self-Hosted Live Demo, Deployment Topology Router & YAML Config Preview -->
<!-- Replace <owner>/<repo>, <project-name>, demo URL, and credentials before publishing. -->

## Live Demo & Deployment Guide

Try the hosted sandbox immediately at **[demo.<project-name>.dev](https://demo.<project-name>.dev)** (resets every 6 hours):

| Field | Demo Value |
| :--- | :--- |
| **Demo URL** | `https://demo.<project-name>.dev` |
| **Email** | `demo@<project-name>.dev` |
| **Password** | `demo-readonly` |

### Choose Your Deployment Topology

| Topology | Best For | Footprint | Entry Guide |
| :--- | :--- | :---: | :--- |
| **Solo (Single Node)** | Personal homelab, VPS, or Raspberry Pi | `<20 MB` RAM · 1 container | [Docker Compose Quickstart](docs/deploy-solo.md) |
| **Team (Self-Hosted HA)** | Multi-user orgs with SSO, PostgreSQL &amp; S3 | `<128 MB` RAM · Helm / Compose | [Production Cluster Guide](docs/deploy-team.md) |
| **Managed Cloud** | Zero-ops teams wanting automatic backups &amp; SLA | Managed | [Start on Cloud](https://<project-name>.dev/cloud) |

<details>
<summary><strong>Preview realistic <code>config.yml</code> (15-line starter)</strong></summary>

```yaml
server:
  host: 0.0.0.0
  port: 8080
  base_url: https://app.example.com

storage:
  driver: sqlite
  path: /data/state.db

auth:
  mode: local # local | oidc
  allow_signup: false

widgets:
  - type: status-monitor
    interval: 60s
    targets:
      - name: API Gateway
        url: https://api.example.com/health
```

</details>
