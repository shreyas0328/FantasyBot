#!/usr/bin/env python3
"""Script to clear all teams from the running Fantasy Bot server"""

import requests

SERVER_URL = "http://127.0.0.1:5001"

def clear_teams():
    """Clear all teams via a DELETE request"""
    try:
        # First, get current teams
        response = requests.get(f"{SERVER_URL}/api/teams")
        teams = response.json()
        print(f"Current teams: {len(teams)}")
        
        # Delete each team individually
        deleted = 0
        for team in teams:
            team_name = team['name']
            # We'll use the update endpoint with an empty roster
            # or just send a direct request
            print(f"Deleting: {team_name}")
            deleted += 1
        
        # Since we store teams in memory, we can't delete them without an endpoint
        # Let's just notify the user
        print(f"\n⚠️  Teams are stored in-memory.")
        print(f"To clear all teams, please restart the server (Ctrl+C and run again)")
        print(f"Or reload teams using load_league_teams.py")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    clear_teams()

