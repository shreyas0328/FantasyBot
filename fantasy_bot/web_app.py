"""
Flask web application for FantasyBot
"""
from flask import Flask, render_template, request, jsonify, session
import json
import os
import random
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta

from .models import Team, PlayerStats, Category
from .calculator import CategoryCalculator
from .data_fetcher import CSVDataLoader


# Get the absolute path to the project root (parent of fantasy_bot)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
template_dir = os.path.join(project_root, 'templates')
static_dir = os.path.join(project_root, 'static')

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Global state (in production, use a database)
teams_data = []
players_data = []
calculator = CategoryCalculator(use_uncertainty=True)

# Weekly games constant
GAMES_PER_WEEK = 3.5

# Roster configuration
ACTIVE_ROSTER_SIZE = 9  # Number of active players that contribute to stats
MIN_ROSTER_SIZE = 8     # Minimum total roster size (some teams may have empty bench spots)
MAX_ROSTER_SIZE = 11    # Maximum total roster size (9 active + 2 IR)
# Note: IR (Injured Reserve) players are part of the roster but don't contribute to stats


class DailyLineup:
    """Represents a daily lineup with configurable active players
    
    Note: Only active players (not IR) contribute to stats.
    Teams have up to 11 total roster spots (9 active + 2 IR).
    """
    def __init__(self, team: Team, active_player_names: List[str], roster_size: int = ACTIVE_ROSTER_SIZE):
        self.team = team
        self.active_player_names = active_player_names
        self.roster_size = roster_size
        self.active_players = [
            p for p in team.players if p.name in active_player_names
        ]
        
        # Validate we have 8-9 active players (some teams may have empty bench spots)
        if len(self.active_players) < 8:
            raise ValueError(f"Must have at least 8 active players, got {len(self.active_players)}")
        
        if len(self.active_players) < roster_size:
            print(f"INFO: {team.name} has {len(self.active_players)} active players (target: {roster_size})")
    
    def get_weekly_stats(self) -> Dict[Category, float]:
        """Calculate weekly stats based on ~3.5 games per week"""
        weekly_stats = {
            Category.PTS: 0.0,
            Category.REB: 0.0,
            Category.AST: 0.0,
            Category.STL: 0.0,
            Category.BLK: 0.0,
            Category.THREES: 0.0,
            Category.FG_PCT: 0.0,
            Category.FT_PCT: 0.0,
            Category.TO: 0.0,
        }
        
        total_fg_made = 0.0
        total_fg_attempted = 0.0
        total_ft_made = 0.0
        total_ft_attempted = 0.0
        
        for player in self.active_players:
            # Get per-game stats
            if player.games_played > 0:
                ppg = player.points / player.games_played
                rpg = player.rebounds / player.games_played
                apg = player.assists / player.games_played
                spg = player.steals / player.games_played
                bpg = player.blocks / player.games_played
                threes_pg = player.threes / player.games_played
                topg = player.turnovers / player.games_played
                
                fga_pg = player.fg_attempted / player.games_played
                fta_pg = player.ft_attempted / player.games_played
                
                # Multiply by games per week
                weekly_stats[Category.PTS] += ppg * GAMES_PER_WEEK
                weekly_stats[Category.REB] += rpg * GAMES_PER_WEEK
                weekly_stats[Category.AST] += apg * GAMES_PER_WEEK
                weekly_stats[Category.STL] += spg * GAMES_PER_WEEK
                weekly_stats[Category.BLK] += bpg * GAMES_PER_WEEK
                weekly_stats[Category.THREES] += threes_pg * GAMES_PER_WEEK
                weekly_stats[Category.TO] += topg * GAMES_PER_WEEK
                
                total_fg_made += (player.fg_made / player.games_played) * GAMES_PER_WEEK
                total_fg_attempted += fga_pg * GAMES_PER_WEEK
                total_ft_made += (player.ft_made / player.games_played) * GAMES_PER_WEEK
                total_ft_attempted += fta_pg * GAMES_PER_WEEK
        
        # Calculate percentages
        if total_fg_attempted > 0:
            weekly_stats[Category.FG_PCT] = total_fg_made / total_fg_attempted
        if total_ft_attempted > 0:
            weekly_stats[Category.FT_PCT] = total_ft_made / total_ft_attempted
        
        return weekly_stats
    
    def get_weekly_stats_with_variance(self) -> Dict[Category, float]:
        """Get weekly stats with added variance for Monte Carlo simulation"""
        stats = self.get_weekly_stats()
        
        # Variance coefficients based on stat type
        variance_map = {
            Category.PTS: 0.12,      # Low variance
            Category.REB: 0.12,      # Low variance  
            Category.AST: 0.12,      # Low variance
            Category.STL: 0.30,      # High variance
            Category.BLK: 0.30,      # High variance
            Category.THREES: 0.18,   # Medium variance
            Category.FG_PCT: 0.05,   # Very low variance (percentage)
            Category.FT_PCT: 0.05,   # Very low variance (percentage)
            Category.TO: 0.18,       # Medium variance
        }
        
        varied_stats = {}
        for category, value in stats.items():
            variance = variance_map.get(category, 0.15)
            # Use normal distribution
            noise = random.gauss(0, value * variance)
            result = value + noise
            
            # For percentages, clamp between 0 and 1
            if category in [Category.FG_PCT, Category.FT_PCT]:
                result = max(0.0, min(1.0, result))
            else:
                result = max(0.0, result)  # Ensure non-negative
            
            varied_stats[category] = result
        
        return varied_stats


