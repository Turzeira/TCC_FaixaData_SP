import os
import pandas as pd
import geopandas as gpd
import streamlit as st
from datetime import datetime, timedelta
import numpy as np
from .sinistros_cache_manager import get_cache_manager

@st.cache_data(ttl=3600)  # Cache por 1 hora
def load_sinistros_data():
    """
    Carrega os dados de sinistros dos arquivos CSV filtrados.
    Retorna um dicionário com os dados organizados por raio de atribuição.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))  # Subir 3 níveis: app/sinistros -> app -> raiz
    sinistros_dir = os.path.join(base_dir, 'analiseDeDados', 'Scripts', 'GeracaoCSV')
    
    sinistros_files = {
        '10m': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv',
        '30m': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv',
        '50m': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_50m.csv'
    }
    
    sinistros_data = {}
    
    for raio, filename in sinistros_files.items():
        filepath = os.path.join(sinistros_dir, filename)
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            # Converter coordenadas para geometria e processar
            gdf = create_geodataframe_from_sinistros(df)
            gdf = preprocess_sinistros_data(gdf)
            sinistros_data[raio] = gdf
        else:
            st.warning(f"Arquivo não encontrado: {filename}")
            sinistros_data[raio] = gpd.GeoDataFrame()
    
    return sinistros_data

def create_geodataframe_from_sinistros(df):
    """
    Converte um DataFrame de sinistros em um GeoDataFrame com geometria baseada em latitude/longitude.
    """
    if df.empty:
        return gpd.GeoDataFrame()
    
    # Verificar se as colunas de coordenadas existem e remover linhas com valores NaN
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        st.warning("Colunas de latitude ou longitude não encontradas nos dados de sinistros.")
        return gpd.GeoDataFrame()
    
    # Remover linhas com coordenadas inválidas antes de criar geometria
    df_clean = df.dropna(subset=['latitude', 'longitude']).copy()
    
    if df_clean.empty:
        st.warning("Nenhum dado válido encontrado após remoção de coordenadas inválidas.")
        return gpd.GeoDataFrame()
    
    # Converter coordenadas para numérico e tratar valores inválidos
    df_clean['latitude'] = pd.to_numeric(df_clean['latitude'], errors='coerce')
    df_clean['longitude'] = pd.to_numeric(df_clean['longitude'], errors='coerce')
    
    # Remover novamente após conversão (caso houvesse valores não numéricos)
    df_clean = df_clean.dropna(subset=['latitude', 'longitude'])
    
    if df_clean.empty:
        st.warning("Nenhum dado válido encontrado após limpeza das coordenadas.")
        return gpd.GeoDataFrame()
    
    # Criar geometria a partir de latitude e longitude
    geometry = gpd.points_from_xy(df_clean['longitude'], df_clean['latitude'])
    gdf = gpd.GeoDataFrame(df_clean, geometry=geometry, crs='EPSG:4326')
    
    # Converter colunas de data
    gdf['data_acidente'] = pd.to_datetime(gdf['data_acidente'])
    gdf['data_implementacao_faixa'] = pd.to_datetime(gdf['data_implementacao_faixa'], format='%d/%m/%Y')
    
    # Calcular dias desde a implementação
    gdf['dias_desde_implementacao'] = (gdf['data_acidente'] - gdf['data_implementacao_faixa']).dt.days
    
    return gdf

def preprocess_sinistros_data(gdf_sinistros):
    """
    Realiza pré-processamento dos dados de sinistros.
    """
    if gdf_sinistros.empty:
        return gdf_sinistros
    
    # Criar categorias de gravidade
    gdf_sinistros['total_vitimas'] = (
        gdf_sinistros['vitimas_fatais'] + 
        gdf_sinistros['vitimas_graves'] + 
        gdf_sinistros['vitimas_leves'] + 
        gdf_sinistros['vitimas_nao_disponivel']
    )
    
    # Categorizar gravidade do acidente
    def categorizar_gravidade(row):
        if row['vitimas_fatais'] > 0:
            return 'Fatal'
        elif row['vitimas_graves'] > 0:
            return 'Grave'
        elif row['vitimas_leves'] > 0:
            return 'Leve'
        elif row['vitimas_nao_disponivel'] > 0:
            return 'Nao Disponivel'

    
    gdf_sinistros['gravidade'] = gdf_sinistros.apply(categorizar_gravidade, axis=1)
    
    # Tratar valores NaN na coluna tipo_vitima
    gdf_sinistros['tipo_vitima'] = gdf_sinistros['tipo_vitima'].fillna('NAO DISPONIVEL')
    
    # Categorizar período relativo de forma mais clara
    gdf_sinistros['periodo_descricao'] = gdf_sinistros['periodo_relativo'].map({
        'ANTES': 'Antes da Implementação',
        'DEPOIS': 'Depois da Implementação'
    })
    
    return gdf_sinistros

def filter_sinistros_by_faixas(gdf_sinistros, faixas_selecionadas):
    """
    Filtra sinistros baseado nas faixas selecionadas.
    """
    if gdf_sinistros.empty or not faixas_selecionadas:
        return gdf_sinistros
    
    return gdf_sinistros[gdf_sinistros['nome_faixa_azul'].isin(faixas_selecionadas)]

def filter_sinistros_by_periodo(gdf_sinistros, periodo_inicio, periodo_fim):
    """
    Filtra sinistros por período de data do acidente.
    """
    if gdf_sinistros.empty:
        return gdf_sinistros
    
    if periodo_inicio and periodo_fim:
        mask = (gdf_sinistros['data_acidente'] >= periodo_inicio) & (gdf_sinistros['data_acidente'] <= periodo_fim)
        return gdf_sinistros[mask]
    
    return gdf_sinistros

def filter_sinistros_by_gravidade(gdf_sinistros, gravidades_selecionadas):
    """
    Filtra sinistros por gravidade selecionada.
    """
    if gdf_sinistros.empty or not gravidades_selecionadas:
        return gdf_sinistros
    
    return gdf_sinistros[gdf_sinistros['gravidade'].isin(gravidades_selecionadas)]

def filter_sinistros_by_tipo_vitima(gdf_sinistros, tipos_vitima_selecionados):
    """
    Filtra sinistros por tipo de vítima selecionado.
    """
    if gdf_sinistros.empty or not tipos_vitima_selecionados:
        return gdf_sinistros
    
    return gdf_sinistros[gdf_sinistros['tipo_vitima'].isin(tipos_vitima_selecionados)]

def apply_sinistros_filters_with_cache(gdf_sinistros, faixas_selecionadas=None, 
                                     periodo_selecionado=None, gravidades_selecionadas=None,
                                     tipos_vitima_selecionados=None, tipos_analise_selecionados=None):
    """
    Aplica filtros aos dados de sinistros usando cache inteligente.
    """
    if gdf_sinistros.empty:
        return gdf_sinistros
    
    # Preparar filtros para o cache
    filters = {
        'faixas_selecionadas': faixas_selecionadas,
        'periodo_selecionado': periodo_selecionado,
        'gravidades_selecionadas': gravidades_selecionadas,
        'tipos_vitima_selecionados': tipos_vitima_selecionados,
        'tipos_analise_selecionados': tipos_analise_selecionados
    }
    
    # Usar cache manager para processar dados
    cache_manager = get_cache_manager()
    filtered_data = cache_manager.process_sinistros_with_cache(gdf_sinistros, filters)
    
    return filtered_data


def get_sinistros_summary(gdf_sinistros):
    """
    Gera resumo estatístico dos sinistros.
    Esta função mantém a compatibilidade com o código existente.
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
