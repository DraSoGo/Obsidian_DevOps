# DevOps

> [!NOTE]
> Index of my DevOps study. Each topic is a page under this one and fills up with notes as the lectures progress. The order follows the KodeKloud DevOps learning path.

## Roadmap

### 01 · Learn the basics of DevOps, Networking and Application
- [Basic Knowledge](Basic_knowledge/index.md) — KodeKloud *DevOps Pre-Requisite Course*: Linux, networking, applications, Git, web servers, databases, TLS, YAML/JSON, lab setup

### 02 · Programming and Scripting
- **Shell Script** — *coming soon*
- **Python** — *coming soon*
- **Golang** — *coming soon*

### 03 · Version Control
- **Git** — *coming soon* (basics are in *Basic Knowledge → Source Control Management*)

### 04 · CI/CD
- **Jenkins** — *coming soon*
- **GitOps** — *coming soon*

### 05 · Containers
- *Docker* — *coming soon*

### 06 · Container Orchestration
- **Kubernetes** — *coming soon*
- **Helm** — *coming soon*
- **Istio** — *coming soon*

### 07 · Automation and 08 · Infrastructure as Code
- **Terraform** — *coming soon*

### 09 · Observability and Monitoring
- *coming soon*

### 10 · Career
- **PCA** — *coming soon*
- **Interview** — *coming soon*

## Progress

| **Topic** | **Status** | **Pages** |
| --- | --- | --- |
| Basic Knowledge | 🟢 In progress | 11 section pages + Home Server Runbook |
| Linux (deep dive) | ⚪ Not started | — |
| Shell Script | ⚪ Not started | — |
| Git | ⚪ Not started | — |
| Docker | ⚪ Not started | — |
| Kubernetes | ⚪ Not started | — |
| Helm | ⚪ Not started | — |
| Istio | ⚪ Not started | — |
| Jenkins | ⚪ Not started | — |
| GitOps | ⚪ Not started | — |
| Terraform | ⚪ Not started | — |
| Python | ⚪ Not started | — |
| Golang | ⚪ Not started | — |
| PCA | ⚪ Not started | — |
| Interview | ⚪ Not started | — |

## How to add a topic
1. Create the topic page in AFFiNE and link it from the roadmap above (a page link, not inside the table, so it shows in the sidebar).
1. Add the page to `affine-map.json` in the GitHub repo (doc id → file path, one folder per topic).
1. Update the Progress table (🟢 In progress / 🟡 Draft / ✅ Done).
1. Run `scripts/sync_from_affine.py --push` to mirror AFFiNE to GitHub; the website rebuilds automatically.
