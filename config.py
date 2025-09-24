import os
from typing import Dict, List, Set

class Config:
    """
    Configurações centrais do sistema de análise de apostas
    """
    
    # API Configuration
    API_KEY = os.getenv('FOOTBALL_API_KEY', '8961c2d775f0096722b5f104d39a4080')
    API_BASE_URL = "https://v3.football.api-sports.io"
    API_TIMEOUT = 30
    
    # Países/ligas permitidos (Europa + Brasil)
    ALLOWED_COUNTRIES: Set[str] = {
        "Brazil", "England", "Spain", "Italy", "Germany", "France", 
        "Portugal", "Netherlands", "Belgium", "Switzerland", 
        "Austria", "Scotland", "Russia", "Ukraine", "Poland",
        "Turkey", "Greece", "Denmark", "Sweden", "Norway",
        "Czech Republic", "Croatia", "Serbia", "Romania", "Bulgaria"
    }
    
    # Pesos para análise
    ANALYSIS_WEIGHTS: Dict[str, float] = {
        'form': 0.25,      # Forma recente
        'statistical': 0.30, # Estatísticas
        'motivational': 0.20, # Motivação
        'tactical': 0.15,    # Aspectos táticos
        'risk': 0.10        # Avaliação de risco
    }
    
    # Thresholds para recomendações
    RECOMMENDATION_THRESHOLDS: Dict[str, float] = {
        'STRONG_BET': 8.0,
        'MODERATE_BET': 6.5,
        'CAUTIOUS_BET': 5.0,
        'AVOID': 3.0
    }
    
    # Configurações de cache (em segundos)
    CACHE_TTL: Dict[str, int] = {
        'matches': 3600,      # 1 hora
        'fixtures': 1800,     # 30 minutos
        'standings': 86400,   # 24 horas
        'statistics': 7200,   # 2 horas
        'predictions': 3600   # 1 hora
    }
    
    # Configurações de análise
    ANALYSIS_SETTINGS: Dict[str, Any] = {
        'form_window': 5,           # Jogos para análise de forma
        'stats_season': 'current',  # Temporada para estatísticas
        'min_confidence': 0.4,      # Confiança mínima para análise
        'max_retries': 3,           # Tentativas de API
        'retry_delay': 1            # Delay entre tentativas (segundos)
    }
    
    # Configurações do servidor
    SERVER_CONFIG: Dict[str, Any] = {
        'host': '0.0.0.0',
        'port': 8000,
        'debug': False,
        'workers': 2
    }
    
    @classmethod
    def validate_config(cls) -> List[str]:
        """Valida as configurações do sistema"""
        issues = []
        
        # Verificar chave da API
        if not cls.API_KEY or cls.API_KEY == 'sua_chave_aqui':
            issues.append("Chave da API não configurada")
        
        # Verificar pesos da análise
        total_weight = sum(cls.ANALYSIS_WEIGHTS.values())
        if abs(total_weight - 1.0) > 0.01:
            issues.append(f"Pesos da análise não somam 100%: {total_weight}")
        
        # Verificar países permitidos
        if not cls.ALLOWED_COUNTRIES:
            issues.append("Nenhum país configurado para análise")
        
        return issues