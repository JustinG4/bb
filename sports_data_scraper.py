"""
Sports Data Scraper for collecting fixtures, odds, and team information
"""

import asyncio
import aiohttp
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import re
from dataclasses import dataclass
import pandas as pd

@dataclass
class Match:
    """Match data structure"""
    home_team: str
    away_team: str
    date: datetime
    league: str
    odds: Dict[str, float]
    venue: str = ""
    status: str = "scheduled"

@dataclass
class Team:
    """Team data structure"""
    name: str
    league: str
    position: Optional[int] = None
    points: Optional[int] = None
    form: List[str] = None
    injuries: List[str] = None
    recent_news: List[str] = None

class SportsDataScraper:
    """Main sports data scraper class"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # API endpoints (you'll need to get actual API keys)
        self.sports_api_base = "https://api.football-data.org/v4"
        self.odds_api_base = "https://api.the-odds-api.com/v4"
        self.news_api_base = "https://newsapi.org/v2"
        
    def scrape_fixtures(self, query: str, league: str = None) -> Dict[str, Any]:
        """
        Scrape sports fixtures based on query
        
        Args:
            query: Natural language query (e.g., "Italian Soccer")
            league: Specific league filter
            
        Returns:
            Dictionary containing fixtures and related data
        """
        try:
            # Parse query to determine leagues and competitions
            leagues = self._parse_query_to_leagues(query)
            
            all_matches = []
            all_teams = {}
            
            for league_info in leagues:
                # Get fixtures for this league
                matches = self._get_league_fixtures(league_info['id'], league_info['name'])
                all_matches.extend(matches)
                
                # Get team information
                teams = self._get_league_teams(league_info['id'], league_info['name'])
                all_teams.update(teams)
            
            return {
                "query": query,
                "leagues": [l['name'] for l in leagues],
                "matches": [self._match_to_dict(m) for m in all_matches],
                "teams": {k: self._team_to_dict(v) for k, v in all_teams.items()},
                "total_matches": len(all_matches),
                "scraped_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error scraping fixtures: {e}")
            return self._get_mock_fixtures(query)
    
    def _parse_query_to_leagues(self, query: str) -> List[Dict[str, Any]]:
        """Parse natural language query to determine relevant leagues"""
        query_lower = query.lower()
        
        league_mappings = {
            "italian soccer": [
                {"id": "SA", "name": "Serie A", "country": "Italy"},
                {"id": "SB", "name": "Serie B", "country": "Italy"}
            ],
            "premier league": [
                {"id": "PL", "name": "Premier League", "country": "England"}
            ],
            "spanish soccer": [
                {"id": "PD", "name": "La Liga", "country": "Spain"},
                {"id": "SD", "name": "Segunda División", "country": "Spain"}
            ],
            "german soccer": [
                {"id": "BL1", "name": "Bundesliga", "country": "Germany"},
                {"id": "BL2", "name": "2. Bundesliga", "country": "Germany"}
            ],
            "french soccer": [
                {"id": "FL1", "name": "Ligue 1", "country": "France"},
                {"id": "FL2", "name": "Ligue 2", "country": "France"}
            ]
        }
        
        # Check for exact matches first
        for key, leagues in league_mappings.items():
            if key in query_lower:
                return leagues
        
        # Check for country/league keywords
        if any(word in query_lower for word in ["italy", "italian", "serie"]):
            return league_mappings["italian soccer"]
        elif any(word in query_lower for word in ["england", "premier", "epl"]):
            return league_mappings["premier league"]
        elif any(word in query_lower for word in ["spain", "spanish", "la liga"]):
            return league_mappings["spanish soccer"]
        elif any(word in query_lower for word in ["germany", "german", "bundesliga"]):
            return league_mappings["german soccer"]
        elif any(word in query_lower for word in ["france", "french", "ligue"]):
            return league_mappings["french soccer"]
        
        # Default to major European leagues
        return [
            {"id": "PL", "name": "Premier League", "country": "England"},
            {"id": "SA", "name": "Serie A", "country": "Italy"},
            {"id": "PD", "name": "La Liga", "country": "Spain"},
            {"id": "BL1", "name": "Bundesliga", "country": "Germany"}
        ]
    
    def _get_league_fixtures(self, league_id: str, league_name: str) -> List[Match]:
        """Get fixtures for a specific league"""
        try:
            # In a real implementation, you'd call the actual API
            # For now, return mock data
            return self._get_mock_league_fixtures(league_name)
        except Exception as e:
            print(f"Error getting fixtures for {league_name}: {e}")
            return []
    
    def _get_league_teams(self, league_id: str, league_name: str) -> Dict[str, Team]:
        """Get teams for a specific league"""
        try:
            # In a real implementation, you'd call the actual API
            # For now, return mock data
            return self._get_mock_league_teams(league_name)
        except Exception as e:
            print(f"Error getting teams for {league_name}: {e}")
            return {}
    
    def get_team_news(self, team_name: str) -> Dict[str, Any]:
        """Get latest news and injury reports for a team"""
        try:
            # In a real implementation, you'd scrape news websites or use news APIs
            return {
                "team": team_name,
                "injuries": [
                    {"player": "John Doe", "injury": "Hamstring", "expected_return": "2 weeks"},
                    {"player": "Jane Smith", "injury": "Ankle", "expected_return": "1 week"}
                ],
                "recent_news": [
                    f"{team_name} signs new striker for €20M",
                    f"{team_name} manager confident ahead of next match",
                    f"Key player returns from injury for {team_name}"
                ],
                "form": ["W", "W", "L", "W", "D"],  # Last 5 matches
                "last_updated": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error getting team news for {team_name}: {e}")
            return {"team": team_name, "injuries": [], "recent_news": [], "form": []}
    
    def _get_mock_fixtures(self, query: str) -> Dict[str, Any]:
        """Return mock fixtures for testing"""
        return {
            "query": query,
            "leagues": ["Serie A", "Serie B"],
            "matches": [
                {
                    "home_team": "AC Milan",
                    "away_team": "Empoli",
                    "date": "2025-08-22T11:45:00",
                    "league": "Serie A",
                    "odds": {"home": 1.65, "draw": 3.8, "away": 5.2},
                    "venue": "San Siro"
                },
                {
                    "home_team": "Juventus",
                    "away_team": "Inter Milan",
                    "date": "2025-08-22T11:45:00",
                    "league": "Serie A",
                    "odds": {"home": 2.1, "draw": 3.2, "away": 3.5},
                    "venue": "Allianz Stadium"
                },
                {
                    "home_team": "Napoli",
                    "away_team": "Parma",
                    "date": "2025-08-22T11:45:00",
                    "league": "Serie A",
                    "odds": {"home": 1.4, "draw": 4.5, "away": 7.0},
                    "venue": "Stadio Diego Armando Maradona"
                },
                {
                    "home_team": "AS Roma",
                    "away_team": "Vitesse",
                    "date": "2025-08-22T11:45:00",
                    "league": "Serie A",
                    "odds": {"home": 1.8, "draw": 3.6, "away": 4.2},
                    "venue": "Stadio Olimpico"
                }
            ],
            "teams": {
                "AC Milan": {
                    "name": "AC Milan",
                    "league": "Serie A",
                    "position": 3,
                    "points": 45,
                    "form": ["W", "W", "L", "W", "W"]
                },
                "Empoli": {
                    "name": "Empoli",
                    "league": "Serie A",
                    "position": 12,
                    "points": 28,
                    "form": ["L", "L", "D", "W", "L"]
                }
            },
            "total_matches": 4,
            "scraped_at": datetime.now().isoformat()
        }
    
    def _get_mock_league_fixtures(self, league_name: str) -> List[Match]:
        """Get mock fixtures for a league"""
        if league_name == "Serie A":
            return [
                Match(
                    home_team="AC Milan",
                    away_team="Empoli",
                    date=datetime.now() + timedelta(days=1),
                    league="Serie A",
                    odds={"home": 1.65, "draw": 3.8, "away": 5.2},
                    venue="San Siro"
                ),
                Match(
                    home_team="Juventus",
                    away_team="Inter Milan",
                    date=datetime.now() + timedelta(days=1),
                    league="Serie A",
                    odds={"home": 2.1, "draw": 3.2, "away": 3.5},
                    venue="Allianz Stadium"
                ),
                Match(
                    home_team="Napoli",
                    away_team="Parma",
                    date=datetime.now() + timedelta(days=1),
                    league="Serie A",
                    odds={"home": 1.4, "draw": 4.5, "away": 7.0},
                    venue="Stadio Diego Armando Maradona"
                ),
                Match(
                    home_team="AS Roma",
                    away_team="Vitesse",
                    date=datetime.now() + timedelta(days=1),
                    league="Serie A",
                    odds={"home": 1.8, "draw": 3.6, "away": 4.2},
                    venue="Stadio Olimpico"
                )
            ]
        return []
    
    def _get_mock_league_teams(self, league_name: str) -> Dict[str, Team]:
        """Get mock teams for a league"""
        if league_name == "Serie A":
            return {
                "AC Milan": Team(
                    name="AC Milan",
                    league="Serie A",
                    position=3,
                    points=45,
                    form=["W", "W", "L", "W", "W"],
                    injuries=["Player A (hamstring)", "Player B (ankle)"],
                    recent_news=["Milan signs new striker", "Key player returns"]
                ),
                "Empoli": Team(
                    name="Empoli",
                    league="Serie A",
                    position=12,
                    points=28,
                    form=["L", "L", "D", "W", "L"],
                    injuries=["Main striker (knee)"],
                    recent_news=["Empoli struggles with injuries"]
                )
            }
        return {}
    
    def _match_to_dict(self, match: Match) -> Dict[str, Any]:
        """Convert Match object to dictionary"""
        return {
            "home_team": match.home_team,
            "away_team": match.away_team,
            "date": match.date.isoformat(),
            "league": match.league,
            "odds": match.odds,
            "venue": match.venue,
            "status": match.status
        }
    
    def _team_to_dict(self, team: Team) -> Dict[str, Any]:
        """Convert Team object to dictionary"""
        return {
            "name": team.name,
            "league": team.league,
            "position": team.position,
            "points": team.points,
            "form": team.form or [],
            "injuries": team.injuries or [],
            "recent_news": team.recent_news or []
        }

