import logging
from typing import Dict, List
from enum import Enum

class RiskLevel(Enum):
    LOW = "BAIXO"
    MEDIUM = "MÉDIO"
    HIGH = "ALTO"
    VERY_HIGH = "MUITO ALTO"

logger = logging.getLogger(__name__)

class RiskAssessor:
    def __init__(self):
        self.risk_factors = {
            'team_instability': 0.25,
            'external_factors': 0.20,
            'match_importance': 0.20,
            'historical_volatility': 0.15,
            'data_quality': 0.20
        }
        
        self.risk_thresholds = {
            'LOW': 3.0,
            'MEDIUM': 5.0,
            'HIGH': 7.0,
            'VERY_HIGH': 9.0
        }
    
    def analyze(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Avalia riscos associados à aposta no jogo"""
        try:
            risk_assessment = {
                'team_risks': self._assess_team_risks(match_data, additional_data),
                'external_risks': self._assess_external_risks(match_data, additional_data),
                'match_specific_risks': self._assess_match_specific_risks(match_data, additional_data),
                'overall_risk_score': 0.0,
                'risk_level': RiskLevel.LOW,
                'risk_factors': [],
                'mitigation_strategies': [],
                'confidence': 0.0
            }
            
            # Calcular risco geral
            risk_assessment['overall_risk_score'] = self._calculate_overall_risk(risk_assessment)
            risk_assessment['risk_level'] = self._determine_risk_level(risk_assessment['overall_risk_score'])
            
            # Identificar fatores de risco
            risk_assessment['risk_factors'] = self._identify_risk_factors(risk_assessment)
            risk_assessment['mitigation_strategies'] = self._suggest_mitigation_strategies(risk_assessment)
            risk_assessment['confidence'] = self._calculate_risk_confidence(risk_assessment)
            
            return risk_assessment
            
        except Exception as e:
            logger.error(f"Erro na avaliação de risco: {str(e)}")
            return self._get_default_risk_assessment()
    
    def _assess_team_risks(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Avalia riscos relacionados às equipes"""
        team_risks = {
            'injuries_suspensions': self._assess_absence_risk(match_data),
            'form_instability': self._assess_form_instability(match_data),
            'manager_instability': self._assess_manager_risk(match_data),
            'squad_depth': self._assess_squad_depth_risk(match_data),
            'total_team_risk': 0.0
        }
        
        # Calcular risco total da equipe
        weights = [0.35, 0.25, 0.20, 0.20]
        risks = [
            team_risks['injuries_suspensions'],
            team_risks['form_instability'],
            team_risks['manager_instability'],
            team_risks['squad_depth']
        ]
        
        team_risks['total_team_risk'] = sum(r * w for r, w in zip(risks, weights))
        
        return team_risks
    
    def _assess_absence_risk(self, match_data: Dict) -> float:
        """Avalia risco de desfalques (lesões/suspensões)"""
        # Mock data - será substituído por API real
        base_risk = 3.0
        key_players_missing = np.random.randint(0, 3)
        
        return min(10.0, base_risk + (key_players_missing * 2.5))
    
    def _assess_form_instability(self, match_data: Dict) -> float:
        """Avalia instabilidade de forma"""
        recent_results = ['W', 'L', 'W', 'L', 'D']  # Mock
        consistency_score = len(set(recent_results))  # Mais variedade = menos consistência
        
        if consistency_score >= 4:
            return 8.0  # Alta instabilidade
        elif consistency_score == 3:
            return 5.0  # Média instabilidade
        else:
            return 2.0  # Baixa instabilidade
    
    def _assess_manager_risk(self, match_data: Dict) -> float:
        """Avalia risco relacionado ao manager"""
        # Mock - será implementado com dados reais
        manager_tenure = np.random.randint(1, 48)  # meses
        recent_results = np.random.randint(1, 10)  # vitórias nos últimos 10 jogos
        
        if manager_tenure < 6 and recent_results < 3:
            return 8.0  # Alto risco
        elif manager_tenure < 12:
            return 5.0  # Risco médio
        else:
            return 2.0  # Baixo risco
    
    def _assess_squad_depth_risk(self, match_data: Dict) -> float:
        """Avalia risco de profundidade do elenco"""
        # Mock data
        squad_size = np.random.randint(18, 25)
        international_players = np.random.randint(5, 15)
        
        depth_score = (squad_size / 25) * 0.6 + (international_players / 15) * 0.4
        return 10.0 - (depth_score * 10.0)  # Inverter: maior profundidade = menor risco
    
    def _assess_external_risks(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Avalia riscos externos"""
        return {
            'weather_conditions': np.random.uniform(1.0, 6.0),
            'venue_factors': np.random.uniform(1.0, 5.0),
            'schedule_congestion': np.random.uniform(2.0, 8.0),
            'media_pressure': np.random.uniform(1.0, 7.0),
            'total_external_risk': np.random.uniform(3.0, 7.0)
        }
    
    def _assess_match_specific_risks(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Avalia riscos específicos do jogo"""
        importance_level = self._assess_match_importance(match_data)
        historical_volatility = self._assess_historical_volatility(match_data)
        rivalry_factor = self._assess_rivalry_risk(match_data)
        
        return {
            'match_importance': importance_level,
            'historical_volatility': historical_volatility,
            'rivalry_factor': rivalry_factor,
            'referee_factor': np.random.uniform(1.0, 6.0),
            'total_match_risk': (importance_level + historical_volatility + rivalry_factor) / 3
        }
    
    def _assess_match_importance(self, match_data: Dict) -> float:
        """Avalia importância do jogo"""
        # Mock - baseado na posição das equipes
        home_pos = np.random.randint(1, 20)
        away_pos = np.random.randint(1, 20)
        position_diff = abs(home_pos - away_pos)
        
        if position_diff <= 3:
            return 8.0  # Jogo crucial
        elif position_diff <= 6:
            return 5.0  # Importância média
        else:
            return 3.0  # Importância baixa
    
    def _assess_historical_volatility(self, match_data: Dict) -> float:
        """Avalia volatilidade histórica do confronto"""
        # Mock data
        recent_goals_avg = np.random.uniform(1.5, 4.5)
        cards_avg = np.random.uniform(2.0, 6.0)
        
        volatility = (recent_goals_avg / 4.5) * 0.6 + (cards_avg / 6.0) * 0.4
        return volatility * 10.0
    
    def _assess_rivalry_risk(self, match_data: Dict) -> float:
        """Avalia risco de rivalidade"""
        rivalry_intensity = np.random.choice(['low', 'medium', 'high'], p=[0.5, 0.3, 0.2])
        
        if rivalry_intensity == 'high':
            return 8.0
        elif rivalry_intensity == 'medium':
            return 5.0
        else:
            return 2.0
    
    def _calculate_overall_risk(self, risk_assessment: Dict) -> float:
        """Calcula pontuação geral de risco"""
        team_risk = risk_assessment['team_risks']['total_team_risk']
        external_risk = risk_assessment['external_risks']['total_external_risk']
        match_risk = risk_assessment['match_specific_risks']['total_match_risk']
        
        weights = [0.4, 0.3, 0.3]  # Pesos para cada categoria
        return (team_risk * weights[0] + external_risk * weights[1] + match_risk * weights[2])
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """Determina nível de risco baseado na pontuação"""
        if risk_score <= self.risk_thresholds['LOW']:
            return RiskLevel.LOW
        elif risk_score <= self.risk_thresholds['MEDIUM']:
            return RiskLevel.MEDIUM
        elif risk_score <= self.risk_thresholds['HIGH']:
            return RiskLevel.HIGH
        else:
            return RiskLevel.VERY_HIGH
    
    def _identify_risk_factors(self, risk_assessment: Dict) -> List[str]:
        """Identifica os principais fatores de risco"""
        factors = []
        team_risks = risk_assessment['team_risks']
        external_risks = risk_assessment['external_risks']
        match_risks = risk_assessment['match_specific_risks']
        
        # Fatores de risco da equipe
        if team_risks['injuries_suspensions'] > 6:
            factors.append("Desfalques importantes por lesão/suspensão")
        
        if team_risks['form_instability'] > 6:
            factors.append("Instabilidade recente de resultados")
        
        # Fatores externos
        if external_risks['schedule_congestion'] > 6:
            factors.append("Congestionamento de jogos pode afetar performance")
        
        # Fatores específicos do jogo
        if match_risks['historical_volatility'] > 7:
            factors.append("Histórico de jogos voláteis entre as equipes")
        
        return factors
    
    def _suggest_mitigation_strategies(self, risk_assessment: Dict) -> List[str]:
        """Sugere estratégias para mitigar riscos"""
        strategies = []
        risk_level = risk_assessment['risk_level']
        
        if risk_level in [RiskLevel.HIGH, RiskLevel.VERY_HIGH]:
            strategies.append("Considerar apostas menores ou evitar apostas principais")
            strategies.append("Diversificar em apostas alternativas (escanteios, cartões)")
        
        if risk_level == RiskLevel.VERY_HIGH:
            strategies.append("Recomendado evitar apostas neste jogo")
            strategies.append("Acompanhar notícias pré-jogo para últimos desenvolvimentos")
        
        if risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM]:
            strategies.append("Risco aceitável para apostas principais")
        
        return strategies
    
    def _calculate_risk_confidence(self, risk_assessment: Dict) -> float:
        """Calcula confiança na avaliação de risco"""
        # Baseado na clareza dos fatores de risco identificados
        risk_factors_count = len(risk_assessment['risk_factors'])
        
        if risk_factors_count >= 3:
            return 0.8  # Alta confiança quando múltiplos fatores são identificados
        elif risk_factors_count >= 1:
            return 0.6  # Confiança média
        else:
            return 0.4  # Baixa confiança
    
    def _get_default_risk_assessment(self) -> Dict:
        return {
            'team_risks': {},
            'external_risks': {},
            'match_specific_risks': {},
            'overall_risk_score': 5.0,
            'risk_level': RiskLevel.MEDIUM,
            'risk_factors': ['Dados insuficientes para avaliação completa de risco'],
            'mitigation_strategies': ['Aguardar mais informações antes de apostar'],
            'confidence': 0.3
        }