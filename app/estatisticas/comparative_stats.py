"""
Estatísticas Comparativas

Este módulo contém funções para análises comparativas entre diferentes
períodos, faixas e métricas do sistema FaixaData.
"""

import pandas as pd
import geopandas as gpd
from typing import Dict, Any, Optional, List, Tuple
import numpy as np

from .sinistros_stats import (
    calculate_period_comparison,
    calculate_faixas_comparison_stats,
    calculate_effectiveness_metrics
)

from .faixas_stats import (
    calculate_extensions_stats,
    calculate_zona_coverage_stats
)


def compare_periods_effectiveness(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Compara a efetividade entre diferentes períodos de análise.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com comparação de efetividade entre períodos
    """
    if gdf_sinistros.empty:
        return {
            'comparacao_periodos': {},
            'periodo_mais_efetivo': None,
            'periodo_menos_efetivo': None,
            'diferenca_maxima': 0
        }
    
    # Agrupar por período e calcular métricas
    periodos = gdf_sinistros['periodo_relativo'].unique()
    comparacao = {}
    
    for periodo in periodos:
        dados_periodo = gdf_sinistros[gdf_sinistros['periodo_relativo'] == periodo]
        stats = calculate_effectiveness_metrics(dados_periodo)
        comparacao[periodo] = {
            'total_sinistros': len(dados_periodo),
            'taxa_reducao': stats['taxa_reducao_geral'],
            'faixas_efetivas': stats['faixas_efetivas'],
            'indice_efetividade': stats['indice_efetividade']
        }
    
    # Encontrar período mais e menos efetivo
    if len(comparacao) > 1:
        periodos_ordenados = sorted(comparacao.items(), 
                                  key=lambda x: x[1]['indice_efetividade'], 
                                  reverse=True)
        periodo_mais_efetivo = periodos_ordenados[0][0]
        periodo_menos_efetivo = periodos_ordenados[-1][0]
        
        diferenca_maxima = (comparacao[periodo_mais_efetivo]['indice_efetividade'] - 
                          comparacao[periodo_menos_efetivo]['indice_efetividade'])
    else:
        periodo_mais_efetivo = None
        periodo_menos_efetivo = None
        diferenca_maxima = 0
    
    return {
        'comparacao_periodos': comparacao,
        'periodo_mais_efetivo': periodo_mais_efetivo,
        'periodo_menos_efetivo': periodo_menos_efetivo,
        'diferenca_maxima': diferenca_maxima
    }


def compare_faixas_performance(gdf_sinistros: gpd.GeoDataFrame, gdf_faixas_existentes: gpd.GeoDataFrame = None) -> Dict[str, Any]:
    """
    Compara o desempenho entre diferentes faixas azuis.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        gdf_faixas_existentes: GeoDataFrame com todas as faixas existentes (opcional)
        
    Returns:
        Dict com comparação de desempenho entre faixas
    """
    if gdf_sinistros.empty:
        return {
            'ranking_faixas': {},
            'faixa_mais_efetiva': None,
            'faixa_menos_efetiva': None,
            'desvio_padrao_efetividade': 0
        }
    
    # Calcular estatísticas por faixa
    faixas_stats = calculate_faixas_comparison_stats(gdf_sinistros, gdf_faixas_existentes)
    
    # Criar ranking das faixas
    ranking_data = []
    for faixa, stats in faixas_stats['comparacao_por_faixa'].items():
        ranking_data.append({
            'faixa': faixa,
            'antes': stats['ANTES'],
            'depois': stats['DEPOIS'],
            'reducao_percentual': stats['reducao_percentual'],
            'total_sinistros': stats['ANTES'] + stats['DEPOIS']
        })
    
    df_ranking = pd.DataFrame(ranking_data)
    df_ranking = df_ranking.sort_values('reducao_percentual', ascending=False)
    
    # Calcular estatísticas do ranking
    faixa_mais_efetiva = df_ranking.iloc[0]['faixa'] if not df_ranking.empty else None
    faixa_menos_efetiva = df_ranking.iloc[-1]['faixa'] if not df_ranking.empty else None
    desvio_padrao = df_ranking['reducao_percentual'].std() if not df_ranking.empty else 0
    
    return {
        'ranking_faixas': df_ranking.to_dict('records'),
        'faixa_mais_efetiva': faixa_mais_efetiva,
        'faixa_menos_efetiva': faixa_menos_efetiva,
        'desvio_padrao_efetividade': desvio_padrao
    }


def compare_zona_effectiveness(gdf_sinistros: gpd.GeoDataFrame, gdf_existing: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Compara a efetividade das faixas azuis por zona de São Paulo.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        gdf_existing: GeoDataFrame com faixas existentes
        
    Returns:
        Dict com comparação de efetividade por zona
    """
    if gdf_sinistros.empty or gdf_existing.empty:
        return {
            'efetividade_por_zona': {},
            'zona_mais_efetiva': None,
            'zona_menos_efetiva': None,
            'correlacao_extensao_efetividade': 0
        }
    
    # Agrupar sinistros por zona
    zonas_sinistros = {}
    for zona in gdf_existing['Zona de SP'].unique():
        faixas_zona = gdf_existing[gdf_existing['Zona de SP'] == zona]['Principal Base'].tolist()
        sinistros_zona = gdf_sinistros[gdf_sinistros['nome_faixa_azul'].isin(faixas_zona)]
        
        if not sinistros_zona.empty:
            stats = calculate_effectiveness_metrics(sinistros_zona)
            zonas_sinistros[zona] = {
                'total_sinistros': len(sinistros_zona),
                'taxa_reducao': stats['taxa_reducao_geral'],
                'faixas_efetivas': stats['faixas_efetivas'],
                'indice_efetividade': stats['indice_efetividade']
            }
    
    # Calcular extensões por zona
    zonas_extensao = {}
    for zona in gdf_existing['Zona de SP'].unique():
        faixas_zona = gdf_existing[gdf_existing['Zona de SP'] == zona]
        zonas_extensao[zona] = faixas_zona['Extensão (KM)'].sum()
    
    # Combinar dados
    efetividade_por_zona = {}
    for zona in zonas_sinistros:
        efetividade_por_zona[zona] = {
            **zonas_sinistros[zona],
            'extensao_total': zonas_extensao.get(zona, 0),
            'densidade_sinistros': (zonas_sinistros[zona]['total_sinistros'] / 
                                  zonas_extensao.get(zona, 1)) if zonas_extensao.get(zona, 0) > 0 else 0
        }
    
    # Encontrar zona mais e menos efetiva
    if efetividade_por_zona:
        zonas_ordenadas = sorted(efetividade_por_zona.items(), 
                               key=lambda x: x[1]['indice_efetividade'], 
                               reverse=True)
        zona_mais_efetiva = zonas_ordenadas[0][0]
        zona_menos_efetiva = zonas_ordenadas[-1][0]
        
        # Calcular correlação entre extensão e efetividade
        extensoes = [dados['extensao_total'] for dados in efetividade_por_zona.values()]
        efetividades = [dados['indice_efetividade'] for dados in efetividade_por_zona.values()]
        correlacao = np.corrcoef(extensoes, efetividades)[0, 1] if len(extensoes) > 1 else 0
    else:
        zona_mais_efetiva = None
        zona_menos_efetiva = None
        correlacao = 0
    
    return {
        'efetividade_por_zona': efetividade_por_zona,
        'zona_mais_efetiva': zona_mais_efetiva,
        'zona_menos_efetiva': zona_menos_efetiva,
        'correlacao_extensao_efetividade': correlacao
    }


def compare_gravidade_trends(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Compara tendências de gravidade entre períodos.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com comparação de tendências de gravidade
    """
    if gdf_sinistros.empty:
        return {
            'tendencias_gravidade': {},
            'gravidade_mais_reduzida': None,
            'gravidade_menos_reduzida': None
        }
    
    # Calcular distribuição por gravidade e período
    gravidade_periodo = gdf_sinistros.groupby(['gravidade', 'periodo_relativo']).size().unstack(fill_value=0)
    
    # Calcular variações percentuais
    tendencias = {}
    for gravidade in gravidade_periodo.index:
        antes = gravidade_periodo.loc[gravidade, 'ANTES'] if 'ANTES' in gravidade_periodo.columns else 0
        depois = gravidade_periodo.loc[gravidade, 'DEPOIS'] if 'DEPOIS' in gravidade_periodo.columns else 0
        
        variacao = depois - antes
        variacao_percentual = (variacao / antes * 100) if antes > 0 else 0
        
        tendencias[gravidade] = {
            'antes': antes,
            'depois': depois,
            'variacao': variacao,
            'variacao_percentual': variacao_percentual
        }
    
    # Encontrar gravidade mais e menos reduzida
    if tendencias:
        gravidades_ordenadas = sorted(tendencias.items(), 
                                    key=lambda x: x[1]['variacao_percentual'])
        gravidade_mais_reduzida = gravidades_ordenadas[0][0]  # Menor variação (mais redução)
        gravidade_menos_reduzida = gravidades_ordenadas[-1][0]  # Maior variação (menos redução)
    else:
        gravidade_mais_reduzida = None
        gravidade_menos_reduzida = None
    
    return {
        'tendencias_gravidade': tendencias,
        'gravidade_mais_reduzida': gravidade_mais_reduzida,
        'gravidade_menos_reduzida': gravidade_menos_reduzida
    }


def compare_temporal_patterns(gdf_sinistros: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Compara padrões temporais entre períodos.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        
    Returns:
        Dict com comparação de padrões temporais
    """
    if gdf_sinistros.empty:
        return {
            'padroes_mensais': {},
            'padroes_diarios': {},
            'mes_mais_impactado': None,
            'dia_mais_impactado': None
        }
    
    # Padrões mensais
    gdf_sinistros['mes'] = gdf_sinistros['data_acidente'].dt.month_name()
    padroes_mensais = {}
    
    for mes in gdf_sinistros['mes'].unique():
        dados_mes = gdf_sinistros[gdf_sinistros['mes'] == mes]
        antes = len(dados_mes[dados_mes['periodo_relativo'] == 'ANTES'])
        depois = len(dados_mes[dados_mes['periodo_relativo'] == 'DEPOIS'])
        
        variacao = depois - antes
        variacao_percentual = (variacao / antes * 100) if antes > 0 else 0
        
        padroes_mensais[mes] = {
            'antes': antes,
            'depois': depois,
            'variacao': variacao,
            'variacao_percentual': variacao_percentual
        }
    
    # Padrões diários
    gdf_sinistros['dia_semana'] = gdf_sinistros['data_acidente'].dt.day_name()
    padroes_diarios = {}
    
    for dia in gdf_sinistros['dia_semana'].unique():
        dados_dia = gdf_sinistros[gdf_sinistros['dia_semana'] == dia]
        antes = len(dados_dia[dados_dia['periodo_relativo'] == 'ANTES'])
        depois = len(dados_dia[dados_dia['periodo_relativo'] == 'DEPOIS'])
        
        variacao = depois - antes
        variacao_percentual = (variacao / antes * 100) if antes > 0 else 0
        
        padroes_diarios[dia] = {
            'antes': antes,
            'depois': depois,
            'variacao': variacao,
            'variacao_percentual': variacao_percentual
        }
    
    # Encontrar período mais impactado
    mes_mais_impactado = min(padroes_mensais.items(), 
                           key=lambda x: x[1]['variacao_percentual'])[0] if padroes_mensais else None
    dia_mais_impactado = min(padroes_diarios.items(), 
                           key=lambda x: x[1]['variacao_percentual'])[0] if padroes_diarios else None
    
    return {
        'padroes_mensais': padroes_mensais,
        'padroes_diarios': padroes_diarios,
        'mes_mais_impactado': mes_mais_impactado,
        'dia_mais_impactado': dia_mais_impactado
    }


def generate_comparative_report(gdf_sinistros: gpd.GeoDataFrame, gdf_existing: gpd.GeoDataFrame) -> Dict[str, Any]:
    """
    Gera um relatório comparativo completo.
    
    Args:
        gdf_sinistros: GeoDataFrame com dados de sinistros
        gdf_existing: GeoDataFrame com faixas existentes
        
    Returns:
        Dict com relatório comparativo completo
    """
    # Calcular todas as comparações
    periodos_efetividade = compare_periods_effectiveness(gdf_sinistros)
    faixas_performance = compare_faixas_performance(gdf_sinistros)
    zona_efetividade = compare_zona_effectiveness(gdf_sinistros, gdf_existing)
    gravidade_trends = compare_gravidade_trends(gdf_sinistros)
    temporal_patterns = compare_temporal_patterns(gdf_sinistros)
    
    # Calcular métricas gerais
    effectiveness = calculate_effectiveness_metrics(gdf_sinistros)
    
    return {
        'resumo_executivo': {
            'taxa_reducao_geral': effectiveness['taxa_reducao_geral'],
            'faixas_efetivas': effectiveness['faixas_efetivas'],
            'indice_efetividade': effectiveness['indice_efetividade'],
            'faixa_mais_efetiva': faixas_performance['faixa_mais_efetiva'],
            'zona_mais_efetiva': zona_efetividade['zona_mais_efetiva']
        },
        'comparacao_periodos': periodos_efetividade,
        'ranking_faixas': faixas_performance,
        'efetividade_zonas': zona_efetividade,
        'tendencias_gravidade': gravidade_trends,
        'padroes_temporais': temporal_patterns,
        'timestamp': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
    }

