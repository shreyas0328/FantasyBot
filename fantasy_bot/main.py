"""
Main application for FantasyBot
Provides CLI interface and example usage
"""
import argparse
import json
from typing import List, Dict
from tabulate import tabulate

from .models import Team, PlayerStats, Category
from .calculator import CategoryCalculator
from .data_fetcher import ManualDataEntry, CSVDataLoader


def create_example_league() -> List[Team]:
    """Create an example league with sample teams"""
    # Example team 1
    team1 = Team(name="Team Alpha", owner="Alice")
    
    # Add players to team 1
    lebron = ManualDataEntry.create_player_from_per_game(
        name="LeBron James", team="LAL", position="SF",
        games_played=71, ppg=25.0, rpg=7.3, apg=8.3, spg=1.3, bpg=0.5,
        threes_pg=2.1, topg=3.5, fg_pct=0.540, ft_pct=0.750,
        fga_pg=18.2, fta_pg=5.1
    )
    curry = ManualDataEntry.create_player_from_per_game(
        name="Stephen Curry", team="GSW", position="PG",
        games_played=74, ppg=26.4, rpg=4.5, apg=5.1, spg=0.7, bpg=0.4,
        threes_pg=4.8, topg=3.0, fg_pct=0.453, ft_pct=0.923,
        fga_pg=19.7, fta_pg=4.6
    )
    jokic = ManualDataEntry.create_player_from_per_game(
        name="Nikola Jokic", team="DEN", position="C",
        games_played=79, ppg=26.4, rpg=12.4, apg=9.0, spg=1.4, bpg=0.9,
        threes_pg=1.3, topg=3.6, fg_pct=0.583, ft_pct=0.817,
        fga_pg=17.7, fta_pg=6.1
    )
    
    team1.add_player(lebron)
    team1.add_player(curry)
    team1.add_player(jokic)
    
    # Example team 2
    team2 = Team(name="Team Beta", owner="Bob")
    
    durant = ManualDataEntry.create_player_from_per_game(
        name="Kevin Durant", team="PHX", position="PF",
        games_played=75, ppg=29.1, rpg=6.7, apg=5.0, spg=0.9, bpg=1.2,
        threes_pg=2.4, topg=3.2, fg_pct=0.523, ft_pct=0.885,
        fga_pg=18.8, fta_pg=6.8
    )
    luka = ManualDataEntry.create_player_from_per_game(
        name="Luka Doncic", team="DAL", position="PG",
        games_played=70, ppg=33.9, rpg=9.2, apg=9.8, spg=1.4, bpg=0.5,
        threes_pg=3.9, topg=4.0, fg_pct=0.487, ft_pct=0.789,
        fga_pg=22.9, fta_pg=8.7
    )
    giannis = ManualDataEntry.create_player_from_per_game(
        name="Giannis Antetokounmpo", team="MIL", position="PF",
        games_played=73, ppg=30.4, rpg=11.5, apg=6.5, spg=1.2, bpg=1.1,
        threes_pg=0.8, topg=3.4, fg_pct=0.611, ft_pct=0.656,
        fga_pg=18.2, fta_pg=11.4
    )
    
    team2.add_player(durant)
    team2.add_player(luka)
    team2.add_player(giannis)
    
    # Example team 3
    team3 = Team(name="Team Gamma", owner="Charlie")
    
    embiid = ManualDataEntry.create_player_from_per_game(
        name="Joel Embiid", team="PHI", position="C",
        games_played=66, ppg=34.7, rpg=11.0, apg=5.6, spg=1.2, bpg=1.7,
        threes_pg=1.4, topg=3.4, fg_pct=0.548, ft_pct=0.883,
        fga_pg=20.5, fta_pg=11.7
    )
    tatum = ManualDataEntry.create_player_from_per_game(
        name="Jayson Tatum", team="BOS", position="SF",
        games_played=74, ppg=26.9, rpg=8.1, apg=4.9, spg=1.0, bpg=0.6,
        threes_pg=3.1, topg=2.9, fg_pct=0.471, ft_pct=0.831,
        fga_pg=20.8, fta_pg=5.9
    )
    ad = ManualDataEntry.create_player_from_per_game(
        name="Anthony Davis", team="LAL", position="PF",
        games_played=76, ppg=24.7, rpg=12.6, apg=3.5, spg=1.2, bpg=2.3,
        threes_pg=0.3, topg=2.1, fg_pct=0.554, ft_pct=0.816,
        fga_pg=17.1, fta_pg=6.4
    )
    
    team3.add_player(embiid)
    team3.add_player(tatum)
    team3.add_player(ad)
    
    return [team1, team2, team3]


def print_team_stats(teams: List[Team]):
    """Print category scores for all teams"""
    print("\n" + "="*80)
    print("TEAM CATEGORY SCORES")
    print("="*80)
    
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