def calculate_weekly_matchup_probability(
    team1: Team,
    team2: Team,
    team1_lineup: Optional[List[str]] = None,
    team2_lineup: Optional[List[str]] = None
) -> Tuple[float, Dict]:
    """Calculate weekly matchup probability with daily lineups"""
    # Use default lineups (first N players) if not specified
    if team1_lineup is None:
        team1_lineup = [p.name for p in team1.players[:ACTIVE_ROSTER_SIZE]]
    if team2_lineup is None:
        team2_lineup = [p.name for p in team2.players[:ACTIVE_ROSTER_SIZE]]
    
    try:
        lineup1 = DailyLineup(team1, team1_lineup)
    except ValueError as e:
        print(f"Error creating lineup1 for {team1.name}: {e}")
        print(f"  Team has {len(team1.players)} players: {[p.name for p in team1.players]}")
        print(f"  Lineup provided: {team1_lineup}")
        raise
    
    try:
        lineup2 = DailyLineup(team2, team2_lineup)
    except ValueError as e:
        print(f"Error creating lineup2 for {team2.name}: {e}")
        print(f"  Team has {len(team2.players)} players: {[p.name for p in team2.players]}")
        print(f"  Lineup provided: {team2_lineup}")
        raise
    
    # Get expected stats (no variance) for display
    stats1 = lineup1.get_weekly_stats()
    stats2 = lineup2.get_weekly_stats()
    
    # Calculate category wins for expected stats
    team1_wins = 0
    team2_wins = 0
    category_results = {}
    
    for category in Category:
        score1 = stats1[category]
        score2 = stats2[category]
        
        if category == Category.TO:
            # Lower is better
            if score1 < score2:
                team1_wins += 1
                winner = team1.name
            elif score2 < score1:
                team2_wins += 1
                winner = team2.name
            else:
                winner = "Tie"
        else:
            # Higher is better
            if score1 > score2:
                team1_wins += 1
                winner = team1.name
            elif score2 > score1:
                team2_wins += 1
                winner = team2.name
            else:
                winner = "Tie"
        
        category_results[category.value] = {
            "team1": score1,
            "team2": score2,
            "winner": winner
        }
    
    # Monte Carlo simulation to calculate win probability with variance
    NUM_SIMULATIONS = 1000
    team1_sim_wins = 0
    
    for _ in range(NUM_SIMULATIONS):
        sim_stats1 = lineup1.get_weekly_stats_with_variance()
        sim_stats2 = lineup2.get_weekly_stats_with_variance()
        
        sim_team1_cats = 0
        sim_team2_cats = 0
        
        for category in Category:
            sim_score1 = sim_stats1[category]
            sim_score2 = sim_stats2[category]
            
            if category == Category.TO:
                # Lower is better
                if sim_score1 < sim_score2:
                    sim_team1_cats += 1
                elif sim_score2 < sim_score1:
                    sim_team2_cats += 1
            else:
                # Higher is better
                if sim_score1 > sim_score2:
                    sim_team1_cats += 1
                elif sim_score2 > sim_score1:
                    sim_team2_cats += 1
        
        if sim_team1_cats > sim_team2_cats:
            team1_sim_wins += 1
    
    win_prob = team1_sim_wins / NUM_SIMULATIONS
    
    return win_prob, {
        "team1_wins": team1_wins,
        "team2_wins": team2_wins,
        "category_results": category_results
    }


