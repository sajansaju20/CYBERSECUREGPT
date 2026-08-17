# CyberSecureGPT — Production Deployment & Architecture Guide

> **Learn. Investigate. Defend.**
> AI-Native Cybersecurity Assistant & Investigation Platform.

---

## 🏛️ Architecture Overview

```text
                                 INTERNET
                                    │
                       ┌────────────┴────────────┐
                       ▼                         ▼
            https://cybersecuregpt.com    https://api.cybersecuregpt.com
                       │                         │
                       └────────────┬────────────┘
                                    ▼
                             NGINX (80 / 443)
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
          Next.js Frontend (3000)         FastAPI Backend (8000)
                                                    │
                               ┌────────────────────┼─────────────────┐
                               ▼                    ▼                 ▼
                        Ollama (11434)      ChromaDB (/data)    MongoDB (27017)
                               │
                               ▼
                          Qwen 2.5 7B
```

---

## 🚀 Quick Start: Local Full-Stack Docker

### 1. Configure Environment
```bash
cp .env.example .env
```

### 2. Build & Launch Containers
```bash
docker compose build
docker compose up -d
```

### 3. Pull Qwen 2.5 7B Model into Ollama
```bash
docker exec -it cybersecuregpt_ollama ollama pull qwen2.5:7b
```

### 4. Verify Services
* **Frontend**: [http://localhost](http://localhost)
* **Backend Health**: [http://localhost/api/chat/health](http://localhost/api/chat/health)
* **API Documentation**: [http://localhost/docs](http://localhost/docs)

---

## ☁️ Production AWS EC2 Deployment

### 1. Recommended EC2 Instance Types

| Deployment Tier | EC2 Instance | vCPU / RAM | GPU | Expected Inference Speed |
|---|---|---|---|---|
| **GPU (Recommended)** | `g4dn.xlarge` | 4 vCPUs / 16 GB | NVIDIA T4 (16 GB) | **~40–60 tokens/sec** |
| **High Performance GPU** | `g5.xlarge` | 4 vCPUs / 16 GB | NVIDIA A10G (24 GB) | **~60–90 tokens/sec** |
| **CPU Only (Budget)** | `c6i.2xlarge` | 8 vCPUs / 16 GB | None (CPU only) | **~8–14 tokens/sec** |

* **Storage**: 60 GB+ EBS `gp3` (for Docker images, OS, and Qwen 2.5 7B weights).
* **OS**: Ubuntu 24.04 LTS (x86_64).

### 2. AWS Security Group Rules

| Type | Port | Source | Description |
|---|---|---|---|
| **SSH** | `22` | `Your IP / Admin CIDR` | Secure administrative access |
| **HTTP** | `80` | `0.0.0.0/0` | Public Web & Certbot validation |
| **HTTPS** | `443` | `0.0.0.0/0` | Encrypted Web & API traffic |

> **IMPORTANT**: Ports `8000` (FastAPI), `11434` (Ollama), and `27017` (MongoDB) are strictly internal to the Docker network and must **NOT** be opened in AWS Security Groups.

### 3. Production Deployment Commands on EC2

```bash
# 1. Update & Install Docker
sudo apt update && sudo apt upgrade -y
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# 2. Clone Repository
git clone <YOUR_GITHUB_REPO_URL> CyberSecureGPT
cd CyberSecureGPT

# 3. Create Production .env
cp .env.example .env
nano .env

# 4. Build & Start Containers
docker compose build
docker compose up -d

# 5. Download Qwen 2.5 7B Model (Stored in persistent Docker volume)
docker exec -it cybersecuregpt_ollama ollama pull qwen2.5:7b

# 6. Verify Model
docker exec -it cybersecuregpt_ollama ollama list
```

---

## 🔒 Automated HTTPS Setup (Let's Encrypt / Certbot)

```bash
# 1. Install Certbot
sudo apt install -y certbot

# 2. Obtain SSL Certificates for both domains
sudo certbot certonly --standalone -d cybersecuregpt.com -d www.cybersecuregpt.com -d api.cybersecuregpt.com

# 3. Mount certificates into Nginx (in /etc/letsencrypt/live/...) and reload Nginx
```

---

## 🛡️ Cybersecurity Modules & Endpoints

* **Chat Operations & SSE Streaming**: `POST /api/chat/stream`
* **SOC Blind Spot Analyzer**: `POST /api/cyber/blindspot`
* **SOC Auto-Patcher**: `POST /api/cyber/autopatch`
* **Threat Intelligence Feeds**: `POST /api/threat/cve`, `POST /api/threat/ip`, `POST /api/threat/hash`
* **APK Static Analysis**: `POST /api/apk/scan`
* **RAG Knowledge Base**: `POST /api/rag/index`, `GET /api/rag/documents`
* **Health Probes**: `GET /health`, `GET /api/chat/health`
