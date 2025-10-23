"""
Estatísticas de Sinistros

Este módulo contém todas as funções relacionadas ao cálculo e análise
de estatísticas dos sinistros de trânsito.
"""

import pandas as pd
import geopandas as gpd
from typing import Dict, Any, Optional, Tuple


def get_sinistros_summary(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Gera resumo estatístico dos sinistros.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com estatísticas resumidas dos sinistros
    """
    if gdf_sinistros.empty:
        return {
            'total_sinistros': 0,
            'total_vitimas_fatais': 0,
            'total_vitimas_graves': 0,
            'total_vitimas_leves': 0,
            'periodo_antes': 0,
            'periodo_depois': 0,
            'faixas_afetadas': 0
        }
    
    summary = {
        'total_sinistros': len(gdf_sinistros),
        'total_vitimas_fatais': gdf_sinistros['vitimas_fatais'].sum(),
        'total_vitimas_graves': gdf_sinistros['vitimas_graves'].sum(),
        'total_vitimas_leves': gdf_sinistros['vitimas_leves'].sum(),
        'periodo_antes': len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'ANTES']),
        'periodo_depois': len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'DEPOIS']),
        'faixas_afetadas': gdf_sinistros['nome_faixa_azul'].nunique()
    }
    
    return summary


def calculate_period_comparison(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas de comparação entre períodos (antes vs depois).
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com estatísticas de comparação entre períodos
    """
    if gdf_sinistros.empty:
        return {
            'antes': 0,
            'depois': 0,
            'diferenca': 0,
            'percentual_variacao': 0,
            'status_variacao': 'sem_dados'
        }
    
    # Calcular valores
    antes = len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'ANTES'])
    depois = len(gdf_sinistros[gdf_sinistros['periodo_relativo'] == 'DEPOIS'])
    
    # Calcular diferença e percentual de variação
    diferenca = depois - antes
    percentual_variacao = (diferenca / antes * 100) if antes > 0 else 0
    
    # Determinar status da variação
    if diferenca < 0:
        status_variacao = 'reducao'  # Redução (positivo)
    elif diferenca > 0:
        status_variacao = 'aumento'  # Aumento (negativo)
    else:
        status_variacao = 'sem_alteracao'  # Sem alteração
    
    return {
        'antes': antes,
        'depois': depois,
        'diferenca': diferenca,
        'percentual_variacao': percentual_variacao,
        'status_variacao': status_variacao
    }


