#!/bin/bash

# HomeHub Setup Script
# Run this to set up the development environment

set -e

echo "🏠 HomeHub Setup"
echo "================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

echo "✓ Python found: $(python3 --version)"

# Check Node
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed"
    exit 1
fi

echo "✓ Node.js found: $(node --version)"
echo ""

# Backend setup
echo "📦 Setting up backend..."
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Seed database
echo "Seeding database..."
python3 -m app.seed

# Generate VAPID keys for push notifications
echo "Generating VAPID keys..."
python3 -m app.generate_vapid

echo "✓ Backend setup complete"
echo ""

# Frontend setup
echo "📦 Setting up frontend..."
cd ../frontend

# Install dependencies
echo "Installing Node dependencies..."
npm install

echo "✓ Frontend setup complete"
echo ""

cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start development:"
echo ""
echo "  Terminal 1 (Backend):"
echo "    cd backend"
echo "    source venv/bin/activate"
echo "    uvicorn app.main:app --reload --port 8000"
echo ""
echo "  Terminal 2 (Frontend):"
echo "    cd frontend"
echo "    npm run dev"
echo ""
echo "Then open: http://localhost:5173"
echo ""
echo "Default credentials:"
echo "  Username: parent1 or parent2"
echo "  Password: homehub123"
echo ""
