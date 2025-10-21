"""
Módulo de otimizações para o mapa de sinistros.
Implementa técnicas avançadas para melhorar a performance do mapa.
"""

import streamlit as st
import pandas as pd
import geopandas as gpd
from typing import Optional, Tuple, List
import numpy as np


class MapOptimizer:
    """
    Classe para otimizar a performance do mapa de sinistros.
    """
    
    def __init__(self):
        self.cache = {}
        self.last_zoom_level = None
        self.last_bounds = None
    
    def optimize_sinistros_data(self, gdf_sinistros: gpd.GeoDataFrame, 
                               zoom_level: float = 11, 
                               bounds: Optional[Tuple] = None) -> gpd.GeoDataFrame:
        """
        Otimiza os dados de sinistros baseado no nível de zoom e bounds atuais.
        
        Args:
            gdf_sinistros: GeoDataFrame com dados de sinistros
            zoom_level: Nível atual de zoom do mapa
            bounds: Bounds atuais do mapa (min_lat, max_lat, min_lon, max_lon)
        
        Returns:
            GeoDataFrame otimizado
        """
        if gdf_sinistros.empty:
            return gdf_sinistros
        
        # Cache baseado no zoom level
        cache_key = f"sinistros_zoom_{zoom_level}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Filtrar por bounds se disponível
        if bounds:
            min_lat, max_lat, min_lon, max_lon = bounds
            mask = (
                (gdf_sinistros['latitude'] >= min_lat) &
                (gdf_sinistros['latitude'] <= max_lat) &
                (gdf_sinistros['longitude'] >= min_lon) &
                (gdf_sinistros['longitude'] <= max_lon)
            )
            gdf_sinistros = gdf_sinistros[mask]
        
        # Reduzir dados baseado no zoom level
        if zoom_level < 12:
            # Zoom baixo - mostrar menos pontos, priorizar os mais importantes
            gdf_sinistros = self._filter_by_importance(gdf_sinistros, max_points=100)
        elif zoom_level < 14:
            # Zoom médio - mostrar pontos importantes e alguns outros
            gdf_sinistros = self._filter_by_importance(gdf_sinistros, max_points=200)
        else:
            # Zoom alto - mostrar mais pontos
            gdf_sinistros = self._filter_by_importance(gdf_sinistros, max_points=300)
        
        # Cachear resultado
        self.cache[cache_key] = gdf_sinistros.copy()
        
        return gdf_sinistros
    
    def _filter_by_importance(self, gdf_sinistros: gpd.GeoDataFrame, 
                            max_points: int) -> gpd.GeoDataFrame:
        """
        Filtra sinistros por importância (gravidade, recência).
        
        Args:
            gdf_sinistros: GeoDataFrame com dados de sinistros
            max_points: Número máximo de pontos a retornar
        
        Returns:
            GeoDataFrame filtrado
        """
        if len(gdf_sinistros) <= max_points:
            return gdf_sinistros
        
        # Criar score de importância
        gdf_sinistros = gdf_sinistros.copy()
        
        # Score baseado na gravidade (fatais = 3, graves = 2, leves = 1)
        gravidade_scores = {
            'Fatal': 3,
            'Grave': 2,
            'Leve': 1,
            'Não Disponível': 0
        }
        
        gdf_sinistros['gravidade_score'] = gdf_sinistros['gravidade'].map(gravidade_scores)
        
        # Score baseado na recência (mais recente = maior score)
        max_date = gdf_sinistros['data_acidente'].max()
        gdf_sinistros['recencia_score'] = (
            gdf_sinistros['data_acidente'] - max_date
        ).dt.days.abs()
        
        # Normalizar scores
        gdf_sinistros['recencia_score'] = (
            1 - (gdf_sinistros['recencia_score'] / gdf_sinistros['recencia_score'].max())
        )
        
        # Score combinado
        gdf_sinistros['importance_score'] = (
            gdf_sinistros['gravidade_score'] * 0.7 + 
            gdf_sinistros['recencia_score'] * 0.3
        )
        
        # Selecionar os mais importantes
        top_sinistros = gdf_sinistros.nlargest(max_points, 'importance_score')
        
        return top_sinistros.drop(['gravidade_score', 'recencia_score', 'importance_score'], axis=1)
    
    def should_update_map(self, zoom_level: float, bounds: Optional[Tuple]) -> bool:
        """
        Determina se o mapa deve ser atualizado baseado nas mudanças de zoom/bounds.
        
        Args:
            zoom_level: Nível atual de zoom
            bounds: Bounds atuais do mapa
        
        Returns:
            True se o mapa deve ser atualizado
        """
        # Sempre atualizar na primeira vez
        if self.last_zoom_level is None:
            self.last_zoom_level = zoom_level
            self.last_bounds = bounds
            return True
        
        # Verificar mudanças significativas
        zoom_change = abs(zoom_level - self.last_zoom_level)
        significant_zoom_change = zoom_change > 1.0
        
        # Verificar mudanças nos bounds
        bounds_change = False
        if bounds and self.last_bounds:
            lat_change = abs(bounds[0] - self.last_bounds[0]) + abs(bounds[1] - self.last_bounds[1])
            lon_change = abs(bounds[2] - self.last_bounds[2]) + abs(bounds[3] - self.last_bounds[3])
            bounds_change = lat_change > 0.01 or lon_change > 0.01
        
        # Atualizar se houve mudança significativa
        should_update = significant_zoom_change or bounds_change
        
        if should_update:
            self.last_zoom_level = zoom_level
            self.last_bounds = bounds
        
        return should_update
    
    def clear_cache(self):
        """Limpa o cache de otimizações."""
        self.cache.clear()
        self.last_zoom_level = None
        self.last_bounds = None


