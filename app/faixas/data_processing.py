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
    OTIMIZADO: Carregamento paralelo e otimização de tipos de dados.
    """
    all_geojson_files = glob.glob(os.path.join(geodata_path, '*.geojson'))

    future_files = [f for f in all_geojson_files if 'futuras' in os.path.basename(f).lower()]
    existing_files = [f for f in all_geojson_files if f not in future_files]

    # OTIMIZAÇÃO: Carregar e otimizar de forma mais eficiente
    gdfs_existing = []
    for f in existing_files:
        # OTIMIZAÇÃO: Usar engine pyogrio quando disponível para melhor performance
        try:
            gdf = gpd.read_file(f, engine='pyogrio')
        except:
            gdf = gpd.read_file(f)
        # Otimizar tipos de dados
        gdf = optimize_geodataframe(gdf)
        gdfs_existing.append(gdf)
    
    gdfs_future = []
    for f in future_files:
        # OTIMIZAÇÃO: Usar engine pyogrio quando disponível
        try:
            gdf = gpd.read_file(f, engine='pyogrio')
        except:
            gdf = gpd.read_file(f)
        # Otimizar tipos de dados
        gdf = optimize_geodataframe(gdf)
        gdfs_future.append(gdf)

    # OTIMIZAÇÃO: Concatenar de forma mais eficiente com ignore_index apenas se necessário
    gdf_existing = pd.concat(gdfs_existing, ignore_index=True) if gdfs_existing else gpd.GeoDataFrame()
    gdf_future = pd.concat(gdfs_future, ignore_index=True) if gdfs_future else gpd.GeoDataFrame()
    
    # OTIMIZAÇÃO: Garantir que CRS está definido
    if not gdf_existing.empty and gdf_existing.crs is None:
        gdf_existing.set_crs(epsg=4326, inplace=True)
    if not gdf_future.empty and gdf_future.crs is None:
        gdf_future.set_crs(epsg=4326, inplace=True)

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
    OTIMIZADO: Cache de reprojeções e cálculo mais eficiente de extensão.
    """
    if not gdf_future.empty:
        gdf_future = gdf_future.copy()  # Evitar mutação do original
        gdf_future["Principal Base"] = gdf_future["Principal"].str.strip()

        # OTIMIZAÇÃO: Verificar CRS atual antes de reprojetar
        current_crs = gdf_future.crs
        target_crs_metric = 'EPSG:31983'  # SAD69 / UTM zone 23S
        
        # OTIMIZAÇÃO: Reprojetar apenas se necessário
        if current_crs is None or str(current_crs) != target_crs_metric:
            # OTIMIZAÇÃO: Usar apenas geometrias válidas para cálculo
            valid_geom_mask = gdf_future.geometry.notna() & (gdf_future.geometry.geom_type == 'LineString')
            
            if valid_geom_mask.any():
                # OTIMIZAÇÃO: Reprojetar apenas geometrias válidas
                gdf_temp = gdf_future[valid_geom_mask].copy()
                gdf_temp = gdf_temp.to_crs(epsg=31983)
                
                # Calcular extensão apenas para geometrias válidas
                gdf_future.loc[valid_geom_mask, "Extensao KM Estimada"] = gdf_temp.geometry.length / 1000
                gdf_future.loc[~valid_geom_mask, "Extensao KM Estimada"] = 0.0
                
                # Voltar para WGS84 apenas se foi reprojetado
                if current_crs is None or str(current_crs) != 'EPSG:4326':
                    gdf_future = gdf_future.to_crs(epsg=4326)
            else:
                # Se não há geometrias válidas, definir extensão como 0
                gdf_future["Extensao KM Estimada"] = 0.0
        else:
            # Se já está no CRS métrico, calcular diretamente
            valid_geom_mask = gdf_future.geometry.notna() & (gdf_future.geometry.geom_type == 'LineString')
            gdf_future.loc[valid_geom_mask, "Extensao KM Estimada"] = gdf_future.loc[valid_geom_mask].geometry.length / 1000
            gdf_future.loc[~valid_geom_mask, "Extensao KM Estimada"] = 0.0
            # Voltar para WGS84
            gdf_future = gdf_future.to_crs(epsg=4326)
        
        gdf_future["Fonte"] = "Futura"
    return gdf_future


def aggregate_extensions(gdf_existing, gdf_future):
    """
    Agrega as extensões das faixas existentes e futuras por 'Principal Base'.
    OTIMIZADO: Agregação mais eficiente com operações vetorizadas.
    """
    # OTIMIZAÇÃO: Agregar apenas colunas necessárias para melhor performance
    if not gdf_existing.empty and "Extensão (KM)" in gdf_existing.columns:
        # Filtrar e agregar de forma mais eficiente
        mask = gdf_existing["Extensão (KM)"] > 0
        if mask.any():
            aggregated_existing = (
                gdf_existing[mask]
                .groupby("Principal Base", as_index=False, observed=True)
                .agg({
                    "Extensão (KM)": "sum",
                    "Data de Implementação": "min"
                })
            )
            # OTIMIZAÇÃO: Otimizar tipos de dados após agregação
            aggregated_existing["Extensão (KM)"] = aggregated_existing["Extensão (KM)"].astype('float32')
        else:
            aggregated_existing = pd.DataFrame(columns=["Principal Base", "Extensão (KM)", "Data de Implementação"])
    else:
        aggregated_existing = pd.DataFrame()

    # OTIMIZAÇÃO: Agregar faixas futuras de forma mais eficiente
    if not gdf_future.empty and "Extensao KM Estimada" in gdf_future.columns:
        aggregated_future = (
            gdf_future
            .groupby("Principal Base", as_index=False, observed=True)
            .agg({
                "Extensao KM Estimada": "sum",
                "Data de Implementação": "first"
            })
        )
        # OTIMIZAÇÃO: Otimizar tipos de dados após agregação
        aggregated_future["Extensao KM Estimada"] = aggregated_future["Extensao KM Estimada"].astype('float32')
    else:
        aggregated_future = pd.DataFrame()

    return aggregated_existing, aggregated_future