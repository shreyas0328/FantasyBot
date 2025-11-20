# IR (Injured Reserve) System

## Overview
Teams can have up to 11 total roster spots:
- **9 Active Players**: Contribute to stats (7 starters + 2 bench)
- **2 IR Slots**: Injured Reserve players who DON'T contribute to stats

## How It Works

### Roster Structure
- **Total Roster**: 9-11 players
  - Minimum: 9 players (all active)
  - Maximum: 11 players (9 active + 2 IR)

### Active vs IR
- **Active Players (9)**: 
  - PG, SG, SF, PF, C positions + 2 UTIL spots + 2 Bench
  - Their stats count for weekly matchups
  - Loaded into the "lineup"
  
- **IR Players (0-2)**:
  - Part of the team roster
  - Their stats DO NOT count
  - Not included in the active lineup

### In the Code
1. `load_new_rosters.py`:
   - Defines rosters as `{"active": [...], "ir": [...]}`
   - Creates team with ALL players (active + IR)
   - Sets lineup to ONLY active players

2. `fantasy_bot/web_app.py`:
   - `ACTIVE_ROSTER_SIZE = 9`: Players contributing to stats
   - `MIN_ROSTER_SIZE = 9`: Minimum roster (all active)
   - `MAX_ROSTER_SIZE = 11`: Maximum roster (9 active + 2 IR)
   - `DailyLineup`: Only uses active players from lineup
   - `get_clean_lineup()`: Returns exactly 9 active player names

### Important Notes
- When calculating matchup probabilities, only the 9 active players' stats are used
- IR players are visible in the roster but don't affect team performance
- Teams can have fewer than 2 IR players (0-2 IR spots used)
- When an IR player recovers, they must be moved to an active spot and another player moved to bench/IR or dropped

### Example Team
```python
"Aaron's Astounding Team": {
    "active": [
        "CJ McCollum", "Norman Powell", "Andrew Wiggins", 
        "Julius Randle", "Domantas Sabonis", "Jabari Smith Jr.", 
        "De'Aaron Fox", "Nikola Jokic", "Jusuf Nurkic"
    ],  # 9 players - contribute to stats
    "ir": ["Jalen Brunson", "Grayson Allen"]  # 2 IR - don't contribute
}
# Total: 11 players on roster, only 9 active for stats
```

## Trade Analyzer
When analyzing trades:
- Only active players (not IR) are considered in stat calculations
- If a trade involves an IR player, they won't contribute to the receiving team's stats until moved to an active spot
- The analyzer shows win probability changes for BOTH teams

