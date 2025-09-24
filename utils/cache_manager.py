import time
import functools
from typing import Any, Dict, Optional

class CacheManager:
    """
    Gerenciador de cache simples para otimizar requisições à API
    """
    def __init__(self):
        self._cache = {}
        self._hits = 0
        self._misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        """Obtém valor do cache"""
        if key in self._cache:
            entry = self._cache[key]
            if time.time() - entry['timestamp'] < entry['ttl']:
                self._hits += 1
                return entry['value']
            else:
                # Cache expirado
                del self._cache[key]
        self._misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Define valor no cache"""
        self._cache[key] = {
            'value': value,
            'timestamp': time.time(),
            'ttl': ttl
        }
    
    def clear(self) -> None:
        """Limpa o cache"""
        self._cache.clear()
    
    def stats(self) -> Dict[str, int]:
        """Retorna estatísticas do cache"""
        return {
            'hits': self._hits,
            'misses': self._misses,
            'size': len(self._cache),
            'hit_rate': self._hits / (self._hits + self._misses) if (self._hits + self._misses) > 0 else 0
        }

# Instância global do cache
cache = CacheManager()

def cached(ttl: int = 3600):
    """
    Decorator para cache de funções
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Cria chave única baseada na função e argumentos
            key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Tenta obter do cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result
            
            # Executa função e armazena no cache
            result = func(*args, **kwargs)
            cache.set(key, result, ttl)
            
            return result
        return wrapper
    return decorator