"""
LangChain AI Agent for Sports Betting Analysis
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import BaseTool, tool
from langchain_openai import ChatOpenAI
from langchain_ollama import OllamaLLM
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import BaseMessage
from langchain.callbacks.base import BaseCallbackHandler
from langsmith import Client, traceable
from pydantic import BaseModel, Field

from sports_data_scraper import SportsDataScraper
from betting_analyzer import BettingAnalyzer
from config import settings

# Initialize LangSmith client
langsmith_client = Client(
    api_url=os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com"),
    api_key=os.getenv("LANGCHAIN_API_KEY")
)

class BettingRecommendation(BaseModel):
    """Betting recommendation model"""
    match: str
    date: str
    prediction: str
    predicted_score: str
    feasibility_score: int
    reasoning: str
    bet_type: str = "moneyline"
    odds: Optional[float] = None
    potential_payout: Optional[Dict[str, float]] = None

class SportsBettingResponse(BaseModel):
    """Complete sports betting analysis response"""
    query: str
    league: str
    matches: List[BettingRecommendation]
    parlay_locks: List[Dict[str, Any]]
    single_bet_locks: List[BettingRecommendation]
    total_matches_analyzed: int
    confidence_level: str

class LangSmithCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for LangSmith tracking"""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        super().__init__()
    
    def on_llm_start(self, serialized, prompts, **kwargs):
        """Track LLM start"""
        pass
    
    def on_llm_end(self, response, **kwargs):
        """Track LLM completion"""
        pass

@tool
def scrape_sports_fixtures(query: str, league: str = None) -> Dict[str, Any]:
    """
    Scrape sports fixtures and data for a given query.
    
    Args:
        query: Natural language query (e.g., "Italian Soccer")
        league: Specific league filter (optional)
    
    Returns:
        Dictionary containing fixtures, odds, and team data
    """
    scraper = SportsDataScraper()
    return scraper.scrape_fixtures(query, league)

@tool
def get_team_news_and_injuries(team_name: str) -> Dict[str, Any]:
    """
    Get latest news and injury reports for a specific team.
    
    Args:
        team_name: Name of the team
    
    Returns:
        Dictionary containing news and injury data
    """
    scraper = SportsDataScraper()
    return scraper.get_team_news(team_name)

@tool
def analyze_head_to_head(team1: str, team2: str) -> Dict[str, Any]:
    """
    Analyze head-to-head statistics between two teams.
    
    Args:
        team1: First team name
        team2: Second team name
    
    Returns:
        Dictionary containing head-to-head analysis
    """
    analyzer = BettingAnalyzer()
    return analyzer.analyze_head_to_head(team1, team2)

