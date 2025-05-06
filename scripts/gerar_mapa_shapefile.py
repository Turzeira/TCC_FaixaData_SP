import os
import glob
import geopandas as gpd
import pandas as pd
from config.logger_config import get_logger

# Configuração do logger
logger = get_logger(__name__)

# Caminhos
base_dir = os.path.dirname(os.path.dirname(__file__))
geodata_dir = os.path.join(base_dir, 'geodata')
output_dir = os.path.join(base_dir, 'shapefiles')


# Funções de Validação
def validar_arquivos_geojson(arquivos):
    if not arquivos:
        logger.error("Nenhum arquivo GeoJSON encontrado no diretório especificado.")
        raise FileNotFoundError("Nenhum arquivo GeoJSON foi localizado.")
    logger.info(f"{len(arquivos)} arquivo(s) GeoJSON encontrado(s).")


def validar_colunas_gdf(gdf, colunas_obrigatorias, nome_arquivo):
    for coluna in colunas_obrigatorias:
        if coluna not in gdf.columns:
            raise ValueError(f"Coluna obrigatória '{coluna}' ausente em '{nome_arquivo}'.")


# Função de Exportação
def exportar_shapefile(gdf: gpd.GeoDataFrame, nome_saida: str):
    os.makedirs(output_dir, exist_ok=True)
    caminho_saida = os.path.join(output_dir, nome_saida)

    #Renomear colunas para caber no formato de shapefile
    colunas_renomeadas = {
        'Extensão (KM)': 'Extensao',
        'Data de Implementação': 'DataImpl',
        'Origem Longitude': 'OriLong',
        'Origem Latitude': 'OriLat',
        'Destino Longitude': 'DestLong',
        'Destino Latitude': 'DestLat',
        'Principal Base': 'BasePrin',
        'Extensao KM Estimada': 'ExtKmEst'
    }
    gdf.rename(columns=colunas_renomeadas, inplace=True)

    gdf.to_file(caminho_saida, driver='ESRI Shapefile', encoding='utf-8')
    logger.info(f"Shapefile exportado com sucesso: {caminho_saida}.shp")


# Execução Principal
def main():
    try:
        # Buscar arquivos
        arquivos_geojson = glob.glob(os.path.join(geodata_dir, '*.geojson'))
        arquivos_futuras = [a for a in arquivos_geojson if 'futuras' in os.path.basename(a).lower()]
        arquivos_existentes = [a for a in arquivos_geojson if a not in arquivos_futuras]

        # Validar se existem arquivos
        validar_arquivos_geojson(arquivos_geojson)

        gdfs_existentes = []
        gdfs_futuras = []

        # Carregar faixas existentes
        for arquivo in arquivos_existentes:
            nome = os.path.basename(arquivo)
            gdf = gpd.read_file(arquivo)
            validar_colunas_gdf(gdf, ["Principal", "Extensão (KM)", "Data de Implementação", "geometry"], nome)
            gdf["Principal Base"] = gdf["Principal"].str.replace(r' - \dª Implementação', '', regex=True).str.strip()
            gdfs_existentes.append(gdf)
            logger.info(f"Arquivo '{nome}' carregado com sucesso.")

        # Carregar faixas futuras
        for arquivo in arquivos_futuras:
            nome = os.path.basename(arquivo)
            gdf = gpd.read_file(arquivo)
            validar_colunas_gdf(gdf, ["Principal", "geometry"], nome)
            gdf["Principal Base"] = gdf["Principal"]
            gdf = gdf.to_crs(epsg=31983)
            gdf["Extensao KM Estimada"] = gdf.geometry.length / 1000
            gdf = gdf.to_crs(epsg=4326)
            gdfs_futuras.append(gdf)
            logger.info(f"Arquivo '{nome}' carregado com sucesso.")

        # Concatenar os dados e exportar
        if gdfs_existentes:
            gdf_existentes = pd.concat(gdfs_existentes, ignore_index=True)
            logger.info(f"Created {len(gdf_existentes)} records")
            exportar_shapefile(gdf_existentes, 'faixas_existentes')
        else:
            logger.warning("Nenhuma faixa existente encontrada.")

        if gdfs_futuras:
            gdf_futuras = pd.concat(gdfs_futuras, ignore_index=True)
            logger.info(f"Created {len(gdf_futuras)} records")
            exportar_shapefile(gdf_futuras, 'faixas_futuras')
        else:
            logger.warning("Nenhuma faixa futura encontrada.")

    except Exception as e:
        logger.critical(f"Erro fatal: {e}")
        # Opcional: remover qualquer shapefile gerado se quiser garantir 100% atomicidade
        if os.path.exists(output_dir):
            for f in os.listdir(output_dir):
                if f.endswith(".shp") or f.endswith(".dbf") or f.endswith(".shx") or f.endswith(".prj") or f.endswith(".cpg"):
                    os.remove(os.path.join(output_dir, f))
            logger.warning("Arquivos shapefile removidos por falha no processo.")


if __name__ == '__main__':
    main()
