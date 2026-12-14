# Introduction

> [!NOTE]
> The DevOps Pre-Requisite Course is a crash course in the fundamentals (Linux, networking, Git, applications, web servers, databases, data formats) that the bigger DevOps and cloud tools assume you already know.

## Introduction

### Why a prerequisite course

Beginners often jump straight into Docker, Kubernetes, Ansible, Terraform, or a cloud platform and get stuck on basics nobody explained. Typical gaps:
- Local or cloud lab environment, and how to set it up
- Moving from Windows to the Linux command line
- IP addresses, ports, and routing when connecting VMs
- Building, packaging, and deploying Java, Node.js, or Python applications
- Troubleshooting web servers, application servers, and databases
- Reading and writing JSON, YAML, and JSONPath

### Course format
- Short video lectures followed by hands-on labs that open in the browser; no infrastructure to provision.
- Hints are available inside labs, and a community forum helps when stuck.

### My lab

The commands I use to run my own home server farm (Docker VM, Proxmox, TrueNAS, Tailscale) are collected in *Home Server Runbook*. That page stays in AFFiNE only and is not published to GitHub.

## Curriculum

The course prepares for KodeKloud's *Fundamentals of DevOps* course. Topics, in order:

| **Topic** | **What it covers** |
| --- | --- |
| Linux basics | CLI commands, the vi editor, package management, services |
| Lab environment | Building your own persistent lab with VirtualBox (and Vagrant); fixing VM networking problems |
| Linux networking | Interfaces, IP addresses, routing, gateways, DNS; VM without Internet, VMs that cannot reach each other |
| Source code management | Git: clone/pull, modify, commit, push |
| Applications | Python, Node.js, and Java from an operations view: install runtimes, fetch code, build, run |
| Web servers | Apache HTTPD, NGINX, Tengine, Gunicorn, PM2; choosing IPs and ports; SSL/TLS |
| Databases | SQL vs NoSQL; installing and administering MySQL and MongoDB; basic user privileges |
| Multi-tier deployment | A LAMP-style stack: front end, web server, database server |
| Data formats | JSON, YAML, JSONPath, as used by Ansible, Docker, and Kubernetes |

Examples of the level of detail expected:

``` bash
# Install and start MySQL on an RPM-based system
sudo yum install mysql-server
sudo systemctl start mysqld
sudo systemctl status mysqld
```

``` sql
GRANT SELECT, UPDATE ON school.persons TO 'john'@'%';
```

## DevOps Tools

The DevOps tool landscape makes more sense as a story: each tool appears when an application outgrows the previous setup.

### From laptop to server
- An app running on a laptop (`http://localhost:8080`) is only available while the laptop is on, so it must move to an always-on server or cloud VM.
- The server needs the same runtime and library versions as development.
- **Build**: turn source code into something runnable (compile, package, bundle dependencies).
- **Deploy**: copy that artifact to the target server and run it.

### The toolchain

| **Problem** | **Category** | **Common tools** |
| --- | --- | --- |
| Several developers change the same code | Version control and hosting | Git, GitHub, GitLab, Bitbucket |
| Manual builds and deployments are slow and error-prone | CI/CD | Jenkins, GitHub Actions, GitLab CI/CD |
| Servers differ in runtimes and libraries | Containers | Docker |
| Many containers across many machines | Orchestration | Kubernetes |
| Creating servers and networks by hand in a console | Infrastructure as Code | Terraform |
| Configuring the OS inside each server | Configuration management | Ansible |
| Not knowing whether the system is healthy | Monitoring and observability | Prometheus, Grafana |

### How they fit together
1. Developers push code to a Git repository (`git pull`, `git add`, `git commit`, `git push`).
1. A CI pipeline pulls the code, builds artifacts and Docker images, runs tests, and pushes images to a registry.
1. Images are tested in staging, then Kubernetes deploys approved images to production. Kubernetes keeps the desired number of containers running, restarts failed ones, and scales with demand.
1. Terraform provisions the VMs, networks, load balancers, and storage underneath; Ansible playbooks (YAML) configure packages, files, and services inside the machines.
1. Prometheus scrapes metrics and stores time series; Grafana visualises them. That feedback drives the next round of changes.

This is the DevOps infinity loop: code, build, test, release, deploy, operate, monitor, feedback.

``` bash
docker build -t myapp:latest .
docker run -p 8080:8080 myapp:latest
```

### Adopt tools gradually
- Start with Git and a basic CI pipeline that builds and tests.
- Add containers when environments drift.
- Add Kubernetes only when there are many containers to schedule and scale.
- Use Terraform to make provisioning reproducible and reviewable.
- Use Ansible for configuration inside VMs.
- Instrument applications early so monitoring has useful data.

## Conclusion

### What to learn next

After the prerequisites, KodeKloud suggests this path:
1. **Linux Basics** course for deeper Linux practice.
1. **Docker for Absolute Beginners** for containers.
1. **Kubernetes for Beginners**, then the **CKA** or **CKAD** certification courses.
1. **Red Hat OpenShift** after Kubernetes (CKAD).
1. **Ansible for Absolute Beginners** for automation, even without scripting experience.

Hands-on practice in realistic, job-like tasks is the best way to consolidate these skills.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Introduction/Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Introduction/Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Introduction/Curriculum](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Introduction/Curriculum)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Introduction/DevOps-Tools](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Introduction/DevOps-Tools)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Conclusion/Conclusion](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Conclusion/Conclusion)