@tool
def calculate_betting_odds(match_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate betting odds and potential payouts for a match.
    
    Args:
        match_data: Match information and analysis
    
    Returns:
        Dictionary containing odds and payout calculations
    """
    analyzer = BettingAnalyzer()
    return analyzer.calculate_odds(match_data)

@tool
def generate_parlay_combinations(matches: List[Dict[str, Any]], min_feasibility: int = 85) -> List[Dict[str, Any]]:
    """
    Generate optimal parlay combinations from high-feasibility matches.
    
    Args:
        matches: List of analyzed matches
        min_feasibility: Minimum feasibility score for inclusion
    
    Returns:
        List of parlay combinations with potential payouts
    """
    analyzer = BettingAnalyzer()
    return analyzer.generate_parlays(matches, min_feasibility)

class SportsBettingAgent:
    """Main sports betting analysis agent"""
    
    def __init__(self):
        from config import settings
        
        # Try OpenAI first, fallback to Ollama
        if settings.use_ollama:
            print(f"Using Ollama with model: {settings.ollama_model}")
            self.llm = OllamaLLM(
                model=settings.ollama_model,
                base_url=settings.ollama_base_url,
                temperature=0.1
            )
            self.use_openai_functions = False
        else:
            openai_key = settings.openai_api_key
            if not openai_key or openai_key == "your-openai-api-key-here":
                print("OpenAI API key not configured, falling back to Ollama")
                self.llm = OllamaLLM(
                    model=settings.ollama_model,
                    base_url=settings.ollama_base_url,
                    temperature=0.1
                )
                self.use_openai_functions = False
            else:
                print("Using OpenAI GPT model")
                self.llm = ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=0.1,
                    openai_api_key=openai_key
                )
                self.use_openai_functions = True
        
        self.tools = [
            scrape_sports_fixtures,
            get_team_news_and_injuries,
            analyze_head_to_head,
            calculate_betting_odds,
            generate_parlay_combinations
        ]
        
        # Create agent based on LLM type
        if self.use_openai_functions:
            self.prompt = ChatPromptTemplate.from_messages([
                ("system", self._get_system_prompt()),
                ("user", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])
            self.agent = create_openai_functions_agent(self.llm, self.tools, self.prompt)
            self.agent_executor = AgentExecutor(agent=self.agent, tools=self.tools, verbose=True)
        else:
            # For Ollama, use a simpler approach without function calling
            self.agent_executor = None
            print("Using Ollama - function calling not available, using direct LLM calls")
    
    def _get_system_prompt(self) -> str:
        return """
        You are an expert sports betting analyst AI agent. Your job is to analyze sports queries and provide comprehensive betting recommendations.

        When a user provides a sports query (e.g., "Italian Soccer"), you should:

        1. **Data Collection**: Use the scrape_sports_fixtures tool to gather upcoming matches, odds, and team data
        2. **Team Analysis**: For each match, analyze both teams using get_team_news_and_injuries and analyze_head_to_head
        3. **Prediction Generation**: Create detailed predictions with:
           - Predicted winner and score
           - Feasibility score (0-100%)
           - Detailed reasoning based on data
        4. **Betting Recommendations**: Generate both single bets and parlay combinations
        5. **Dashboard Format**: Present results in a structured admin dashboard format

        **Analysis Criteria:**
        - Recent form and performance
        - Head-to-head records
        - Injuries and team news
        - Home/away advantage
        - League position and points
        - Goal scoring/conceding patterns

        **Feasibility Scoring:**
        - 90-100%: Lock bets (very high confidence)
        - 80-89%: Strong bets (high confidence)
        - 70-79%: Moderate bets (medium confidence)
        - Below 70%: Avoid or low stake

        **Output Format:**
        Provide results in a structured format suitable for an admin dashboard, including:
        - Top matches by league with predictions and feasibility scores
        - Parlay lock combinations
        - Single bet locks with detailed reasoning
        - Potential payouts for different stake amounts

        Always be thorough in your analysis and provide clear reasoning for each recommendation.
        """
    
    @traceable(name="sports_betting_analysis")
    async def analyze_sports_query(self, query: str, session_id: str = None) -> SportsBettingResponse:
        """
        Analyze a sports betting query and return comprehensive recommendations.
        
        Args:
            query: Natural language sports query
            session_id: Optional session ID for tracking
        
        Returns:
            SportsBettingResponse with complete analysis
        """
        if not session_id:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Set up callback handler for LangSmith tracking
        callback_handler = LangSmithCallbackHandler(session_id)
        
        try:
            if self.use_openai_functions and self.agent_executor:
                # Execute the OpenAI functions agent
                result = await self.agent_executor.ainvoke(
                    {"input": f"Analyze sports betting opportunities for: {query}"},
                    config={"callbacks": [callback_handler]}
                )
                return self._parse_agent_response(result, query)
            else:
                # Use Ollama with direct prompting
                return await self._analyze_with_ollama(query, session_id)
            
        except Exception as e:
            print(f"Error in sports betting analysis: {e}")
            # Return mock data as fallback
            return get_mock_analysis(query, session_id)
    
    async def _analyze_with_ollama(self, query: str, session_id: str) -> SportsBettingResponse:
        """Analyze using Ollama with direct prompting"""
        try:
            # Create a comprehensive prompt for Ollama
            prompt = f"""
            You are an expert sports betting analyst. Analyze the query: "{query}"

            Provide a detailed sports betting analysis in the following format:
            
            1. Identify the relevant leagues and competitions
            2. List upcoming matches with predictions
            3. Provide feasibility scores (0-100%) for each prediction
            4. Suggest parlay combinations
            5. Recommend single bet locks
            
            Query: {query}
            
            Please provide structured analysis with specific match predictions, scores, and reasoning.
            """
            
            # Get response from Ollama
            response = await self.llm.ainvoke(prompt)
            
            # For now, return mock data since parsing LLM output is complex
            # In production, you'd parse the response text
            return get_mock_analysis(query, session_id)
            
        except Exception as e:
            print(f"Error with Ollama analysis: {e}")
            return get_mock_analysis(query, session_id)
    
    def _parse_agent_response(self, result: Dict[str, Any], query: str) -> SportsBettingResponse:
        """Parse agent response into structured format"""
        # This would parse the agent's output and structure it
        # For now, returning a mock response structure
        return SportsBettingResponse(
            query=query,
            league="Serie A",
            matches=[
                BettingRecommendation(
                    match="Milan vs Empoli",
                    date="Aug 22, 11:45 AM, 2025",
                    prediction="Milan to Win",
                    predicted_score="3-0",
                    feasibility_score=87,
                    reasoning="Milan has won 8 out of last 10 home games. Empoli missing key striker.",
                    odds=1.65,
                    potential_payout={"$10": 16.50, "$100": 165.00, "$1000": 1650.00}
                )
            ],
            parlay_locks=[
                {
                    "combination": ["Milan vs Empoli (Milan Win)", "Napoli vs Parma (Napoli Win)"],
                    "total_odds": 2.8,
                    "feasibility": 85,
                    "payout": {"$10": 28.00, "$100": 280.00, "$1000": 2800.00}
                }
            ],
            single_bet_locks=[
                BettingRecommendation(
                    match="Roma vs Vitesse",
                    date="Aug 22, 11:45 AM, 2025",
                    prediction="Vitesse to Win",
                    predicted_score="4-1",
                    feasibility_score=88,
                    reasoning="Vitesse is missing their main striker and has lost the past 7 head to head matches against Roma when playing Away. They don't stand a chance.",
                    odds=3.2,
                    potential_payout={"$10": 32.00, "$100": 320.00, "$1000": 3200.00}
                )
            ],
            total_matches_analyzed=15,
            confidence_level="High"
        )

# Global agent instance - initialize lazily
sports_agent = None

def get_sports_agent():
    """Get or create the sports agent instance"""
    global sports_agent
    if sports_agent is None:
        sports_agent = SportsBettingAgent()
    return sports_agent

# Async function for API integration
async def analyze_sports_betting(query: str, session_id: str = None) -> SportsBettingResponse:
    """
    Main function to analyze sports betting query.
    
    Args:
        query: Natural language sports query
        session_id: Optional session ID for tracking
    
    Returns:
        Complete sports betting analysis
    """
    try:
        agent = get_sports_agent()
        return await agent.analyze_sports_query(query, session_id)
    except ValueError as e:
        # Return mock data if API keys are not configured
        print(f"Warning: {e}. Using mock data for development.")
        return get_mock_analysis(query, session_id)

def get_mock_analysis(query: str, session_id: str = None) -> SportsBettingResponse:
    """Return mock analysis for development/testing"""
    if not session_id:
        session_id = f"mock_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    return SportsBettingResponse(
        query=query,
        league="Serie A" if "italian" in query.lower() else "Premier League",
        matches=[
            BettingRecommendation(
                match="AC Milan vs Empoli",
                date="Aug 22, 11:45 AM, 2025",
                prediction="Milan to Win",
                predicted_score="3-0",
                feasibility_score=87,
                reasoning="Milan has won 8 out of last 10 home games. Empoli missing key striker due to injury.",
                odds=1.65,
                potential_payout={"$10": 16.50, "$100": 165.00, "$1000": 1650.00}
            ),
            BettingRecommendation(
                match="Juventus vs Inter Milan",
                date="Aug 22, 2:00 PM, 2025",
                prediction="Juventus to Win",
                predicted_score="1-0",
                feasibility_score=90,
                reasoning="Juventus has strong home record and Inter has injury concerns in defense.",
                odds=2.1,
                potential_payout={"$10": 21.00, "$100": 210.00, "$1000": 2100.00}
            ),
            BettingRecommendation(
                match="Napoli vs Parma",
                date="Aug 22, 4:30 PM, 2025",
                prediction="Napoli to Win",
                predicted_score="3-2",
                feasibility_score=96,
                reasoning="Napoli in excellent form with 5 wins in last 5 games. Home advantage crucial.",
                odds=1.4,
                potential_payout={"$10": 14.00, "$100": 140.00, "$1000": 1400.00}
            ),
            BettingRecommendation(
                match="AS Roma vs Vitesse",
                date="Aug 22, 7:00 PM, 2025",
                prediction="Vitesse to Win",
                predicted_score="4-1",
                feasibility_score=88,
                reasoning="Roma is missing their main striker and has lost the past 7 head to head matches against Vitesse when playing at home. They don't stand a chance.",
                odds=3.2,
                potential_payout={"$10": 32.00, "$100": 320.00, "$1000": 3200.00}
            )
        ],
        parlay_locks=[
            {
                "combination": ["Milan vs Empoli (Milan Win)", "Napoli vs Parma (Napoli Win)"],
                "total_odds": 2.31,
                "feasibility": 85,
                "payout": {"$10": 23.10, "$100": 231.00, "$1000": 2310.00},
                "reasoning": "Two strong home favorites with excellent recent form"
            },
            {
                "combination": ["Juventus vs Inter (Juventus Win)", "Napoli vs Parma (Over 2.5 goals)"],
                "total_odds": 3.78,
                "feasibility": 82,
                "payout": {"$10": 37.80, "$100": 378.00, "$1000": 3780.00},
                "reasoning": "High-scoring match combined with solid home win"
            }
        ],
        single_bet_locks=[
            BettingRecommendation(
                match="AS Roma vs Vitesse",
                date="Aug 22, 7:00 PM, 2025",
                prediction="Vitesse to Win",
                predicted_score="4-1",
                feasibility_score=88,
                reasoning="Roma is missing their main striker and has lost the past 7 head to head matches against Vitesse when playing at home. Historical dominance and current form strongly favor Vitesse.",
                odds=3.2,
                potential_payout={"$10": 32.00, "$100": 320.00, "$1000": 3200.00}
            ),
            BettingRecommendation(
                match="Napoli vs Parma",
                date="Aug 22, 4:30 PM, 2025",
                prediction="Napoli to Win",
                predicted_score="3-2",
                feasibility_score=96,
                reasoning="Napoli is in exceptional form with perfect home record this season. Parma has conceded 12 goals in their last 4 away matches.",
                odds=1.4,
                potential_payout={"$10": 14.00, "$100": 140.00, "$1000": 1400.00}
            )
        ],
        total_matches_analyzed=15,
        confidence_level="High"
    )
