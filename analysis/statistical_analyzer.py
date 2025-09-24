import logging
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class StatisticalAnalyzer:
    def __init__(self):
        self.weights = {
            'offensive_stats': 0.35,
            'defensive_stats': 0.35,
            'special_stats': 0.15,
            'efficiency_stats': 0.15
        }
        
        # Limites para normalização
        self.stat_ranges = {
            'goals_scored_avg': (0, 4),
            'goals_conceded_avg': (0, 4),
            'shots_on_target_avg': (0, 10),
            'possession_avg': (0, 100),
            'pass_accuracy_avg': (0, 100)
        }
    
    def analyze(self, match_data: Dict, additional_data: Dict) -> Dict:
        """Análise estatística detalhada das equipes"""
        try:
            home_team_id = match_data['teams']['home']['id']
            away_team_id = match_data['teams']['away']['id']
            league_id = match_data['league']['id']
            season = match_data['league']['season']
            
            analysis = {
                'home_team_stats': self._analyze_team_statistics(home_team_id, league_id, season, 'home'),
                'away_team_stats': self._analyze_team_statistics(away_team_id, league_id, season, 'away'),
                'comparative_analysis': {},
                'statistical_advantage': None,
                'confidence': 0.0,
                'key_insights': []
            }
            
            # Análise comparativa
            analysis['comparative_analysis'] = self._compare_teams_statistically(
                analysis['home_team_stats'], 
                analysis['away_team_stats']
            )
            
            analysis['statistical_advantage'] = self._determine_statistical_advantage(
                analysis['comparative_analysis']
            )
            
            analysis['confidence'] = self._calculate_confidence(analysis)
            analysis['key_insights'] = self._generate_statistical_insights(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Erro na análise estatística: {str(e)}")
            return self._get_default_analysis()
    
    def _analyze_team_statistics(self, team_id: int, league_id: int, season: int, venue: str) -> Dict:
        """Analisa estatísticas detalhadas de uma equipe"""
        # Dados mockados para desenvolvimento - serão substituídos por API real
        base_stats = {
            'goals_scored_avg': np.random.uniform(1.0, 2.5),
            'goals_conceded_avg': np.random.uniform(0.8, 2.0),
            'shots_on_target_avg': np.random.uniform(3.0, 7.0),
            'possession_avg': np.random.uniform(40.0, 65.0),
            'pass_accuracy_avg': np.random.uniform(75.0, 90.0),
            'clean_sheets': np.random.randint(2, 10),
            'big_chances_created_avg': np.random.uniform(1.0, 3.0),
            'big_chances_missed_avg': np.random.uniform(0.5, 2.0),
            'corners_avg': np.random.uniform(3.0, 8.0),
            'fouls_avg': np.random.uniform(8.0, 15.0)
        }
        
        # Ajustar por venue (casa/fora)
        if venue == 'home':
            base_stats['goals_scored_avg'] *= 1.2
            base_stats['goals_conceded_avg'] *= 0.8
        else:  # away
            base_stats['goals_scored_avg'] *= 0.8
            base_stats['goals_conceded_avg'] *= 1.2
        
        # Calcular ratings
        base_stats['offensive_rating'] = self._calculate_offensive_rating(base_stats)
        base_stats['defensive_rating'] = self._calculate_defensive_rating(base_stats)
        base_stats['overall_rating'] = (base_stats['offensive_rating'] + base_stats['defensive_rating']) / 2
        
        return base_stats
    
    def _calculate_offensive_rating(self, stats: Dict) -> float:
        """Calcula rating ofensivo baseado em múltiplas estatísticas"""
        weights = {
            'goals_scored_avg': 0.4,
            'shots_on_target_avg': 0.3,
            'big_chances_created_avg': 0.2,
            'possession_avg': 0.1
        }
        
        rating = 0
        for stat, weight in weights.items():
            normalized = self._normalize_stat(stats[stat], self.stat_ranges.get(stat, (0, 10)))
            rating += normalized * weight
        
        return min(10, rating * 10)
    
    def _calculate_defensive_rating(self, stats: Dict) -> float:
        """Calcula rating defensivo"""
        weights = {
            'goals_conceded_avg': 0.5,  # Quanto menor, melhor - inverter
            'clean_sheets': 0.3,
            'pass_accuracy_avg': 0.2
        }
        
        rating = 0
        for stat, weight in weights.items():
            if stat == 'goals_conceded_avg':
                # Inverter: menos gols sofridos = melhor rating
                normalized = 1 - self._normalize_stat(stats[stat], self.stat_ranges[stat])
            else:
                normalized = self._normalize_stat(stats[stat], self.stat_ranges.get(stat, (0, 10)))
            
            rating += normalized * weight
        
        return min(10, rating * 10)
    
    def _normalize_stat(self, value: float, range_tuple: Tuple[float, float]) -> float:
        """Normaliza estatística para escala 0-1"""
        min_val, max_val = range_tuple
        return max(0, min(1, (value - min_val) / (max_val - min_val)))
    
    def _compare_teams_statistically(self, home_stats: Dict, away_stats: Dict) -> Dict:
        """Compara estatísticas das duas equipes"""
        comparison = {}
        
        for stat in ['goals_scored_avg', 'goals_conceded_avg', 'offensive_rating', 'defensive_rating']:
            home_val = home_stats[stat]
            away_val = away_stats[stat]
            
            comparison[stat] = {
                'home': home_val,
                'away': away_val,
                'difference': home_val - away_val,
                'advantage': 'home' if home_val > away_val else 'away' if away_val > home_val else 'equal'
            }
        
        return comparison
    
    def _determine_statistical_advantage(self, comparison: Dict) -> Dict:
        """Determina vantagem estatística geral"""
        advantages = {
            'home': 0,
            'away': 0,
            'equal': 0
        }
        
        for stat, data in comparison.items():
            advantages[data['advantage']] += 1
        
        total_stats = len(comparison)
        return {
            'advantage_team': max(advantages, key=advantages.get),
            'confidence': advantages[max(advantages, key=advantages.get)] / total_stats,
            'breakdown': advantages
        }
    
    def _calculate_confidence(self, analysis: Dict) -> float:
        """Calcula confiança na análise estatística"""
        # Baseado na consistência dos dados e diferenças estatísticas
        home_rating = analysis['home_team_stats']['overall_rating']
        away_rating = analysis['away_team_stats']['overall_rating']
        rating_diff = abs(home_rating - away_rating)
        
        # Maior diferença = maior confiança
        base_confidence = min(1.0, rating_diff / 5.0)
        return round(base_confidence, 2)
    
    def _generate_statistical_insights(self, analysis: Dict) -> List[str]:
        """Gera insights baseados nas estatísticas"""
        insights = []
        home_stats = analysis['home_team_stats']
        away_stats = analysis['away_team_stats']
        comparison = analysis['comparative_analysis']
        
        # Insight ofensivo
        if comparison['goals_scored_avg']['advantage'] == 'home':
            insights.append(f"Vantagem ofensiva clara do time da casa: {home_stats['goals_scored_avg']:.1f} vs {away_stats['goals_scored_avg']:.1f} gols por jogo")
        elif comparison['goals_scored_avg']['advantage'] == 'away':
            insights.append(f"Time visitante mais eficiente: {away_stats['goals_scored_avg']:.1f} vs {home_stats['goals_scored_avg']:.1f} gols por jogo")
        
        # Insight defensivo
        if comparison['goals_conceded_avg']['advantage'] == 'home':
            insights.append(f"Defesa sólida da equipe mandante: apenas {home_stats['goals_conceded_avg']:.1f} gols sofridos em média")
        elif comparison['goals_conceded_avg']['advantage'] == 'away':
            insights.append(f"Time visitante com defesa organizada: {away_stats['goals_conceded_avg']:.1f} gols sofridos em média")
        
        # Insight geral
        overall_advantage = analysis['statistical_advantage']['advantage_team']
        confidence = analysis['statistical_advantage']['confidence']
        
        if confidence > 0.7:
            team = "mandante" if overall_advantage == 'home' else "visitante"
            insights.append(f"Clara superioridade estatística do time {team} (confiança: {confidence:.0%})")
        
        return insights
    
    def _get_default_analysis(self) -> Dict:
        return {
            'home_team_stats': {},
            'away_team_stats': {},
            'comparative_analysis': {},
            'statistical_advantage': {'advantage_team': 'equal', 'confidence': 0.0},
            'confidence': 0.0,
            'key_insights': ['Dados estatísticos insuficientes para análise detalhada']
        }