"""
Gerenciador de estado do mapa para evitar reruns desnecessários.
Otimiza a navegação e performance do mapa.
"""

import streamlit as st
import hashlib
import json
from typing import Dict, Any, Optional


class MapStateManager:
    """
    Gerencia o estado do mapa para evitar regenerações desnecessárias.
    """
    
    def __init__(self):
        self.state_key = "map_state"
        self.last_hash_key = "map_last_hash"
    
    def get_data_hash(self, data_dict: Dict[str, Any]) -> str:
        """
        Gera hash dos dados para detectar mudanças.
        
        Args:
            data_dict: Dicionário com dados do mapa
            
        Returns:
            Hash único dos dados
        """
        # Converter dados para string para hash
        data_str = json.dumps(data_dict, sort_keys=True, default=str)
        return hashlib.md5(data_str.encode()).hexdigest()
    
    def should_regenerate_map(self, current_data: Dict[str, Any]) -> bool:
        """
        Determina se o mapa deve ser regenerado baseado nas mudanças.
        Otimizado para resposta mais rápida aos filtros.
        
        Args:
            current_data: Dados atuais do mapa
            
        Returns:
            True se o mapa deve ser regenerado
        """
        current_hash = self.get_data_hash(current_data)
        last_hash = st.session_state.get(self.last_hash_key, "")
        
        # Sempre regenerar para resposta imediata aos filtros
        # O cache interno do Streamlit já otimiza a performance
        if current_hash != last_hash:
            st.session_state[self.last_hash_key] = current_hash
            return True
        
        # Para primeira execução, sempre regenerar
        if not last_hash:
            st.session_state[self.last_hash_key] = current_hash
            return True
        
        return False
    
    def update_map_state(self, map_data: Dict[str, Any]):
        """
        Atualiza o estado do mapa.
        
        Args:
            map_data: Dados do mapa
        """
        st.session_state[self.state_key] = map_data
    
    def get_map_state(self) -> Optional[Dict[str, Any]]:
        """
        Recupera o estado atual do mapa.
        
        Returns:
            Estado do mapa ou None se não existir
        """
        return st.session_state.get(self.state_key)
    
    def clear_map_state(self):
        """Limpa o estado do mapa."""
        if self.state_key in st.session_state:
            del st.session_state[self.state_key]
        if self.last_hash_key in st.session_state:
            del st.session_state[self.last_hash_key]


def get_map_state_manager():
    """Retorna instância do gerenciador de estado."""
    if 'map_state_manager' not in st.session_state:
        st.session_state.map_state_manager = MapStateManager()
    return st.session_state.map_state_manager


def create_map_data_dict(gdf_existing, gdf_future, show_future, gdf_sinistros, mostrar_faixas=True):
    """
    Cria dicionário com dados do mapa para controle de mudanças.
    
    Args:
        gdf_existing: GeoDataFrame das faixas existentes
        gdf_future: GeoDataFrame das faixas futuras
        show_future: Se deve mostrar faixas futuras
        gdf_sinistros: GeoDataFrame dos sinistros
        mostrar_faixas: Se deve mostrar faixas no mapa
        
    Returns:
        Dicionário com dados do mapa
    """
    return {
        'existing_count': len(gdf_existing) if gdf_existing is not None else 0,
        'future_count': len(gdf_future) if gdf_future is not None else 0,
        'show_future': show_future,
        'sinistros_count': len(gdf_sinistros) if gdf_sinistros is not None else 0,
        'mostrar_faixas': mostrar_faixas,
        'sinistros_antes': len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'ANTES']) if gdf_sinistros is not None and not gdf_sinistros.empty else 0,
        'sinistros_depois': len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'DEPOIS']) if gdf_sinistros is not None and not gdf_sinistros.empty else 0
    }
