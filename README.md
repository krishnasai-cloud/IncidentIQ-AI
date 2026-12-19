# ⚡ IncidentIQ AI

### Self-Learning AI Incident Response Agent

**Every failure makes the system smarter.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Hindsight](https://img.shields.io/badge/Hindsight-Persistent_AI_Memory-00B8D9?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-AI_Reasoning-F55036?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)
![Plotly](https://img.shields.io/badge/Plotly-Analytics-636EFA?style=for-the-badge)

## 🚀 Overview

IncidentIQ AI is an intelligent, memory-powered incident response agent designed for DevOps engineers and Site Reliability Engineering teams.

Unlike traditional AI assistants that investigate incidents independently, IncidentIQ AI learns from previous successful and failed recovery actions using Hindsight's persistent memory capabilities.

It combines infrastructure evidence, historical experiences and AI reasoning to provide context-aware recovery recommendations with human approval.

## 🎯 Problem Statement

DevOps teams frequently encounter recurring infrastructure failures, database connection exhaustion, application crashes and service outages.

Traditional incident response systems face several challenges:

- Repeated investigation of similar incidents.
- Loss of operational knowledge.
- Repetition of unsuccessful recovery actions.
- Time-consuming root cause analysis.
- Limited utilization of historical incident data.

IncidentIQ AI addresses these challenges through persistent operational memory and experience-driven reasoning.

## ✨ Key Features

- Premium dark enterprise dashboard.
- AI-powered incident investigation.
- Root cause analysis and evidence-based reasoning.
- Persistent Hindsight Cloud memory.
- Learning from successful and failed recovery actions.
- Memory Explorer and recovery journal.
- AI with memory versus AI without memory comparison.
- Human-approved recovery recommendations.
- Incident history and post-mortem workflow.
- Realistic simulated infrastructure incidents.
- Interactive operational analytics.

## 🧠 Hindsight Memory Integration

### Retain

Stores recovery experiences, incident evidence, successful actions, failed actions and lessons learned in a persistent memory bank.

### Recall

Retrieves relevant historical experiences when a similar incident occurs.

### Reflect

Analyzes previous experiences to identify effective recovery strategies, unsuccessful approaches and preventive recommendations.

This creates an experience-driven learning cycle without retraining the underlying language model.

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Infrastructure Incident] --> B[Streamlit Dashboard]
    B --> C[Incident Investigation]
    C --> D[Hindsight Recall]
    D --> E[Groq AI Reasoning]
    C --> F[Standard AI Without Memory]
    E --> G[Root Cause Analysis]
    F --> H[Memory Comparison]
    G --> H
    G --> I[Human Approval]
    I --> J[Manual or Simulated Recovery]
    J --> K[Outcome Verification]
    K --> L[SQLite Storage]
    K --> M[Hindsight Retain]
    M --> N[Hindsight Reflect]
    N --> D
```

## 🔬 Demonstrated Use Case

### Incident 1: Checkout API Database Connection Saturation

A simulated infrastructure incident increased application replicas from 8 to 24, causing potential database connection demand to exceed available capacity.

**Failed recovery:**

Restarting Nginx did not resolve the simulated HTTP 503 errors.

**Successful recovery:**

Reducing the per-pod database connection pool from 12 to 6 lowered potential connection demand from 288 to 144.

Both recovery experiences were retained in Hindsight Cloud.

### Incident 2: Order API Database Connection Saturation

A similar simulated incident increased application replicas from 10 to 30.

IncidentIQ AI recalled previous recovery experiences and incorporated them into its investigation, identifying relevant connection capacity constraints and highlighting previously unsuccessful actions.

## ⚖️ AI Memory Comparison

| Standard AI | IncidentIQ AI |
|---|---|
| Uses current incident evidence | Uses evidence and historical experiences |
| No persistent operational memory | Hindsight-powered persistent memory |
| Cannot independently recall previous outcomes | Retrieves relevant successful and failed actions |
| General recovery recommendations | Experience-informed recommendations |
| No historical reflection | Reflects on previous recovery experiences |

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive dashboard |
| Hindsight Cloud | Persistent agent memory |
| Groq API | AI reasoning and investigation |
| GPT-OSS-120B | Language model |
| SQLite | Local incident and outcome storage |
| Plotly | Interactive visualizations |
| Band AI | Agent-assisted development |
| GitHub | Version control |

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/krishnasai-cloud/IncidentIQ-AI.git
cd IncidentIQ-AI
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file using `.env.example` as a reference.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_API_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=incidentiq
```

API credentials can be obtained from:

- Groq: https://console.groq.com/
- Hindsight: https://ui.hindsight.ai/

Never commit API keys to GitHub.

### 5. Run the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open:

http://127.0.0.1:8501

## 🔄 Agent Workflow

1. Create an infrastructure incident.
2. Retrieve relevant historical experiences.
3. Analyze incident evidence using Groq.
4. Generate root cause hypotheses and recovery recommendations.
5. Obtain human approval.
6. Perform manual or simulated recovery.
7. Record the recovery outcome.
8. Retain the experience in Hindsight.
9. Reflect on previous outcomes.
10. Apply historical knowledge to future investigations.

## 🔐 Security and Responsible AI

- API keys are stored in local environment variables.
- Recovery actions require human approval.
- Infrastructure commands are not executed automatically.
- Sensitive information should be removed before sending logs to cloud APIs.
- Simulated outcomes are distinguished from live infrastructure measurements.

## 📌 Current Status

Working hackathon prototype.

Real Groq reasoning and Hindsight Retain, Recall and Reflect operations have been demonstrated using simulated infrastructure incidents.

Incident closure and post-mortem workflows require additional end-to-end validation. The prototype is not intended for autonomous production infrastructure remediation.

## 🔮 Future Enhancements

- AWS CloudWatch integration.
- Kubernetes monitoring integration.
- Prometheus and Grafana connectivity.
- Real-time infrastructure alerts.
- Slack and Microsoft Teams notifications.
- Automated incident classification.
- Multi-agent incident collaboration.
- Production-grade access control.

## 🏆 Hackathon

Developed for the AI Agents That Learn Using Hindsight Hackathon.

Built using Hindsight Cloud, Groq and Band AI.

## Band AI development

IncidentIQ AI was built with assistance from the Band AI Desktop Developer agent running Codex. The development conversation records implementation of the SQLite storage, incident dashboard, recovery approval workflow, outcome journal, and Hindsight and Groq request code.

At the time of capture, the Band dashboard reported 84 messages, 24 tool calls, and zero reported errors. The Developer agent reported passing local unit tests. Live cloud integration was tested separately after API configuration.

### Developer agent
![Band AI Developer agent](screenshots/b1.webp)

### Development analytics
![Band AI usage metrics](screenshots/b3.webp)

### Implementation discussion
![Band AI development discussion](screenshots/b4.webp)

### Local implementation and testing report
![Band AI completion report](screenshots/b5.webp)

### Runtime capacity
![Codex runtime metrics](screenshots/b2.webp)

## 👨‍💻 Developer

**Krishnasai Allu**

B.Tech Artificial Intelligence Student

Interested in Agentic AI, Generative AI, Cloud Computing and DevOps.

GitHub: https://github.com/krishnasai-cloud

---

**IncidentIQ AI — Remember. Reason. Recover. Learn.**