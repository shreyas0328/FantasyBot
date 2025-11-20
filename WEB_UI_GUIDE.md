# FantasyBot Web UI Guide

## Quick Start

1. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Start the web server:**
   ```bash
   python3 run_web_app.py
   ```

3. **Open your browser:**
   Navigate to `http://127.0.0.1:5000`

## Features

### Dashboard

The main dashboard shows:
- **Matchup Probability Matrix**: A table showing win probabilities for all team matchups
- **Detailed Matchups**: Category-by-category breakdowns for each matchup
- **Team Statistics**: Number of teams and players loaded

### Team Management

1. Click "Teams" in the navigation bar
2. Click "Create Team" button
3. Fill in team details:
   - Team Name
   - Owner Name
4. Add 9 players to your team:
   - Search for players in the "Available Players" section
   - Click "Add" to add players to your team
5. Set your active lineup (7 players):
   - From your 9 selected players, choose 7 for the active lineup
   - Click "Add to Lineup" for each player you want active
6. Click "Create Team"

### Weekly Scoring

The system automatically:
- Uses only the 7 active players for scoring
- Calculates weekly stats based on ~3.5 games per week
- Aggregates category totals for matchups

### Matchup Probabilities

The matchup probability matrix shows:
- **Green cells**: High win probability (≥70%)
- **Yellow cells**: Medium win probability (50-70%)
- **Red cells**: Low win probability (<50%)

Each cell shows the percentage chance that the row team beats the column team.

### Loading Data

1. Click "Load CSV" on the dashboard
2. Enter the path to your FantasyPros CSV file
3. The system will automatically load all players

## API Endpoints

The web app provides REST API endpoints:

- `GET /api/teams` - Get all teams
- `POST /api/teams` - Create a new team
- `PUT /api/teams/<name>` - Update team lineup
- `GET /api/players` - Get list of players (with optional `?search=query`)
- `POST /api/load-csv` - Load players from CSV
- `GET /api/matchups` - Get detailed matchup results
- `GET /api/matchup-matrix` - Get full probability matrix

## Weekly Scoring Logic

- Each player's per-game stats are multiplied by 3.5 (games per week)
- Only the 7 active players contribute to team totals
- Percentages (FG%, FT%) are calculated as weighted averages
- Turnovers are summed (lower is better)

## Tips

1. **Lineup Strategy**: Choose your 7 active players based on:
   - Matchup advantages
   - Player health/availability
   - Category needs

2. **Team Building**: Balance your 9-player roster:
   - Include players who excel in different categories
   - Consider position eligibility
   - Plan for injuries/rest days

3. **Matchup Analysis**: Use the detailed matchup view to:
   - Identify which categories you're likely to win
   - Adjust lineups to maximize category wins
   - Plan weekly strategy

## Troubleshooting

**Server won't start:**
- Make sure Flask is installed: `pip3 install flask`
- Check that port 5000 is not in use

**CSV won't load:**
- Verify the CSV file path is correct
- Make sure the CSV is in FantasyPros format

**Teams not showing:**
- Make sure you've created at least 2 teams
- Check that each team has exactly 9 players and 7 in the active lineup

**Matchup probabilities seem wrong:**
- Verify your active lineups are set correctly
- Check that players have valid stats in the CSV

