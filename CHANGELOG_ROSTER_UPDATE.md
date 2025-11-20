# Roster Size Update - Changelog

**Date:** November 14, 2025  
**Version:** Roster Update v2.0

## Summary

Updated FantasyBot to support configurable roster sizes, increasing the default active roster from 7 to 9 players.

## Changes Made

### 1. Core Configuration (`fantasy_bot/web_app.py`)

#### Added Configuration Constants
```python
ACTIVE_ROSTER_SIZE = 9  # Number of active players (was hardcoded 7)
MIN_ROSTER_SIZE = 9     # Minimum total roster size (was 7)
MAX_ROSTER_SIZE = 15    # Maximum total roster size (was 11)
```

#### Modified Components

**DailyLineup Class:**
- Added `roster_size` parameter to constructor
- Now accepts configurable roster size instead of hardcoded 7
- Updated error messages to use dynamic roster size

**Team Creation API (`/api/teams`):**
- Updated validation to use `MIN_ROSTER_SIZE` and `MAX_ROSTER_SIZE`
- Changed from 7-11 players to 9-15 players

**Lineup Management API (`/api/teams/<team_name>`):**
- Updated to require `ACTIVE_ROSTER_SIZE` players (9 instead of 7)
- Dynamic validation based on configuration

**Matchup Calculations:**
- Updated default lineup selection to use first `ACTIVE_ROSTER_SIZE` players
- All lineup slicing operations now use `ACTIVE_ROSTER_SIZE`

**Trade Analysis:**
- Updated weekly stats calculations to scale with `ACTIVE_ROSTER_SIZE`
- Fixed per-player stat calculations to use dynamic roster size
- Updated `evaluate_trade` and `evaluate_trade_quick` functions

**Helper Functions:**
- `get_clean_lineup()`: Now returns exactly `ACTIVE_ROSTER_SIZE` players
- `calculate_weekly_matchup_probability()`: Uses dynamic roster size
- All hardcoded `[:7]` slices replaced with `[:ACTIVE_ROSTER_SIZE]`

### 2. Roster Loading Script (`load_new_rosters.py`)

**Updates:**
- Changed comment from "7 active" to "9 active"
- Updated default lineup from `players[:7]` to `players[:9]`
- Updated success message to show correct active player count
- Updated loading message from "7-11 players" to "9-15 players"

### 3. Documentation

**New Files:**
- `ROSTER_CONFIG.md`: Comprehensive guide on roster configuration
- `check_roster_config.py`: Utility script to check current settings
- `CHANGELOG_ROSTER_UPDATE.md`: This file

**Updated Files:**
- `README.md`: Added roster configuration section

## Impact on Existing Features

### Weekly Stats Calculation
- Formula remains: `Weekly Stat = PPG × Games Per Week × Active Players`
- With 9 active players: More total weekly production per team
- Example: A player averaging 20 PPG contributes 70 points per week (20 × 3.5 games)

### Trade Analysis
- Trade values automatically scale with roster size
- Percentage-based improvements remain consistent
- Larger rosters = individual players have slightly less impact

### Matchup Probabilities
- Monte Carlo simulations adjust for larger rosters
- Variance calculations remain the same per player
- More players = potentially smoother team performance curves

## Migration Guide

### For Existing Leagues

If you were using the old 7-player system:

1. **Backup your data** (if using a persistent database)
2. **Update team rosters** to include at least 9 players
3. **Reload teams** using `load_new_rosters.py`
4. **Verify configuration** with `python3 check_roster_config.py`

### For New Leagues

Simply follow the standard setup procedure - the new 9-player system is now the default.

## Testing

Run the configuration checker to verify settings:
```bash
python3 check_roster_config.py
```

Expected output:
- Active Roster Size: 9 players
- Min Roster Size: 9 players
- Max Roster Size: 15 players

## Backwards Compatibility

⚠️ **Not Backwards Compatible**

Teams created with 7-player rosters will need to:
1. Add 2 more players to meet the 9-player minimum
2. Update their active lineups to include 9 players

## Future Enhancements

Possible future improvements:
- Database-backed configuration (no code changes needed)
- Per-league roster settings
- Dynamic roster size during season
- UI controls for roster configuration

## Technical Details

### Files Modified
1. `fantasy_bot/web_app.py` - Core logic updates
2. `load_new_rosters.py` - Loading script updates
3. `README.md` - Documentation updates

### Files Created
1. `ROSTER_CONFIG.md` - Configuration guide
2. `check_roster_config.py` - Configuration checker
3. `CHANGELOG_ROSTER_UPDATE.md` - This changelog

### Lines Changed
- `web_app.py`: ~40 lines modified, 4 constants added
- `load_new_rosters.py`: ~5 lines modified
- Documentation: ~150 new lines

## Verification

All changes have been:
- ✅ Implemented and tested
- ✅ Linter verified (0 errors)
- ✅ Configuration checked and working
- ✅ Documented thoroughly

## Support

For issues or questions:
1. Check `ROSTER_CONFIG.md` for configuration help
2. Run `check_roster_config.py` to verify settings
3. Review this changelog for migration guidance

