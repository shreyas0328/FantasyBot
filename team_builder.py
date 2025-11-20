"""
Interactive script to build teams from FantasyPros CSV
Allows you to assign players to different teams
"""
import sys
from fantasy_bot import Team, CategoryCalculator
from fantasy_bot.data_fetcher import CSVDataLoader


def build_teams_interactive(csv_file: str):
    """Interactively build teams from CSV"""
    print(f"Loading players from {csv_file}...")
    players = CSVDataLoader.load_fantasypros_csv(csv_file)
    print(f"Loaded {len(players)} players\n")
    
    # Display players
    print("Available players:")
    for i, player in enumerate(players[:20], 1):  # Show first 20
        print(f"{i}. {player.name} ({player.team}) - {player.position}")
    if len(players) > 20:
        print(f"... and {len(players) - 20} more players")
    
    teams = []
    team_names = []
    
    print("\n" + "="*80)
    print("Team Builder")
    print("="*80)
    print("Enter team names (press Enter with empty name to finish):")
    
    # Get team names
    while True:
        team_name = input("Team name (or Enter to finish): ").strip()
        if not team_name:
            break
        if team_name in team_names:
            print(f"Team '{team_name}' already exists. Please use a different name.")
            continue
        team_names.append(team_name)
        teams.append(Team(name=team_name, owner=team_name))
        print(f"Created team: {team_name}")
    
    if not teams:
        print("No teams created. Exiting.")
        return []
    
    print(f"\nCreated {len(teams)} teams: {', '.join(team_names)}")
    print("\nNow assign players to teams.")
    print("Enter player name (or number) and team name to assign.")
    print("Type 'done' when finished, 'list' to see players, 'teams' to see teams.")
    
    assigned_players = set()
    
    while True:
        command = input("\n> ").strip()
        
        if command.lower() == 'done':
            break
        elif command.lower() == 'list':
            print("\nAvailable players:")
            for i, player in enumerate(players, 1):
                status = "✓" if player.name in assigned_players else " "
                print(f"{status} {i}. {player.name} ({player.team}) - {player.position}")
        elif command.lower() == 'teams':
            print("\nTeams:")
            for team in teams:
                print(f"  {team.name}: {len(team.players)} players")
        elif command.lower().startswith('add '):
            # Format: add <player_name_or_number> to <team_name>
            parts = command[4:].split(' to ')
            if len(parts) != 2:
                print("Format: add <player_name_or_number> to <team_name>")
                continue
            
            player_input = parts[0].strip()
            team_name = parts[1].strip()
            
            # Find team
            team = None
            for t in teams:
                if t.name.lower() == team_name.lower():
                    team = t
                    break
            
            if not team:
                print(f"Team '{team_name}' not found.")
                continue
            
            # Find player
            player = None
            if player_input.isdigit():
                idx = int(player_input) - 1
                if 0 <= idx < len(players):
                    player = players[idx]
            else:
                # Search by name
                for p in players:
                    if p.name.lower() == player_input.lower():
                        player = p
                        break
            
            if not player:
                print(f"Player '{player_input}' not found.")
                continue
            
            if player.name in assigned_players:
                print(f"{player.name} is already assigned to a team.")
                continue
            
            team.add_player(player)
            assigned_players.add(player.name)
            print(f"Added {player.name} to {team.name}")
        else:
            print("Commands: 'done', 'list', 'teams', 'add <player> to <team>'")
    
    return teams


def build_teams_from_config(csv_file: str, config: dict):
    """
    Build teams from a configuration dictionary
    
    Args:
        csv_file: Path to FantasyPros CSV
        config: Dictionary mapping team names to lists of player names
                Example: {"Team 1": ["LeBron James", "Stephen Curry"], ...}
    """
    players = CSVDataLoader.load_fantasypros_csv(csv_file)
    
    # Create a name-to-player mapping
    player_map = {p.name.lower(): p for p in players}
    
    teams = []
    for team_name, player_names in config.items():
        team = Team(name=team_name, owner=team_name)
        for player_name in player_names:
            player_key = player_name.lower()
            if player_key in player_map:
                team.add_player(player_map[player_key])
            else:
                print(f"Warning: Player '{player_name}' not found in CSV")
        teams.append(team)
    
    return teams


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python3 team_builder.py <fantasypros_csv_file>")
        print("\nExample:")
        print("  python3 team_builder.py FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    teams = build_teams_interactive(csv_file)
    
    if not teams:
        return
    
    # Calculate and display results
    calculator = CategoryCalculator(use_uncertainty=True)
    
    print("\n" + "="*80)
    print("TEAM STATISTICS")
    print("="*80)
    
    from tabulate import tabulate
    from fantasy_bot.models import Category
    
    headers = ["Team"] + [cat.value for cat in Category]
    rows = []
    
    for team in teams:
        stats = team.get_team_stats()
        row = [team.name]
        for category in Category:
            value = stats[category]
            if category in [Category.FG_PCT, Category.FT_PCT]:
                row.append(f"{value:.3f}")
            else:
                row.append(f"{value:.1f}")
        rows.append(row)
    
    print(tabulate(rows, headers=headers, tablefmt="grid"))
    
    if len(teams) >= 2:
        print("\n" + "="*80)
        print("MATCHUP PROBABILITIES")
        print("="*80)
        
        for i, team1 in enumerate(teams):
            for team2 in teams[i+1:]:
                prob, result = calculator.calculate_matchup_probability(team1, team2)
                print(f"\n{team1.name} vs {team2.name}: {prob:.1%} win probability")
                print(f"  Category Wins: {result.team1_wins} - {result.team2_wins}")


if __name__ == "__main__":
    main()

