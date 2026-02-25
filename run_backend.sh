#!/bin/bash

# Configuration
BACKEND_DIR="backend"
VENV_NAME="venv"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check if file exists in current directory first, or try to cd into backend
if [ -d "$BACKEND_DIR" ]; then
    cd "$BACKEND_DIR"
fi

if [ ! -d "$VENV_NAME" ]; then
    echo -e "${RED}Virtual environment not found! Please run setup_backend.sh first.${NC}"
    exit 1
fi

echo -e "${GREEN}Starting TalentScout AI Backend...${NC}"
source "$VENV_NAME/bin/activate"

# Start Uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
