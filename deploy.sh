#!/usr/bin/env bash
# ==============================================================================
# CyberSecureGPT — Production Deployment & Automation Script
# Targets: Ubuntu 22.04 / 24.04 LTS (AWS EC2 / VPS)
# ==============================================================================

set -e

COLOR_GREEN="\033[0;32m"
COLOR_CYAN="\033[0;36m"
COLOR_YELLOW="\033[1;33m"
COLOR_RED="\033[0;31m"
COLOR_RESET="\033[0m"

echo -e "${COLOR_CYAN}"
echo "================================================================="
echo "        CYBERSECUREGPT — PRODUCTION DEPLOYMENT ENGINE            "
echo "================================================================="
echo -e "${COLOR_RESET}"

# 1. Check Docker & Compose installation
echo -e "${COLOR_YELLOW}[1/6] Verifying Docker environment...${COLOR_RESET}"
if ! command -v docker &> /dev/null; then
    echo -e "${COLOR_RED}[!] Docker is not installed. Installing Docker...${COLOR_RESET}"
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker "$USER"
    echo -e "${COLOR_GREEN}[✓] Docker installed. Please re-login or run 'newgrp docker' if needed.${COLOR_RESET}"
else
    echo -e "${COLOR_GREEN}[✓] Docker is ready: $(docker --version)${COLOR_RESET}"
fi

# 2. Check Environment file
echo -e "\n${COLOR_YELLOW}[2/6] Checking environment configuration...${COLOR_RESET}"
if [ ! -f ".env" ]; then
    echo -e "${COLOR_YELLOW}[i] .env not found. Creating from .env.example...${COLOR_RESET}"
    cp .env.example .env
    echo -e "${COLOR_GREEN}[✓] Created .env file. Update API keys if required.${COLOR_RESET}"
else
    echo -e "${COLOR_GREEN}[✓] Existing .env file found.${COLOR_RESET}"
fi

# 3. Create persistent directories
echo -e "\n${COLOR_YELLOW}[3/6] Setting up volume directories & permissions...${COLOR_RESET}"
mkdir -p data/chroma backend/reports backend/uploads nginx/ssl
chmod -R 755 data/ backend/reports backend/uploads

# 4. Build and start containers
echo -e "\n${COLOR_YELLOW}[4/6] Building & launching Docker Compose stack...${COLOR_RESET}"
docker compose build
docker compose up -d

# 5. Wait for Ollama service and pull Qwen 2.5 7B model
echo -e "\n${COLOR_YELLOW}[5/6] Initializing Ollama & pulling Qwen 2.5 7B model...${COLOR_RESET}"
echo "Waiting for Ollama service to become healthy..."
until docker exec cybersecuregpt_ollama ollama list &> /dev/null; do
    echo "Waiting for Ollama daemon to initialize..."
    sleep 3
done

echo "Pulling qwen2.5:7b model (this may take 2-5 minutes on first run)..."
docker exec -i cybersecuregpt_ollama ollama pull qwen2.5:7b

# 6. Verify Services & Print Summary
echo -e "\n${COLOR_YELLOW}[6/6] Verifying deployed services...${COLOR_RESET}"
docker compose ps

echo -e "\n${COLOR_GREEN}================================================================="
echo "       CYBERSECUREGPT DEPLOYMENT SUCCESSFULLY COMPLETED!        "
echo "=================================================================${COLOR_RESET}"
echo -e "Web Application:  ${COLOR_CYAN}http://localhost${COLOR_RESET} (or https://cybersecuregpt.com)"
echo -e "API Gateway:      ${COLOR_CYAN}http://localhost/docs${COLOR_RESET} (or https://api.cybersecuregpt.com/docs)"
echo -e "Backend Health:   ${COLOR_CYAN}http://localhost/api/chat/health${COLOR_RESET}"
echo -e "Ollama Model:     ${COLOR_CYAN}qwen2.5:7b (Active in Ollama Container)${COLOR_RESET}"
echo "================================================================="
