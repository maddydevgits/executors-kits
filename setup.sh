#!/bin/bash

# Fridge Tracker Setup Script
# This script helps set up the Flask application

echo "🧊 Fridge Tracker Setup Script"
echo "================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3 first."
    exit 1
fi

echo "✅ pip3 found: $(pip3 --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing requirements..."
pip install -r requirements.txt

# Create database
echo "🗄️  Creating database..."
python -c "
from app import app, db
with app.app_context():
    db.create_all()
    print('Database created successfully!')
"

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Start the application: python app.py"
echo "3. Open your browser and go to http://localhost:5000"
echo "4. Create an account and start adding items to your fridge!"
echo ""
echo "🔧 For ESP32 integration:"
echo "1. Update the WiFi credentials in esp32_examples/fridge_tracker_esp32.ino"
echo "2. Update the server IP address in the ESP32 code"
echo "3. Upload the code to your ESP32"
echo "4. Connect your sensors (HX711, RFID reader, LCD)"
echo ""
echo "🧪 To run tests: python test_app.py"
