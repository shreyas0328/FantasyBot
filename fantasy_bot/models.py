"""
Data models for NBA Fantasy League
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class Category(Enum):
    """9CAT NBA Fantasy Categories"""
    PTS = "Points"
    REB = "Rebounds"
    AST = "Assists"
    STL = "Steals"
    BLK = "Blocks"
    THREES = "3PM"
    FG_PCT = "FG%"
    FT_PCT = "FT%"
    TO = "Turnovers"


@dataclass
class PlayerStats:
    """Individual player statistics"""
    name: str
    team: str
    position: str
    games_played: int = 0
    
    # Counting stats
    points: float = 0.0
    rebounds: float = 0.0
    assists: float = 0.0
    steals: float = 0.0
    blocks: float = 0.0
    threes: float = 0.0
    turnovers: float = 0.0
    
    # Shooting stats
    fg_made: float = 0.0
    fg_attempted: float = 0.0
    ft_made: float = 0.0
    ft_attempted: float = 0.0
    
    @property
    def fg_percentage(self) -> float:
        """Calculate field goal percentage"""
        if self.fg_attempted == 0:
            return 0.0
        return self.fg_made / self.fg_attempted
    
    @property
    def ft_percentage(self) -> float:
        """Calculate free throw percentage"""
        if self.ft_attempted == 0:
            return 0.0
        return self.ft_made / self.ft_attempted
    
    def get_category_value(self, category: Category) -> float:
        """Get the value for a specific category"""
        category_map = {
            Category.PTS: self.points,
            Category.REB: self.rebounds,
            Category.AST: self.assists,
            Category.STL: self.steals,
            Category.BLK: self.blocks,
            Category.THREES: self.threes,
            Category.FG_PCT: self.fg_percentage,
            Category.FT_PCT: self.ft_percentage,
            Category.TO: self.turnovers,
        }
        return category_map[category]
    
    def get_per_game_stats(self) -> 'PlayerStats':
        """Get per-game statistics"""
        if self.games_played == 0:
            return self
        
        per_game = PlayerStats(
            name=self.name,
            team=self.team,
            position=self.position,
            games_played=1,
            points=self.points / self.games_played,
            rebounds=self.rebounds / self.games_played,
            assists=self.assists / self.games_played,
            steals=self.steals / self.games_played,
            blocks=self.blocks / self.games_played,
            threes=self.threes / self.games_played,
            turnovers=self.turnovers / self.games_played,
            fg_made=self.fg_made / self.games_played,
            fg_attempted=self.fg_attempted / self.games_played,
            ft_made=self.ft_made / self.games_played,
            ft_attempted=self.ft_attempted / self.games_played,
        )
        return per_game


@dataclass
class Team:
    """Fantasy team with roster"""
    name: str
    owner: str
    players: List[PlayerStats] = field(default_factory=list)
    
    def add_player(self, player: PlayerStats):
        """Add a player to the team"""
        self.players.append(player)
    
    def get_team_stats(self) -> Dict[Category, float]:
        """Calculate total team stats across all categories"""
        team_stats = {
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
        
        # For counting stats, sum them up
        for player in self.players:
            team_stats[Category.PTS] += player.points
            team_stats[Category.REB] += player.rebounds
            team_stats[Category.AST] += player.assists
            team_stats[Category.STL] += player.steals
            team_stats[Category.BLK] += player.blocks
            team_stats[Category.THREES] += player.threes
            team_stats[Category.TO] += player.turnovers
        
        # For percentages, calculate weighted average
        total_fg_made = sum(p.fg_made for p in self.players)
        total_fg_attempted = sum(p.fg_attempted for p in self.players)
        if total_fg_attempted > 0:
            team_stats[Category.FG_PCT] = total_fg_made / total_fg_attempted
        
        total_ft_made = sum(p.ft_made for p in self.players)
        total_ft_attempted = sum(p.ft_attempted for p in self.players)
        if total_ft_attempted > 0:
            team_stats[Category.FT_PCT] = total_ft_made / total_ft_attempted
        
        return team_stats
    
    def get_category_score(self, category: Category) -> float:
        """Get team's score for a specific category"""
        stats = self.get_team_stats()
        return stats[category]


@dataclass
class MatchupResult:
    """Result of a head-to-head matchup"""
    team1: Team
    team2: Team
    category_scores: Dict[Category, Dict[str, float]] = field(default_factory=dict)
    category_wins: Dict[Category, str] = field(default_factory=dict)
    team1_wins: int = 0
    team2_wins: int = 0
    team1_win_probability: float = 0.0
    
    def calculate_winner(self):
        """Calculate category wins and overall winner"""
        self.team1_wins = 0
        self.team2_wins = 0
        
        for category in Category:
            team1_score = self.category_scores[category]["team1"]
            team2_score = self.category_scores[category]["team2"]
            
            # For turnovers, lower is better
            if category == Category.TO:
                if team1_score < team2_score:
                    self.category_wins[category] = self.team1.name
                    self.team1_wins += 1
                elif team2_score < team1_score:
                    self.category_wins[category] = self.team2.name
                    self.team2_wins += 1
                else:
                    self.category_wins[category] = "Tie"
            else:
                # For all other categories, higher is better
                if team1_score > team2_score:
                    self.category_wins[category] = self.team1.name
                    self.team1_wins += 1
                elif team2_score > team1_score:
                    self.category_wins[category] = self.team2.name
                    self.team2_wins += 1
                else:
                    self.category_wins[category] = "Tie"

