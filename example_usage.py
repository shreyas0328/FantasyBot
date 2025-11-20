"""
Example usage of FantasyBot
"""
from fantasy_bot import Team, PlayerStats, CategoryCalculator, Category
from fantasy_bot.data_fetcher import ManualDataEntry


def main():
    # Create teams
    team1 = Team(name="Team Alpha", owner="Alice")
    team2 = Team(name="Team Beta", owner="Bob")
    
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
    
    team1.add_player(lebron)
    team1.add_player(curry)
    
    # Add players to team 2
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
    
    team2.add_player(durant)
    team2.add_player(luka)
    
    # Initialize calculator
    calculator = CategoryCalculator(use_uncertainty=True)
    
    # Calculate matchup probability
    prob, result = calculator.calculate_matchup_probability(team1, team2)
    
    print(f"{team1.name} vs {team2.name}")
    print(f"Win Probability: {prob:.1%}")
    print(f"Category Wins: {result.team1_wins} - {result.team2_wins}")
    print("\nCategory Scores:")
    for category in Category:
        team1_score = result.category_scores[category]["team1"]
        team2_score = result.category_scores[category]["team2"]
        winner = result.category_wins[category]
        print(f"{category.value}: {team1.name}={team1_score:.2f}, {team2.name}={team2_score:.2f} -> {winner}")
    
    # Get all matchups for multiple teams
    teams = [team1, team2]
    all_matchups = calculator.calculate_all_matchups(teams)
    
    print("\n\nAll Matchups:")
    for (t1_name, t2_name), (win_prob, _) in all_matchups.items():
        print(f"{t1_name} beats {t2_name}: {win_prob:.1%}")


if __name__ == "__main__":
    main()

