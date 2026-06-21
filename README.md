<div align="center">

# 🎓 Flask Student Registry App

<img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/python/python-original.svg" width="40" height="40"/>
<img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/html5/html5-original.svg" width="40" height="40"/>
<img src="https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/gitlab/gitlab-original.svg" width="40" height="40"/>

**Simple Flask Student Registry App**

[Infrastructure Repo](https://gitlab.com/mirwanasikin-productions/aws-ec2-server.git) · [Kubernetes Manifest Repo](https://gitlab.com/mirwanasikin-productions/kubernetes-app)

</div>

> [!IMPORTANT]
> If you found this repository through my github, keep in mind this is just mirror repository. The main repository is on my [Gitlab](https://gitlab.com/mirwanasikin-productions/flask-registry-app). I'm also going to move my main repository to Gitlab since I'm moving to Gitlab CI now. So if you want to contribute please go to my Gitlab instead.

---

## 🗺️ Architecture Overview

This project is part of a 3-repository GitOps system:

```
┌──────────────────────────────────────────────────────────────┐
│                        Gitlab                                │
│                                                              │
│  ┌─────────────────┐      ┌──────────────────────────────┐   │
│  │ flask-registry- │ push │     kubernetes-app           │   │
│  │ app             │─────▶│  (this repo — GitOps source) │   │
│  │ (app source +   │image │                              │   │
│  │  CI pipeline)   │      └──────────────┬───────────────┘   │
│  └─────────────────┘                     │ ArgoCD polls      │
│                                          │                   │
│  ┌─────────────────┐                     │                   │
│  │ aws-ec2-server  │                     │                   │
│  │ (OpenTofu +     │                     │                   │
│  │  Ansible)       │                     │                   │
│  └────────┬────────┘                     │                   │
└───────────┼──────────────────────────────┼───────────────────┘
            │ provisions                   │ syncs
            ▼                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     AWS EC2 (k3s Cluster)                   │
│                                                             │
│  Control Plane ──┬── Worker Node 1 ──┬── Worker Node 2      │
│                  │                   │                      │
│             ┌────▼───────────────────▼─────┐                │
│             │   Namespace: registry-       │                │
│             │   mahasiswa                  │                │
│             │                              │                │
│             │  ┌─────────┐  ┌──────────┐   │                │
│             │  │ Nginx   │  │  Flask   │   │                │
│             │  │Frontend │─▶│ Backend  │   │                │
│             │  └────┬────┘  └────┬─────┘   │                │
│             │       │            │         │                │
│             │  ┌────▼────────────▼─────┐   │                │
│             │  │   PostgreSQL (StatefulSet)│                │
│             │  └───────────────────────┘   │                │
│             └──────────────────────────────┘                │
│                                                             │
│  ArgoCD (namespace: argocd) ◀── polls this repo             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Repository Tree

This repository Structure:

```yaml
.
├── backend
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend
│   ├── Dockerfile
│   ├── index.html
│   └── nginx.conf
├── LICENSE
└── README.md
```

> [!NOTE]
> Yes it's still simple and need to work more especially on the Backend

---

## 🧰 Tech Stack

| Layer    | Technology                   | Notes                                                      |
| -------- | ---------------------------- | ---------------------------------------------------------- |
| Frontend | HTML + CSS + JavaScript      | I'm using Vanilla JavaScript inside my Html for simplicity |
| Backend  | Python 3.13, Flask, Gunicorn | Lightweight, Customizable Backend                          |
| CI       | Gitlab CI, Pytest, Docker    | using Gitlab CI to Check using pyright and build the image |

---

## ⚙️ Prerequisites

Before using this container, make sure:

- [ ] You are pull it from my [Gitlab Registry](https://gitlab.com/mirwanasikin-productions/flask-registry-app/container_registry)
- [ ] Have kubernetes manifest.
- [ ] Cluster is running

---

## 🔗 Related Repositories

| Repository                                                                   | Role                                                                    |
| ---------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| [aws-ec2-server](https://gitlab.com/mirwanasikin-productions/aws-ec2-server) | Provisions the EC2 cluster with OpenTofu and configures it with Ansible |
| **flask-registry-app** This Repo                                             | Flask + Nginx app source code, CI pipeline pushes images to ghcr.io     |
| [kubernetes-app](https://gitlab.com/mirwanasikin-productions/kubernetes-app) | GitOps manifests, ArgoCD reads from here                                |

---
