#!/bin/bash

# PaperMonitorSite Development Startup Script
# This script starts the backend, frontend, and ngrok tunnel

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  PaperMonitorSite Development Startup${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo -e "${RED}❌ ngrok is not installed${NC}"
    echo -e "${YELLOW}Please install ngrok:${NC}"
    echo -e "  sudo snap install ngrok"
    echo -e "  OR"
    echo -e "  wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz"
    echo -e "  tar xvzf ngrok-v3-stable-linux-amd64.tgz"
    echo -e "  sudo mv ngrok /usr/local/bin/"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "$PROJECT_ROOT/.venv" ]; then
    echo -e "${RED}❌ Virtual environment not found${NC}"
    echo -e "${YELLOW}Please run: python3 -m venv .venv${NC}"
    exit 1
fi

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Shutting down services...${NC}"

    # Kill background processes
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        echo -e "${GREEN}✓ Backend stopped${NC}"
    fi

    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        echo -e "${GREEN}✓ Frontend stopped${NC}"
    fi

    if [ ! -z "$NGROK_PID" ]; then
        kill $NGROK_PID 2>/dev/null || true
        echo -e "${GREEN}✓ Ngrok stopped${NC}"
    fi

    echo -e "${BLUE}Goodbye!${NC}"
    exit 0
}

# Trap SIGINT and SIGTERM
trap cleanup SIGINT SIGTERM

# Step 1: Start Backend
echo -e "${YELLOW}[1/3] Starting Backend Server...${NC}"
cd "$BACKEND_DIR"
source "$PROJECT_ROOT/.venv/bin/activate"
python main.py > /tmp/papermonitor-backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

# Check if backend started successfully
if ps -p $BACKEND_PID > /dev/null; then
    echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"
    echo -e "  Log: /tmp/papermonitor-backend.log"
else
    echo -e "${RED}❌ Backend failed to start${NC}"
    echo -e "${YELLOW}Check log: tail -f /tmp/papermonitor-backend.log${NC}"
    exit 1
fi

# Step 2: Start Frontend
echo -e "\n${YELLOW}[2/3] Starting Frontend Server...${NC}"
cd "$FRONTEND_DIR"
npm run dev > /tmp/papermonitor-frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 3

# Check if frontend started successfully
if ps -p $FRONTEND_PID > /dev/null; then
    echo -e "${GREEN}✓ Frontend started (PID: $FRONTEND_PID)${NC}"
    echo -e "  Log: /tmp/papermonitor-frontend.log"
else
    echo -e "${RED}❌ Frontend failed to start${NC}"
    echo -e "${YELLOW}Check log: tail -f /tmp/papermonitor-frontend.log${NC}"
    cleanup
    exit 1
fi

# Step 3: Start Ngrok
echo -e "\n${YELLOW}[3/3] Starting Ngrok Tunnel...${NC}"
ngrok http 3000 > /tmp/papermonitor-ngrok.log 2>&1 &
NGROK_PID=$!
sleep 3

# Check if ngrok started successfully
if ps -p $NGROK_PID > /dev/null; then
    echo -e "${GREEN}✓ Ngrok started (PID: $NGROK_PID)${NC}"
else
    echo -e "${RED}❌ Ngrok failed to start${NC}"
    cleanup
    exit 1
fi

# Get ngrok URL
sleep 2
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"https://[^"]*' | grep -o 'https://[^"]*' | head -1)

# Update frontend .env with ngrok URL
if [ ! -z "$NGROK_URL" ]; then
    echo -e "${YELLOW}Updating frontend .env with ngrok URL...${NC}"
    cat > "$FRONTEND_DIR/.env.local" << EOF
VITE_TELEGRAM_BOT_USERNAME=hot123bb_bot
VITE_API_BASE_URL=$NGROK_URL
VITE_PUBLIC_URL=$NGROK_URL
EOF
    echo -e "${GREEN}✓ Frontend .env.local updated${NC}"

    # Restart frontend to pick up new env vars
    echo -e "${YELLOW}Restarting frontend to apply changes...${NC}"
    kill $FRONTEND_PID 2>/dev/null || true
    sleep 1
    cd "$FRONTEND_DIR"
    npm run dev > /tmp/papermonitor-frontend.log 2>&1 &
    FRONTEND_PID=$!
    sleep 3
    echo -e "${GREEN}✓ Frontend restarted${NC}"
fi

echo -e "\n${BLUE}========================================${NC}"
echo -e "${GREEN}✓ All services started successfully!${NC}"
echo -e "${BLUE}========================================${NC}\n"

echo -e "${YELLOW}Service URLs:${NC}"
echo -e "  Backend:  ${GREEN}http://localhost:8000${NC}"
echo -e "  Frontend: ${GREEN}http://localhost:3000${NC}"

if [ ! -z "$NGROK_URL" ]; then
    echo -e "  Public:   ${GREEN}$NGROK_URL${NC}"
    echo -e "\n${YELLOW}⚠️  IMPORTANT: Configure Telegram Bot${NC}"
    echo -e "1. Open Telegram and find ${BLUE}@BotFather${NC}"
    echo -e "2. Send: ${GREEN}/setdomain${NC}"
    echo -e "3. Select your bot: ${GREEN}@hot123bb_bot${NC}"
    echo -e "4. Enter domain: ${GREEN}$(echo $NGROK_URL | sed 's|https://||')${NC}"
    echo -e "\n${YELLOW}Then access your app at:${NC} ${GREEN}$NGROK_URL${NC}"
else
    echo -e "  ${RED}⚠️  Could not get ngrok URL${NC}"
    echo -e "  Check ngrok dashboard: ${BLUE}http://localhost:4040${NC}"
fi

echo -e "\n${YELLOW}Logs:${NC}"
echo -e "  Backend:  tail -f /tmp/papermonitor-backend.log"
echo -e "  Frontend: tail -f /tmp/papermonitor-frontend.log"
echo -e "  Ngrok:    tail -f /tmp/papermonitor-ngrok.log"

echo -e "\n${YELLOW}Press Ctrl+C to stop all services${NC}\n"

# Keep script running
while true; do
    sleep 1

    # Check if processes are still running
    if ! ps -p $BACKEND_PID > /dev/null; then
        echo -e "${RED}❌ Backend process died${NC}"
        cleanup
    fi

    if ! ps -p $FRONTEND_PID > /dev/null; then
        echo -e "${RED}❌ Frontend process died${NC}"
        cleanup
    fi

    if ! ps -p $NGROK_PID > /dev/null; then
        echo -e "${RED}❌ Ngrok process died${NC}"
        cleanup
    fi
done
