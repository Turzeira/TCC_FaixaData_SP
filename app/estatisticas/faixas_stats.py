"""
Estatísticas de Faixas Azuis

Este módulo contém todas as funções relacionadas ao cálculo e análise
de estatísticas das faixas azuis de São Paulo.
"""

import pandas as pd
import geopandas as gpd
from typing import Dict, Any, Optional, Tuple


def get_faixas_summary(gdf_existing: gpd.GeoDataFrame, gdf_future: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Gera resumo estatístico das faixas azuis.
    
    Args:
        gdf_existing: GeoDataFrame com faixas existentes
        gdf_future: GeoDataFrame com faixas futuras
        
    Returns:
        Dict com estatísticas resumidas das faixas
    """
    summary = {
        'total_existentes': len(gdf_existing) if not gdf_existing.empty else 0,
        'total_futuras': len(gdf_future) if not gdf_future.empty else 0,
        'extensao_total_existentes': 0,
        'extensao_total_futuras': 0,
        'extensao_total_geral': 0,
        'zonas_cobertas': 0,
        'ruas_cobertas': 0
    }
    
    # Calcular extensões
    if not gdf_existing.empty:
        summary['extensao_total_existentes'] = gdf_existing['Extensão (KM)'].sum()
        summary['zonas_cobertas'] = gdf_existing['Zona de SP'].nunique()
        summary['ruas_cobertas'] = gdf_existing['Principal Base'].nunique()
    
    if not gdf_future.empty:
        summary['extensao_total_futuras'] = gdf_future['Extensao KM Estimada'].sum()
        summary['zonas_cobertas'] = max(summary['zonas_cobertas'], gdf_future['Zona de SP'].nunique())
        summary['ruas_cobertas'] = max(summary['ruas_cobertas'], gdf_future['Principal Base'].nunique())
    
    summary['extensao_total_geral'] = summary['extensao_total_existentes'] + summary['extensao_total_futuras']
    
    return summary


def calculate_extensions_stats(gdf_existing: gpd.GeoDataFrame, gdf_future: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas de extensões das faixas azuis.
    
    Args:
        gdf_existing: GeoDataFrame com faixas existentes
        gdf_future: GeoDataFrame com faixas futuras
        
    Returns:
        Dict com estatísticas de extensões
    """
    stats = {
        'extensao_existentes': {
            'total': 0,
            'media': 0,
            'minima': 0,
            'maxima': 0,
            'mediana': 0
        },
        'extensao_futuras': {
            'total': 0,
            'media': 0,
            'minima': 0,
            'maxima': 0,
            'mediana': 0
        },
        'extensao_geral': {
            'total': 0,
            'percentual_existentes': 0,
            'percentual_futuras': 0
        }
    }
    
    # Estatísticas das faixas existentes
    if not gdf_existing.empty and 'Extensão (KM)' in gdf_existing.columns:
        extensoes_existentes = gdf_existing['Extensão (KM)']
        stats['extensao_existentes'] = {
            'total': extensoes_existentes.sum(),
            'media': extensoes_existentes.mean(),
            'minima': extensoes_existentes.min(),
            'maxima': extensoes_existentes.max(),
            'mediana': extensoes_existentes.median()
        }
    
    # Estatísticas das faixas futuras
    if not gdf_future.empty and 'Extensao KM Estimada' in gdf_future.columns:
        extensoes_futuras = gdf_future['Extensao KM Estimada']
        stats['extensao_futuras'] = {
            'total': extensoes_futuras.sum(),
            'media': extensoes_futuras.mean(),
            'minima': extensoes_futuras.min(),
            'maxima': extensoes_futuras.max(),
            'mediana': extensoes_futuras.median()
        }
    
    # Estatísticas gerais
    total_existentes = stats['extensao_existentes']['total']
    total_futuras = stats['extensao_futuras']['total']
    total_geral = total_existentes + total_futuras
    
    stats['extensao_geral'] = {
        'total': total_geral,
        'percentual_existentes': (total_existentes / total_geral * 100) if total_geral > 0 else 0,
        'percentual_futuras': (total_futuras / total_geral * 100) if total_geral > 0 else 0
    }
    
    return stats


def calculate_implementation_stats(gdf_existing: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas de implementação das faixas azuis.
    
    Args:
        gdf_existing: GeoDataFrame com faixas existentes
        
    Returns:
        Dict com estatísticas de implementação
    """
    if gdf_existing.empty or 'Data de Implementação' not in gdf_existing.columns:
        return {
            'total_implementadas': 0,
            'por_ano': {},
            'por_mes': {},
            'ano_mais_implementacoes': None,
            'mes_mais_implementacoes': None,
            'periodo_implementacao': {
                'inicio': None,
                'fim': None,
                'duracao_dias': 0
            }
        }
    
    # Converter datas
    gdf_existing['data_impl'] = pd.to_datetime(gdf_existing['Data de Implementação'], errors='coerce')
    gdf_existing = gdf_existing.dropna(subset=['data_impl'])
    
    if gdf_existing.empty:
        return {
            'total_implementadas': 0,
            'por_ano': {},
            'por_mes': {},
            'ano_mais_implementacoes': None,
            'mes_mais_implementacoes': None,
            'periodo_implementacao': {
                'inicio': None,
                'fim': None,
                'duracao_dias': 0
            }
        }
    
    # Estatísticas por ano
    gdf_existing['ano'] = gdf_existing['data_impl'].dt.year
    implementacoes_por_ano = gdf_existing['ano'].value_counts().sort_index()
    
    # Estatísticas por mês
    gdf_existing['mes'] = gdf_existing['data_impl'].dt.month_name()
    implementacoes_por_mes = gdf_existing['mes'].value_counts()
    
    # Período de implementação
    data_inicio = gdf_existing['data_impl'].min()
    data_fim = gdf_existing['data_impl'].max()
    duracao_dias = (data_fim - data_inicio).days if data_inicio and data_fim else 0
    
    return {
        'total_implementadas': len(gdf_existing),
        'por_ano': implementacoes_por_ano.to_dict(),
        'por_mes': implementacoes_por_mes.to_dict(),
        'ano_mais_implementacoes': implementacoes_por_ano.index[0] if not implementacoes_por_ano.empty else None,
        'mes_mais_implementacoes': implementacoes_por_mes.index[0] if not implementacoes_por_mes.empty else None,
        'periodo_implementacao': {
            'inicio': data_inicio.strftime('%d/%m/%Y') if data_inicio else None,
            'fim': data_fim.strftime('%d/%m/%Y') if data_fim else None,
            'duracao_dias': duracao_dias
        }
    }


def calculate_zona_coverage_stats(gdf_existing: gpd.GeoDataFrame, gdf_future: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas de cobertura por zona de São Paulo.
    
    Args:
        gdf_existing: GeoDataFrame com faixas existentes
        gdf_future: GeoDataFrame com faixas futuras
        
    Returns:
        Dict com estatísticas de cobertura por zona
    """
    stats = {
        'cobertura_por_zona': {},
        'zonas_com_faixas': 0,
        'zona_mais_coberta': None,
        'zona_menos_coberta': None
    }
    
    # Combinar dados existentes e futuros
    zonas_data = {}
    
    if not gdf_existing.empty and 'Zona de SP' in gdf_existing.columns:
        for zona in gdf_existing['Zona de SP'].unique():
            if zona not in zonas_data:
                zonas_data[zona] = {'existentes': 0, 'futuras': 0, 'extensao_existente': 0, 'extensao_futura': 0}
            
            faixas_zona = gdf_existing[gdf_existing['Zona de SP'] == zona]
            zonas_data[zona]['existentes'] = len(faixas_zona)
            zonas_data[zona]['extensao_existente'] = faixas_zona['Extensão (KM)'].sum()
    
    if not gdf_future.empty and 'Zona de SP' in gdf_future.columns:
        for zona in gdf_future['Zona de SP'].unique():
            if zona not in zonas_data:
                zonas_data[zona] = {'existentes': 0, 'futuras': 0, 'extensao_existente': 0, 'extensao_futura': 0}
            
            faixas_zona = gdf_future[gdf_future['Zona de SP'] == zona]
            zonas_data[zona]['futuras'] = len(faixas_zona)
            zonas_data[zona]['extensao_futura'] = faixas_zona['Extensao KM Estimada'].sum()
    
    # Calcular totais por zona
    for zona in zonas_data:
        zonas_data[zona]['total_faixas'] = zonas_data[zona]['existentes'] + zonas_data[zona]['futuras']
        zonas_data[zona]['extensao_total'] = zonas_data[zona]['extensao_existente'] + zonas_data[zona]['extensao_futura']
    
    stats['cobertura_por_zona'] = zonas_data
    stats['zonas_com_faixas'] = len(zonas_data)
    
    if zonas_data:
        # Encontrar zona mais e menos coberta
        zonas_ordenadas = sorted(zonas_data.items(), key=lambda x: x[1]['extensao_total'], reverse=True)
        stats['zona_mais_coberta'] = zonas_ordenadas[0][0]
        stats['zona_menos_coberta'] = zonas_ordenadas[-1][0]
    
    return stats


def calculate_rua_coverage_stats(gdf_existing: gpd.GeoDataFrame, gdf_future: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas de cobertura por rua/avenida.
    
    Args:
        gdf_existing: GeoDataFrame com faixas existentes
        gdf_future: GeoDataFrame com faixas futuras
        
    Returns:
        Dict com estatísticas de cobertura por rua
    """
    stats = {
        'cobertura_por_rua': {},
        'ruas_com_faixas': 0,
        'rua_mais_coberta': None,
        'rua_menos_coberta': None
    }
    
    # Combinar dados existentes e futuros
    ruas_data = {}
    
    if not gdf_existing.empty and 'Principal Base' in gdf_existing.columns:
        for rua in gdf_existing['Principal Base'].unique():
            if rua not in ruas_data:
                ruas_data[rua] = {'existentes': 0, 'futuras': 0, 'extensao_existente': 0, 'extensao_futura': 0}
            
            faixas_rua = gdf_existing[gdf_existing['Principal Base'] == rua]
            ruas_data[rua]['existentes'] = len(faixas_rua)
            ruas_data[rua]['extensao_existente'] = faixas_rua['Extensão (KM)'].sum()
    
    if not gdf_future.empty and 'Principal Base' in gdf_future.columns:
        for rua in gdf_future['Principal Base'].unique():
            if rua not in ruas_data:
                ruas_data[rua] = {'existentes': 0, 'futuras': 0, 'extensao_existente': 0, 'extensao_futura': 0}
            
            faixas_rua = gdf_future[gdf_future['Principal Base'] == rua]
            ruas_data[rua]['futuras'] = len(faixas_rua)
            ruas_data[rua]['extensao_futura'] = faixas_rua['Extensao KM Estimada'].sum()
    
    # Calcular totais por rua
    for rua in ruas_data:
        ruas_data[rua]['total_faixas'] = ruas_data[rua]['existentes'] + ruas_data[rua]['futuras']
        ruas_data[rua]['extensao_total'] = ruas_data[rua]['extensao_existente'] + ruas_data[rua]['extensao_futura']
    
    stats['cobertura_por_rua'] = ruas_data
    stats['ruas_com_faixas'] = len(ruas_data)
    
    if ruas_data:
        # Encontrar rua mais e menos coberta
        ruas_ordenadas = sorted(ruas_data.items(), key=lambda x: x[1]['extensao_total'], reverse=True)
        stats['rua_mais_coberta'] = ruas_ordenadas[0][0]
        stats['rua_menos_coberta'] = ruas_ordenadas[-1][0]
    
    return stats


