"""
Sistema de cache ultra-otimizado para o mapa.
Evita regeneração desnecessária e melhora drasticamente a performance.
"""

import streamlit as st
import hashlib
import pickle
import os
from typing import Optional, Dict, Any
import folium
import geopandas as gpd


class MapCache:
    """
    Cache ultra-otimizado para o mapa Folium.
    """
    
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir
        self.ensure_cache_dir()
    
    def ensure_cache_dir(self):
        """Garante que o diretório de cache existe."""
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
    
    def get_map_cache_key(self, gdf_existing, gdf_future, show_future, gdf_sinistros) -> str:
        """
        Gera chave única para o cache do mapa.
        
        Args:
            gdf_existing: GeoDataFrame das faixas existentes
            gdf_future: GeoDataFrame das faixas futuras
            show_future: Se deve mostrar faixas futuras
            gdf_sinistros: GeoDataFrame dos sinistros
            
        Returns:
            Chave única para o cache
        """
        # Criar hash baseado nos dados essenciais
        data_for_hash = {
            'existing_count': len(gdf_existing) if gdf_existing is not None else 0,
            'future_count': len(gdf_future) if gdf_future is not None else 0,
            'show_future': show_future,
            'sinistros_count': len(gdf_sinistros) if gdf_sinistros is not None else 0,
            'sinistros_antes': len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'ANTES']) if gdf_sinistros is not None and not gdf_sinistros.empty else 0,
            'sinistros_depois': len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'DEPOIS']) if gdf_sinistros is not None and not gdf_sinistros.empty else 0
        }
        
        # Adicionar IDs dos primeiros sinistros para detectar mudanças
        if gdf_sinistros is not None and not gdf_sinistros.empty:
            data_for_hash['sinistros_ids'] = gdf_sinistros['id_sinistro'].tolist()[:10]
        
        # Criar hash
        data_str = str(sorted(data_for_hash.items()))
        return hashlib.md5(data_str.encode()).hexdigest()
    
    def get_cached_map(self, cache_key: str) -> Optional[folium.Map]:
        """
        Recupera mapa do cache se disponível.
        
        Args:
            cache_key: Chave do cache
            
        Returns:
            Mapa em cache ou None se não encontrado
        """
        cache_file = os.path.join(self.cache_dir, f"map_osm_v1_{cache_key}.pkl")
        
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    cached_map = pickle.load(f)
                    return cached_map
            except Exception:
                return None
        
        return None
    
    def save_map_to_cache(self, cache_key: str, map_obj: folium.Map):
        """
        Salva mapa no cache.
        
        Args:
            cache_key: Chave do cache
            map_obj: Objeto do mapa para salvar
        """
        cache_file = os.path.join(self.cache_dir, f"map_osm_v1_{cache_key}.pkl")
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(map_obj, f)
        except Exception:
            pass  # Falha silenciosa
    
    def clear_map_cache(self):
        """Limpa todos os arquivos de cache do mapa."""
        if os.path.exists(self.cache_dir):
            for file in os.listdir(self.cache_dir):
                if file.startswith('map_') and file.endswith('.pkl'):
                    try:
                        os.remove(os.path.join(self.cache_dir, file))
                    except Exception:
                        pass


# Instância global do cache do mapa
@st.cache_resource
def get_map_cache():
    """Retorna instância do cache do mapa."""
    return MapCache()
