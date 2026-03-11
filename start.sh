#!/bin/bash
echo "Installing Playwright browsers..."
playwright install chromium
echo "Starting server..."
gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --timeout 120 --log-level info
