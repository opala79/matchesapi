from flask import Flask, jsonify, request
from datetime import datetime
import logging
import sys
import os

# Adicionar diretórios ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'analysis'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from services.analysis_engine import ComprehensiveAnalysisEngine
from utils.logger import setup_logger
from config import Config

# Configurar logging
logger = setup_logger('betting_analyzer')

app = Flask(__name__)

# Inicializar motor de análise
try:
    analysis_engine = ComprehensiveAnalysisEngine()
    logger.info("Motor de análise inicializado com sucesso")
except Exception as e:
    logger.error(f"Erro ao inicializar motor de análise: {e}")
    analysis_engine = None

@app.route('/')
def home():
    """Endpoint principal com informações da API"""
    return {
        "status": "Betting Analysis API 🚀",
        "version": "2.0.0",
        "description": "Sistema completo de análise de apostas esportivas",
        "endpoints": {
            "health": "/health",
            "daily_analysis": "/analysis/daily?date=YYYY-MM-DD",
            "match_analysis": "/analysis/match/<fixture_id>",
            "cache_stats": "/debug/cache",
            "config": "/debug/config"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.route('/health')
def health_check():
    """Health check da aplicação"""
    status = "healthy" if analysis_engine else "unhealthy"
    
    return {
        "status": status,
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0",
        "components": {
            "analysis_engine": "ok" if analysis_engine else "error",
            "api_connection": "unknown"  # Será verificado na primeira requisição
        }
    }

@app.route('/analysis/daily')
def analyze_daily_matches():
    """
    Analisa todos os jogos de uma data específica
    Query Parameters:
    - date: Data no formato YYYY-MM-DD (padrão: hoje)
    - detailed: Incluir análise detalhada (true/false)
    """
    try:
        if not analysis_engine:
            return jsonify({"error": "Motor de análise não disponível"}), 503
        
        date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
        detailed = request.args.get('detailed', 'false').lower() == 'true'
        
        logger.info(f"Iniciando análise para {date} (detalhado: {detailed})")
        
        # Analisar jogos do dia
        results = analysis_engine.analyze_date(date, detailed=detailed)
        
        # Estatísticas da análise
        total_matches = len(results)
        strong_opportunities = len([r for r in results if r['recommendation']['confidence_score'] > 0.7])
        avoid_matches = len([r for r in results if r['recommendation']['recommendation'] == 'EVITAR'])
        
        response = {
            "analysis_date": datetime.now().isoformat(),
            "requested_date": date,
            "summary": {
                "total_matches_analyzed": total_matches,
                "strong_opportunities": strong_opportunities,
                "avoid_recommendations": avoid_matches,
                "success_rate": f"{(strong_opportunities / total_matches * 100):.1f}%" if total_matches > 0 else "0%"
            },
            "matches": results
        }
        
        logger.info(f"Análise concluída: {total_matches} jogos, {strong_opportunities} oportunidades")
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Erro na análise diária: {str(e)}")
        return jsonify({
            "error": "Erro interno no servidor",
            "message": str(e)
        }), 500

@app.route('/analysis/match/<int:fixture_id>')
def analyze_single_match(fixture_id):
    """
    Análise detalhada de um jogo específico
    """
    try:
        if not analysis_engine:
            return jsonify({"error": "Motor de análise não disponível"}), 503
        
        logger.info(f"Analisando jogo {fixture_id}")
        
        analysis = analysis_engine.analyze_match(fixture_id)
        
        return jsonify(analysis)
        
    except ValueError as e:
        logger.warning(f"Jogo não encontrado: {fixture_id} - {e}")
        return jsonify({"error": "Jogo não encontrado"}), 404
    except Exception as e:
        logger.error(f"Erro analisando jogo {fixture_id}: {str(e)}")
        return jsonify({"error": "Erro na análise do jogo"}), 500

@app.route('/debug/cache')
def cache_stats():
    """Estatísticas do cache"""
    from utils.cache_manager import cache
    stats = cache.stats()
    
    return jsonify({
        "cache_stats": stats,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/debug/config')
def config_info():
    """Informações de configuração"""
    config_issues = Config.validate_config()
    
    return jsonify({
        "allowed_countries": sorted(list(Config.ALLOWED_COUNTRIES)),
        "analysis_weights": Config.ANALYSIS_WEIGHTS,
        "cache_ttl": Config.CACHE_TTL,
        "config_issues": config_issues,
        "timestamp": datetime.now().isoformat()
    })

@app.route('/debug/clear-cache')
def clear_cache():
    """Limpa o cache (apenas para desenvolvimento)"""
    from utils.cache_manager import cache
    cache.clear()
    
    return jsonify({
        "message": "Cache limpo com sucesso",
        "timestamp": datetime.now().isoformat()
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint não encontrado"}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Erro interno do servidor: {error}")
    return jsonify({"error": "Erro interno do servidor"}), 500

if __name__ == '__main__':
    # Validar configuração antes de iniciar
    config_issues = Config.validate_config()
    
    if config_issues:
        logger.warning("Problemas na configuração:")
        for issue in config_issues:
            logger.warning(f"  - {issue}")
    else:
        logger.info("Configuração validada com sucesso")
    
    # Iniciar servidor
    logger.info(f"Iniciando servidor na porta {Config.SERVER_CONFIG['port']}")
    
    app.run(
        host=Config.SERVER_CONFIG['host'],
        port=Config.SERVER_CONFIG['port'],
        debug=Config.SERVER_CONFIG['debug']
    )