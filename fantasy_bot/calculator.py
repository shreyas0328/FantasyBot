"""
Category score calculator and matchup probability predictor
"""
import numpy as np
from typing import Dict, List, Tuple
from scipy import stats

from .models import Team, Category, MatchupResult


class CategoryCalculator:
    """Calculate category scores and matchup probabilities"""
    
    def __init__(self, use_uncertainty: bool = True):
        """
        Initialize calculator
        
        Args:
            use_uncertainty: If True, use statistical uncertainty in predictions
        """
        self.use_uncertainty = use_uncertainty
    
    def calculate_category_scores(self, team1: Team, team2: Team) -> Dict[Category, Dict[str, float]]:
        """
        Calculate category scores for both teams
        
        Returns:
            Dictionary mapping categories to team scores
        """
        team1_stats = team1.get_team_stats()
        team2_stats = team2.get_team_stats()
        
        scores = {}
        for category in Category:
            scores[category] = {
                "team1": team1_stats[category],
                "team2": team2_stats[category]
            }
        
        return scores
    
    def calculate_matchup_probability(
        self, 
        team1: Team, 
        team2: Team,
        num_simulations: int = 10000
    ) -> Tuple[float, MatchupResult]:
        """
        Calculate probability that team1 wins against team2
        
        Args:
            team1: First team
            team2: Second team
            num_simulations: Number of Monte Carlo simulations to run
        
        Returns:
            Tuple of (team1_win_probability, matchup_result)
        """
        if not self.use_uncertainty:
            # Simple deterministic calculation
            result = MatchupResult(team1=team1, team2=team2)
            result.category_scores = self.calculate_category_scores(team1, team2)
            result.calculate_winner()
            
            # Calculate win probability based on category wins
            total_categories = len(Category)
            if result.team1_wins > result.team2_wins:
                result.team1_win_probability = 1.0
            elif result.team2_wins > result.team1_wins:
                result.team1_win_probability = 0.0
            else:
                result.team1_win_probability = 0.5
            
            return result.team1_win_probability, result
        
        # Monte Carlo simulation with uncertainty
        team1_wins = 0
        
        # Get base stats
        team1_stats = team1.get_team_stats()
        team2_stats = team2.get_team_stats()
        
        # Estimate variance based on player count and typical game-to-game variation
        # This is a simplified model - in practice, you'd use historical variance
        variance_factor = 0.1  # 10% coefficient of variation
        
        for _ in range(num_simulations):
            team1_category_wins = 0
            team2_category_wins = 0
            
            for category in Category:
                # Sample from normal distribution around the mean
                team1_value = np.random.normal(
                    team1_stats[category],
                    abs(team1_stats[category] * variance_factor)
                )
                
                team2_value = np.random.normal(
                    team2_stats[category],
                    abs(team2_stats[category] * variance_factor)
                )
                
                # Determine winner for this category
                if category == Category.TO:
                    # Lower is better for turnovers
                    if team1_value < team2_value:
                        team1_category_wins += 1
                    elif team2_value < team1_value:
                        team2_category_wins += 1
                else:
                    # Higher is better for other categories
                    if team1_value > team2_value:
                        team1_category_wins += 1
                    elif team2_value > team1_value:
                        team2_category_wins += 1
            
            # Team1 wins if they win more categories
            if team1_category_wins > team2_category_wins:
                team1_wins += 1
        
        win_probability = team1_wins / num_simulations
        
        # Create result with deterministic scores
        result = MatchupResult(team1=team1, team2=team2)
        result.category_scores = self.calculate_category_scores(team1, team2)
        result.calculate_winner()
        result.team1_win_probability = win_probability
        
        return win_probability, result
    
    def calculate_all_matchups(
        self, 
        teams: List[Team]
    ) -> Dict[Tuple[str, str], Tuple[float, MatchupResult]]:
        """
        Calculate matchup probabilities for all team pairs
        
        Args:
            teams: List of all teams in the league
        
        Returns:
            Dictionary mapping (team1_name, team2_name) to (win_probability, matchup_result)
        """
        matchups = {}
        
        for i, team1 in enumerate(teams):
            for j, team2 in enumerate(teams):
                if i != j:
                    prob, result = self.calculate_matchup_probability(team1, team2)
                    matchups[(team1.name, team2.name)] = (prob, result)
        
        return matchups
    
    def get_team_category_rankings(self, teams: List[Team]) -> Dict[Category, List[Tuple[str, float]]]:
        """
        Rank all teams in each category
        
        Args:
            teams: List of all teams
        
        Returns:
            Dictionary mapping categories to sorted list of (team_name, score) tuples
        """
        rankings = {category: [] for category in Category}
        
        for team in teams:
            stats = team.get_team_stats()
            for category in Category:
                rankings[category].append((team.name, stats[category]))
        
        # Sort each category (descending for most, ascending for TO)
        for category in Category:
            if category == Category.TO:
                rankings[category].sort(key=lambda x: x[1])  # Ascending for TO
            else:
                rankings[category].sort(key=lambda x: x[1], reverse=True)  # Descending
        
        return rankings

