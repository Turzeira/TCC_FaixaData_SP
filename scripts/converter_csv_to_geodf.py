import os
import json
import pandas as pd
import geopandas as gpd
import time
from shapely.geometry import LineString
from openrouteservice import Client
from config.logger_config import get_logger
from tqdm import tqdm

# Configuração do logger
logger = get_logger(__name__)

# Inicializa cliente ORS
client = Client(key=os.environ["OPENROUTESERVICE_API_KEY"], base_url="https://api.heigit.org/openrouteservice")

# Caminhos
input_dir = '../data/processed'
output_dir = '../geodata'
os.makedirs(output_dir, exist_ok=True)

# Cache
cache_path = os.path.join(input_dir, 'rota_cache.json')
rota_cache = {}

# Valida se o diretório de entrada existe
if not os.path.exists(input_dir):
    logger.error(f"O diretório de entrada '{os.path.normpath(input_dir)}' não existe.")
    raise FileNotFoundError(f"O diretório de entrada '{os.path.normpath(input_dir)}' não foi encontrado.")

# Carrega o cache, se existir
if os.path.exists(cache_path):
    try:
        with open(cache_path, 'r', encoding='utf-8') as f:
            rota_cache = json.load(f)
            logger.info(f"Cache carregado de {os.path.normpath(cache_path)}")
            print()
    except json.JSONDecodeError as e:
        logger.error(f"Erro ao carregar o cache: {e}")
        rota_cache = {}
else:
    logger.info('Nenhum cache encontrado. Um novo será criado.')


# Função para validar as colunas do CSV
def validar_colunas(df, colunas_necessarias):
    for coluna in colunas_necessarias:
        if coluna not in df.columns:
            logger.error(f"Coluna obrigatória '{coluna}' não encontrada no arquivo CSV.")
            raise ValueError(f"Coluna obrigatória '{coluna}' não encontrada.")
    logger.info("[OK] Todas as colunas obrigatórias estão presentes.")


# Função que processa um CSV
def processar_csv(csv_path, output_geojson_path):
    logger.info(f"Processando arquivo: {os.path.normpath(csv_path)}")

    try:
        df = pd.read_csv(csv_path)
        logger.info("[OK] Arquivo CSV lido com sucesso.")
    except Exception as e:
        logger.error(f"Erro ao ler o arquivo CSV '{os.path.normpath(csv_path)}': {e}")
        return

    # Valida as colunas necessárias
    colunas_necessarias = ['Origem Longitude', 'Origem Latitude', 'Destino Longitude', 'Destino Latitude']
    try:
        validar_colunas(df, colunas_necessarias)
    except ValueError as e:
        logger.error(f"Erro no arquivo '{os.path.normpath(csv_path)}': {e}")
        return

    geometrias = []

    for _, row in tqdm(df.iterrows(), total=len(df), desc=f"Rotas {os.path.basename(csv_path)}", colour=False):
        try:
            origem = (row['Origem Longitude'], row['Origem Latitude'])
            destino = (row['Destino Longitude'], row['Destino Latitude'])

            # Valida se as coordenadas são números
            if not all(isinstance(coord, (int, float)) for coord in origem + destino):
                logger.warning(f"Coordenadas inválidas no arquivo '{os.path.normpath(csv_path)}': {origem}, {destino}")
                continue

            chave_cache = f"{origem[0]},{origem[1]}_{destino[0]},{destino[1]}"

            if chave_cache in rota_cache:
                coordenadas = rota_cache[chave_cache]
                logger.debug(f'Rota de cache usada: {chave_cache}')
            else:
                try:
                    rota = client.directions(
                        coordinates=[origem, destino],
                        profile='driving-car',
                        format='geojson'
                    )
                    coordenadas = rota['features'][0]['geometry']['coordinates']
                    rota_cache[chave_cache] = coordenadas
                    time.sleep(1.1)
                except Exception as e:
                    logger.warning(f"Erro ORS em {chave_cache}: {e}")
                    coordenadas = [origem, destino]

            geometrias.append(LineString(coordenadas))
        except Exception as e:
            logger.error(f"Erro ao processar linha do arquivo '{os.path.normpath(csv_path)}': {e}")
            continue

    # Gera o GeoDataFrame e salva o GeoJSON
    try:
        if not geometrias:
            raise ValueError("Nenhuma geometria válida foi gerada. O GeoDataFrame não será criado.")

        # Renomeia a coluna 'stPrincipal' para 'Principal', se necessário
        df.rename(columns={'stPrincipal': 'Principal'}, inplace=True)

        df['geometry'] = geometrias
        gdf = gpd.GeoDataFrame(df, geometry='geometry', crs='EPSG:4326')
        gdf.to_file(output_geojson_path, driver='GeoJSON')
        logger.info(f"GeoJSON salvo em: {os.path.normpath(output_geojson_path)}")
    except Exception as e:
        logger.error(
            f"Erro ao criar ou salvar o GeoDataFrame para o arquivo '{os.path.normpath(output_geojson_path)}': {e}")

# Processa todos os CSVs
for file_name in os.listdir(input_dir):
    if file_name.endswith('.csv'):
        csv_path = os.path.join(input_dir, file_name)
        output_geojson_path = os.path.join(output_dir, f"{os.path.splitext(file_name)[0]}.geojson")
        processar_csv(csv_path, output_geojson_path)
        print()  # Adiciona uma linha em branco após o processamento de cada arquivo

# Salva cache atualizado
try:
    with open(cache_path, 'w', encoding='utf-8') as f:
        json.dump(rota_cache, f, ensure_ascii=False, indent=2)
        logger.info(f"Cache atualizado salvo em: {os.path.normpath(cache_path)}")
except Exception as e:
    logger.error(f"Erro ao salvar o cache: {e}")

# Finaliza o processo
logger.info("Todos os GeoJSONs foram gerados com sucesso.")