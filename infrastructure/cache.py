"""
Sistema avançado de cache para o ERP
Implementa cache em memória, persistente e com TTL
"""

import json
import pickle
import time
import threading
from typing import Any, Optional, Dict, List, Callable
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime, timedelta

from core.interfaces import CacheInterface
from core.base import BaseCache
from infrastructure.logging import logger


@dataclass
class CacheEntry:
    """Entrada do cache com metadados"""
    value: Any
    created_at: datetime
    expires_at: Optional[datetime]
    access_count: int = 0
    last_accessed: datetime = None
    
    def __post_init__(self):
        if self.last_accessed is None:
            self.last_accessed = self.created_at
    
    def is_expired(self) -> bool:
        """Verifica se entrada expirou"""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def touch(self):
        """Atualiza último acesso"""
        self.last_accessed = datetime.now()
        self.access_count += 1


class MemoryCache(CacheInterface):
    """
    Cache em memória com TTL e estatísticas
    """
    
    def __init__(self, default_ttl: int = 3600, max_size: int = 1000):
        self.default_ttl = default_ttl
        self.max_size = max_size
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = threading.RLock()
        self._stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0,
            'evictions': 0
        }
    
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        with self._lock:
            if key not in self._cache:
                self._stats['misses'] += 1
                return None
            
            entry = self._cache[key]
            
            if entry.is_expired():
                del self._cache[key]
                self._stats['misses'] += 1
                return None
            
            entry.touch()
            self._stats['hits'] += 1
            return entry.value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Armazena valor no cache"""
        with self._lock:
            ttl = ttl or self.default_ttl
            expires_at = datetime.now() + timedelta(seconds=ttl) if ttl > 0 else None
            
            entry = CacheEntry(
                value=value,
                created_at=datetime.now(),
                expires_at=expires_at
            )
            
            # Verificar se precisa evictar
            if len(self._cache) >= self.max_size and key not in self._cache:
                self._evict_least_recently_used()
            
            self._cache[key] = entry
            self._stats['sets'] += 1
            return True
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                self._stats['deletes'] += 1
                return True
            return False
    
    def clear(self) -> bool:
        """Limpa todo o cache"""
        with self._lock:
            self._cache.clear()
            return True
    
    def exists(self, key: str) -> bool:
        """Verifica se chave existe no cache"""
        with self._lock:
            if key not in self._cache:
                return False
            
            entry = self._cache[key]
            if entry.is_expired():
                del self._cache[key]
                return False
            
            return True
    
    def _evict_least_recently_used(self):
        """Remove entrada menos usada recentemente"""
        if not self._cache:
            return
        
        lru_key = min(
            self._cache.keys(),
            key=lambda k: self._cache[k].last_accessed
        )
        
        del self._cache[lru_key]
        self._stats['evictions'] += 1
    
    def cleanup_expired(self):
        """Remove entradas expiradas"""
        with self._lock:
            expired_keys = [
                key for key, entry in self._cache.items()
                if entry.is_expired()
            ]
            
            for key in expired_keys:
                del self._cache[key]
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cache"""
        with self._lock:
            total_requests = self._stats['hits'] + self._stats['misses']
            hit_rate = (self._stats['hits'] / total_requests * 100) if total_requests > 0 else 0
            
            return {
                'size': len(self._cache),
                'max_size': self.max_size,
                'hit_rate': round(hit_rate, 2),
                'hits': self._stats['hits'],
                'misses': self._stats['misses'],
                'sets': self._stats['sets'],
                'deletes': self._stats['deletes'],
                'evictions': self._stats['evictions']
            }


