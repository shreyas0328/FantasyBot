"""
Data fetcher for NBA player statistics
Supports multiple data sources
"""
import requests
from typing import List, Optional, Dict
import json

from .models import PlayerStats


class NBAAPIFetcher:
    """Fetch player data from NBA API or similar sources"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize fetcher
        
        Args:
            api_key: Optional API key for premium data sources
        """
        self.api_key = api_key
        self.base_url = "https://stats.nba.com/stats"
    
    def fetch_player_stats(
        self, 
        player_name: str,
        season: str = "2023-24"
    ) -> Optional[PlayerStats]:
        """
        Fetch player statistics by name
        
        Args:
            player_name: Name of the player
            season: Season in format "YYYY-YY"
        
        Returns:
            PlayerStats object or None if not found
        """
        # This is a template - you'll need to implement actual API calls
        # For now, returns None to indicate manual data entry needed
        return None
    
    def fetch_player_by_id(
        self,
        player_id: int,
        season: str = "2023-24"
    ) -> Optional[PlayerStats]:
        """
        Fetch player statistics by NBA player ID
        
        Args:
            player_id: NBA player ID
            season: Season in format "YYYY-YY"
        
        Returns:
            PlayerStats object or None if not found
        """
        # Template for API implementation
        return None


class ManualDataEntry:
    """Helper class for manual data entry"""
    
    @staticmethod
    def create_player_from_dict(data: Dict) -> PlayerStats:
        """
        Create PlayerStats from dictionary
        
        Args:
            data: Dictionary with player stats
        
        Example:
            data = {
                "name": "LeBron James",
                "team": "LAL",
                "position": "SF",
                "games_played": 71,
                "points": 25.0,
                "rebounds": 7.3,
                "assists": 8.3,
                "steals": 1.3,
                "blocks": 0.5,
                "threes": 2.1,
                "turnovers": 3.5,
                "fg_made": 9.5,
                "fg_attempted": 18.2,
                "ft_made": 4.0,
                "ft_attempted": 5.1
            }
        """
        return PlayerStats(
            name=data.get("name", ""),
            team=data.get("team", ""),
            position=data.get("position", ""),
            games_played=data.get("games_played", 0),
            points=data.get("points", 0.0),
            rebounds=data.get("rebounds", 0.0),
            assists=data.get("assists", 0.0),
            steals=data.get("steals", 0.0),
            blocks=data.get("blocks", 0.0),
            threes=data.get("threes", 0.0),
            turnovers=data.get("turnovers", 0.0),
            fg_made=data.get("fg_made", 0.0),
            fg_attempted=data.get("fg_attempted", 0.0),
            ft_made=data.get("ft_made", 0.0),
            ft_attempted=data.get("ft_attempted", 0.0),
        )
    
    @staticmethod
    def create_player_from_per_game(
        name: str,
        team: str,
        position: str,
        games_played: int,
        ppg: float,
        rpg: float,
        apg: float,
        spg: float,
        bpg: float,
        threes_pg: float,
        topg: float,
        fg_pct: float,
        ft_pct: float,
        fga_pg: float,
        fta_pg: float
    ) -> PlayerStats:
        """
        Create PlayerStats from per-game averages
        
        Args:
            name: Player name
            team: Team abbreviation
            position: Player position
            games_played: Number of games played
            ppg: Points per game
            rpg: Rebounds per game
            apg: Assists per game
            spg: Steals per game
            bpg: Blocks per game
            threes_pg: Three-pointers per game
            topg: Turnovers per game
            fg_pct: Field goal percentage
            ft_pct: Free throw percentage
            fga_pg: Field goal attempts per game
            fta_pg: Free throw attempts per game
        """
        total_fga = fga_pg * games_played
        total_fgm = total_fga * fg_pct
        total_fta = fta_pg * games_played
        total_ftm = total_fta * ft_pct
        
        return PlayerStats(
            name=name,
            team=team,
            position=position,
            games_played=games_played,
            points=ppg * games_played,
            rebounds=rpg * games_played,
            assists=apg * games_played,
            steals=spg * games_played,
            blocks=bpg * games_played,
            threes=threes_pg * games_played,
            turnovers=topg * games_played,
            fg_made=total_fgm,
            fg_attempted=total_fga,
            ft_made=total_ftm,
            ft_attempted=total_fta,
        )


