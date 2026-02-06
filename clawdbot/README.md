# ClawdBot — Multi-Agent Docker System

A three-bot Docker system powered by Claude Opus 4.6 and Kimi K2.5, designed for deployment from Docker Desktop to Digital Ocean.

## Architecture

```
Nginx (reverse proxy, SSL, rate limiting)
  |
  ├── Orchestrator Gateway (intent routing, cross-agent coordination)
  │     ├── Personal Assistant  (Claude Opus 4.6 + Google Calendar)
  │     ├── Business Advisor    (Kimi K2.5 primary, Claude fallback)
  │     └── Code Generator      (Claude Opus 4.6 + sandbox execution)
  |
  ├── Redis 7 (Streams + Pub/Sub + Cache)
  └── PostgreSQL 17 + pgvector (State / Memory / RAG)
```

## Quick Start

```bash
# 1. Copy environment template
cp .env.example .env
# Edit .env with your credentials

# 2. Create secret files
mkdir -p secrets
echo "sk-ant-..." > secrets/anthropic_key.txt
echo "sk-..."     > secrets/moonshot_key.txt
echo "changeme"   > secrets/pg_password.txt
# Optional: copy Google credentials JSON
# cp ~/google_credentials.json secrets/google_credentials.json

# 3. Start the stack
docker compose up -d

# 4. Verify health
curl http://localhost:8000/health
curl http://localhost:8000/agents
```

## API Usage

```bash
# Auto-route to the best agent
curl -X POST http://localhost:80/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Schedule a meeting for tomorrow at 2pm", "agent": "auto"}'

# Target a specific agent
curl -X POST http://localhost:80/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Write a Python function to merge two sorted lists", "agent": "codegen"}'
```

## Agents

| Agent | Model | Purpose |
|-------|-------|---------|
| **Personal Assistant** | Claude Opus 4.6 | Calendar, scheduling, reminders, daily briefings |
| **Business Advisor** | Kimi K2.5 (Claude fallback) | Market research, strategic analysis, SWOT |
| **Code Generator** | Claude Opus 4.6 | Code generation, review, sandboxed execution |

## Deployment to Digital Ocean

```bash
# One-time droplet setup (run as root on a Docker 1-Click Droplet)
bash scripts/setup-droplet.sh

# Deploy (run from your local machine)
bash scripts/deploy.sh <droplet-ip>
```

## Project Structure

```
clawdbot/
├── docker-compose.yml          # Full stack definition
├── .env.example                # Environment template
├── agents/
│   ├── base/Dockerfile         # Shared base image pattern
│   ├── orchestrator/           # Gateway + intent router
│   ├── personal-assistant/     # Calendar + scheduling bot
│   ├── business-advisor/       # Research + analysis bot
│   ├── code-generator/         # Code gen + review bot
│   └── sandbox/                # Isolated code execution
├── shared/
│   └── messaging.py            # Redis Streams inter-agent comms
├── nginx/
│   ├── nginx.conf              # Reverse proxy config
│   └── certs/                  # SSL certificates
├── scripts/
│   ├── deploy.sh               # Digital Ocean deployment
│   └── setup-droplet.sh        # One-time server setup
└── secrets/                    # API keys (git-ignored)
```
