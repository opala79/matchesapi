import requests
import logging
from typing import Dict, List, Optional
from config import Config
from utils.cache_manager import cache

logger = logging.getLogger(__name__)

class FootballAPIClient:
    def __init__(self):
        self.api_key = Config.API_KEY
        self.base_url = Config.API_BASE_URL
        self.headers = {"x-apisports-key": self.api_key}
        self.timeout = 30
    
    @cache(ttl=Config.CACHE_TTL_MATCHES)
    def get_matches_by_date(self, date: str) -> List[Dict]:
        """Busca jogos por data"""
        params = {"date": date}
        return self._make_request("fixtures", params)
    
    @cache(ttl=1800)  # 30 minutos
    def get_fixture_details(self, fixture_id: int) -> Dict:
        """Busca detalhes de um jogo específico"""
        params = {"id": fixture_id}
        response = self._make_request("fixtures", params)
        return response[0] if response else {}
    
    def get_comprehensive_match_data(self, fixture_id: int) -> Dict:
        """Busca dados completos para análise"""
        return {
            'h2h': self._get_head_to_head(fixture_id),
            'standings': self._get_standings(fixture_id),
            'statistics': self._get_statistics(fixture_id),
            'predictions': self._get_predictions(fixture_id),
            'odds': self._get_odds(fixture_id)
        }
    
    @cache(ttl=Config.CACHE_TTL_H2H)
    def _get_head_to_head(self, fixture_id: int) -> List[Dict]:
        """Busca confrontos diretos entre as equipes"""
        params = {"h2h": f"{self._get_home_team_id(fixture_id)}-{self._get_away_team_id(fixture_id)}"}
        return self._make_request("fixtures", params)
    
    @cache(ttl=Config.CACHE_TTL_STANDINGS)
    def _get_standings(self, fixture_id: int) -> List[Dict]:
        """Busca a tabela de classificação do campeonato"""
        league_id = self._get_league_id(fixture_id)
        season = self._get_season(fixture_id)
        params = {"league": league_id, "season": season}
        return self._make_request("standings", params)
    
    def _get_statistics(self, fixture_id: int) -> Dict:
        """Busca estatísticas do jogo"""
        params = {"fixture": fixture_id}
        return self._make_request("fixtures/statistics", params)
    
    def _get_predictions(self, fixture_id: int) -> Dict:
        """Busca previsões para o jogo"""
        params = {"fixture": fixture_id}
        return self._make_request("predictions", params)
    
    def _get_odds(self, fixture_id: int) -> Dict:
        """Busca odds para o jogo"""
        params = {"fixture": fixture_id}
        return self._make_request("odds", params)
    
    def _get_home_team_id(self, fixture_id: int) -> int:
        """Obtém o ID do time da casa"""
        fixture_data = self.get_fixture_details(fixture_id)
        return fixture_data['teams']['home']['id']
    
    def _get_away_team_id(self, fixture_id: int) -> int:
        """Obtém o ID do time visitante"""
        fixture_data = self.get_fixture_details(fixture_id)
        return fixture_data['teams']['away']['id']
    
    def _get_league_id(self, fixture_id: int) -> int:
        """Obtém o ID da liga"""
        fixture_data = self.get_fixture_details(fixture_id)
        return fixture_data['league']['id']
    
    def _get_season(self, fixture_id: int) -> int:
        """Obtém a temporada"""
        fixture_data = self.get_fixture_details(fixture_id)
        return fixture_data['league']['season']
    
    def _make_request(self, endpoint: str, params: Dict) -> List[Dict]:
        """Faz requisição para a API"""
        try:
            url = f"{self.base_url}/{endpoint}"
            response = requests.get(url, headers=self.headers, params=params, timeout=self.timeout)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', [])
            else:
                logger.error(f"API Error: {response.status_code} - {response.text}")
                return []
                
        except Exception as e:
            logger.error(f"Request error: {str(e)}")
            return []