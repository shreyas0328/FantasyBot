#!/usr/bin/env python3
"""
ESPN Fantasy Basketball Roster Scraper
Scrapes team rosters from ESPN Fantasy Basketball league
"""

import requests
import json
from typing import Dict, List, Optional

# ESPN API Configuration
LEAGUE_ID = "641307327"
SEASON_YEAR = 2025  # Current season year


def get_espn_cookies() -> Dict[str, str]:
    """
    Get ESPN cookies for authentication.
    
    To get your cookies:
    1. Go to https://fantasy.espn.com/basketball/
    2. Log in to your account
    3. Open browser DevTools (F12)
    4. Go to Application/Storage > Cookies
    5. Find 'espn_s2' and 'SWID' values
    6. Paste them below
    
    Returns:
        Dictionary with espn_s2 and SWID cookies
    """
    # TODO: Replace these with your actual cookie values
    cookies = {
        'espn_s2': 'YOUR_ESPN_S2_COOKIE_HERE',
        'SWID': 'YOUR_SWID_COOKIE_HERE'
    }
    return cookies


def scrape_espn_rosters(
    league_id: str = LEAGUE_ID,
    season: int = SEASON_YEAR,
    cookies: Optional[Dict[str, str]] = None
) -> Dict[str, Dict[str, List[str]]]:
    """
    Scrape rosters from ESPN Fantasy Basketball
    
    Args:
        league_id: ESPN league ID
        season: Season year (e.g., 2025)
        cookies: Authentication cookies (espn_s2 and SWID)
    
    Returns:
        Dictionary mapping team names to roster data with 'active' and 'ir' lists
    """
    if cookies is None:
        cookies = get_espn_cookies()
    
    # ESPN Fantasy API endpoint
    url = f"https://fantasy.espn.com/apis/v3/games/fba/seasons/{season}/segments/0/leagues/{league_id}"
    
    # Parameters to get full roster data
    params = {
        'view': ['mTeam', 'mRoster', 'mSettings']
    }
    
    print(f"Fetching roster data from ESPN League {league_id}...")
    
    try:
        response = requests.get(
            url,
            params=params,
            cookies=cookies,
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        response.raise_for_status()
        
        data = response.json()
        
        # Parse teams and rosters
        teams_dict = {}
        
        # Get player map
        if 'players' in data:
            player_map = {}
            for player_entry in data.get('players', []):
                player_data = player_entry.get('player', {})
                player_id = player_data.get('id')
                player_name = player_data.get('fullName', 'Unknown Player')
                player_map[player_id] = player_name
        
        # Process each team
        for team_data in data.get('teams', []):
            team_id = team_data.get('id')
            team_abbrev = team_data.get('abbrev', f'Team{team_id}')
            
            # Try to get team name or location + nickname
            location = team_data.get('location', '')
            nickname = team_data.get('nickname', '')
            team_name = f"{location} {nickname}".strip() if location or nickname else team_abbrev
            
            # Get roster entries
            roster_entries = team_data.get('roster', {}).get('entries', [])
            
            active_players = []
            ir_players = []
            
            for entry in roster_entries:
                player_data = entry.get('playerPoolEntry', {}).get('player', {})
                player_name = player_data.get('fullName', 'Unknown')
                
                # Check if player is on IR (lineup slot ID 13 is typically IR in ESPN)
                lineup_slot_id = entry.get('lineupSlotId', 0)
                # IR slots are typically 13+ in ESPN Fantasy Basketball
                is_ir = lineup_slot_id >= 13
                
                if is_ir:
                    ir_players.append(player_name)
                else:
                    active_players.append(player_name)
            
            teams_dict[team_name] = {
                'active': active_players,
                'ir': ir_players
            }
            
            print(f"✓ {team_name}: {len(active_players)} active, {len(ir_players)} IR")
        
        return teams_dict
    
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            print("\n❌ Authentication failed!")
            print("Please update your ESPN cookies in the script.")
            print("See get_espn_cookies() function for instructions.")
        else:
            print(f"\n❌ HTTP Error: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Error scraping ESPN data: {e}")
        raise


def format_for_load_script(teams_dict: Dict[str, Dict[str, List[str]]]) -> str:
    """
    Format scraped roster data for load_new_rosters.py
    
    Args:
        teams_dict: Dictionary of team rosters
    
    Returns:
        Formatted Python code string
    """
    output = 'teams = {\n'
    
    for team_name, roster in teams_dict.items():
        output += f'    "{team_name}": {{\n'
        output += f'        "active": [\n'
        
        # Format active players (9 per line for readability)
        active_players = roster['active']
        for i in range(0, len(active_players), 3):
            chunk = active_players[i:i+3]
            players_str = ', '.join(f'"{p}"' for p in chunk)
            output += f'            {players_str}'
            if i + 3 < len(active_players):
                output += ','
            output += '\n'
        
        output += f'        ],\n'
        output += f'        "ir": {roster["ir"]}\n'
        output += f'    }},\n'
    
    output += '}\n'
    return output


def main():
    """Main function to scrape and display rosters"""
    print("ESPN Fantasy Basketball Roster Scraper")
    print("=" * 50)
    print()
    
    # Check if cookies are configured
    cookies = get_espn_cookies()
    if cookies.get('espn_s2') == 'YOUR_ESPN_S2_COOKIE_HERE':
        print("⚠️  WARNING: ESPN cookies not configured!")
        print()
        print("To scrape rosters, you need to:")
        print("1. Open https://fantasy.espn.com/basketball/ in your browser")
        print("2. Log in to your account")
        print("3. Open DevTools (F12) > Application/Storage > Cookies")
        print("4. Copy the values for 'espn_s2' and 'SWID'")
        print("5. Paste them into the get_espn_cookies() function in this script")
        print()
        print("Attempting to scrape without authentication (may fail)...")
        print()
        cookies = {}
    
    try:
        # Scrape rosters
        teams_dict = scrape_espn_rosters(
            league_id=LEAGUE_ID,
            season=SEASON_YEAR,
            cookies=cookies if cookies else None
        )
        
        print()
        print("=" * 50)
        print("SUCCESS! Rosters scraped successfully.")
        print("=" * 50)
        print()
        
        # Generate formatted output
        formatted_output = format_for_load_script(teams_dict)
        
        # Save to file
        output_file = "espn_rosters_scraped.py"
        with open(output_file, 'w') as f:
            f.write("# Scraped from ESPN Fantasy Basketball\n")
            f.write(f"# League ID: {LEAGUE_ID}\n")
            f.write(f"# Season: {SEASON_YEAR}\n\n")
            f.write(formatted_output)
        
        print(f"✅ Rosters saved to: {output_file}")
        print()
        print("Copy the 'teams' dictionary from that file into load_new_rosters.py")
        print()
        
        # Display summary
        print("Team Summary:")
        for team_name, roster in sorted(teams_dict.items()):
            active_count = len(roster['active'])
            ir_count = len(roster['ir'])
            total = active_count + ir_count
            ir_info = f" + {ir_count} IR" if ir_count > 0 else ""
            print(f"  • {team_name}: {active_count} active{ir_info} (total: {total})")
        
    except Exception as e:
        print(f"\n❌ Failed to scrape rosters: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())

