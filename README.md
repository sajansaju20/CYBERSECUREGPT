🛡️ CyberSecureGPT

Learn. Investigate. Defend.
Your AI Cybersecurity Mentor & Investigation Assistant.

CyberSecureGPT is an AI-powered cybersecurity platform that combines Traditional NLP, Local LLMs, RAG, specialized cybersecurity agents, threat intelligence, APK analysis, and real-time streaming into a unified security assistant.

The platform is designed for cybersecurity students, learners, CTF participants, SOC analysts, and security practitioners who need an intelligent assistant for learning, investigation, analysis, and security operations.

🚀 Features
🤖 AI Cybersecurity Chat

Interactive cybersecurity assistant powered by a local Qwen 2.5:7B model through Ollama.

Supports:

Cybersecurity questions
Concept explanations
Security recommendations
Investigation guidance
Concise and detailed responses
Real-time streaming responses
🔍 Blind Spot Analyzer

Analyzes security information to identify potential weaknesses and overlooked risks.

Can work with:

Security logs
Configurations
Scan results
Security observations
Incident information
🛠️ SOC Auto-Patcher

AI-assisted vulnerability analysis and remediation.

Provides:

Vulnerability identification
Severity analysis
Vulnerability explanation
Secure coding recommendations
Suggested patches

The system does not execute submitted code.

📱 APK Investigator

Security analysis workflow for Android applications.

Designed to integrate with:

MobSF
JADX
Android reverse-engineering tools
AI-assisted security summarization

The system can help identify suspicious behavior, permissions, components, and potential security risks.

🌐 Threat Intelligence Hub

CyberSecureGPT is designed to integrate with multiple threat intelligence sources:

NVD
CISA KEV
MITRE ATT&CK
AbuseIPDB
VirusTotal
Shodan

The platform can correlate security information and provide AI-assisted explanations.

External threat-intelligence providers are optional and depend on their availability/configuration.

🚩 CTF Mentor

A dedicated assistant for Capture-the-Flag challenges.

Supports investigation guidance for areas such as:

Web exploitation
Cryptography
Digital forensics
Reverse engineering
Binary exploitation
OSINT
Encoding and decoding

CyberSecureGPT focuses on explaining the investigation process rather than inventing flags.

🐧 Linux Security Assistant

Provides guidance for cybersecurity-related Linux commands and workflows.

Examples include:

File investigation
Network analysis
Process investigation
Permission analysis
Log investigation
Security troubleshooting

User-provided commands are treated as information and are not automatically executed.

📚 RAG Knowledge Base

CyberSecureGPT includes a Retrieval-Augmented Generation (RAG) pipeline using ChromaDB.

Supported knowledge sources include:

PDF
Markdown
TXT
Cybersecurity documentation
Research material
User-provided security documents

Pipeline:

Document
   ↓
Text Extraction
   ↓
Chunking
   ↓
Local Embeddings
   ↓
ChromaDB
   ↓
Semantic Retrieval
   ↓
Context Builder
   ↓
Qwen 2.5:7B
   ↓
Grounded Answer

The system preserves document metadata for source-aware responses.

🧠 AI Architecture

CyberSecureGPT uses a layered architecture rather than sending every request directly to an LLM.

User
 │
 ▼
Next.js Frontend
 │
 ▼
FastAPI Backend
 │
 ▼
Traditional NLP
 │
 ├── spaCy
 ├── NLTK
 ├── Regex
 └── scikit-learn
 │
 ▼
Intent Classification
 │
 ▼
Agent Router
 │
 ├── General Agent
 ├── CTF Agent
 ├── APK Agent
 ├── Threat Intelligence Agent
 ├── Blind Spot Agent
 ├── Auto-Patch Agent
 └── Security Agent
 │
 ├───────────────┐
 ▼               ▼
RAG          Security Tools
 │               │
 ▼               ▼
ChromaDB      Analysis
 │
 └───────┬───────┘
         ▼
     LLMManager
         │
         ▼
      Ollama
         │
         ▼
   Qwen 2.5:7B
         │
         ▼
      SSE Stream
         │
         ▼
    Next.js Chat UI
⚡ Real-Time Streaming

The platform uses Server-Sent Events (SSE) for real-time AI responses.

User Message
     ↓
FastAPI
     ↓
Agent
     ↓
Ollama
     ↓
Generated Token
     ↓
SSE
     ↓
Frontend
     ↓
Displayed Immediately

This allows users to see the response progressively rather than waiting for the entire answer.

🧩 Technology Stack
Frontend
Next.js
React
TypeScript
Tailwind CSS
Lucide React
React Markdown
Remark GFM
Server-Sent Events
Backend
Python
FastAPI
Pydantic
Uvicorn
NLP
spaCy
NLTK
Regex
scikit-learn
LLM
Ollama
Qwen 2.5:7B
RAG
ChromaDB
Local embeddings
Document loaders
Semantic retrieval
Database
MongoDB
Cybersecurity
NVD
CISA KEV
MITRE ATT&CK
AbuseIPDB
VirusTotal
Shodan
MobSF
JADX
Deployment
Docker
Docker Compose
Nginx
AWS EC2
📁 Project Structure
CyberSecureGPT/

