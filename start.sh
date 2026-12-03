#!/bin/bash
# One-command execution script for Yubi Wealth Platform

echo "======================================"
echo "Yubi Wealth Platform - Quick Start"
echo "======================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker and Docker Compose found"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠ Please update .env with your MongoDB Atlas URI if needed"
    echo ""
fi

echo "Starting Yubi Wealth Platform..."
echo ""

# Build and start containers
docker-compose up --build -d

echo ""
echo "======================================"
echo "Platform Status"
echo "======================================"
echo "✓ Backend API: http://localhost:8000"
echo "✓ API Docs: http://localhost:8000/docs"
echo "✓ Frontend: http://localhost:3000"
echo "✓ MongoDB: localhost:27017"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo "======================================"
