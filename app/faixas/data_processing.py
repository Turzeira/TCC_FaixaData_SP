import os
import glob
import geopandas as gpd
import pandas as pd
import streamlit as st


@st.cache_data(ttl=7200)  # Cache por 2 horas para melhor performance
def load_geodataframes(geodata_path):
    """
    Carrega GeoDataFrames de arquivos .geojson no diretório especificado.
    Separa os arquivos em "existentes" e "futuras" com base no nome do arquivo.
    """
    all_geojson_files = glob.glob(os.path.join(geodata_path, '*.geojson'))

    future_files = [f for f in all_geojson_files if 'futuras' in os.path.basename(f).lower()]
    existing_files = [f for f in all_geojson_files if f not in future_files]

    # Carregar com otimizações de performance
    gdfs_existing = []
    for f in existing_files:
        gdf = gpd.read_file(f)
        # Otimizar tipos de dados
        gdf = optimize_geodataframe(gdf)
        gdfs_existing.append(gdf)
    
    gdfs_future = []
    for f in future_files:
        gdf = gpd.read_file(f)
        # Otimizar tipos de dados
        gdf = optimize_geodataframe(gdf)
        gdfs_future.append(gdf)

    gdf_existing = pd.concat(gdfs_existing, ignore_index=True) if gdfs_existing else gpd.GeoDataFrame()
    gdf_future = pd.concat(gdfs_future, ignore_index=True) if gdfs_future else gpd.GeoDataFrame()

    return gdf_existing, gdf_future


def optimize_geodataframe(gdf):
    """
    Otimiza um GeoDataFrame para melhor performance.
    """
    if gdf.empty:
        return gdf
    
    # Otimizar colunas de texto para categoria
    text_columns = ['Principal', 'Data de Implementação']
    for col in text_columns:
        if col in gdf.columns:
            gdf[col] = gdf[col].astype('category')
    
    # Otimizar colunas numéricas
    if 'Extensão (KM)' in gdf.columns:
        gdf['Extensão (KM)'] = pd.to_numeric(gdf['Extensão (KM)'], errors='coerce').astype('float32')
    
    return gdf


def preprocess_existing_data(gdf_existing):
    """
    Realiza o pré-processamento dos dados de faixas existentes.
    Cria a coluna 'Principal Base' e converte 'Extensão (KM)' para numérico.
    """
    if not gdf_existing.empty:
        gdf_existing["Principal Base"] = gdf_existing["Principal"].str.replace(r' - \dª Implementação', '',
                                                                                regex=True).str.strip()
        gdf_existing["Extensão (KM)"] = pd.to_numeric(gdf_existing["Extensão (KM)"], errors='coerce').fillna(0)
    return gdf_existing


def preprocess_future_data(gdf_future):
    """
    Realiza o pré-processamento dos dados de faixas futuras.
    Calcula 'Extensao KM Estimada' e adiciona a coluna 'Fonte'.
    """
    if not gdf_future.empty:
        gdf_future["Principal Base"] = gdf_future["Principal"].str.strip()

        # Reprojetar para um sistema métrico para calcular extensão
        gdf_future = gdf_future.to_crs(epsg=31983)  # SAD69 / UTM zone 23S
        gdf_future["Extensao KM Estimada"] = gdf_future.geometry.length / 1000

        # Voltar para WGS84 para plotar no mapa
        gdf_future = gdf_future.to_crs(epsg=4326)
        gdf_future["Fonte"] = "Futura"
    return gdf_future


def aggregate_extensions(gdf_existing, gdf_future):
    """
    Agrega as extensões das faixas existentes e futuras por 'Principal Base'.
    """
    aggregated_existing = gdf_existing[gdf_existing["Extensão (KM)"] > 0].groupby("Principal Base", as_index=False).agg(
        {
            "Extensão (KM)": "sum",
            "Data de Implementação": "min"
        }) if not gdf_existing.empty else pd.DataFrame()

    aggregated_future = gdf_future.groupby("Principal Base", as_index=False).agg({
        "Extensao KM Estimada": "sum",
        "Data de Implementação": "first"
    }) if not gdf_future.empty else pd.DataFrame()

    return aggregated_existing, aggregated_future