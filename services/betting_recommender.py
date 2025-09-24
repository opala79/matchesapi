import logging
from typing import Dict, List
from enum import Enum

class BettingRecommendation(Enum):
    STRONG_BET = "APOSTA_FORTE"
    MODERATE_BET = "APOSTA_MODERADA"
    CAUTIOUS_BET = "APOSTA_CUIDADOSA"
    AVOID = "EVITAR"
    NO_BET = "SEM_APOSTA"

class ConfidenceLevel(Enum):
    VERY_HIGH = "MUITO ALTA"
    HIGH = "ALTA"
    MEDIUM = "MÉDIA"
    LOW = "BAIXA"

logger = logging.getLogger(__name__)

class BettingRecommendationEngine:
    def __init__(self):
        self.analysis_weights = {
            'form': 0.25,      # Forma recente
            'statistical': 0.30, # Estatísticas
            'motivational': 0.20, # Motivação
            'tactical': 0.15,    # Aspectos táticos
            'risk': 0.10        # Avaliação de risco
        }
        
        self.recommendation_thresholds = {
            'STRONG_BET': 8.0,
            'MODERATE_BET': 6.5,
            'CAUTIOUS_BET': 5.0,
            'AVOID': 3.0
        }
    
    def generate_recommendation(self, match_data: Dict, analyses: Dict) -> Dict:
        """Gera recomendação final de aposta baseada em todas as análises"""
        try:
            # Consolidar scores de todas as análises
            consolidated_scores = self._consolidate_analysis_scores(analyses)
            
            # Calcular score geral
            overall_score = self._calculate_overall_score(consolidated_scores)
            
            # Determinar recomendação
            recommendation = self._determine_recommendation(overall_score, analyses['risk'])
            
            # Gerar detalhes da recomendação
            recommendation_details = self._generate_recommendation_details(
                recommendation, overall_score, analyses
            )
            
            return recommendation_details
            
        except Exception as e:
            logger.error(f"Erro gerando recomendação: {str(e)}")
            return self._get_default_recommendation()
    
    def _consolidate_analysis_scores(self, analyses: Dict) -> Dict:
        """Consolida scores de todas as análises"""
        scores = {}
        
        for analysis_type, analysis in analyses.items():
            if analysis_type == 'risk':
                # Para risco, inverter a escala (menor risco = melhor)
                risk_score = analysis.get('overall_risk_score', 5.0)
                scores[analysis_type] = max(0, 10 - risk_score)
            else:
                scores[analysis_type] = analysis.get('confidence', 5.0) * 2  # Converter para escala 0-10
        
        return scores
    
    def _calculate_overall_score(self, scores: Dict) -> float:
        """Calcula score geral ponderado"""
        total_score = 0.0
        total_weight = 0.0
        
        for analysis_type, score in scores.items():
            weight = self.analysis_weights.get(analysis_type, 0.0)
            total_score += score * weight
            total_weight += weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
    
    def _determine_recommendation(self, overall_score: float, risk_analysis: Dict) -> BettingRecommendation:
        """Determina a recomendação final baseada no score e risco"""
        risk_level = risk_analysis.get('risk_level')
        risk_score = risk_analysis.get('overall_risk_score', 5.0)
        
        # Ajustar recomendação baseado no risco
        if risk_level in ['HIGH', 'VERY_HIGH'] and risk_score > 7.0:
            # Risco muito alto - ser conservador
            if overall_score > 8.0:
                return BettingRecommendation.CAUTIOUS_BET
            elif overall_score > 6.0:
                return BettingRecommendation.AVOID
            else:
                return BettingRecommendation.AVOID
        
        # Recomendações normais baseadas no score
        if overall_score >= self.recommendation_thresholds['STRONG_BET']:
            return BettingRecommendation.STRONG_BET
        elif overall_score >= self.recommendation_thresholds['MODERATE_BET']:
            return BettingRecommendation.MODERATE_BET
        elif overall_score >= self.recommendation_thresholds['CAUTIOUS_BET']:
            return BettingRecommendation.CAUTIOUS_BET
        elif overall_score >= self.recommendation_thresholds['AVOID']:
            return BettingRecommendation.AVOID
        else:
            return BettingRecommendation.NO_BET
    
    def _generate_recommendation_details(self, recommendation: BettingRecommendation, 
                                       overall_score: float, analyses: Dict) -> Dict:
        """Gera detalhes completos da recomendação"""
        
        # Determinar nível de confiança
        confidence_level = self._determine_confidence_level(overall_score)
        
        # Sugerir tipos de aposta
        suggested_bets = self._suggest_bet_types(analyses, recommendation)
        
        # Sugerir tamanho da aposta
        stake_suggestion = self._suggest_stake_size(recommendation, confidence_level, analyses['risk'])
        
        # Extrair fatores chave
        key_factors = self._extract_key_factors(analyses, recommendation)
        
        # Calcular valor esperado
        expected_value = self._calculate_expected_value(analyses, recommendation)
        
        return {
            'recommendation': recommendation.value,
            'overall_score': round(overall_score, 2),
            'confidence_level': confidence_level.value,
            'confidence_score': round(overall_score / 10, 2),
            'suggested_bets': suggested_bets,
            'stake_suggestion': stake_suggestion,
            'expected_value': expected_value,
            'key_factors': key_factors,
            'risk_assessment': {
                'level': analyses['risk']['risk_level'].value,
                'score': round(analyses['risk']['overall_risk_score'], 2)
            },
            'analysis_breakdown': self._create_analysis_breakdown(analyses)
        }
    
    def _determine_confidence_level(self, overall_score: float) -> ConfidenceLevel:
        """Determina nível de confiança baseado no score"""
        if overall_score >= 8.5:
            return ConfidenceLevel.VERY_HIGH
        elif overall_score >= 7.0:
            return ConfidenceLevel.HIGH
        elif overall_score >= 5.5:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW
    
    def _suggest_bet_types(self, analyses: Dict, recommendation: BettingRecommendation) -> List[str]:
        """Sugere tipos de aposta baseados nas análises"""
        bets = []
        
        if recommendation in [BettingRecommendation.AVOID, BettingRecommendation.NO_BET]:
            return ["Nenhuma aposta recomendada"]
        
        # Analisar vantagens específicas
        form_analysis = analyses.get('form', {})
        stats_analysis = analyses.get('statistical', {})
        
        # Apostas baseadas em forma
        if form_analysis.get('form_advantage') == 'home':
            bets.append("Vitória da Casa")
        elif form_analysis.get('form_advantage') == 'away':
            bets.append("Vitória do Visitante")
        
        # Apostas baseadas em estatísticas
        stats_advantage = stats_analysis.get('statistical_advantage', {})
        if stats_advantage.get('advantage_team') == 'home':
            bets.append("Handicap Casa (+0.5)")
        
        # Apostas em gols baseadas em estatísticas ofensivas/defensivas
        home_stats = stats_analysis.get('home_team_stats', {})
        away_stats = stats_analysis.get('away_team_stats', {})
        
        avg_goals = (home_stats.get('goals_scored_avg', 0) + away_stats.get('goals_scored_avg', 0)) / 2
        if avg_goals > 2.5:
            bets.append("Over 2.5 Gols")
        elif avg_goals < 1.8:
            bets.append("Under 2.5 Gols")
        
        # Se não houver apostas específicas, sugerir apostas genéricas
        if not bets and recommendation != BettingRecommendation.AVOID:
            bets.append("Dupla Chance")
            bets.append("Ambos Marcam")
        
        return bets[:3]  # Limitar a 3 sugestões
    
    def _suggest_stake_size(self, recommendation: BettingRecommendation, 
                          confidence: ConfidenceLevel, risk_analysis: Dict) -> str:
        """Sugere tamanho da aposta"""
        base_stakes = {
            BettingRecommendation.STRONG_BET: "3-5% da banca",
            BettingRecommendation.MODERATE_BET: "2-3% da banca",
            BettingRecommendation.CAUTIOUS_BET: "1-2% da banca",
            BettingRecommendation.AVOID: "0.5-1% da banca (se apostar)",
            BettingRecommendation.NO_BET: "0% - Não apostar"
        }
        
        stake = base_stakes.get(recommendation, "1% da banca")
        
        # Ajustar baseado no risco
        risk_level = risk_analysis.get('risk_level')
        if risk_level in ['HIGH', 'VERY_HIGH'] and 'da banca' in stake:
            # Reduzir stake para risco alto
            stake = stake.replace('3-5%', '2-3%').replace('2-3%', '1-2%').replace('1-2%', '0.5-1%')
        
        return stake
    
    def _calculate_expected_value(self, analyses: Dict, recommendation: BettingRecommendation) -> float:
        """Calcula valor esperado da aposta"""
        if recommendation in [BettingRecommendation.AVOID, BettingRecommendation.NO_BET]:
            return 0.0
        
        # Baseado no score geral e análise de risco
        overall_score = self._calculate_overall_score(self._consolidate_analysis_scores(analyses))
        risk_score = analyses['risk']['overall_risk_score']
        
        # Fórmula simplificada de valor esperado
        expected_value = (overall_score / 10) * (1 - (risk_score / 20))
        
        return round(expected_value, 3)
    
    def _extract_key_factors(self, analyses: Dict, recommendation: BettingRecommendation) -> List[str]:
        """Extrai fatores chave que influenciaram a recomendação"""
        factors = []
        
        # Fatores positivos para apostas
        if recommendation in [BettingRecommendation.STRONG_BET, BettingRecommendation.MODERATE_BET]:
            form_advantage = analyses['form'].get('form_advantage')
            if form_advantage and form_advantage != 'equal':
                factors.append(f"Vantagem clara de forma para o time {form_advantage}")
            
            stats_advantage = analyses['statistical'].get('statistical_advantage', {})
            if stats_advantage.get('confidence', 0) > 0.7:
                factors.append("Superioridade estatística significativa")
            
            motivation_advantage = analyses['motivational'].get('motivational_advantage', {})
            if motivation_advantage.get('significance') == 'high':
                factors.append("Alta motivação identificada")
        
        # Fatores de cautela
        if recommendation in [BettingRecommendation.CAUTIOUS_BET, BettingRecommendation.AVOID]:
            risk_factors = analyses['risk'].get('risk_factors', [])
            factors.extend(risk_factors[:2])  # Limitar a 2 fatores de risco
        
        return factors
    
    def _create_analysis_breakdown(self, analyses: Dict) -> Dict:
        """Cria breakdown detalhado das análises"""
        breakdown = {}
        
        for analysis_type, analysis in analyses.items():
            breakdown[analysis_type] = {
                'score': round(analysis.get('confidence', 0) * 10, 2),
                'key_insights': analysis.get('key_insights', [])[:2]  # Limitar a 2 insights
            }
        
        return breakdown
    
    def _get_default_recommendation(self) -> Dict:
        return {
            'recommendation': BettingRecommendation.NO_BET.value,
            'overall_score': 0.0,
            'confidence_level': ConfidenceLevel.LOW.value,
            'confidence_score': 0.0,
            'suggested_bets': ["Análise indisponível"],
            'stake_suggestion': "Aguardar análise completa",
            'expected_value': 0.0,
            'key_factors': ["Dados insuficientes para análise"],
            'risk_assessment': {'level': 'INDETERMINADO', 'score': 0.0},
            'analysis_breakdown': {}
        }