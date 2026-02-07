#!/bin/bash

# Flood Risk Alert System - Unix/Linux/Mac Startup Script

echo ""
echo "===================================="
echo "Flood Risk Alert System - Startup"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "[1/4] Checking Python installation..."
python3 --version

echo ""
echo "[2/4] Installing/Updating dependencies..."
echo ""
pip3 install -r requirements.txt

echo ""
echo "[3/4] Starting Flask server..."
echo ""

# Set Flask environment variables
export FLASK_APP=app.py
export FLASK_ENV=development

# Run Flask
python3 app.py

echo ""
echo "Server stopped."
