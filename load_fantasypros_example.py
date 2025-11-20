"""
Example: Load and analyze FantasyPros CSV data
"""
from fantasy_bot import Team, CategoryCalculator, Category
from fantasy_bot.data_fetcher import CSVDataLoader


def main():
    # Load players from FantasyPros CSV
    csv_file = "FantasyPros_Rest_of_Season_NBA_Projections___Fantasy_Basketball.csv"
    print(f"Loading players from {csv_file}...")
    players = CSVDataLoader.load_fantasypros_csv(csv_file)
    print(f"Loaded {len(players)} players\n")
    
    # Show top 10 players by points per game
    print("Top 10 Players by Points Per Game:")
    print("-" * 60)
    sorted_players = sorted(players, key=lambda p: p.points / p.games_played, reverse=True)
    for i, player in enumerate(sorted_players[:10], 1):
        ppg = player.points / player.games_played
        print(f"{i}. {player.name:30s} ({player.team}) - {ppg:.1f} PPG")
    
    # Create example teams
    print("\n" + "="*80)
    print("Creating Example Teams")
    print("="*80)
    
    # Team 1: Top scoring players
    team1 = Team(name="Team Alpha", owner="Alice")
    for player in sorted_players[:5]:
        team1.add_player(player)
        print(f"Added {player.name} to Team Alpha")
    
    # Team 2: Next 5 players
    team2 = Team(name="Team Beta", owner="Bob")
    for player in sorted_players[5:10]:
        team2.add_player(player)
        print(f"Added {player.name} to Team Beta")
    
    # Team 3: Balanced team (mix of different positions)
    team3 = Team(name="Team Gamma", owner="Charlie")
    # Get players from different positions
    centers = [p for p in players if 'C' in p.position][:2]
    guards = [p for p in players if any(pos in p.position for pos in ['PG', 'SG'])][:2]
    forwards = [p for p in players if any(pos in p.position for pos in ['SF', 'PF'])][:1]
    
    for player in centers + guards + forwards:
        team3.add_player(player)
        print(f"Added {player.name} to Team Gamma")
    
    teams = [team1, team2, team3]
    
    # Calculate matchup probabilities
    print("\n" + "="*80)
    print("MATCHUP PROBABILITIES")
    print("="*80)
    
    calculator = CategoryCalculator(use_uncertainty=True)
    
    for i, team1 in enumerate(teams):
        for team2 in teams[i+1:]:
            prob, result = calculator.calculate_matchup_probability(team1, team2)
            print(f"\n{team1.name} vs {team2.name}")
            print(f"  Win Probability: {prob:.1%}")
            print(f"  Category Wins: {result.team1_wins} - {result.team2_wins}")
            
            # Show category breakdown
            print("  Category Scores:")
            for category in Category:
                t1_score = result.category_scores[category]["team1"]
                t2_score = result.category_scores[category]["team2"]
                winner = result.category_wins[category]
                
                if category in [Category.FG_PCT, Category.FT_PCT]:
                    print(f"    {category.value:12s}: {t1_score:.3f} vs {t2_score:.3f} -> {winner}")
                else:
                    print(f"    {category.value:12s}: {t1_score:.1f} vs {t2_score:.1f} -> {winner}")
    
    # Show team category rankings
    print("\n" + "="*80)
    print("TEAM CATEGORY RANKINGS")
    print("="*80)
    
    rankings = calculator.get_team_category_rankings(teams)
    
    for category in Category:
        print(f"\n{category.value}:")
        for rank, (team_name, score) in enumerate(rankings[category], 1):
            if category in [Category.FG_PCT, Category.FT_PCT]:
                print(f"  {rank}. {team_name}: {score:.3f}")
            else:
                print(f"  {rank}. {team_name}: {score:.1f}")


if __name__ == "__main__":
    main()

