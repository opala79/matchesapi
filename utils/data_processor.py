import logging
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DataProcessor:
    """
    Processador de dados para análises estatísticas
    """
    
    @staticmethod
    def calculate_moving_average(values: List[float], window: int) -> List[float]:
        """Calcula média móvel"""
        if not values or window <= 0:
            return []
        
        if len(values) < window:
            return [np.mean(values)] * len(values) if values else []
        
        return [np.mean(values[i:i+window]) for i in range(len(values) - window + 1)]
    
    @staticmethod
    def normalize_data(values: List[float]) -> List[float]:
        """Normaliza dados para escala 0-1"""
        if not values:
            return []
        
        min_val = min(values)
        max_val = max(values)
        
        if max_val == min_val:
            return [0.5] * len(values)
        
        return [(x - min_val) / (max_val - min_val) for x in values]
    
    @staticmethod
    def calculate_trend(values: List[float]) -> Dict[str, Any]:
        """Calcula tendência dos dados"""
        if len(values) < 2:
            return {'direction': 'stable', 'slope': 0, 'strength': 0}
        
        x = list(range(len(values)))
        slope = np.polyfit(x, values, 1)[0]
        
        if slope > 0.1:
            direction = 'up'
        elif slope < -0.1:
            direction = 'down'
        else:
            direction = 'stable'
        
        # Força da tendência (valor absoluto do slope)
        strength = min(1.0, abs(slope) * 10)
        
        return {
            'direction': direction,
            'slope': slope,
            'strength': strength,
            'description': f'Tendência {direction} com força {strength:.2f}'
        }
    
    @staticmethod
    def analyze_consistency(values: List[float]) -> Dict[str, Any]:
        """Analisa consistência dos dados"""
        if len(values) < 2:
            return {'consistent': True, 'variance': 0, 'stability': 1.0}
        
        variance = np.var(values)
        mean_val = np.mean(values)
        
        # Coeficiente de variação
        cv = variance / mean_val if mean_val != 0 else 0
        stability = 1 / (1 + cv)  # Mais próximo de 1 = mais estável
        
        return {
            'consistent': stability > 0.7,
            'variance': variance,
            'stability': stability,
            'cv': cv
        }
    
    @staticmethod
    def detect_anomalies(values: List[float], threshold: float = 2.0) -> List[Dict[str, Any]]:
        """Detecta anomalias nos dados"""
        if len(values) < 3:
            return []
        
        anomalies = []
        mean_val = np.mean(values)
        std_val = np.std(values)
        
        if std_val == 0:
            return []
        
        for i, value in enumerate(values):
            z_score = abs(value - mean_val) / std_val
            if z_score > threshold:
                anomalies.append({
                    'index': i,
                    'value': value,
                    'z_score': z_score,
                    'deviation': (value - mean_val) / mean_val if mean_val != 0 else 0
                })
        
        return anomalies
    
    @staticmethod
    def calculate_correlation(x_values: List[float], y_values: List[float]) -> Dict[str, Any]:
        """Calcula correlação entre duas séries de dados"""
        if len(x_values) != len(y_values) or len(x_values) < 2:
            return {'correlation': 0, 'strength': 'weak', 'significance': 0}
        
        correlation = np.corrcoef(x_values, y_values)[0, 1]
        
        if np.isnan(correlation):
            correlation = 0
        
        # Classifica força da correlação
        abs_corr = abs(correlation)
        if abs_corr > 0.7:
            strength = 'strong'
        elif abs_corr > 0.5:
            strength = 'moderate'
        elif abs_corr > 0.3:
            strength = 'weak'
        else:
            strength = 'very weak'
        
        return {
            'correlation': correlation,
            'strength': strength,
            'abs_correlation': abs_corr,
            'description': f'Correlação {strength} ({correlation:.3f})'
        }

class MatchDataProcessor(DataProcessor):
    """
    Processador especializado para dados de partidas
    """
    
    @staticmethod
    def calculate_team_form(results: List[str], window: int = 5) -> Dict[str, Any]:
        """Calcula forma da equipe baseada em resultados recentes"""
        if not results:
            return {'form_rating': 5.0, 'momentum': 'neutral', 'points_per_game': 0}
        
        # Considera apenas os últimos N jogos
        recent_results = results[:window]
        
        # Pontuação: Vitória=3, Empate=1, Derrota=0
        points_map = {'W': 3, 'D': 1, 'L': 0}
        points = [points_map.get(result, 0) for result in recent_results]
        
        points_per_game = sum(points) / len(points) if points else 0
        form_rating = (points_per_game / 3) * 10  # Converter para escala 0-10
        
        # Determinar momentum
        if len(recent_results) >= 3:
            wins = recent_results.count('W')
            losses = recent_results.count('L')
            
            if wins >= losses + 2:
                momentum = 'positive'
            elif losses >= wins + 2:
                momentum = 'negative'
            else:
                momentum = 'neutral'
        else:
            momentum = 'neutral'
        
        return {
            'form_rating': form_rating,
            'momentum': momentum,
            'points_per_game': points_per_game,
            'recent_results': recent_results,
            'window_size': len(recent_results)
        }
    
    @staticmethod
    def analyze_goals_pattern(home_goals: List[int], away_goals: List[int]) -> Dict[str, Any]:
        """Analisa padrão de gols de uma equipe"""
        total_matches = len(home_goals)
        
        if total_matches == 0:
            return {}
        
        goals_scored = home_goals + away_goals
        goals_conceded = away_goals + home_goals  # Invertido para perspectiva oposta
        
        analysis = {
            'avg_goals_scored': np.mean(goals_scored) if goals_scored else 0,
            'avg_goals_conceded': np.mean(goals_conceded) if goals_conceded else 0,
            'goal_difference': np.mean(goals_scored) - np.mean(goals_conceded),
            'clean_sheets': sum(1 for gc in goals_conceded if gc == 0) / total_matches,
            'failed_to_score': sum(1 for gs in goals_scored if gs == 0) / total_matches,
            'over_2.5_rate': sum(1 for gs, gc in zip(goals_scored, goals_conceded) if gs + gc > 2.5) / total_matches,
            'both_teams_score_rate': sum(1 for gs, gc in zip(goals_scored, goals_conceded) if gs > 0 and gc > 0) / total_matches
        }
        
        return analysis