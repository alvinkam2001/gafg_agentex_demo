# Global Atlantic Financial Group - AgentEx Demo

This project brings up the following environment:

1. **scale-agentex** - AgentEx platform (submodule)
    - AgentEx backend API
    - AgentEx UI
    - Infrastructure (Temporal, Redis, MongoDB, PostgreSQL)
2. **gafg-test** - Global Atlantic Financial Advisor Agent
    - AI-powered assistant for Global Atlantic annuity and insurance products
    - Uses Llama 3.1 70B through AWS Bedrock
    - Multi-step pipeline: Intent Classification → Data Retrieval → Synthesis

All components are dockerized. Once running, browse to [http://localhost:3000](http://localhost:3000) to interact with the agent.

# Quick Start

## Prerequisites

- Docker or Podman installed
- Access to Scale GP (SGP) gateway for LLM access

## 1. Initialize Submodule

Initialize the scale-agentex submodule:

```bash
git submodule update --init --recursive
```

## 2. Configure Environment Variables

Create a `.env` file in the root directory with your Scale GP credentials:

```bash
SGP_API_KEY=your-api-key
SGP_BASE_URL=https://your-sgp-url
SGP_ACCOUNT_ID=your-account-id
```

## 3. Start the Environment

Run the following from the root directory:

```bash
docker-compose up --build
```

Or if using Podman:

```bash
podman compose up --build
```

This will start:
- AgentEx backend (port 5003)
- AgentEx UI (port 3000)
- Temporal UI (port 8080)
- gafg-test agent
- All supporting infrastructure

## 4. Access the Application

- **AgentEx UI**: http://localhost:3000
- **AgentEx API**: http://localhost:5003
- **Temporal UI**: http://localhost:8080

## Working with the Agent

Rebuild the agent container after code changes:

```bash
docker-compose stop gafg-test
docker-compose up -d --build gafg-test
```

To view agent logs:

```bash
docker logs gafg-test --tail 100 -f
```

# Troubleshooting

If you encounter issues:

1. Stop and remove all containers and volumes:
   ```bash
   docker compose down --volumes
   ```

2. Clean up Docker system (use with caution):
   ```bash
   docker system prune -a
   ```
   **Note**: This removes all stopped containers and unused images. Use only if you have no other important Docker projects.

3. Rebuild from scratch:
   ```bash
   docker-compose up --build
   ```

## Common Issues

- **Agent not showing in UI**: Check that the agent container is running with `docker ps`
- **Environment variables not loading**: Ensure `.env` file is in the root directory and properly formatted
- **Build failures**: Try clearing Docker cache with `docker builder prune`

# Setup

## Mac
- **Rancher Desktop** (recommended): `brew install --cask rancher`
- **Podman**: Follow [podman.io installation guide](https://podman.io/docs/installation)

## Windows
- **Rancher Desktop**: Follow [Windows installation guide](https://docs.rancherdesktop.io/getting-started/installation/#windows)
- **Podman**: Follow [podman.io installation guide](https://podman.io/docs/installation)

# Project Structure

```
.
├── gafg_test/              # Global Atlantic Financial Advisor agent
│   ├── project/
│   │   ├── acp.py         # Main agent implementation
│   │   └── tools.py       # Product database and lookup tools
│   └── Dockerfile
├── scale-agentex/          # AgentEx platform (submodule)
├── docker-compose.yaml     # Main compose file
└── .env                    # Environment variables (create this)
```