def print_category_rankings(calculator: CategoryCalculator, teams: List[Team]):
    """Print category rankings for all teams"""
    print("\n" + "="*80)
    print("CATEGORY RANKINGS")
    print("="*80)
    
    rankings = calculator.get_team_category_rankings(teams)
    
    for category in Category:
        print(f"\n{category.value}:")
        print("-" * 40)
        for rank, (team_name, score) in enumerate(rankings[category], 1):
            if category in [Category.FG_PCT, Category.FT_PCT]:
                print(f"  {rank}. {team_name}: {score:.3f}")
            else:
                print(f"  {rank}. {team_name}: {score:.1f}")


def print_matchup_matrix(calculator: CategoryCalculator, teams: List[Team]):
    """Print matchup probability matrix"""
    print("\n" + "="*80)
    print("MATCHUP PROBABILITY MATRIX")
    print("="*80)
    print("(Probability that row team beats column team)")
    print()
    
    # Header row
    header = ["Team"] + [team.name for team in teams]
    rows = []
    
    for team1 in teams:
        row = [team1.name]
        for team2 in teams:
            if team1 == team2:
                row.append("-")
            else:
                prob, _ = calculator.calculate_matchup_probability(team1, team2)
                row.append(f"{prob:.1%}")
        rows.append(row)
    
    print(tabulate(rows, headers=header, tablefmt="grid"))


def print_detailed_matchup(team1: Team, team2: Team, calculator: CategoryCalculator):
    """Print detailed matchup breakdown"""
    print("\n" + "="*80)
    print(f"DETAILED MATCHUP: {team1.name} vs {team2.name}")
    print("="*80)
    
    prob, result = calculator.calculate_matchup_probability(team1, team2)
    
    print(f"\n{team1.name} Win Probability: {prob:.1%}")
    print(f"Category Wins: {result.team1_wins} - {result.team2_wins}")
    
    print("\nCategory Breakdown:")
    print("-" * 80)
    
    headers = ["Category", team1.name, team2.name, "Winner"]
    rows = []
    
    for category in Category:
        team1_score = result.category_scores[category]["team1"]
        team2_score = result.category_scores[category]["team2"]
        winner = result.category_wins[category]
        
        if category in [Category.FG_PCT, Category.FT_PCT]:
            rows.append([
                category.value,
                f"{team1_score:.3f}",
                f"{team2_score:.3f}",
                winner
            ])
        else:
            rows.append([
                category.value,
                f"{team1_score:.1f}",
                f"{team2_score:.1f}",
                winner
            ])
    
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(description="9CAT NBA Fantasy League Analyzer")
    parser.add_argument(
        "--teams",
        type=str,
        help="JSON file with team data",
        default=None
    )
    parser.add_argument(
        "--csv",
        type=str,
        help="CSV file with player data (standard format)",
        default=None
    )
    parser.add_argument(
        "--fantasypros",
        type=str,
        help="FantasyPros CSV file with projections",
        default=None
    )
    parser.add_argument(
        "--example",
        action="store_true",
        help="Use example league data"
    )
    parser.add_argument(
        "--matchup",
        nargs=2,
        metavar=("TEAM1", "TEAM2"),
        help="Show detailed matchup between two teams"
    )
    parser.add_argument(
        "--no-uncertainty",
        action="store_true",
        help="Disable uncertainty in probability calculations"
    )
    
    args = parser.parse_args()
    
    # Load teams
    if args.fantasypros:
        # Load from FantasyPros CSV
        print(f"Loading players from FantasyPros CSV: {args.fantasypros}")
        players = CSVDataLoader.load_fantasypros_csv(args.fantasypros)
        print(f"Loaded {len(players)} players from CSV")
        print("\nTo create teams, you need to assign players to teams.")
        print("For now, creating a single team with all players as an example.")
        print("Use the team_builder.py script to properly assign players to teams.")
        
        # Create a single team with all players as example
        team = Team(name="All Players", owner="Example")
        for player in players:
            team.add_player(player)
        teams = [team]
    elif args.example:
        teams = create_example_league()
    elif args.teams:
        # Load from JSON (you'd implement this)
        print("JSON loading not yet implemented")
        return
    elif args.csv:
        # Load from standard CSV format
        print(f"Loading players from CSV: {args.csv}")
        players = CSVDataLoader.load_from_csv(args.csv)
        print(f"Loaded {len(players)} players from CSV")
        print("\nTo create teams, you need to assign players to teams.")
        print("For now, creating a single team with all players as an example.")
        
        # Create a single team with all players as example
        team = Team(name="All Players", owner="Example")
        for player in players:
            team.add_player(player)
        teams = [team]
    else:
        teams = create_example_league()
        print("Using example league data. Use --example to explicitly enable.")
    
    # Initialize calculator
    calculator = CategoryCalculator(use_uncertainty=not args.no_uncertainty)
    
    # Show results
    print_team_stats(teams)
    print_category_rankings(calculator, teams)
    print_matchup_matrix(calculator, teams)
    
    # Show detailed matchup if requested
    if args.matchup:
        team1_name, team2_name = args.matchup
        team1 = next((t for t in teams if t.name == team1_name), None)
        team2 = next((t for t in teams if t.name == team2_name), None)
        
        if team1 and team2:
            print_detailed_matchup(team1, team2, calculator)
        else:
            print(f"Error: Could not find teams {team1_name} and/or {team2_name}")


if __name__ == "__main__":
    main()

