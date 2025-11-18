import os
import pandas as pd
import geopandas as gpd
import streamlit as st
from datetime import datetime, timedelta
import numpy as np
from .sinistros_cache_manager import get_cache_manager

@st.cache_data(ttl=7200)  # Cache por 2 horas para melhor performance
def load_sinistros_data():
    """
    Carrega os dados de sinistros dos arquivos CSV filtrados.
    Retorna um dicionário com os dados organizados por raio de atribuição.
    """
    import time
    start_time = time.time()
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))  # Subir 3 níveis: app/sinistros -> app -> raiz
    sinistros_dir = os.path.join(base_dir, 'analiseDeDados', 'Scripts', 'GeracaoCSV')
    
    sinistros_files = {
        '10m': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv',
        '30m': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv',
        '50m': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_50m.csv'
    }
    
    sinistros_data = {}
    total_size_mb = 0
    
    for raio, filename in sinistros_files.items():
        filepath = os.path.join(sinistros_dir, filename)
        if os.path.exists(filepath):
            # Leitura robusta do CSV (sem parse automático de datas para evitar avisos)
            df = pd.read_csv(
                filepath,
                low_memory=False
            )

            # Parse robusto de datas pós-leitura: aceita dd/mm/YYYY e ISO com hora
            def _parse_mixed_date(series):
                # 1) Tenta dd/mm/YYYY
                s = pd.to_datetime(series, format='%d/%m/%Y', errors='coerce')
                # 2) Preenche faltantes tentando ISO (ex.: %Y-%m-%d %H:%M:%S)
                mask = s.isna()
                if mask.any():
                    s2 = pd.to_datetime(series[mask], errors='coerce')
                    s.loc[mask] = s2
                return s

            if 'data_acidente' in df.columns:
                df['data_acidente'] = _parse_mixed_date(df['data_acidente'])
            if 'data_implementacao_faixa' in df.columns:
                df['data_implementacao_faixa'] = _parse_mixed_date(df['data_implementacao_faixa'])

            # Conversões seguras de tipos após leitura
            for col in ['id_sinistro', 'vitimas_fatais', 'vitimas_graves', 'vitimas_leves', 'vitimas_nao_disponivel']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            # Categorias para colunas textuais repetitivas
            for col in ['tipo_vitima', 'gravidade', 'periodo_relativo', 'tipo_analise_periodo', 'nome_faixa_azul']:
                if col in df.columns:
                    df[col] = df[col].astype('category')
            
            # Converter coordenadas para geometria e processar
            gdf = create_geodataframe_from_sinistros(df)
            gdf = preprocess_sinistros_data(gdf)
            sinistros_data[raio] = gdf
            
            # Calcular tamanho dos dados
            total_size_mb += gdf.memory_usage(deep=True).sum() / (1024 * 1024)
        else:
            st.warning(f"Arquivo não encontrado: {filename}")
            sinistros_data[raio] = gpd.GeoDataFrame()
    
    # Log de performance
    processing_time = time.time() - start_time
    try:
        from ..core.performance_monitor import get_performance_monitor
        monitor = get_performance_monitor()
        monitor.log_processing_time("load_sinistros_data", processing_time)
        monitor.log_data_loaded(total_size_mb)
        monitor.log_memory_usage()
    except:
        pass  # Falha silenciosa se monitor não estiver disponível
    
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
    
    # Converter colunas de data apenas se necessário (evita sobrescrever precisão de horário)
    if not np.issubdtype(gdf['data_acidente'].dtype, np.datetime64):
        gdf['data_acidente'] = pd.to_datetime(gdf['data_acidente'], errors='coerce')
    if not np.issubdtype(gdf['data_implementacao_faixa'].dtype, np.datetime64):
        gdf['data_implementacao_faixa'] = pd.to_datetime(gdf['data_implementacao_faixa'], errors='coerce')
    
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
    
    # Categorizar gravidade do acidente - OTIMIZADO com operação vetorizada
    # Usar np.select para operação vetorizada em vez de apply (muito mais rápido)
    conditions = [
        gdf_sinistros['vitimas_fatais'] > 0,
        gdf_sinistros['vitimas_graves'] > 0,
        gdf_sinistros['vitimas_leves'] > 0,
        gdf_sinistros['vitimas_nao_disponivel'] > 0
    ]
    choices = ['Fatal', 'Grave', 'Leve', 'Nao Disponivel']
    gdf_sinistros['gravidade'] = np.select(conditions, choices, default='Nao Disponivel')
    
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
