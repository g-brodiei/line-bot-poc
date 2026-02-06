#!/bin/bash
# Start ngrok tunnel for LINE webhook testing
# Usage: ./scripts/dev-ngrok.sh

set -e

echo "Starting ngrok tunnel for LINE webhook..."
echo ""

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo "ERROR: ngrok is not installed!"
    echo ""
    echo "Install ngrok:"
    echo "  macOS:   brew install ngrok"
    echo "  Linux:   snap install ngrok"
    echo "  Or download from: https://ngrok.com/download"
    echo ""
    echo "After installing, authenticate:"
    echo "  ngrok config add-authtoken YOUR_AUTH_TOKEN"
    echo ""
    exit 1
fi

# Check if server is running on port 8001
if ! curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "WARNING: Server doesn't appear to be running on port 8001"
    echo "   Start the server first: ./scripts/dev-start.sh"
    echo ""
    read -p "Start ngrok anyway? (y/N) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "================================================================"
echo "LINE Webhook Configuration Instructions"
echo "================================================================"
echo ""
echo "After ngrok starts, copy the HTTPS URL and configure LINE:"
echo ""
echo "1. Go to LINE Developers Console:"
echo "   https://developers.line.biz/console/"
echo ""
echo "2. Select your channel > Messaging API tab"
echo ""
echo "3. Set Webhook URL to:"
echo "   https://YOUR_NGROK_URL/webhook"
echo ""
echo "4. Enable 'Use webhook'"
echo ""
echo "5. Click 'Verify' to test the connection"
echo ""
echo "================================================================"
echo ""
echo "Starting ngrok... (Press Ctrl+C to stop)"
echo ""

ngrok http 8001