class CSVDataLoader:
    """Load player data from CSV files"""
    
    @staticmethod
    def load_from_csv(filepath: str) -> List[PlayerStats]:
        """
        Load player stats from CSV file
        
        Expected CSV format:
        name,team,position,games_played,points,rebounds,assists,steals,blocks,threes,turnovers,fg_made,fg_attempted,ft_made,ft_attempted
        
        Args:
            filepath: Path to CSV file
        
        Returns:
            List of PlayerStats objects
        """
        import csv
        
        players = []
        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                player = PlayerStats(
                    name=row['name'],
                    team=row['team'],
                    position=row['position'],
                    games_played=int(row.get('games_played', 0)),
                    points=float(row.get('points', 0)),
                    rebounds=float(row.get('rebounds', 0)),
                    assists=float(row.get('assists', 0)),
                    steals=float(row.get('steals', 0)),
                    blocks=float(row.get('blocks', 0)),
                    threes=float(row.get('threes', 0)),
                    turnovers=float(row.get('turnovers', 0)),
                    fg_made=float(row.get('fg_made', 0)),
                    fg_attempted=float(row.get('fg_attempted', 0)),
                    ft_made=float(row.get('ft_made', 0)),
                    ft_attempted=float(row.get('ft_attempted', 0)),
                )
                players.append(player)
        
        return players
    
    @staticmethod
    def load_fantasypros_csv(filepath: str) -> List[PlayerStats]:
        """
        Load player stats from FantasyPros CSV format
        
        Expected CSV format:
        Player,Team,Positions,PTS,REB,AST,BLK,STL,FG%,FT%,3PM,GP,MIN,TO
        
        Where stats are per-game averages and percentages are strings like ".517"
        
        Args:
            filepath: Path to FantasyPros CSV file
        
        Returns:
            List of PlayerStats objects
        """
        import csv
        
        players = []
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Skip empty rows
                if not row.get('Player') or not row.get('Player').strip():
                    continue
                
                # Parse basic info
                name = row['Player'].strip().strip('"')
                team = row['Team'].strip().strip('"')
                positions = row.get('Positions', '').strip().strip('"')
                # Use first position if multiple
                position = positions.split(',')[0].split()[0] if positions else 'N/A'
                
                # Parse per-game stats
                try:
                    ppg = float(row['PTS'].strip().strip('"'))
                    rpg = float(row['REB'].strip().strip('"'))
                    apg = float(row['AST'].strip().strip('"'))
                    bpg = float(row['BLK'].strip().strip('"'))
                    spg = float(row['STL'].strip().strip('"'))
                    threes_pg = float(row['3PM'].strip().strip('"'))
                    topg = float(row['TO'].strip().strip('"'))
                    gp = int(float(row['GP'].strip().strip('"')))  # Handle "0" as int
                except (ValueError, KeyError) as e:
                    # Skip rows with invalid data
                    continue
                
                # Parse percentages (format: ".517" -> 0.517)
                fg_pct_str = row.get('FG%', '0').strip().strip('"')
                ft_pct_str = row.get('FT%', '0').strip().strip('"')
                
                try:
                    fg_pct = float(fg_pct_str) if fg_pct_str else 0.0
                    ft_pct = float(ft_pct_str) if ft_pct_str else 0.0
                except ValueError:
                    fg_pct = 0.0
                    ft_pct = 0.0
                
                # Skip players with 0 games played
                if gp == 0:
                    continue
                
                # Estimate FGA and FTA from points and percentages
                # Formula: PTS ≈ 2*FGM + 3PM*3 + FTM
                # We need to estimate FGA and FTA
                # Rough estimate: FGA ≈ (PTS - 3PM*3) / 2 / FG% (if FG% > 0)
                # For FTA, estimate based on typical FTA/FGA ratio (~0.3-0.4)
                
                if fg_pct > 0:
                    # Estimate FGA: points from 2s = PTS - 3PM*3 - FTM
                    # We don't know FTM yet, so estimate FGA first
                    # Typical: FGA ≈ PTS / (2 * FG% + 0.3 * 3PM / FGA_ratio)
                    # Simpler: FGA ≈ (PTS - 3PM*3) / (2 * FG%) + 3PM
                    estimated_fga_pg = max(0, (ppg - threes_pg * 3) / (2 * fg_pct) + threes_pg)
                    # Cap at reasonable range (5-30 FGA per game)
                    estimated_fga_pg = max(5, min(30, estimated_fga_pg))
                else:
                    estimated_fga_pg = 10.0  # Default
                
                # Estimate FTA: typical ratio is ~0.3-0.4 of FGA, but varies
                # Use a more sophisticated estimate: FTA ≈ (PTS * 0.3) / FT% if FT% > 0
                if ft_pct > 0:
                    # Estimate FTM from points: FTM ≈ (PTS - 2*FGM - 3PM*3)
                    # But we don't have FGM, so use: FTA ≈ PTS * 0.25 / FT%
                    estimated_fta_pg = max(0, ppg * 0.25 / ft_pct)
                    estimated_fta_pg = max(0, min(15, estimated_fta_pg))  # Cap at 15
                else:
                    estimated_fta_pg = 3.0  # Default
                
                # Calculate totals
                total_fga = estimated_fga_pg * gp
                total_fgm = total_fga * fg_pct
                total_fta = estimated_fta_pg * gp
                total_ftm = total_fta * ft_pct
                
                player = PlayerStats(
                    name=name,
                    team=team,
                    position=position,
                    games_played=gp,
                    points=ppg * gp,
                    rebounds=rpg * gp,
                    assists=apg * gp,
                    steals=spg * gp,
                    blocks=bpg * gp,
                    threes=threes_pg * gp,
                    turnovers=topg * gp,
                    fg_made=total_fgm,
                    fg_attempted=total_fga,
                    ft_made=total_ftm,
                    ft_attempted=total_fta,
                )
                players.append(player)
        
        return players

