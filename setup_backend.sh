#!/bin/bash

# Configuration
BACKEND_DIR="backend"
VENV_NAME="venv"
ENV_FILE=".env"
ENV_TEMPLATE=".env.template"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting TalentScout AI Backend Setup...${NC}"

# 1. Navigate to backend if script is run from project root
if [ -d "$BACKEND_DIR" ]; then
    cd "$BACKEND_DIR"
    echo -e "${GREEN}Moved to '$BACKEND_DIR' directory.${NC}"
elif [ ! -f "requirements.txt" ]; then
    echo -e "${RED}Error: Please run this script from the project root or backend directory.${NC}"
    exit 1
fi

# 2. Check/Create Virtual Environment
if [ ! -d "$VENV_NAME" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv "$VENV_NAME"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Failed to create virtual environment.${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}Virtual environment already exists.${NC}"
fi

# 3. Activate Virtual Environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source "$VENV_NAME/bin/activate"

# 4. Install Dependencies
echo -e "${YELLOW}Installing/Updating dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${RED}Failed to install dependencies.${NC}"
    exit 1
fi

# 5. Download Spacy Model
echo -e "${YELLOW}Checking/Downloading Spacy model 'en_core_web_lg'...${NC}"
python -m spacy download en_core_web_lg

# 6. Environment Setup
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp "$ENV_TEMPLATE" "$ENV_FILE"
    echo -e "${GREEN}.env file created. Please update it with your API keys!${NC}"
else
    echo -e "${GREEN}.env file already exists.Skipping creation.${NC}"
fi

# 7. Check for Keys before ingestion
if grep -q "OPENAI_API_KEY=$" "$ENV_FILE" && grep -q "GOOGLE_API_KEY=$" "$ENV_FILE"; then
    echo -e "${RED}Warning: API Keys seem to be empty in .env. RAG Ingestion might fail.${NC}"
    echo -e "${YELLOW}Please edit '$BACKEND_DIR/$ENV_FILE' and add your keys.${NC}"
else 
    # 8. RAG Ingestion
    echo -e "${YELLOW}Running RAG Ingestion...${NC}"
    python -m app.rag.ingest
fi

echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${YELLOW}To start the server run: cd backend && source venv/bin/activate && uvicorn app.main:app --reload${NC}"
