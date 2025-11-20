#!/usr/bin/env python3
"""Set default lineups for all teams (first 7 players as active)"""

import requests

SERVER_URL = "http://127.0.0.1:5001"

def set_all_lineups():
    """Get all teams and set their default lineups"""
    print("Setting default lineups for all teams...\n")
    
    # Get all teams
    response = requests.get(f"{SERVER_URL}/api/teams")
    teams = response.json()
    
    success_count = 0
    
    for team in teams:
        team_name = team['name']
        players = [p['name'] for p in team['players']]
        
        # First 7 players as active lineup
        active_lineup = players[:7]
        
        try:
            # Set default lineup
            lineup_response = requests.put(
                f"{SERVER_URL}/api/teams/{team_name}",
                json={"default_lineup": active_lineup}
            )
            
            if lineup_response.status_code == 200:
                print(f"✅ {team_name}: {len(active_lineup)} active players")
                success_count += 1
            else:
                print(f"❌ {team_name}: Failed - {lineup_response.status_code} - {lineup_response.text}")
                
        except Exception as e:
            print(f"❌ {team_name}: Error - {e}")
    
    print(f"\n✅ Set lineups for {success_count}/{len(teams)} teams")

if __name__ == "__main__":
    set_all_lineups()

