"""
FantasyBot - 9CAT NBA Fantasy League Analyzer
"""
from .models import Team, PlayerStats, Category, MatchupResult
from .calculator import CategoryCalculator
from .data_fetcher import NBAAPIFetcher, ManualDataEntry, CSVDataLoader

__version__ = "1.0.0"
__all__ = [
    "Team",
    "PlayerStats",
    "Category",
    "MatchupResult",
    "CategoryCalculator",
    "NBAAPIFetcher",
    "ManualDataEntry",
    "CSVDataLoader",
]

