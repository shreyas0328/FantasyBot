#!/usr/bin/env python3
"""
Run the FantasyBot web application
"""
from fantasy_bot.web_app import run_app

if __name__ == '__main__':
    print("Starting FantasyBot Web Application...")
    print("Open your browser to http://127.0.0.1:5001")
    print("Press Ctrl+C to stop the server")
    run_app(host='127.0.0.1', port=5001, debug=True)