def calculate_gravidade_stats(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas por gravidade dos acidentes.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com estatísticas por gravidade
    """
    if gdf_sinistros.empty:
        return {
            'distribuicao': {},
            'total_por_gravidade': {},
            'percentual_por_gravidade': {}
        }
    
    # Contar por gravidade
    gravidade_counts = gdf_sinistros['gravidade'].value_counts()
    
    # Calcular percentuais
    total_sinistros = len(gdf_sinistros)
    percentuais = (gravidade_counts / total_sinistros * 100).round(1)
    
    return {
        'distribuicao': gravidade_counts.to_dict(),
        'total_por_gravidade': gravidade_counts.to_dict(),
        'percentual_por_gravidade': percentuais.to_dict()
    }


def calculate_tipo_vitima_stats(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas por tipo de vítima.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com estatísticas por tipo de vítima
    """
    if gdf_sinistros.empty:
        return {
            'distribuicao': {},
            'total_por_tipo': {},
            'percentual_por_tipo': {}
        }
    
    # Contar por tipo de vítima
    tipo_vitima_counts = gdf_sinistros['tipo_vitima'].value_counts()
    
    # Calcular percentuais
    total_sinistros = len(gdf_sinistros)
    percentuais = (tipo_vitima_counts / total_sinistros * 100).round(1)
    
    return {
        'distribuicao': tipo_vitima_counts.to_dict(),
        'total_por_tipo': tipo_vitima_counts.to_dict(),
        'percentual_por_tipo': percentuais.to_dict()
    }


def calculate_faixas_comparison_stats(gdf_sinistros: gpd.GeoDataFrame, gdf_faixas_existentes: gpd.GeoDataFrame = None) -> Dict[str, Any]:
    """
    Calcula estatísticas de comparação por faixa azul.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        gdf_faixas_existentes: GeoDataFrame com todas as faixas existentes (opcional)
        
    Returns:
        Dict com estatísticas de comparação por faixa
    """
    if gdf_sinistros.empty:
        return {
            'comparacao_por_faixa': {},
            'reducao_percentual': {},
            'faixas_com_reducao': 0,
            'reducao_media': 0,
            'maior_reducao': 0
        }
    
    # Agrupar por faixa e período - contar acidentes por faixa
    comparison_data = gdf_sinistros.groupby(['nome_faixa_azul', 'periodo_relativo']).size().reset_index(name='quantidade')
    
    # Pivotar para ter antes e depois como colunas
    pivot_data = comparison_data.pivot(index='nome_faixa_azul', columns='periodo_relativo', values='quantidade').fillna(0)
    
    # Se temos faixas existentes, incluir todas as faixas, mesmo as sem sinistros
    if gdf_faixas_existentes is not None and not gdf_faixas_existentes.empty:
        todas_faixas = set(gdf_faixas_existentes['Principal Base'].unique())
        faixas_com_sinistros = set(pivot_data.index)
        faixas_sem_sinistros = todas_faixas - faixas_com_sinistros
        
        # Adicionar faixas sem sinistros (0 antes, 0 depois)
        for faixa in faixas_sem_sinistros:
            pivot_data.loc[faixa, 'ANTES'] = 0
            pivot_data.loc[faixa, 'DEPOIS'] = 0
    
    if 'ANTES' not in pivot_data.columns:
        pivot_data['ANTES'] = 0
    if 'DEPOIS' not in pivot_data.columns:
        pivot_data['DEPOIS'] = 0
    
    # Calcular redução percentual com tratamento de casos especiais
    def calculate_percentage_change(antes, depois):
        """
        Calcula a variação percentual com tratamento de casos especiais.
        
        Casos especiais:
        - Se antes = 0 e depois > 0: aumento de 100% (apareceu um novo acidente)
        - Se antes > 0 e depois = 0: redução de 100%
        - Se antes = 0 e depois = 0: variação de 0%
        """
        if antes == 0 and depois > 0:
            # Quando não havia sinistros antes e apareceu pelo menos um, é um aumento
            return 100.0
        elif antes > 0 and depois == 0:
            return -100.0  # Redução de 100% quando não há mais sinistros
        elif antes == 0 and depois == 0:
            return 0.0  # Sem variação quando não há sinistros em ambos os períodos
        else:
            return ((depois - antes) / antes) * 100
    
    pivot_data['reducao_percentual'] = pivot_data.apply(
        lambda row: calculate_percentage_change(row['ANTES'], row['DEPOIS']), axis=1
    )
    
    # Calcular estatísticas agregadas
    # Valores negativos indicam redução, valores positivos indicam aumento
    faixas_com_reducao = len(pivot_data[pivot_data['reducao_percentual'] < 0])
    reducao_media = pivot_data[pivot_data['reducao_percentual'] < 0]['reducao_percentual'].mean() if len(pivot_data[pivot_data['reducao_percentual'] < 0]) > 0 else 0
    maior_reducao = pivot_data[pivot_data['reducao_percentual'] < 0]['reducao_percentual'].min() if len(pivot_data[pivot_data['reducao_percentual'] < 0]) > 0 else 0
    
    return {
        'comparacao_por_faixa': pivot_data.to_dict('index'),
        'reducao_percentual': pivot_data['reducao_percentual'].to_dict(),
        'faixas_com_reducao': faixas_com_reducao,
        'reducao_media': reducao_media,
        'maior_reducao': maior_reducao
    }


def calculate_temporal_stats(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Calcula estatísticas temporais dos sinistros.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com estatísticas temporais
    """
    if gdf_sinistros.empty:
        return {
            'distribuicao_mensal': {},
            'distribuicao_diaria': {},
            'mes_mais_acidentes': None,
            'dia_mais_acidentes': None
        }
    
    # Distribuição por mês
    gdf_sinistros['mes'] = gdf_sinistros['data_acidente'].dt.month_name()
    mes_counts = gdf_sinistros['mes'].value_counts()
    
    # Distribuição por dia da semana
    gdf_sinistros['dia_semana'] = gdf_sinistros['data_acidente'].dt.day_name()
    dia_counts = gdf_sinistros['dia_semana'].value_counts()
    
    return {
        'distribuicao_mensal': mes_counts.to_dict(),
        'distribuicao_diaria': dia_counts.to_dict(),
        'mes_mais_acidentes': mes_counts.index[0] if not mes_counts.empty else None,
        'dia_mais_acidentes': dia_counts.index[0] if not dia_counts.empty else None
    }


def calculate_effectiveness_metrics(gdf_sinistros: gpd.GeoDataFrame, gdf_faixas_existentes: gpd.GeoDataFrame = None) -> Dict[str, Any]:
    """
    Calcula métricas de efetividade das faixas azuis.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        gdf_faixas_existentes: GeoDataFrame com todas as faixas existentes (opcional)
        
    Returns:
        Dict com métricas de efetividade
    """
    if gdf_sinistros.empty:
        return {
            'taxa_reducao_geral': 0,
            'faixas_efetivas': 0,
            'faixas_inefetivas': 0,
            'indice_efetividade': 0
        }
    
    # Calcular comparação por período
    period_stats = calculate_period_comparison(gdf_sinistros)
    
    # Calcular comparação por faixa
    faixas_stats = calculate_faixas_comparison_stats(gdf_sinistros, gdf_faixas_existentes)
    
    # Taxa de redução geral
    taxa_reducao_geral = period_stats['percentual_variacao']
    
    # Contar faixas efetivas vs inefetivas
    faixas_com_reducao = faixas_stats['faixas_com_reducao']
    total_faixas = len(faixas_stats['comparacao_por_faixa'])
    faixas_inefetivas = total_faixas - faixas_com_reducao
    
    # Índice de efetividade (percentual de faixas com redução)
    indice_efetividade = (faixas_com_reducao / total_faixas * 100) if total_faixas > 0 else 0
    
    return {
        'taxa_reducao_geral': taxa_reducao_geral,
        'faixas_efetivas': faixas_com_reducao,
        'faixas_inefetivas': faixas_inefetivas,
        'indice_efetividade': indice_efetividade
    }
