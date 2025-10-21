import os
import sys
import glob
import geopandas as gpd
import pandas as pd
import folium

# Adicionar o diretório pai ao sys.path para permitir imports do módulo config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.logger_config import get_logger

# Configuração do logger
logger = get_logger(__name__)

# Caminhos
base_dir = os.path.dirname(os.path.dirname(__file__))
geodata_dir = os.path.join(base_dir, 'geodata')
output_dir = os.path.join(base_dir, 'visualizacoes')
output_map_path = os.path.join(output_dir, 'mapa_faixas_azuis_completo.html')

# Função para validar se os arquivos GeoJSON existem
def validar_arquivos_geojson(arquivos):
    if not arquivos:
        logger.error("Nenhum arquivo GeoJSON encontrado no diretório especificado.")
        raise FileNotFoundError("Nenhum arquivo GeoJSON foi localizado.")
    logger.info(f"{len(arquivos)} arquivo(s) GeoJSON encontrado(s).")

# Função para validar colunas obrigatórias em um GeoDataFrame
def validar_colunas_gdf(gdf, colunas_obrigatorias):
    for coluna in colunas_obrigatorias:
        if coluna not in gdf.columns:
            logger.error(f"Coluna obrigatória '{coluna}' não encontrada no GeoDataFrame.")
            raise ValueError(f"Coluna obrigatória '{coluna}' não encontrada.")
    logger.info("Todas as colunas obrigatórias estão presentes no GeoDataFrame.")

# Localizar arquivos dinamicamente
arquivos_gerais = glob.glob(os.path.join(geodata_dir, '*.geojson'))
arquivos_futuras = [arquivo for arquivo in arquivos_gerais if 'futuras' in os.path.basename(arquivo).lower()]
arquivos_existentes = [arquivo for arquivo in arquivos_gerais if arquivo not in arquivos_futuras]

# Validação dos arquivos
try:
    validar_arquivos_geojson(arquivos_gerais)
except FileNotFoundError as e:
    logger.critical(e)
    raise

# Carregar bases
gdfs_existentes = []
gdfs_futuras = []

for arquivo in arquivos_existentes:
    try:
        gdf = gpd.read_file(arquivo)
        validar_colunas_gdf(gdf, ["Principal", "Extensão (KM)", "Data de Implementação", "geometry"])
        gdfs_existentes.append(gdf)
        logger.info(f"Arquivo '{os.path.basename(arquivo)}' carregado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao carregar o arquivo '{os.path.basename(arquivo)}': {e}")

for arquivo in arquivos_futuras:
    try:
        gdf = gpd.read_file(arquivo)
        validar_colunas_gdf(gdf, ["Principal", "geometry"])
        gdfs_futuras.append(gdf)
        logger.info(f"Arquivo '{os.path.basename(arquivo)}' carregado com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao carregar o arquivo '{os.path.basename(arquivo)}': {e}")

# Concatenar bases
gdf_existentes = pd.concat(gdfs_existentes, ignore_index=True) if gdfs_existentes else gpd.GeoDataFrame()
gdf_futuras = pd.concat(gdfs_futuras, ignore_index=True) if gdfs_futuras else gpd.GeoDataFrame()

# Adicionar coluna "Principal Base" e normalizar os valores
if not gdf_existentes.empty:
    gdf_existentes["Principal Base"] = gdf_existentes["Principal"].str.replace(r' - \dª Implementação', '', regex=True).str.strip()
    gdf_existentes["Extensão (KM)"] = pd.to_numeric(gdf_existentes["Extensão (KM)"], errors='coerce').fillna(0)

# Agregar extensão total por "Principal Base"
if not gdf_existentes.empty:
    agregado_extensao = gdf_existentes.groupby("Principal Base", as_index=False).agg({
        "Extensão (KM)": "sum",
        "Data de Implementação": "min"  # Usar a data mais antiga como referência
    })

# Criar mapa
m = folium.Map(location=[-23.57, -46.63], zoom_start=11)

# === Adicionar faixas existentes com agregação (azul) ===
for _, row in gdf_existentes.iterrows():
    if row.geometry and row.geometry.geom_type == 'LineString':
        coords = [[lat, lon] for lon, lat in row.geometry.coords]
        principal_base = row["Principal Base"]
        data_impl = row.get("Data de Implementação", "Desconhecida")

        extensao_total = agregado_extensao.loc[agregado_extensao["Principal Base"] == principal_base, "Extensão (KM)"].values
        extensao_total = extensao_total[0] if len(extensao_total) > 0 else 0.0

        tooltip = (
            f"<b>{principal_base}</b><br>"
            f"Extensão total: {extensao_total:.2f} km<br>"
            f"Data de implementação: {data_impl}"
        )

        folium.PolyLine(
            coords,
            color='blue',
            weight=5,
            opacity=0.8,
            tooltip=tooltip
        ).add_to(m)

# === Faixas futuras: estimar extensão via geometria e agregar ===
if not gdf_futuras.empty:
    gdf_futuras["Principal Base"] = gdf_futuras["Principal"]
    gdf_futuras = gdf_futuras.to_crs(epsg=31983)  # para medir em metros
    gdf_futuras["Extensao KM Estimada"] = gdf_futuras.geometry.length / 1000

    # Agregar extensão estimada por faixa futura
    agregado_futuro = gdf_futuras.groupby("Principal Base").agg({
        "Extensao KM Estimada": "sum",
        "Data de Implementação": "first"
    }).reset_index()

    # Voltar para WGS84 para plotar no mapa
    gdf_futuras = gdf_futuras.to_crs(epsg=4326)

    # Adicionar cada linha ao mapa
    for _, row in gdf_futuras.iterrows():
        coords = [[lat, lon] for lon, lat in row.geometry.coords]

        folium.PolyLine(
            coords,
            color='green',
            weight=5,
            opacity=0.8,
            tooltip=f"<b>{row['Principal']}</b><br>Extensão Estimada: {row['Extensao KM Estimada']:.2f} km<br>Data de implementação: Em análise"
        ).add_to(m)

# Salvar o mapa
try:
    os.makedirs(output_dir, exist_ok=True)
    m.save(output_map_path)

    # Obter o caminho relativo do arquivo gerado
    caminho_relativo = os.path.relpath(output_map_path, start=os.path.dirname(__file__))

    # Log do sucesso com o caminho relativo
    logger.info(f"Mapa com agregações salvo em: {os.path.normpath(caminho_relativo)}")
except Exception as e:
    logger.error(f"Erro ao salvar o mapa: {e}")