class PersistentCache(CacheInterface):
    """
    Cache persistente em disco
    """
    
    def __init__(self, cache_dir: str = "cache", default_ttl: int = 3600):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.default_ttl = default_ttl
        self._lock = threading.RLock()
    
    def _get_cache_file(self, key: str) -> Path:
        """Retorna caminho do arquivo de cache"""
        # Usar hash da chave para evitar caracteres inválidos
        import hashlib
        hash_key = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{hash_key}.cache"
    
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache"""
        with self._lock:
            cache_file = self._get_cache_file(key)
            
            if not cache_file.exists():
                return None
            
            try:
                with open(cache_file, 'rb') as f:
                    entry = pickle.load(f)
                
                # Verificar se expirou
                if entry['expires_at'] and datetime.now() > entry['expires_at']:
                    cache_file.unlink()
                    return None
                
                return entry['value']
                
            except Exception as e:
                logger.error(f"Erro ao ler cache: {e}")
                cache_file.unlink()  # Remove arquivo corrompido
                return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Armazena valor no cache"""
        with self._lock:
            try:
                ttl = ttl or self.default_ttl
                expires_at = datetime.now() + timedelta(seconds=ttl) if ttl > 0 else None
                
                entry = {
                    'value': value,
                    'created_at': datetime.now(),
                    'expires_at': expires_at
                }
                
                cache_file = self._get_cache_file(key)
                with open(cache_file, 'wb') as f:
                    pickle.dump(entry, f)
                
                return True
                
            except Exception as e:
                logger.error(f"Erro ao escrever cache: {e}")
                return False
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        with self._lock:
            cache_file = self._get_cache_file(key)
            
            if cache_file.exists():
                cache_file.unlink()
                return True
            
            return False
    
    def clear(self) -> bool:
        """Limpa todo o cache"""
        with self._lock:
            try:
                for cache_file in self.cache_dir.glob("*.cache"):
                    cache_file.unlink()
                return True
            except Exception as e:
                logger.error(f"Erro ao limpar cache: {e}")
                return False
    
    def exists(self, key: str) -> bool:
        """Verifica se chave existe no cache"""
        with self._lock:
            cache_file = self._get_cache_file(key)
            
            if not cache_file.exists():
                return False
            
            try:
                with open(cache_file, 'rb') as f:
                    entry = pickle.load(f)
                
                # Verificar se expirou
                if entry['expires_at'] and datetime.now() > entry['expires_at']:
                    cache_file.unlink()
                    return False
                
                return True
                
            except Exception:
                cache_file.unlink()  # Remove arquivo corrompido
                return False
    
    def cleanup_expired(self):
        """Remove entradas expiradas"""
        with self._lock:
            for cache_file in self.cache_dir.glob("*.cache"):
                try:
                    with open(cache_file, 'rb') as f:
                        entry = pickle.load(f)
                    
                    if entry['expires_at'] and datetime.now() > entry['expires_at']:
                        cache_file.unlink()
                        
                except Exception:
                    cache_file.unlink()  # Remove arquivo corrompido


class CacheManager:
    """
    Gerenciador de cache com múltiplas camadas
    """
    
    def __init__(self):
        self.memory_cache = MemoryCache()
        self.persistent_cache = PersistentCache()
        self._lock = threading.RLock()
    
    def get(self, key: str) -> Optional[Any]:
        """Recupera valor do cache (memória primeiro, depois persistente)"""
        # Tentar memória primeiro
        value = self.memory_cache.get(key)
        if value is not None:
            return value
        
        # Tentar persistente
        value = self.persistent_cache.get(key)
        if value is not None:
            # Promover para memória
            self.memory_cache.set(key, value)
            return value
        
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None, 
            persistent: bool = True) -> bool:
        """Armazena valor no cache"""
        with self._lock:
            # Sempre armazenar em memória
            memory_success = self.memory_cache.set(key, value, ttl)
            
            # Armazenar em persistente se solicitado
            persistent_success = True
            if persistent:
                persistent_success = self.persistent_cache.set(key, value, ttl)
            
            return memory_success and persistent_success
    
    def delete(self, key: str) -> bool:
        """Remove valor do cache"""
        with self._lock:
            memory_success = self.memory_cache.delete(key)
            persistent_success = self.persistent_cache.delete(key)
            return memory_success or persistent_success
    
    def clear(self) -> bool:
        """Limpa todo o cache"""
        with self._lock:
            memory_success = self.memory_cache.clear()
            persistent_success = self.persistent_cache.clear()
            return memory_success and persistent_success
    
    def exists(self, key: str) -> bool:
        """Verifica se chave existe no cache"""
        return self.memory_cache.exists(key) or self.persistent_cache.exists(key)
    
    def get_or_set(self, key: str, factory: Callable, ttl: Optional[int] = None,
                   persistent: bool = True) -> Any:
        """Recupera valor ou cria usando factory"""
        value = self.get(key)
        if value is not None:
            return value
        
        # Criar valor usando factory
        value = factory()
        self.set(key, value, ttl, persistent)
        return value
    
    def invalidate_pattern(self, pattern: str):
        """Invalida chaves que correspondem ao padrão"""
        import fnmatch
        
        # Limpar memória
        keys_to_remove = [
            key for key in self.memory_cache._cache.keys()
            if fnmatch.fnmatch(key, pattern)
        ]
        
        for key in keys_to_remove:
            self.memory_cache.delete(key)
        
        # Limpar persistente
        for cache_file in self.persistent_cache.cache_dir.glob("*.cache"):
            try:
                with open(cache_file, 'rb') as f:
                    entry = pickle.load(f)
                
                if fnmatch.fnmatch(entry.get('key', ''), pattern):
                    cache_file.unlink()
                    
            except Exception:
                cache_file.unlink()
    
    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do cache"""
        return {
            'memory': self.memory_cache.get_stats(),
            'persistent': {
                'size': len(list(self.persistent_cache.cache_dir.glob("*.cache")))
            }
        }
    
    def cleanup(self):
        """Limpa entradas expiradas"""
        self.memory_cache.cleanup_expired()
        self.persistent_cache.cleanup_expired()


# Instância global do gerenciador de cache
cache_manager = CacheManager()
