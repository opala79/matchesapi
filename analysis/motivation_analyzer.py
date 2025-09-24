import logging
from typing import Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)

class MotivationAnalyzer:
    def __init__(self):
        self.motivation_factors = {
            'league_position': 0.25,
            'recent_form': 0.20,
            'head_to_head': 0.15,
            'external_factors': 0.15,
            'stakes': 0.25
        }
        
        # Objetivos por posição na tabela
        self.position_objectives = {
            1: {'objective': 'Título', 'motivation': 9},
            2: {'objective': 'Título/Champions', 'motivation': 9},
            3: {'objective': 'Champions', 'motivation': 8},
            4: {'objective': 'Europa', 'motivation': 7},
            range(5, 8): {'objective': 'Europa/Meio', 'motivation': 6},
            range(8, 13): {'objective': 'Meio da Tabela', 'motivation': 5},
            range(13, 18): {'objective': 'Rebaixamento', 'motivation': 8},  # Alta motivação para evitar queda
            range(18, 21): {'objective': 'Rebaixamento', 'motivation': 9}
        }
    
    def analyze(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Analisa fatores motivacionais das equipes"""
        try:
            home_team_id = match_data['teams']['home']['id']
            away_team_id = match_data['teams']['away']['id']
            league_id = match_data['league']['id']
            season = match_data['league']['season']
            
            analysis = {
                'home_motivation': self._analyze_team_motivation(home_team_id, league_id, season, 'home', match_data),
                'away_motivation': self._analyze_team_motivation(away_team_id, league_id, season, 'away', match_data),
                'motivational_advantage': {},
                'key_factors': [],
                'confidence': 0.0,
                'insights': []
            }
            
            # Comparar motivações
            analysis['motivational_advantage'] = self._compare_motivations(
                analysis['home_motivation'], 
                analysis['away_motivation']
            )
            
            analysis['key_factors'] = self._identify_key_factors(analysis)
            analysis['confidence'] = self._calculate_motivation_confidence(analysis)
            analysis['insights'] = self._generate_motivational_insights(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Erro na análise motivacional: {str(e)}")
            return self._get_default_analysis()
    
    def _analyze_team_motivation(self, team_id: int, league_id: int, season: int, venue: str, match_data: Dict) -> Dict:
        """Analisa a motivação de uma equipe específica"""
        # Dados mockados - serão substituídos por API real
        position = np.random.randint(1, 20)
        recent_form = ['W', 'D', 'W', 'L', 'W']
        points_from_safety = max(0, np.random.randint(-5, 10))
        points_from_lead = max(0, np.random.randint(0, 15))
        
        motivation_score = 5.0  # Base
        
        # Fator posição na tabela
        position_motivation = self._get_motivation_by_position(position)
        motivation_score += position_motivation['motivation'] * 0.5
        
        # Fator forma recente
        form_motivation = self._calculate_form_motivation(recent_form)
        motivation_score += form_motivation * 0.3
        
        # Fator stakes do jogo
        stakes_motivation = self._calculate_stakes_motivation(position, points_from_safety, points_from_lead)
        motivation_score += stakes_motivation * 0.2
        
        return {
            'league_position': position,
            'objective': position_motivation['objective'],
            'recent_form': recent_form,
            'form_streak': self._calculate_form_streak(recent_form),
            'points_from_safety': points_from_safety,
            'points_from_lead': points_from_lead,
            'motivation_score': min(10, max(1, motivation_score)),
            'key_drivers': self._identify_motivation_drivers(position, points_from_safety, points_from_lead),
            'pressure_level': self._assess_pressure_level(position, points_from_safety)
        }
    
    def _get_motivation_by_position(self, position: int) -> Dict:
        """Determina motivação baseada na posição na tabela"""
        for key, value in self.position_objectives.items():
            if isinstance(key, range) and position in key:
                return value
            elif key == position:
                return value
        return {'objective': 'Indefinido', 'motivation': 5}
    
    def _calculate_form_motivation(self, recent_form: List[str]) -> float:
        """Calcula motivação baseada na forma recente"""
        form_points = {'W': 1, 'D': 0.5, 'L': 0}
        total_points = sum(form_points.get(result, 0) for result in recent_form)
        return (total_points / len(recent_form)) * 10
    
    def _calculate_form_streak(self, recent_form: List[str]) -> Dict:
        """Calcula sequência de resultados"""
        if not recent_form:
            return {'type': 'none', 'length': 0}
        
        current_result = recent_form[0]
        streak_length = 1
        
        for result in recent_form[1:]:
            if result == current_result:
                streak_length += 1
            else:
                break
        
        return {
            'type': current_result,
            'length': streak_length,
            'momentum': 'positive' if current_result == 'W' else 'negative' if current_result == 'L' else 'neutral'
        }
    
    def _calculate_stakes_motivation(self, position: int, points_from_safety: int, points_from_lead: int) -> float:
        """Calcula motivação baseada nas stakes do jogo"""
        # Equipes lutando contra rebaixamento
        if position >= 15 and points_from_safety <= 5:
            return 8.0
        
        # Equipes lutando por título
        if position <= 3 and points_from_lead <= 6:
            return 9.0
        
        # Equipes lutando por competições europeias
        if 4 <= position <= 7:
            return 7.0
        
        return 5.0  # Motivação média
    
    def _identify_motivation_drivers(self, position: int, points_from_safety: int, points_from_lead: int) -> List[str]:
        """Identifica os principais drivers de motivação"""
        drivers = []
        
        if position <= 3:
            drivers.append(f"Luta pelo título ({points_from_lead} pts do líder)")
        elif position <= 6:
            drivers.append("Qualificação para competições europeias")
        elif position >= 16 and points_from_safety <= 5:
            drivers.append(f"Luta contra rebaixamento ({points_from_safety} pts da zona segura)")
        elif position >= 12:
            drivers.append("Consolidação na primeira divisão")
        else:
            drivers.append("Manutenção de posição")
        
        return drivers
    
    def _assess_pressure_level(self, position: int, points_from_safety: int) -> str:
        """Avalia nível de pressão sobre a equipe"""
        if (position >= 16 and points_from_safety <= 3) or (position <= 2 and points_from_safety <= 3):
            return "very_high"
        elif (position >= 14 and points_from_safety <= 6) or (position <= 4):
            return "high"
        elif position >= 10 and position <= 12:
            return "medium"
        else:
            return "low"
    
    def _compare_motivations(self, home_motivation: Dict, away_motivation: Dict) -> Dict:
        """Compara os níveis de motivação das duas equipes"""
        home_score = home_motivation['motivation_score']
        away_score = away_motivation['motivation_score']
        
        advantage = 'home' if home_score > away_score else 'away' if away_score > home_score else 'equal'
        difference = abs(home_score - away_score)
        
        return {
            'advantage_team': advantage,
            'motivation_gap': difference,
            'home_score': home_score,
            'away_score': away_score,
            'significance': 'high' if difference > 2 else 'medium' if difference > 1 else 'low'
        }
    
    def _identify_key_factors(self, analysis: Dict) -> List[str]:
        """Identifica fatores motivacionais chave para o jogo"""
        factors = []
        home = analysis['home_motivation']
        away = analysis['away_motivation']
        advantage = analysis['motivational_advantage']
        
        if advantage['significance'] == 'high':
            team = "mandante" if advantage['advantage_team'] == 'home' else "visitante"
            factors.append(f"Maior motivação do time {team} ({advantage['motivation_gap']:.1f} pontos de diferença)")
        
        if home['pressure_level'] == 'very_high' or away['pressure_level'] == 'very_high':
            factors.append("Alta pressão sobre uma ou ambas as equipes")
        
        if home['form_streak']['momentum'] == 'positive' or away['form_streak']['momentum'] == 'positive':
            factors.append("Equipe(s) em boa sequência de resultados")
        
        return factors
    
    def _calculate_motivation_confidence(self, analysis: Dict) -> float:
        """Calcula confiança na análise motivacional"""
        advantage = analysis['motivational_advantage']
        
        # Baseado na significância da vantagem motivacional
        if advantage['significance'] == 'high':
            return 0.8
        elif advantage['significance'] == 'medium':
            return 0.6
        else:
            return 0.4
    
    def _generate_motivational_insights(self, analysis: Dict) -> List[str]:
        """Gera insights motivacionais"""
        insights = []
        home = analysis['home_motivation']
        away = analysis['away_motivation']
        advantage = analysis['motivational_advantage']
        
        # Insight de motivação geral
        if advantage['advantage_team'] != 'equal':
            team = "da casa" if advantage['advantage_team'] == 'home' else "visitante"
            insights.append(f"Time {team} mostra maior motivação ({home['motivation_score']:.1f} vs {away['motivation_score']:.1f})")
        
        # Insight de objetivos
        if home['objective'] != away['objective']:
            insights.append(f"Objetivos distintos: {home['objective']} (casa) vs {away['objective']} (fora)")
        
        # Insight de pressão
        if home['pressure_level'] in ['high', 'very_high'] or away['pressure_level'] in ['high', 'very_high']:
            insights.append("Jogo de alta pressão com implicações importantes na tabela")
        
        return insights
    
    def _get_default_analysis(self) -> Dict:
        return {
            'home_motivation': {},
            'away_motivation': {},
            'motivational_advantage': {'advantage_team': 'equal', 'motivation_gap': 0, 'significance': 'low'},
            'key_factors': [],
            'confidence': 0.0,
            'insights': ['Dados insuficientes para análise motivacional detalhada']
        }