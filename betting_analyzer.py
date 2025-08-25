"""
Betting Analysis Engine for evaluating matches and generating recommendations
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import json
import math

@dataclass
class MatchAnalysis:
    """Match analysis result"""
    home_team: str
    away_team: str
    predicted_winner: str
    predicted_score: str
    feasibility_score: int
    reasoning: str
    confidence_factors: Dict[str, float]
    recommended_bets: List[Dict[str, Any]]

@dataclass
class ParlayRecommendation:
    """Parlay betting recommendation"""
    matches: List[str]
    bet_types: List[str]
    combined_odds: float
    feasibility_score: int
    potential_payout: Dict[str, float]
    reasoning: str

class BettingAnalyzer:
    """Main betting analysis engine"""
    
    def __init__(self):
        self.form_weights = {
            'W': 1.0,
            'D': 0.5,
            'L': 0.0
        }
        
        # Weights for different factors in feasibility calculation
        self.feasibility_weights = {
            'form': 0.25,
            'head_to_head': 0.20,
            'injuries': 0.15,
            'home_advantage': 0.15,
            'league_position': 0.15,
            'recent_news': 0.10
        }
    
    def analyze_match(self, match_data: Dict[str, Any], team_data: Dict[str, Any]) -> MatchAnalysis:
        """
        Analyze a single match and generate betting recommendation
        
        Args:
            match_data: Match information
            team_data: Team statistics and information
            
        Returns:
            MatchAnalysis with prediction and reasoning
        """
        home_team = match_data['home_team']
        away_team = match_data['away_team']
        
        # Get team information
        home_info = team_data.get(home_team, {})
        away_info = team_data.get(away_team, {})
        
        # Calculate various factors
        form_score = self._calculate_form_score(home_info, away_info)
        position_score = self._calculate_position_score(home_info, away_info)
        injury_score = self._calculate_injury_impact(home_info, away_info)
        home_advantage = self._calculate_home_advantage(match_data)
        
        # Calculate overall feasibility score
        feasibility_score = self._calculate_feasibility_score({
            'form': form_score,
            'position': position_score,
            'injury': injury_score,
            'home_advantage': home_advantage
        })
        
        # Generate prediction
        prediction = self._generate_prediction(
            home_team, away_team, 
            form_score, position_score, injury_score, home_advantage
        )
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            home_team, away_team, home_info, away_info,
            form_score, position_score, injury_score
        )
        
        # Generate recommended bets
        recommended_bets = self._generate_bet_recommendations(
            match_data, prediction, feasibility_score
        )
        
        return MatchAnalysis(
            home_team=home_team,
            away_team=away_team,
            predicted_winner=prediction['winner'],
            predicted_score=prediction['score'],
            feasibility_score=feasibility_score,
            reasoning=reasoning,
            confidence_factors={
                'form': form_score,
                'position': position_score,
                'injury': injury_score,
                'home_advantage': home_advantage
            },
            recommended_bets=recommended_bets
        )
    
    def _calculate_form_score(self, home_info: Dict, away_info: Dict) -> float:
        """Calculate form-based score (0-100)"""
        home_form = home_info.get('form', [])
        away_form = away_info.get('form', [])
        
        if not home_form or not away_form:
            return 50.0  # Neutral if no form data
        
        home_form_value = sum(self.form_weights.get(result, 0) for result in home_form[-5:])
        away_form_value = sum(self.form_weights.get(result, 0) for result in away_form[-5:])
        
        # Normalize to 0-100 scale
        total_possible = 5.0  # 5 wins = 5.0
        home_percentage = (home_form_value / total_possible) * 100
        away_percentage = (away_form_value / total_possible) * 100
        
        # Return advantage score (-100 to +100, positive favors home)
        return home_percentage - away_percentage
    
    def _calculate_position_score(self, home_info: Dict, away_info: Dict) -> float:
        """Calculate league position-based score"""
        home_pos = home_info.get('position', 10)
        away_pos = away_info.get('position', 10)
        
        if home_pos is None or away_pos is None:
            return 0.0
        
        # Lower position number is better, so invert the calculation
        # Position difference normalized to -100 to +100 scale
        max_teams = 20  # Assume 20 teams in league
        position_diff = (away_pos - home_pos) / max_teams * 100
        
        return max(-100, min(100, position_diff))
    
    def _calculate_injury_impact(self, home_info: Dict, away_info: Dict) -> float:
        """Calculate injury impact score"""
        home_injuries = len(home_info.get('injuries', []))
        away_injuries = len(away_info.get('injuries', []))
        
        # More injuries = negative impact
        injury_diff = away_injuries - home_injuries
        
        # Normalize to -100 to +100 scale (max 5 injuries assumed significant)
        return max(-100, min(100, injury_diff * 20))
    
    def _calculate_home_advantage(self, match_data: Dict) -> float:
        """Calculate home advantage (typically 10-15 points)"""
        return 12.0  # Standard home advantage
    
    def _calculate_feasibility_score(self, factors: Dict[str, float]) -> int:
        """Calculate overall feasibility score (0-100)"""
        weighted_score = 0
        
        # Normalize factors to 0-100 scale and apply weights
        for factor, value in factors.items():
            if factor in self.feasibility_weights:
                # Convert -100 to +100 range to 0-100 range
                normalized_value = (value + 100) / 2
                weighted_score += normalized_value * self.feasibility_weights[factor]
        
        # Add base confidence
        base_confidence = 50
        final_score = base_confidence + (weighted_score - 50)
        
        return max(0, min(100, int(final_score)))
    
    def _generate_prediction(self, home_team: str, away_team: str, 
                           form_score: float, position_score: float, 
                           injury_score: float, home_advantage: float) -> Dict[str, str]:
        """Generate match prediction"""
        total_advantage = form_score + position_score + injury_score + home_advantage
        
        if total_advantage > 20:
            winner = home_team
            score = self._generate_score(home_team, away_team, "home_win")
        elif total_advantage < -20:
            winner = away_team
            score = self._generate_score(home_team, away_team, "away_win")
        else:
            # Close match, slight home advantage
            winner = home_team if total_advantage >= 0 else away_team
            score = self._generate_score(home_team, away_team, "close")
        
        return {
            'winner': winner,
            'score': score
        }
    
    def _generate_score(self, home_team: str, away_team: str, match_type: str) -> str:
        """Generate predicted score based on match type"""
        score_patterns = {
            'home_win': ['2-0', '3-1', '2-1', '3-0'],
            'away_win': ['0-2', '1-3', '1-2', '0-3'],
            'close': ['1-1', '2-1', '1-2', '2-2']
        }
        
        import random
        return random.choice(score_patterns.get(match_type, ['1-1']))
    
    def _generate_reasoning(self, home_team: str, away_team: str,
                          home_info: Dict, away_info: Dict,
                          form_score: float, position_score: float, 
                          injury_score: float) -> str:
        """Generate detailed reasoning for the prediction"""
        reasons = []
        
        # Form analysis
        if abs(form_score) > 30:
            better_form = home_team if form_score > 0 else away_team
            reasons.append(f"{better_form} has significantly better recent form")
        
        # Position analysis
        if abs(position_score) > 25:
            better_position = home_team if position_score > 0 else away_team
            reasons.append(f"{better_position} is higher in the league table")
        
        # Injury analysis
        home_injuries = home_info.get('injuries', [])
        away_injuries = away_info.get('injuries', [])
        
        if len(home_injuries) > len(away_injuries):
            reasons.append(f"{home_team} has more injury concerns")
        elif len(away_injuries) > len(home_injuries):
            reasons.append(f"{away_team} has more injury concerns")
        
        # Add specific injury details if available
        if away_injuries and any('striker' in inj.lower() for inj in away_injuries):
            reasons.append(f"{away_team} is missing key attacking players")
        
        # Home advantage
        reasons.append(f"{home_team} has home advantage")
        
        return ". ".join(reasons) + "."
    
    def _generate_bet_recommendations(self, match_data: Dict, prediction: Dict, 
                                    feasibility_score: int) -> List[Dict[str, Any]]:
        """Generate specific bet recommendations"""
        recommendations = []
        odds = match_data.get('odds', {})
        
        # Moneyline bet
        if prediction['winner'] == match_data['home_team']:
            recommendations.append({
                'type': 'moneyline',
                'selection': match_data['home_team'],
                'odds': odds.get('home', 2.0),
                'confidence': feasibility_score
            })
        else:
            recommendations.append({
                'type': 'moneyline',
                'selection': match_data['away_team'],
                'odds': odds.get('away', 2.0),
                'confidence': feasibility_score
            })
        
        # Over/Under recommendations based on predicted score
        predicted_goals = sum(int(x) for x in prediction['score'].split('-'))
        if predicted_goals >= 3:
            recommendations.append({
                'type': 'over_under',
                'selection': 'over_2.5',
                'odds': 1.8,
                'confidence': feasibility_score - 10
            })
        
        return recommendations
    
    def analyze_head_to_head(self, team1: str, team2: str) -> Dict[str, Any]:
        """Analyze head-to-head statistics between two teams"""
        # Mock head-to-head data for demonstration
        return {
            'team1': team1,
            'team2': team2,
            'last_10_matches': {
                f'{team1}_wins': 6,
                f'{team2}_wins': 3,
                'draws': 1
            },
            'last_meeting': {
                'date': '2024-03-15',
                'result': f'{team1} 2-1 {team2}',
                'venue': 'home'
            },
            'goal_statistics': {
                'avg_goals_team1': 1.8,
                'avg_goals_team2': 1.2,
                'avg_total_goals': 3.0
            },
            'trends': [
                f'{team1} has won 6 of the last 10 meetings',
                f'Matches between these teams average 3 goals',
                f'{team1} performs better at home in this fixture'
            ]
        }
    
    def calculate_odds(self, match_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate betting odds and potential payouts"""
        base_odds = match_data.get('odds', {'home': 2.0, 'draw': 3.0, 'away': 2.5})
        
        return {
            'match': f"{match_data['home_team']} vs {match_data['away_team']}",
            'odds': base_odds,
            'implied_probability': {
                'home': round(1 / base_odds['home'] * 100, 1),
                'draw': round(1 / base_odds['draw'] * 100, 1),
                'away': round(1 / base_odds['away'] * 100, 1)
            },
            'potential_payouts': {
                'stake_10': {
                    'home': round(10 * base_odds['home'], 2),
                    'draw': round(10 * base_odds['draw'], 2),
                    'away': round(10 * base_odds['away'], 2)
                },
                'stake_100': {
                    'home': round(100 * base_odds['home'], 2),
                    'draw': round(100 * base_odds['draw'], 2),
                    'away': round(100 * base_odds['away'], 2)
                },
                'stake_1000': {
                    'home': round(1000 * base_odds['home'], 2),
                    'draw': round(1000 * base_odds['draw'], 2),
                    'away': round(1000 * base_odds['away'], 2)
                }
            }
        }
    
    def generate_parlays(self, matches: List[Dict[str, Any]], 
                        min_feasibility: int = 85) -> List[Dict[str, Any]]:
        """Generate optimal parlay combinations"""
        # Filter high-feasibility matches
        high_confidence_matches = [
            match for match in matches 
            if match.get('feasibility_score', 0) >= min_feasibility
        ]
        
        if len(high_confidence_matches) < 2:
            return []
        
        parlays = []
        
        # Generate 2-leg parlays
        for i in range(len(high_confidence_matches)):
            for j in range(i + 1, len(high_confidence_matches)):
                match1 = high_confidence_matches[i]
                match2 = high_confidence_matches[j]
                
                # Calculate combined odds
                odds1 = match1.get('odds', {}).get('home', 2.0)  # Simplified
                odds2 = match2.get('odds', {}).get('home', 2.0)  # Simplified
                combined_odds = odds1 * odds2
                
                # Calculate combined feasibility (conservative approach)
                combined_feasibility = min(
                    match1.get('feasibility_score', 50),
                    match2.get('feasibility_score', 50)
                ) - 5  # Reduce for parlay risk
                
                parlays.append({
                    'type': '2-leg parlay',
                    'matches': [
                        f"{match1['home_team']} vs {match1['away_team']}",
                        f"{match2['home_team']} vs {match2['away_team']}"
                    ],
                    'selections': [
                        f"{match1['home_team']} to win",  # Simplified
                        f"{match2['home_team']} to win"   # Simplified
                    ],
                    'combined_odds': round(combined_odds, 2),
                    'feasibility_score': combined_feasibility,
                    'potential_payouts': {
                        '$10': round(10 * combined_odds, 2),
                        '$100': round(100 * combined_odds, 2),
                        '$1000': round(1000 * combined_odds, 2)
                    },
                    'reasoning': f"High confidence parlay combining two strong favorites"
                })
        
        # Sort by feasibility and return top parlays
        parlays.sort(key=lambda x: x['feasibility_score'], reverse=True)
        return parlays[:5]  # Return top 5 parlays

