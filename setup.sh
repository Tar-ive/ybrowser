#!/bin/bash
# YC AutoApply Demo Setup Script

echo "🚀 Setting up YC AutoApply Demo..."
echo "=================================="

# Check Python version
python_version=$(python3 --version 2>/dev/null)
if [ $? -ne 0 ]; then
    echo "❌ Python 3 not found. Please install Python 3.8+."
    exit 1
fi
echo "✅ Found: $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing requirements..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env from template..."
    cp .env.example .env
    echo "📝 Please edit .env with your credentials"
else
    echo "✅ Found existing .env file"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your credentials:"
echo "   - YC_USERNAME: Your Y Combinator account email"
echo "   - YC_PW: Your Y Combinator password"
echo "   - BROWSER_USE_API_KEY: Your Browser Use API key"
echo ""
echo "2. Run the demo:"
echo "   source venv/bin/activate"
echo "   python demo.py"
echo ""