def get_optimized_marker_size(zoom_level: float, base_size: int = 8) -> int:
    """
    Calcula o tamanho otimizado do marcador baseado no zoom level.
    
    Args:
        zoom_level: Nível atual de zoom
        base_size: Tamanho base do marcador
    
    Returns:
        Tamanho otimizado do marcador
    """
    if zoom_level < 12:
        return max(6, base_size - 2)
    elif zoom_level < 14:
        return base_size
    else:
        return min(12, base_size + 2)


def optimize_popup_content(row: pd.Series, zoom_level: float) -> str:
    """
    Otimiza o conteúdo do popup baseado no zoom level.
    
    Args:
        row: Linha do DataFrame com dados do sinistro
        zoom_level: Nível atual de zoom
    
    Returns:
        Conteúdo otimizado do popup
    """
    if zoom_level < 12:
        # Zoom baixo - popup muito simples
        return (
            f"<b>Sinistro #{row['id_sinistro']}</b><br>"
            f"<b>{row['gravidade']}</b><br>"
            f"{row['data_acidente'].strftime('%d/%m/%Y')}"
        )
    elif zoom_level < 14:
        # Zoom médio - popup intermediário
        return (
            f"<b>Sinistro #{row['id_sinistro']}</b><br>"
            f"<b>Faixa:</b> {row['nome_faixa_azul']}<br>"
            f"<b>Data:</b> {row['data_acidente'].strftime('%d/%m/%Y')}<br>"
            f"<b>Gravidade:</b> {row['gravidade']}"
        )
    else:
        # Zoom alto - popup completo
        return (
            f"<b>Sinistro #{row['id_sinistro']}</b><br>"
            f"<b>Faixa:</b> {row['nome_faixa_azul']}<br>"
            f"<b>Data:</b> {row['data_acidente'].strftime('%d/%m/%Y')}<br>"
            f"<b>Período:</b> {row['periodo_descricao']}<br>"
            f"<b>Tipo de Vítima:</b> {row['tipo_vitima']}<br>"
            f"<b>Gravidade:</b> {row['gravidade']}<br>"
            f"<b>Vítimas:</b> F: {row['vitimas_fatais']}, "
            f"G: {row['vitimas_graves']}, L: {row['vitimas_leves']}<br>"
            f"<b>Logradouro:</b> {row['logradouro']}"
        )