│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── public/
│   ├── package.json
│   ├── next.config.ts
│   └── Dockerfile
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── core/
│   │   ├── llm/
│   │   ├── nlp/
│   │   ├── rag/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── security/
│   │   ├── threat_intel/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── nginx/
│   └── nginx.conf
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
💻 Local Development
Prerequisites

Install:

Node.js
Python
Ollama
Git
MongoDB
ChromaDB

For the local LLM:

ollama pull qwen2.5:7b

Verify:

ollama list
▶️ Run Backend

Navigate to the backend:

cd backend

Create/activate your virtual environment:

Windows
python -m venv .venv
.\.venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Start FastAPI:

uvicorn app.main:app --reload

Backend:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs
▶️ Run Frontend

Open another terminal:

cd frontend

Install dependencies:

npm install

Start Next.js:

npm run dev

Frontend:

http://localhost:3000
🔗 Local Architecture
Browser
   │
   ▼
localhost:3000
   │
   ▼
Next.js
   │
   ▼
127.0.0.1:8000
   │
   ▼
FastAPI
   │
   ▼
Ollama :11434
   │
   ▼
Qwen 2.5:7B
🔐 Environment Variables

Create a .env file based on .env.example.

Example:

APP_ENV=development
APP_NAME=CyberSecureGPT
APP_VERSION=2.0.0


FRONTEND_URL=http://localhost:3000


OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:7b


MONGO_URI=mongodb://localhost:27017
MONGO_DB=cybersecuregpt


CHROMA_HOST=localhost
CHROMA_PORT=8000

Never commit .env or credentials to GitHub.

🐳 Docker Deployment

CyberSecureGPT is designed for containerized deployment.

Build:

docker compose build

Start:

docker compose up -d

Check services:

docker compose ps

View logs:

docker compose logs -f

Expected architecture:

                    Internet
                       │
                       ▼
                    Nginx
                 ┌─────┴─────┐
                 ▼           ▼
             Next.js      FastAPI
                 │           │
                 │     ┌─────┼──────┐
                 │     ▼     ▼      ▼
                 │  Ollama Chroma MongoDB
                 │     │
                 │     ▼
                 │ Qwen 2.5:7B
                 │
                 └──── SSE/API ────┘
☁️ Production Deployment

The project can be deployed on an AWS EC2 server.

Production architecture:

                🌐 Internet
                     │
                     ▼
              AWS EC2 Instance
                     │
                     ▼
                  Nginx
                ┌────┴────┐
                ▼         ▼
            Next.js    FastAPI
                         │
              ┌──────────┼──────────┐
              ▼          ▼          ▼
           Ollama     ChromaDB    MongoDB
              │
              ▼
         Qwen 2.5:7B

Initially, the application can be accessed through the EC2 public IP.

A custom domain and HTTPS can be configured later.

🔒 Security Considerations

CyberSecureGPT follows a local-first architecture for its core AI functionality.

Security considerations include:

No mandatory cloud LLM API key
Local Ollama inference
Input validation
File upload validation
Path traversal protection
No automatic execution of uploaded binaries
No arbitrary command execution
Restricted database access
Nginx as the public gateway
HTTPS for production
Environment-based configuration
Secrets excluded from Git
Structured backend error handling

Cybersecurity analysis should only be performed on systems and resources for which the user has authorization.

🎯 Target Users

CyberSecureGPT is designed for:

Cybersecurity students
CSE students
Cybersecurity learners
CTF participants
SOC analysts
Security researchers
Developers
Security professionals
🌟 What Makes CyberSecureGPT Different?

Traditional cybersecurity chatbots primarily provide text responses.

CyberSecureGPT combines:

AI
+
Traditional NLP
+
Specialized Agents
+
RAG
+
Threat Intelligence
+
Security Tools
+
APK Analysis
+
CTF Guidance
+
Local LLM
+
Real-Time Streaming

This transforms the system from a simple chatbot into a cybersecurity investigation and learning platform.

🗺️ Future Enhancements

Planned improvements include:

Advanced SOC automation
Real-time threat feeds
MITRE ATT&CK visualization
Automated incident timelines
Enhanced APK behavioral analysis
More cybersecurity agents
Advanced RAG reranking
Multi-model local inference
User authentication and role-based access
Production monitoring
GPU-accelerated LLM inference
Advanced security analytics
📜 Project Status

Current Status: Active Development

CyberSecureGPT's frontend, backend architecture, local LLM integration, cybersecurity agents, RAG pipeline, and deployment architecture are being developed incrementally and validated before production deployment.

👨‍💻 Development Philosophy

CyberSecureGPT follows a modular architecture where each major capability is independently maintainable.

Core
 ↓
NLP
 ↓
LLM
 ↓
Agents
 ↓
Security Tools
 ↓
RAG
 ↓
FastAPI
 ↓
Frontend
 ↓
Docker
 ↓
Cloud Deployment

This allows individual components to be improved without rewriting the entire platform.

📄 License

Add the project's chosen license here before publishing the repository publicly.

CyberSecureGPT

Learn. Investigate. Defend.

Your AI Cybersecurity Mentor & Investigation Assistant.

DEVELOPED BY

SAJAN S

BE.CSE CYBER-SECURITY

