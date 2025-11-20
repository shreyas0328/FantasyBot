#!/bin/bash
# Reload rosters script

echo "Clearing existing teams..."
curl -X POST http://127.0.0.1:5001/api/teams/clear

echo -e "\n\nLoading new rosters..."
python3 load_new_rosters.py

echo -e "\n\nDone! Teams reloaded."

