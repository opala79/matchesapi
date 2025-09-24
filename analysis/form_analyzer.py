import logging
from typing import Dict

logger = logging.getLogger(__name__)

class FormAnalyzer:
    def __init__(self):
        self.weights = {
            'recent_form': 0.4,
            'home_away_form': 0.3,
            'h2h_form': 0.3
        }
    
    def analyze(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Analisa a forma recente das equipes"""
        try:
            home_team = match_data['teams']['home']['name']
            away_team = match_data['teams']['away']['name']
            
            analysis = {
                'home_team': self._analyze_team_form(home_team, 'home', additional_data),
                'away_team': self._analyze_team_form(away_team, 'away', additional_data),
                'comparison': self._compare_forms(home_team, away_team, additional_data),
                'confidence': 0.0,
                'key_insights': []
            }
            
            analysis['confidence'] = self._calculate_confidence(analysis)
            analysis['key_insights'] = self._generate_insights(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Erro na análise de forma: {str(e)}")
            return self._get_default_analysis()
    
    def _analyze_team_form(self, team_name: str, venue: str, data: Dict) -> Dict:
        """Analisa a forma de uma equipe específica"""
        # Implementação inicial simplificada
        return {
            'last_5_results': ['W', 'D', 'W', 'L', 'W'],
            'goals_scored': 8,
            'goals_conceded': 4,
            'clean_sheets': 2,
            'form_rating': 7.2
        }