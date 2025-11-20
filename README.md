# FantasyBot

A comprehensive 9CAT NBA Fantasy League analyzer that predicts matchup probabilities and calculates category scores for all teams in your league.

## Features

- **9CAT Support**: Full support for all 9 categories (PTS, REB, AST, STL, BLK, 3PM, FG%, FT%, TO)
- **Matchup Predictions**: Calculate win probabilities for head-to-head matchups
- **Category Rankings**: See how each team ranks in every category
- **Statistical Modeling**: Monte Carlo simulations with uncertainty for realistic predictions
- **Multiple Data Sources**: Support for manual entry, CSV files, and API integration (template)
- **Configurable Rosters**: Support for 9-15 player rosters with 9 active players (customizable)

## Installation

```bash
pip install -r requirements.txt
```

## Roster Configuration

The bot is configured for **9 active players** per team (configurable to 7-15). To check or modify roster settings:

```bash
python3 check_roster_config.py
```

For detailed instructions on changing roster size, see [ROSTER_CONFIG.md](ROSTER_CONFIG.md).

**Default Configuration:**
- Active Roster: 9 players
- Min Total Roster: 9 players
- Max Total Roster: 15 players

## Quick Start

### Basic Usage

```python
from fantasy_bot import Team, CategoryCalculator
from fantasy_bot.data_fetcher import ManualDataEntry

# Create a team
team1 = Team(name="My Team", owner="You")
player = ManualDataEntry.create_player_from_per_game(
    name="LeBron James", team="LAL", position="SF",
    games_played=71, ppg=25.0, rpg=7.3, apg=8.3, spg=1.3, bpg=0.5,
    threes_pg=2.1, topg=3.5, fg_pct=0.540, ft_pct=0.750,
    fga_pg=18.2, fta_pg=5.1
)
team1.add_player(player)

# Calculate matchup
calculator = CategoryCalculator()
prob, result = calculator.calculate_matchup_probability(team1, team2)
print(f"Win probability: {prob:.1%}")
```

### Web Interface (Recommended)

Start the web application:
```bash
python3 run_web_app.py
```

Then open your browser to `http://127.0.0.1:5000`

Features:
- **Dashboard**: View matchup probability matrix for all teams
- **Team Management**: Create teams with 9 players, set 7-player active lineups
- **Weekly Scoring**: Automatically calculates weekly stats (~3.5 games per week)
- **Real-time Updates**: Matchup probabilities update automatically

### Command Line Interface

Run with example data:
```bash
python -m fantasy_bot.main --example
```

Show detailed matchup:
```bash
python -m fantasy_bot.main --example --matchup "Team Alpha" "Team Beta"
```

### Example Script

See `example_usage.py` for a complete example.

## Project Structure

```
FantasyBot/
├── fantasy_bot/
│   ├── __init__.py          # Package initialization
│   ├── models.py            # Data models (Team, PlayerStats, Category)
│   ├── calculator.py        # Matchup probability calculator
│   ├── data_fetcher.py      # Data loading utilities
│   └── main.py              # CLI application
├── example_usage.py         # Example usage script
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 9CAT Categories

1. **PTS** - Points
2. **REB** - Rebounds
3. **AST** - Assists
4. **STL** - Steals
5. **BLK** - Blocks
6. **3PM** - Three-pointers made
7. **FG%** - Field goal percentage
8. **FT%** - Free throw percentage
9. **TO** - Turnovers (lower is better)

## Data Entry

### Manual Entry (Per-Game Stats)

```python
player = ManualDataEntry.create_player_from_per_game(
    name="Player Name",
    team="LAL",
    position="SF",
    games_played=71,
    ppg=25.0, rpg=7.3, apg=8.3, spg=1.3, bpg=0.5,
    threes_pg=2.1, topg=3.5,
    fg_pct=0.540, ft_pct=0.750,
    fga_pg=18.2, fta_pg=5.1
)
```

### CSV Import

#### Standard CSV Format

Create a CSV with columns:
`name,team,position,games_played,points,rebounds,assists,steals,blocks,threes,turnovers,fg_made,fg_attempted,ft_made,ft_attempted`

Then load:
```python
from fantasy_bot.data_fetcher import CSVDataLoader
players = CSVDataLoader.load_from_csv("players.csv")
```

#### FantasyPros CSV Format

Load directly from FantasyPros projections CSV:
```python
from fantasy_bot.data_fetcher import CSVDataLoader
players = CSVDataLoader.load_fantasypros_csv("FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv")
```

Or use the CLI:
```bash
python3 -m fantasy_bot.main --fantasypros "FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv"
```

Or use the interactive team builder:
```bash
python3 team_builder.py "FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv"
```

See `load_fantasypros_example.py` for a complete example.

## API Integration

The `NBAAPIFetcher` class provides a template for integrating with NBA APIs. You'll need to implement the actual API calls based on your data source.

## Matchup Probability Calculation

The calculator uses Monte Carlo simulation to account for statistical uncertainty:
- Samples from normal distributions around team category means
- Runs 10,000 simulations by default
- Accounts for game-to-game variance
- Returns win probability as percentage

## License

MIT License