@app.route('/')
def index():
    """Main dashboard"""
    return render_template('index.html', teams=teams_data, players_count=len(players_data))


@app.route('/teams')
def teams_page():
    """Team management page"""
    return render_template('teams.html', teams=teams_data)


@app.route('/trades')
def trades_page():
    """Trade analyzer page"""
    return render_template('trades.html')


@app.route('/trade-finder')
def trade_finder_page():
    """Trade finder page"""
    return render_template('trade_finder.html')


@app.route('/api/load-csv', methods=['POST'])
def load_csv():
    """Load players from FantasyPros CSV"""
    global players_data
    
    data = request.json
    csv_path = data.get('csv_path', 'FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv')
    
    try:
        players_data = CSVDataLoader.load_fantasypros_csv(csv_path)
        return jsonify({
            "success": True,
            "message": f"Loaded {len(players_data)} players",
            "count": len(players_data)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400


@app.route('/api/players', methods=['GET'])
def get_players():
    """Get list of all players"""
    search = request.args.get('search', '').lower()
    
    if search:
        filtered = [p for p in players_data if search in p.name.lower()]
    else:
        filtered = players_data
    
    # Return first 100 to avoid overwhelming the UI
    players_list = filtered[:100]
    
    return jsonify([{
        "name": p.name,
        "team": p.team,
        "position": p.position,
        "ppg": p.points / p.games_played if p.games_played > 0 else 0,
        "rpg": p.rebounds / p.games_played if p.games_played > 0 else 0,
        "apg": p.assists / p.games_played if p.games_played > 0 else 0,
    } for p in players_list])


@app.route('/api/teams/clear', methods=['POST'])
def clear_teams():
    """Delete all teams from the database"""
    global teams_data
    count = len(teams_data)
    teams_data = []
    return jsonify({"message": f"Deleted {count} teams", "count": 0})


@app.route('/api/teams', methods=['GET'])
def get_teams():
    """Get all teams"""
    return jsonify([{
        "name": t.name,
        "owner": t.owner,
        "player_count": len(t.players),
        "players": [{"name": p.name, "team": p.team, "position": p.position} for p in t.players]
    } for t in teams_data])


@app.route('/api/teams', methods=['POST'])
def create_team():
    """Create a new team"""
    global teams_data
    
    data = request.json
    team_name = data.get('name')
    owner = data.get('owner', team_name)
    player_names = data.get('players', [])
    
    if not team_name:
        return jsonify({"success": False, "message": "Team name required"}), 400
    
    # Find players by name
    player_map = {p.name: p for p in players_data}
    team_players = [player_map[name] for name in player_names if name in player_map]
    
    if len(team_players) < MIN_ROSTER_SIZE or len(team_players) > MAX_ROSTER_SIZE:
        return jsonify({
            "success": False,
            "message": f"Team must have {MIN_ROSTER_SIZE}-{MAX_ROSTER_SIZE} players, got {len(team_players)}"
        }), 400
    
    team = Team(name=team_name, owner=owner)
    for player in team_players:
        team.add_player(player)
    
    teams_data.append(team)
    
    return jsonify({
        "success": True,
        "message": f"Created team {team_name}",
        "team": {
            "name": team.name,
            "owner": team.owner,
            "player_count": len(team.players)
        }
    })


@app.route('/api/teams/<team_name>', methods=['PUT'])
def update_team(team_name):
    """Update team lineup (active players only, not IR)"""
    global teams_data
    
    data = request.json
    lineup = data.get('lineup', [])  # List of active player names for lineup
    
    # Find team
    team = next((t for t in teams_data if t.name == team_name), None)
    if not team:
        return jsonify({"success": False, "message": "Team not found"}), 404
    
    # Lineup should have 8-9 active players (IR players are not in lineup)
    # Some teams may have an empty bench spot, so allow 8-9
    if len(lineup) < 8 or len(lineup) > ACTIVE_ROSTER_SIZE:
        return jsonify({
            "success": False,
            "message": f"Lineup must have 8-{ACTIVE_ROSTER_SIZE} active players (not including IR), got {len(lineup)}"
        }), 400
    
    # Store lineup as attribute on team object
    if not hasattr(team, '_lineups'):
        team._lineups = {}
    team._lineups['default'] = lineup
    
    return jsonify({"success": True, "message": f"Updated lineup for {team_name}"})


@app.route('/api/teams/<team_name>/lineup', methods=['GET'])
def get_team_lineup(team_name):
    """Get team's active lineup"""
    team = next((t for t in teams_data if t.name == team_name), None)
    if not team:
        return jsonify({"success": False, "message": "Team not found"}), 404
    
    lineup = getattr(team, '_lineups', {}).get('default', None)
    if lineup is None:
        # Return first N players as default
        lineup = [p.name for p in team.players[:ACTIVE_ROSTER_SIZE]]
    
    return jsonify({
        "success": True,
        "lineup": lineup,
        "all_players": [p.name for p in team.players]
    })


@app.route('/api/matchups', methods=['GET'])
def get_matchups():
    """Get matchup probability matrix"""
    matchups = []
    
    for i, team1 in enumerate(teams_data):
        for team2 in teams_data[i+1:]:
            lineup1 = get_clean_lineup(team1)
            lineup2 = get_clean_lineup(team2)
            
            prob, details = calculate_weekly_matchup_probability(
                team1, team2, lineup1, lineup2
            )
            
            matchups.append({
                "team1": team1.name,
                "team2": team2.name,
                "probability": prob,
                "team1_wins": details["team1_wins"],
                "team2_wins": details["team2_wins"],
                "category_results": details["category_results"]
            })
    
    return jsonify(matchups)


@app.route('/api/analyze-trade', methods=['POST'])
def analyze_trade():
    """Analyze the impact of a trade"""
    data = request.json
    your_team_name = data.get('your_team')
    other_team_name = data.get('other_team')
    your_players_out = data.get('your_players', [])
    other_players_in = data.get('other_players', [])
    
    # Find teams
    your_team = next((t for t in teams_data if t.name == your_team_name), None)
    other_team = next((t for t in teams_data if t.name == other_team_name), None)
    
    if not your_team or not other_team:
        return jsonify({"success": False, "message": "Teams not found"}), 404
    
    # Get current lineup and calculate WEEKLY stats before trade
    your_lineup = get_clean_lineup(your_team)
    before_lineup = DailyLineup(your_team, your_lineup)
    before_stats = before_lineup.get_weekly_stats()
    
    # Create modified team (simulate trade)
    modified_players = [p for p in your_team.players if p.name not in your_players_out]
    players_to_add = [p for p in other_team.players if p.name in other_players_in]
    modified_players.extend(players_to_add)
    
    # Create temporary team with modified roster
    temp_team = Team(name=your_team.name + "_temp", owner=your_team.owner)
    for player in modified_players:
        temp_team.add_player(player)
    
    # Create new lineup (replace traded out players with traded in players)
    new_lineup = [p for p in your_lineup if p not in your_players_out]
    # Add incoming players to active lineup
    for player_name in other_players_in:
        if len(new_lineup) < ACTIVE_ROSTER_SIZE:
            new_lineup.append(player_name)
    
    # Fill remaining spots if needed
    if len(new_lineup) < ACTIVE_ROSTER_SIZE:
        for p in temp_team.players:
            if p.name not in new_lineup and len(new_lineup) < ACTIVE_ROSTER_SIZE:
                new_lineup.append(p.name)
    
    # Calculate WEEKLY stats after trade
    after_lineup = DailyLineup(temp_team, new_lineup[:ACTIVE_ROSTER_SIZE])
    after_stats = after_lineup.get_weekly_stats()
    
    # Calculate matchup probabilities before and after for YOUR team
    matchup_changes = {}
    total_change = 0
    matchups_improved = 0
    matchups_worsened = 0
    
    for other in teams_data:
        if other.name == your_team.name:
            continue
        
        other_lineup = get_clean_lineup(other)
        
        # Before
        prob_before, _ = calculate_weekly_matchup_probability(your_team, other, your_lineup, other_lineup)
        
        # After
        prob_after, _ = calculate_weekly_matchup_probability(temp_team, other, new_lineup, other_lineup)
        
        change = prob_after - prob_before
        total_change += change
        
        if change > 0.01:
            matchups_improved += 1
        elif change < -0.01:
            matchups_worsened += 1
        
        matchup_changes[other.name] = {
            "before": prob_before,
            "after": prob_after,
            "change": change
        }
    
    avg_change = total_change / len(matchup_changes) if matchup_changes else 0
    
    # Calculate matchup probabilities for OTHER team
    other_lineup = get_clean_lineup(other_team)
    other_temp_team = Team(name=other_team.name + "_temp", owner=other_team.owner)
    for player in other_team.players:
        if player.name not in other_players_in:
            other_temp_team.add_player(player)
    for player in [p for p in your_team.players if p.name in your_players_out]:
        other_temp_team.add_player(player)
    
    other_new_lineup = [p for p in other_lineup if p not in other_players_in]
    for player_name in your_players_out:
        if len(other_new_lineup) < ACTIVE_ROSTER_SIZE:
            other_new_lineup.append(player_name)
    if len(other_new_lineup) < ACTIVE_ROSTER_SIZE:
        for p in other_temp_team.players:
            if p.name not in other_new_lineup and len(other_new_lineup) < ACTIVE_ROSTER_SIZE:
                other_new_lineup.append(p.name)
    
    # Calculate other team's average win prob change
    other_total_change = 0
    other_matchups_improved = 0
    other_matchups_worsened = 0
    
    for opp in teams_data:
        if opp.name == other_team.name:
            continue
        
        opp_lineup = get_clean_lineup(opp)
        
        # Before
        other_prob_before, _ = calculate_weekly_matchup_probability(other_team, opp, other_lineup, opp_lineup)
        
        # After
        other_prob_after, _ = calculate_weekly_matchup_probability(other_temp_team, opp, other_new_lineup[:ACTIVE_ROSTER_SIZE], opp_lineup)
        
        other_change = other_prob_after - other_prob_before
        other_total_change += other_change
        
        if other_change > 0.01:
            other_matchups_improved += 1
        elif other_change < -0.01:
            other_matchups_worsened += 1
    
    other_avg_change = other_total_change / (len(teams_data) - 1) if len(teams_data) > 1 else 0
    
    # Category changes
    category_changes = {}
    for category in Category:
        category_changes[category.value] = {
            "before": before_stats[category],
            "after": after_stats[category],
        }
    
    return jsonify({
        "success": True,
        "before_stats": {cat.value: before_stats[cat] for cat in Category},
        "after_stats": {cat.value: after_stats[cat] for cat in Category},
        "matchup_changes": matchup_changes,
        "category_changes": category_changes,
        "avg_win_prob_change": avg_change,
        "matchups_improved": matchups_improved,
        "matchups_worsened": matchups_worsened,
        "your_players_out": your_players_out,
        "other_players_in": other_players_in,
        "your_team_name": your_team.name,
        "other_team_name": other_team.name,
        "other_team_avg_change": other_avg_change,
        "other_team_matchups_improved": other_matchups_improved,
        "other_team_matchups_worsened": other_matchups_worsened
    })


def get_clean_lineup(team):
    """Get a clean lineup with no duplicates
    
    Returns:
        List of exactly ACTIVE_ROSTER_SIZE unique player names from the team's active lineup
        (excludes IR players)
    
    Note: Teams may have 9-11 total players (9 active + up to 2 IR), but only active players
          are included in the lineup.
    """
    # Get unique players from team (includes active + IR)
    unique_players = []
    seen = set()
    for p in team.players:
        if p.name not in seen:
            unique_players.append(p)
            seen.add(p.name)
    
    # Get lineup preference or default to first N
    lineup = getattr(team, '_lineups', {}).get('default', None)
    
    if lineup is None or len(lineup) < ACTIVE_ROSTER_SIZE:
        # Use first N unique players
        return [p.name for p in unique_players[:ACTIVE_ROSTER_SIZE]]
    
    # Clean the preferred lineup
    # Remove duplicates while preserving order
    clean_lineup = []
    seen_in_lineup = set()
    for player_name in lineup:
        if player_name not in seen_in_lineup and player_name in seen:
            clean_lineup.append(player_name)
            seen_in_lineup.add(player_name)
    
    # Fill remaining spots if needed
    if len(clean_lineup) < ACTIVE_ROSTER_SIZE:
        for player in unique_players:
            if player.name not in seen_in_lineup and len(clean_lineup) < ACTIVE_ROSTER_SIZE:
                clean_lineup.append(player.name)
                seen_in_lineup.add(player.name)
    
    return clean_lineup[:ACTIVE_ROSTER_SIZE]  # Ensure exactly ACTIVE_ROSTER_SIZE


@app.route('/api/find-trades', methods=['POST'])
def find_trades():
    """Find top 10 beneficial trades for a team (quick search)"""
    data = request.json
    team_name = data.get('team_name')
    
    your_team = next((t for t in teams_data if t.name == team_name), None)
    if not your_team:
        return jsonify({"error": "Team not found"}), 404
    
    your_lineup = get_clean_lineup(your_team)
    
    # Calculate current average win probability
    your_current_probs = {}
    for opponent in teams_data:
        if opponent.name == your_team.name:
            continue
        opponent_lineup = get_clean_lineup(opponent)
        prob, _ = calculate_weekly_matchup_probability(your_team, opponent, your_lineup, opponent_lineup)
        your_current_probs[opponent.name] = prob
    
    your_baseline = sum(your_current_probs.values()) / len(your_current_probs)
    
    all_trades = []
    
    # Quick search: only evaluate 1-for-1 trades
    for opponent in teams_data:
        if opponent.name == your_team.name:
            continue
        
        opponent_lineup = get_clean_lineup(opponent)
        
        # Try 1-for-1 trades only (much faster)
        for your_player_name in [p.name for p in your_team.players]:
            for their_player_name in [p.name for p in opponent.players]:
                result = evaluate_trade_quick(
                    your_team, opponent, 
                    [your_player_name], [their_player_name],
                    your_lineup, opponent_lineup,
                    your_baseline, your_current_probs
                )
                
                if result and result['your_gain'] > 0:
                    all_trades.append(result)
    
    # Sort by your gain and return top 10
    all_trades.sort(key=lambda x: x['your_gain'], reverse=True)
    top_trades = all_trades[:10]
    
    return jsonify({
        "trades": top_trades
    })


def evaluate_trade_quick(your_team, opponent, your_players_out, their_players_in,
                          your_lineup, opponent_lineup, your_baseline, your_current_probs):
    """Quickly evaluate a trade focusing only on your team's improvement"""
    player_map = {p.name: p for p in players_data}
    
    # Check if all players exist
    if not all(p in player_map for p in your_players_out + their_players_in):
        return None
    
    # Create temporary team for you
    your_temp = Team(name=your_team.name + "_temp", owner=your_team.owner)
    
    # Add players to temporary team
    for player in your_team.players:
        if player.name not in your_players_out:
            your_temp.add_player(player)
    for player_name in their_players_in:
        your_temp.add_player(player_map[player_name])
    
    # Create new lineup
    your_new_lineup = [p for p in your_lineup if p not in your_players_out]
    # Add incoming players to fill the lineup
    for player_name in their_players_in:
        if player_name not in your_new_lineup:
            your_new_lineup.append(player_name)
    your_new_lineup = get_clean_lineup(your_temp)
    
    # Calculate new average win probability (only for your team)
    your_new_probs = {}
    for other in teams_data:
        if other.name == your_team.name:
            continue
        other_lineup = get_clean_lineup(other)
        try:
            prob, _ = calculate_weekly_matchup_probability(your_temp, other, your_new_lineup, other_lineup)
            your_new_probs[other.name] = prob
        except:
            return None
    
    your_new_avg = sum(your_new_probs.values()) / len(your_new_probs)
    your_gain = your_new_avg - your_baseline
    
    # Calculate category changes
    player_map_full = {p.name: p for p in players_data}
    
    # Players going out
    players_out_objs = [player_map_full[name] for name in your_players_out if name in player_map_full]
    # Players coming in
    players_in_objs = [player_map_full[name] for name in their_players_in if name in player_map_full]
    
    # Calculate weekly stats change
    stats_out = {}
    for cat in ['PTS', 'REB', 'AST', 'STL', 'BLK', '3PM']:
        attr_name = cat.lower() if cat != '3PM' else 'threes'
        stats_out[cat] = sum(getattr(p, attr_name, 0) * 3.5 / ACTIVE_ROSTER_SIZE for p in players_out_objs)
    
    stats_in = {}
    for cat in ['PTS', 'REB', 'AST', 'STL', 'BLK', '3PM']:
        attr_name = cat.lower() if cat != '3PM' else 'threes'
        stats_in[cat] = sum(getattr(p, attr_name, 0) * 3.5 / ACTIVE_ROSTER_SIZE for p in players_in_objs)
    
    # FG% and FT% are trickier - need to calculate based on makes/attempts
    fgm_out = sum(p.fg_made * 3.5 / ACTIVE_ROSTER_SIZE for p in players_out_objs if p.fg_attempted > 0)
    fga_out = sum(p.fg_attempted * 3.5 / ACTIVE_ROSTER_SIZE for p in players_out_objs if p.fg_attempted > 0)
    ftm_out = sum(p.ft_made * 3.5 / ACTIVE_ROSTER_SIZE for p in players_out_objs if p.ft_attempted > 0)
    fta_out = sum(p.ft_attempted * 3.5 / ACTIVE_ROSTER_SIZE for p in players_out_objs if p.ft_attempted > 0)
    
    fgm_in = sum(p.fg_made * 3.5 / ACTIVE_ROSTER_SIZE for p in players_in_objs if p.fg_attempted > 0)
    fga_in = sum(p.fg_attempted * 3.5 / ACTIVE_ROSTER_SIZE for p in players_in_objs if p.fg_attempted > 0)
    ftm_in = sum(p.ft_made * 3.5 / ACTIVE_ROSTER_SIZE for p in players_in_objs if p.ft_attempted > 0)
    fta_in = sum(p.ft_attempted * 3.5 / ACTIVE_ROSTER_SIZE for p in players_in_objs if p.ft_attempted > 0)
    
    return {
        "your_team": your_team.name,
        "opponent_team": opponent.name,
        "your_players_out": your_players_out,
        "their_players_in": their_players_in,
        "your_gain": round(your_gain * 100, 2),  # Convert to percentage points
        "your_new_win_prob": round(your_new_avg * 100, 1),
        "your_old_win_prob": round(your_baseline * 100, 1),
        "stats_change": {
            "PTS": round(stats_in['PTS'] - stats_out['PTS'], 1),
            "REB": round(stats_in['REB'] - stats_out['REB'], 1),
            "AST": round(stats_in['AST'] - stats_out['AST'], 1),
            "STL": round(stats_in['STL'] - stats_out['STL'], 1),
            "BLK": round(stats_in['BLK'] - stats_out['BLK'], 1),
            "3PM": round(stats_in['3PM'] - stats_out['3PM'], 1),
            "FGM": round(fgm_in - fgm_out, 1),
            "FGA": round(fga_in - fga_out, 1),
            "FTM": round(ftm_in - ftm_out, 1),
            "FTA": round(fta_in - fta_out, 1)
        }
    }


def evaluate_trade(your_team, opponent, your_players_out, their_players_in,
                   your_lineup, opponent_lineup, your_baseline, opponent_baseline):
    """Evaluate a specific trade and return the impact"""
    player_map = {p.name: p for p in players_data}
    
    # Check if all players exist
    if not all(p in player_map for p in your_players_out + their_players_in):
        return None
    
    # Create temporary teams
    your_temp = Team(name=your_team.name + "_temp", owner=your_team.owner)
    opponent_temp = Team(name=opponent.name + "_temp", owner=opponent.owner)
    
    # Add players to temporary teams
    for player in your_team.players:
        if player.name not in your_players_out:
            your_temp.add_player(player)
    for player_name in their_players_in:
        your_temp.add_player(player_map[player_name])
    
    for player in opponent.players:
        if player.name not in their_players_in:
            opponent_temp.add_player(player)
    for player_name in your_players_out:
        opponent_temp.add_player(player_map[player_name])
    
    # Create new lineups
    your_new_lineup = [p for p in your_lineup if p not in your_players_out]
    # Add incoming players to fill the lineup
    slots_needed = ACTIVE_ROSTER_SIZE - len(your_new_lineup)
    if slots_needed > 0:
        your_new_lineup.extend(their_players_in[:slots_needed])
    
    opponent_new_lineup = [p for p in opponent_lineup if p not in their_players_in]
    # Add incoming players to fill the lineup
    opponent_slots_needed = ACTIVE_ROSTER_SIZE - len(opponent_new_lineup)
    if opponent_slots_needed > 0:
        opponent_new_lineup.extend(your_players_out[:opponent_slots_needed])
    
    # Need exactly ACTIVE_ROSTER_SIZE players in lineup
    if len(your_new_lineup) != ACTIVE_ROSTER_SIZE or len(opponent_new_lineup) != ACTIVE_ROSTER_SIZE:
        return None
    
    # Calculate new win probabilities
    your_new_probs = {}
    for other in teams_data:
        if other.name == your_team.name:
            continue
        other_lineup = get_clean_lineup(other)
        
        if other.name == opponent.name:
            # Use the opponent's new team
            prob, _ = calculate_weekly_matchup_probability(your_temp, opponent_temp, your_new_lineup, opponent_new_lineup)
        else:
            prob, _ = calculate_weekly_matchup_probability(your_temp, other, your_new_lineup, other_lineup)
        your_new_probs[other.name] = prob
    
    your_new_avg = sum(your_new_probs.values()) / len(your_new_probs)
    your_gain = your_new_avg - your_baseline
    
    # Calculate opponent's new win probability
    opponent_new_probs = {}
    for other in teams_data:
        if other.name == opponent.name:
            continue
        other_lineup = get_clean_lineup(other)
        
        if other.name == your_team.name:
            # Use your new team
            prob, _ = calculate_weekly_matchup_probability(opponent_temp, your_temp, opponent_new_lineup, your_new_lineup)
        else:
            prob, _ = calculate_weekly_matchup_probability(opponent_temp, other, opponent_new_lineup, other_lineup)
        opponent_new_probs[other.name] = prob
    
    opponent_new_avg = sum(opponent_new_probs.values()) / len(opponent_new_probs)
    opponent_gain = opponent_new_avg - opponent_baseline
    
    return {
        "opponent": opponent.name,
        "your_players": your_players_out,
        "their_players": their_players_in,
        "your_gain": your_gain,
        "their_gain": opponent_gain,
        "trade_size": f"{len(your_players_out)}-for-{len(their_players_in)}"
    }


@app.route('/api/matchup-matrix', methods=['GET'])
def get_matchup_matrix():
    """Get full matchup probability matrix"""
    matrix = {}
    
    for team1 in teams_data:
        matrix[team1.name] = {}
        for team2 in teams_data:
            if team1 == team2:
                matrix[team1.name][team2.name] = 0.5  # Tie with self
            else:
                lineup1 = get_clean_lineup(team1)
                lineup2 = get_clean_lineup(team2)
                
                prob, _ = calculate_weekly_matchup_probability(
                    team1, team2, lineup1, lineup2
                )
                matrix[team1.name][team2.name] = prob
    
    return jsonify(matrix)


@app.route('/league-stats')
def league_stats_page():
    """League stats page"""
    return render_template('league_stats.html')


@app.route('/api/league-stats', methods=['GET'])
def get_league_stats():
    """Get league-wide stat rankings"""
    team_stats = []
    
    for team in teams_data:
        lineup = get_clean_lineup(team)
        daily_lineup = DailyLineup(team, lineup)
        weekly_stats = daily_lineup.get_weekly_stats()
        
        team_stats.append({
            'team_name': team.name,
            'stats': {
                'PTS': round(weekly_stats[Category.PTS], 1),
                'REB': round(weekly_stats[Category.REB], 1),
                'AST': round(weekly_stats[Category.AST], 1),
                'STL': round(weekly_stats[Category.STL], 1),
                'BLK': round(weekly_stats[Category.BLK], 1),
                '3PM': round(weekly_stats[Category.THREES], 1),
                'FG%': round(weekly_stats[Category.FG_PCT] * 100, 1),  # Convert to percentage
                'FT%': round(weekly_stats[Category.FT_PCT] * 100, 1),  # Convert to percentage
                'TO': round(weekly_stats[Category.TO], 1)
            }
        })
    
    # Calculate rankings for each category
    categories = ['PTS', 'REB', 'AST', 'STL', 'BLK', '3PM', 'FG%', 'FT%', 'TO']
    rankings = {}
    
    for cat in categories:
        # Sort by category (higher is better, except TO where lower is better)
        reverse = cat != 'TO'
        sorted_teams = sorted(team_stats, key=lambda x: x['stats'][cat], reverse=reverse)
        
        rankings[cat] = {}
        for rank, team_data in enumerate(sorted_teams, start=1):
            rankings[cat][team_data['team_name']] = {
                'rank': rank,
                'value': team_data['stats'][cat]
            }
    
    return jsonify({
        'teams': team_stats,
        'rankings': rankings
    })


def run_app(host='127.0.0.1', port=5000, debug=True):
    """Run the Flask application"""
    # Auto-load CSV if it exists
    csv_file = 'FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv'
    if os.path.exists(csv_file):
        try:
            global players_data
            players_data = CSVDataLoader.load_fantasypros_csv(csv_file)
            print(f"Auto-loaded {len(players_data)} players from {csv_file}")
        except Exception as e:
            print(f"Warning: Could not auto-load CSV: {e}")
    
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_app()

