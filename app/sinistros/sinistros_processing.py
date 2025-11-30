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
            # OTIMIZAÇÃO: Ler CSV sem tipos forçados para evitar erros com valores não numéricos
            # A conversão de tipos será feita após a leitura com tratamento de erros
            df = pd.read_csv(
                filepath,
                low_memory=False,
                na_values=['', 'NA', 'N/A', 'null', 'None'],
                keep_default_na=True
            )
            
            # OTIMIZAÇÃO: Converter tipos numéricos APÓS leitura com tratamento seguro de erros
            # Isso permite lidar com valores não numéricos que podem existir nos dados
            numeric_conversions = {
                'id_sinistro': ('int32', -1),
                'vitimas_fatais': ('int8', 0),
                'vitimas_graves': ('int8', 0),
                'vitimas_leves': ('int8', 0),
                'vitimas_nao_disponivel': ('int8', 0),
            }
            
            for col, (target_dtype, fill_value) in numeric_conversions.items():
                if col in df.columns:
                    # OTIMIZAÇÃO: Converter com tratamento robusto de erros
                    # Valores não numéricos (como 'NEUTRO_REGISTRO') serão convertidos para NaN via errors='coerce'
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    # Preencher NaN com valor padrão apropriado
                    df[col] = df[col].fillna(fill_value)
                    # Converter para tipo final - já deve estar em tipo numérico neste ponto
                    df[col] = df[col].astype(target_dtype)
            
            # OTIMIZAÇÃO: Converter coordenadas para float32 com tratamento de erros
            if 'latitude' in df.columns:
                df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce', downcast='float').astype('float32')
            if 'longitude' in df.columns:
                df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce', downcast='float').astype('float32')

            # OTIMIZAÇÃO: Parse robusto de datas com cache de resultados
            def _parse_mixed_date(series):
                # 1) Tenta dd/mm/YYYY primeiro (mais comum)
                s = pd.to_datetime(series, format='%d/%m/%Y', errors='coerce')
                # 2) Preenche faltantes tentando ISO (ex.: %Y-%m-%d %H:%M:%S)
                mask = s.isna()
                if mask.any():
                    s2 = pd.to_datetime(series[mask], errors='coerce')
                    s.loc[mask] = s2
                return s

            # OTIMIZAÇÃO: Processar datas apenas se necessário
            if 'data_acidente' in df.columns:
                df['data_acidente'] = _parse_mixed_date(df['data_acidente'])
            if 'data_implementacao_faixa' in df.columns:
                df['data_implementacao_faixa'] = _parse_mixed_date(df['data_implementacao_faixa'])

            # OTIMIZAÇÃO: Converter para categorias antes de criar geometria (mais eficiente)
            categorical_cols = ['tipo_vitima', 'gravidade', 'periodo_relativo', 'tipo_analise_periodo', 'nome_faixa_azul']
            for col in categorical_cols:
                if col in df.columns:
                    # Converter para string primeiro se necessário, depois para categoria
                    if df[col].dtype == 'object':
                        df[col] = df[col].fillna('NAO DISPONIVEL').astype('string').astype('category')
                    else:
                        df[col] = df[col].astype('category')
            
            # OTIMIZAÇÃO: Remover linhas com coordenadas inválidas antes de criar geometria
            if 'latitude' in df.columns and 'longitude' in df.columns:
                df = df.dropna(subset=['latitude', 'longitude'])
            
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
    OTIMIZADO: Evita processamentos redundantes já feitos durante a leitura.
    """
    if df.empty:
        return gpd.GeoDataFrame()
    
    # Verificar se as colunas de coordenadas existem
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        st.warning("Colunas de latitude ou longitude não encontradas nos dados de sinistros.")
        return gpd.GeoDataFrame()
    
    # OTIMIZAÇÃO: As coordenadas já foram limpas e convertidas durante a leitura
    # Apenas verificar se ainda há dados válidos
    df_clean = df.copy()
    
    if df_clean.empty:
        st.warning("Nenhum dado válido encontrado.")
        return gpd.GeoDataFrame()
    
    # OTIMIZAÇÃO: Criar geometria diretamente (coordenadas já estão otimizadas)
    geometry = gpd.points_from_xy(df_clean['longitude'], df_clean['latitude'])
    gdf = gpd.GeoDataFrame(df_clean, geometry=geometry, crs='EPSG:4326')
    
    # OTIMIZAÇÃO: Converter colunas de data apenas se necessário
    if 'data_acidente' in gdf.columns:
        if not np.issubdtype(gdf['data_acidente'].dtype, np.datetime64):
            gdf['data_acidente'] = pd.to_datetime(gdf['data_acidente'], errors='coerce')
    if 'data_implementacao_faixa' in gdf.columns:
        if not np.issubdtype(gdf['data_implementacao_faixa'].dtype, np.datetime64):
            gdf['data_implementacao_faixa'] = pd.to_datetime(gdf['data_implementacao_faixa'], errors='coerce')
    
    # OTIMIZAÇÃO: Calcular dias desde a implementação apenas se ambas as datas existirem
    if 'data_acidente' in gdf.columns and 'data_implementacao_faixa' in gdf.columns:
        gdf['dias_desde_implementacao'] = (
            (gdf['data_acidente'] - gdf['data_implementacao_faixa']).dt.days
        ).astype('int16')  # Otimizar tipo de dados
    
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
