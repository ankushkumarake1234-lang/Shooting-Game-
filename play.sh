#!/bin/bash

# 🔫 Shooting Game Launcher
# Simple script to run the game

echo "🚀 Starting Shooting Game..."
echo "================================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null
then
    echo "❌ Python 3 is not installed!"
    echo "Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found"

# Check if Pygame is installed
python3 -c "import pygame" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Pygame not found!"
    echo "Installing Pygame..."
    pip3 install pygame
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install Pygame"
        echo "Please run: pip3 install pygame"
        exit 1
    fi
fi

echo "✅ Pygame ready"
echo ""
echo "🎮 Launching game..."
echo "================================"
echo ""

# Run the game
python3 shooting_game.py

echo ""
echo "================================"
echo "Thanks for playing! 👋"
