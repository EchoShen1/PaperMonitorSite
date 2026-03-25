#!/bin/bash

# PaperMonitorSite Setup Script

echo "=========================================="
echo "PaperMonitorSite Setup"
echo "=========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env file with your credentials:"
    echo "   - TELEGRAM_BOT_TOKEN (get from @BotFather)"
    echo "   - LLM_API_KEY (OpenAI, Anthropic, etc.)"
    echo "   - JWT_SECRET_KEY (generate a random string)"
    echo ""
    read -p "Press Enter after editing .env file..."
else
    echo "✅ .env file already exists"
fi

echo ""
echo "=========================================="
echo "Backend Setup"
echo "=========================================="
echo ""

# Install Python dependencies
echo "Installing Python dependencies..."
cd backend
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Python dependencies installed"
else
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

# Initialize database
echo ""
echo "Initializing database..."
python init_db.py

if [ $? -eq 0 ]; then
    echo "✅ Database initialized"
else
    echo "❌ Failed to initialize database"
    exit 1
fi

cd ..

echo ""
echo "=========================================="
echo "Frontend Setup"
echo "=========================================="
echo ""

# Install Node dependencies
echo "Installing Node dependencies..."
cd frontend
npm install

if [ $? -eq 0 ]; then
    echo "✅ Node dependencies installed"
else
    echo "❌ Failed to install Node dependencies"
    exit 1
fi

cd ..

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "To run the application:"
echo ""
echo "Terminal 1 - Backend + Bot:"
echo "  cd backend"
echo "  python run_bot.py"
echo ""
echo "Terminal 2 - Frontend:"
echo "  cd frontend"
echo "  npm run dev"
echo ""
echo "Access:"
echo "  - Frontend: http://localhost:3000"
echo "  - API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/docs"
echo ""
echo "Telegram Bot: @TrenderLinkBot"
echo ""
