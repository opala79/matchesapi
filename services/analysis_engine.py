import logging
from datetime import datetime
from typing import List, Dict, Optional
from services.football_api import FootballAPIClient
from analysis.form_analyzer import FormAnalyzer
from analysis.tactical_analyzer import TacticalAnalyzer
from analysis.statistical_analyzer import StatisticalAnalyzer
from analysis.motivation_analyzer import MotivationAnalyzer
from analysis.risk_assessor import RiskAssessor
from services.betting_recommender import BettingRecommendationEngine

logger = logging.getLogger(__name__)

class ComprehensiveAnalysisEngine:
    def __init__(self):
        self.api_client = FootballAPIClient()
        self.form_analyzer = FormAnalyzer()
        self.tactical_analyzer = TacticalAnalyzer()
        self.statistical_analyzer = StatisticalAnalyzer()
        self.motivation_analyzer = MotivationAnalyzer()
        self.risk_assessor = RiskAssessor()
        self.recommendation_engine = BettingRecommendationEngine()
        
        logger.info("Motor de análise inicializado")
    
    def analyze_date(self, date: str) -> List[Dict]:
        """Analisa todos os jogos de uma data"""
        try:
            # Buscar jogos do dia
            matches = self.api_client.get_matches_by_date(date)
            logger.info(f"Encontrados {len(matches)} jogos para {date}")
            
            analyses = []
            for match in matches:
                try:
                    analysis = self._analyze_single_match(match)
                    analyses.append(analysis)
                except Exception as e:
                    logger.warning(f"Erro analisando jogo {match.get('id')}: {str(e)}")
                    continue
            
            # Ordenar por confiança
            analyses.sort(key=lambda x: x['recommendation']['confidence'], reverse=True)
            return analyses
            
        except Exception as e:
            logger.error(f"Erro analisando data {date}: {str(e)}")
            return []
    
    def analyze_match(self, fixture_id: int) -> Dict:
        """Analisa um jogo específico"""
        match_data = self.api_client.get_fixture_details(fixture_id)
        return self._analyze_single_match(match_data)
    
    def _analyze_single_match(self, match_data: Dict) -> Dict:
        """Análise completa de um único jogo"""
        
        # Coletar dados adicionais
        fixture_id = match_data['fixture']['id']
        additional_data = self.api_client.get_comprehensive_match_data(fixture_id)
        
        # Executar análises especializadas
        analyses = {
            'form': self.form_analyzer.analyze(match_data, additional_data),
            'tactical': self.tactical_analyzer.analyze(match_data, additional_data),
            'statistical': self.statistical_analyzer.analyze(match_data, additional_data),
            'motivational': self.motivation_analyzer.analyze(match_data, additional_data),
            'risk': self.risk_assessor.analyze(match_data, additional_data)
        }
        
        # Gerar recomendação final
        recommendation = self.recommendation_engine.generate_recommendation(
            match_data, analyses
        )
        
        return {
            'match_info': self._extract_match_info(match_data),
            'analyses': analyses,
            'recommendation': recommendation,
            'timestamp': datetime.now().isoformat()
        }
    
    def _extract_match_info(self, match_data: Dict) -> Dict:
        """Extrai informações básicas do jogo"""
        return {
            'fixture_id': match_data['fixture']['id'],
            'home_team': match_data['teams']['home']['name'],
            'away_team': match_data['teams']['away']['name'],
            'league': match_data['league']['name'],
            'country': match_data['league']['country'],
            'date': match_data['fixture']['date'],
            'status': match_data['fixture']['status']['short']
        }