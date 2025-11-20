# Roster Configuration Guide

## Overview

The FantasyBot now supports configurable roster sizes. By default, rosters are configured to support **9 active players** (increased from 7).

## Current Configuration

### Roster Limits (in `fantasy_bot/web_app.py`)

```python
ACTIVE_ROSTER_SIZE = 9  # Number of active players
MIN_ROSTER_SIZE = 9     # Minimum total roster size
MAX_ROSTER_SIZE = 15    # Maximum total roster size
```

### What This Means

- **Active Roster**: 9 players whose stats count toward weekly matchups
- **Bench**: Additional players beyond the 9 active spots
- **Total Roster**: Can have 9-15 players total per team

## How to Change Roster Size

If you want to adjust the roster configuration, edit these constants in `fantasy_bot/web_app.py`:

### Example: Change to 10 Active Players

1. Open `fantasy_bot/web_app.py`
2. Find the roster configuration section (around line 32-36)
3. Update the values:

```python
ACTIVE_ROSTER_SIZE = 10  # Number of active players
MIN_ROSTER_SIZE = 10     # Minimum total roster size
MAX_ROSTER_SIZE = 16     # Maximum total roster size
```

4. Update `load_new_rosters.py` to match:
   - Update the comment on line 8
   - Update the `players[:9]` references to `players[:10]` on lines 116 and 121

## Impact of Changes

When you change the roster size:

1. **Matchup Calculations**: The system automatically adjusts weekly stat projections based on the new roster size
2. **Trade Analysis**: Trade value calculations scale with the roster size
3. **Team Creation**: Teams must have between `MIN_ROSTER_SIZE` and `MAX_ROSTER_SIZE` players
4. **Lineup Management**: All lineups must have exactly `ACTIVE_ROSTER_SIZE` players

## Weekly Stats Calculation

Weekly stats are calculated as:
```
Weekly Stat = (Per-Game Average) × (Games Per Week) × (# Active Players)
```

With 9 active players and 3.5 games per week, each player contributes approximately 3.5 games worth of stats to the weekly total.

## Notes

- **IR (Injured Reserve) players**: Can be on your roster but do NOT count toward the 9 active players
  - They don't contribute any stats
  - They're roster spots for injured players
  - Example: Team with 11 total players = 9 active + 2 IR (only 9 contribute stats)
- **Bench players**: Also don't contribute stats until moved to active lineup
- The system enforces unique players (no duplicates) in lineups
- When creating or loading teams, ensure all teams have at least `MIN_ROSTER_SIZE` eligible (non-IR) players

## Examples

### Current Setup (9 Active Players)
- 5 starting positions (PG, SG, SF, PF, C)
- 2 UTIL positions
- 2 additional active spots
- 2+ Bench positions (variable)
- 2 IR positions (don't count toward active roster)

### Alternative Setup (7 Active Players - Original)
- 5 starting positions (PG, SG, SF, PF, C)
- 2 UTIL positions
- 2+ Bench positions
- 2 IR positions

### Large Roster Setup (12 Active Players)
- 5 starting positions
- 7 UTIL/Bench positions
- Higher weekly stat totals
- More depth required

## Troubleshooting

**Error: "Team must have 9-15 players"**
- Ensure your team has enough players loaded
- Check that the FantasyPros CSV includes all players on your rosters

**Error: "Lineup must have exactly 9 players"**
- Verify that you're setting lineups with the correct number of active players
- Update existing lineups when changing roster size configuration

**Trade analysis seems off**
- Restart the web app after changing roster configuration
- Clear existing teams and reload with new settings

