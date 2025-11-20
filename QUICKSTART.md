# Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

Or if using python3:
```bash
pip3 install -r requirements.txt
```

## Basic Usage

### Option 1: Use Example Data

Run the example script:
```bash
python3 example_usage.py
```

Or use the CLI with example data:
```bash
python3 -m fantasy_bot.main --example
```

### Option 2: Create Your Own Teams

```python
from fantasy_bot import Team, CategoryCalculator
from fantasy_bot.data_fetcher import ManualDataEntry

# Create your team
my_team = Team(name="My Team", owner="Your Name")

# Add players using per-game stats
player = ManualDataEntry.create_player_from_per_game(
    name="Player Name",
    team="LAL",
    position="SF",
    games_played=71,
    ppg=25.0,      # Points per game
    rpg=7.3,       # Rebounds per game
    apg=8.3,       # Assists per game
    spg=1.3,       # Steals per game
    bpg=0.5,       # Blocks per game
    threes_pg=2.1, # Three-pointers per game
    topg=3.5,      # Turnovers per game
    fg_pct=0.540,  # Field goal percentage
    ft_pct=0.750,  # Free throw percentage
    fga_pg=18.2,   # Field goal attempts per game
    fta_pg=5.1     # Free throw attempts per game
)

my_team.add_player(player)

# Calculate matchup against another team
calculator = CategoryCalculator()
prob, result = calculator.calculate_matchup_probability(my_team, opponent_team)
print(f"Win probability: {prob:.1%}")
```

### Option 3: Load from CSV

1. Create a CSV file with player data (see `sample_players.csv` for format)
2. Load and create teams:

```python
from fantasy_bot.data_fetcher import CSVDataLoader
from fantasy_bot import Team

# Load players
players = CSVDataLoader.load_from_csv("your_players.csv")

# Create team and add players
team = Team(name="My Team", owner="You")
for player in players:
    team.add_player(player)
```

## Understanding the Output

### Category Scores
Each team gets a total score in each of the 9 categories:
- **PTS, REB, AST, STL, BLK, 3PM**: Sum of all players' totals
- **FG%, FT%**: Weighted average (total makes / total attempts)
- **TO**: Sum of all turnovers (lower is better)

### Win Probability
The win probability is calculated using Monte Carlo simulation:
- Simulates 10,000 matchups with statistical uncertainty
- Accounts for game-to-game variance
- Returns the percentage of simulations where team1 wins

### Category Wins
In a head-to-head matchup, the team that wins more categories wins the matchup. Ties are possible but rare.

## Next Steps

- See `README.md` for full documentation
- Check `example_usage.py` for more examples
- Modify `fantasy_bot/main.py` to customize the CLI

