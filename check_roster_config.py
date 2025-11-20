#!/usr/bin/env python3
"""
Check and display the current roster configuration settings
"""

import sys
sys.path.insert(0, '.')

from fantasy_bot.web_app import ACTIVE_ROSTER_SIZE, MIN_ROSTER_SIZE, MAX_ROSTER_SIZE, GAMES_PER_WEEK

def main():
    print("=" * 60)
    print("FANTASY BOT - ROSTER CONFIGURATION")
    print("=" * 60)
    print()
    print(f"Active Roster Size:  {ACTIVE_ROSTER_SIZE} players")
    print(f"Min Roster Size:     {MIN_ROSTER_SIZE} players")
    print(f"Max Roster Size:     {MAX_ROSTER_SIZE} players")
    print(f"Games Per Week:      {GAMES_PER_WEEK}")
    print()
    print("=" * 60)
    print("ROSTER BREAKDOWN")
    print("=" * 60)
    print()
    print(f"• Active Players:    {ACTIVE_ROSTER_SIZE} (contribute to weekly stats)")
    print(f"• Bench Players:     {MIN_ROSTER_SIZE - ACTIVE_ROSTER_SIZE} minimum")
    print(f"• Max Bench:         {MAX_ROSTER_SIZE - ACTIVE_ROSTER_SIZE} maximum")
    print()
    print("=" * 60)
    print("WEEKLY STATS CALCULATION")
    print("=" * 60)
    print()
    print(f"Each player plays approximately {GAMES_PER_WEEK} games per week")
    print(f"With {ACTIVE_ROSTER_SIZE} active players:")
    print(f"  • Total weekly games = {ACTIVE_ROSTER_SIZE} × {GAMES_PER_WEEK} = {ACTIVE_ROSTER_SIZE * GAMES_PER_WEEK}")
    print()
    print("Example: A player averaging 20 PPG contributes:")
    print(f"  • Weekly Points = 20 × {GAMES_PER_WEEK} = {20 * GAMES_PER_WEEK} points/week")
    print()
    print("=" * 60)
    print("NOTES")
    print("=" * 60)
    print()
    print("• To change roster size, edit fantasy_bot/web_app.py")
    print("• See ROSTER_CONFIG.md for detailed instructions")
    print("• Restart the web app after making changes")
    print()

if __name__ == "__main__":
    main()

