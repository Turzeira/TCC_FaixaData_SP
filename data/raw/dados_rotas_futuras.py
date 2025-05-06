import os
import pandas as pd
import logging
from config.logger_config import get_logger

# Dados corrigidos
dados = [
    ["Avenida Jacu Pessego", "Avenida Jacu Pessego", "Avenida Jacu Pessego", "Zona Leste", "", -46.457081, -23.506121, -46.449626, -23.540606],
    ["Avenida Jacu Pessego", "Avenida Jacu Pessego", "Avenida Jacu Pessego", "Zona Leste", "", -46.449229, -23.540502, -46.456688, -23.505915],
    ["Avenida Jacu Pessego", "Avenida Jacu Pessego", "Avenida Jacu Pessego", "Zona Leste", "", -46.447389, -23.569605, -46.442448, -23.581242],
    ["Avenida Jacu Pessego", "Avenida Jacu Pessego", "Avenida Jacu Pessego", "Zona Leste", "", -46.442270, -23.581198, -46.446964, -23.569577],
    ["Av. Eng. Armando de Arruda Pereira", "Av. Eng. Armando de Arruda Pereira", "Av. Eng. Armando de Arruda Pereira", "Zona Sul", "", -46.640384, -23.650677, -46.637200, -23.653082],
    ["Av. Eng. Armando de Arruda Pereira", "Av. Eng. Armando de Arruda Pereira", "Av. Eng. Armando de Arruda Pereira", "Zona Sul", "", -46.636985, -23.653052, -46.640167, -23.650543],
    ["Avenida Jornalista Roberto Marinho", "Avenida Jornalista Roberto Marinho", "Avenida Jornalista Roberto Marinho", "Zona Sul", "", -46.691734, -23.614691, -46.659439, -23.639243],
    ["Avenida Jornalista Roberto Marinho", "Avenida Jornalista Roberto Marinho", "Avenida Jornalista Roberto Marinho", "Zona Sul", "", -46.659455, -23.639130, -46.691905, -23.614438],
    ["Avenida das Nações Unidas", "Avenida das Nações Unidas", "Avenida das Nações Unidas", "Zona Sul", "", -46.701383, -23.673475, -46.693359, -23.682812],
    ["Avenida das Nações Unidas", "Avenida das Nações Unidas", "Avenida das Nações Unidas", "Zona Sul", "", -46.692968, -23.682632, -46.700942, -23.673215],
    ["Estrada de Itapecerica", "Estrada de Itapecerica", "Estrada de Itapecerica", "Zona Oeste", "", -46.756963, -23.650864, -46.737559, -23.642834],
    ["Estrada de Itapecerica", "Estrada de Itapecerica", "Estrada de Itapecerica", "Zona Oeste", "", -46.737552, -23.642692, -46.757047, -23.650757],
    ["Avenida Pirajussara", "Avenida Pirajussara", "Avenida Pirajussara", "Zona Oeste", "", -46.737959, -23.590958, -46.745995, -23.595789],
    ["Avenida Pirajussara", "Avenida Pirajussara", "Avenida Pirajussara", "Zona Oeste", "", -46.745879, -23.595875, -46.737891, -23.591074],
    ["Avenida Rubem Berta", "Avenida Rubem Berta", "Avenida Rubem Berta", "Zona Sul", "", -46.650993, -23.599934, -46.650542, -23.592470],
    ["Corredor Norte-Sul", "Avenida 23 de maio", "Avenida 23 de maio", "Zona Sul", "", -46.649980, -23.581415, -46.638236, -23.558080],
]

# Configuração do logger
logger = get_logger(__name__)

def validar_dados(df):
    # Colunas esperadas
    colunas_esperadas = [
        "Principal", "Origem", "Destino", "Zona de SP",
        "Data de Implementação", "Origem Longitude", "Origem Latitude",
        "Destino Longitude", "Destino Latitude"
    ]

    try:
        # Verificar se todas as colunas esperadas estão presentes
        for coluna in colunas_esperadas:
            if coluna not in df.columns:
                logging.error(f"Erro encontrado: Coluna ausente: {coluna}")
                raise ValueError(f"Coluna ausente: {coluna}")

        # Verificar se há valores ausentes em colunas essenciais
        colunas_essenciais = ["Origem Longitude", "Origem Latitude", "Destino Longitude", "Destino Latitude"]
        if df[colunas_essenciais].isnull().any().any():
            linhas_com_erro = df[df[colunas_essenciais].isnull().any(axis=1)]
            logging.error(f"Erro encontrado: Valores ausentes encontrados nas linhas:\n{linhas_com_erro}")
            raise ValueError("Existem valores ausentes em colunas essenciais (coordenadas).")

        # Verificar se as coordenadas são numéricas
        for coluna in colunas_essenciais:
            if not pd.api.types.is_numeric_dtype(df[coluna]):
                linhas_com_erro = df[~df[coluna].apply(lambda x: isinstance(x, (int, float)))]
                logging.error(f"Erro encontrado: Valores não numéricos encontrados na coluna '{coluna}' nas linhas:\n{linhas_com_erro}")
                raise ValueError(f"A coluna {coluna} contém valores não numéricos.")

        # Verificar se as colunas "Principal", "Origem", "Destino", "Zona de SP" são strings
        colunas_string = ["Principal", "Origem", "Destino", "Zona de SP"]
        for coluna in colunas_string:
            if not df[coluna].apply(lambda x: isinstance(x, str)).all():
                linhas_com_erro = df[~df[coluna].apply(lambda x: isinstance(x, str))]
                logging.error(f"Erro encontrado: Valores não string encontrados na coluna '{coluna}' nas linhas:\n{linhas_com_erro.to_string(index=False)}")
                raise ValueError(f"A coluna {coluna} contém valores que não são strings.")

        logging.info("[OK] Dados validados com sucesso.")

    except Exception as e:
        logging.error(f"Erro encontrado: {e}..CSV não pode ser gerado.")
        raise e

# Criar DataFrame
df = pd.DataFrame(dados, columns=[
    "Principal", "Origem", "Destino", "Zona de SP",
    "Data de Implementação", "Origem Longitude", "Origem Latitude",
    "Destino Longitude", "Destino Latitude"
])

# Validar os dados e gerar o CSV apenas se a validação for bem-sucedida
try:
    validar_dados(df)

    # Obter o nome do arquivo atual sem extensão
    nome_arquivo_atual = os.path.splitext(os.path.basename(__file__))[0]

    # Caminho para a pasta ../processed (relativa a Data/raw/)
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'processed'))
    os.makedirs(output_dir, exist_ok=True)

    # Caminho completo para salvar o arquivo
    nome_arquivo_csv = os.path.join(output_dir, f"{nome_arquivo_atual}.csv")
    df.to_csv(nome_arquivo_csv, index=False, encoding="utf-8")

    # Obter o caminho relativo do arquivo gerado
    caminho_relativo = os.path.relpath(nome_arquivo_csv, start=os.path.dirname(__file__))

    # Log do sucesso com o caminho relativo
    logging.info(f"Arquivo CSV gerado com sucesso na pasta: {os.path.normpath(caminho_relativo)}")

except Exception:
    pass  # O erro já foi registrado no log dentro da função validar_dados