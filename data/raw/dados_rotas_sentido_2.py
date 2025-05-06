import os
import pandas as pd
import logging
from config.logger_config import get_logger

# Dados iniciais
dados = [
    ["Avenida Bandeirantes", "Avenida Bandeirantes", "Afonso D'Escragnolle Taunay", "Zona Sul", "", "06/10/2022", -46.687387, -23.598606, -46.631279, -23.629487],
    ["Av Sumare", "Av Paulo VI", "Av Sumare", "Zona Oeste", "", "06/11/2023", -46.681101, -23.555226, -46.675239, -23.532752],
    ["Avenida das Nações Unidas", "Avenida das Nações Unidas", "Avenida das Nações Unidas", "Zona Sul", "", "20/11/2023", -46.701087, -23.673119, -46.719493, -23.655222],
    ["Miguel Yunes", "Miguel Yunes", "Miguel Yunes", "Zona Sul", "", "20/11/2023", -46.677750, -23.695070, -46.691980, -23.683759],
    ["Avenida Dumont Villares", "Avenida Dumont Villares", "Avenida Dumont Villares", "Zona Norte", "", "04/12/2023", -46.616067, -23.501989, -46.606783, -23.483660],
    ["Avenida Zaki Narchi", "Avenida Zaki Narchi", "Avenida Zaki Narchi", "Zona Norte", "", "04/12/2023", -46.623741, -23.511603, -46.615436, -23.501827],
    ["Avenida Faria Lima", "Avenida Faria Lima", "Avenida Faria Lima", "Zona Sul", "", "04/12/2023", -46.680865, -23.592029, -46.696172, -23.559786],
    ["Avenida Jacu Pessego", "Rua Américo Sugai", "Rodovia Ayrton Senna", "Zona Leste", "", "18/12/2023", -46.457167, -23.505312, -46.452891, -23.485027],
    ["Avenida Jacu Pessego", "Rua Santo André Avelino", "Rua Zituo Karasawa", "Zona Leste", "", "18/12/2023", -46.456253, -23.641273, -46.442104, -23.582075],
    ["Avenida do Estado", "Avenida do Estado", "Avenida do Estado", "Centro", "", "18/12/2023", -46.599369, -23.581831, -46.607443, -23.568801],
    ["Avenida do Estado", "Avenida do Estado", "Avenida do Estado", "Centro", "", "18/12/2023", -46.611528, -23.563060, -46.625313, -23.553220],
    ["Corredor Norte-Sul", "Praça Campo de Bagatelle", "Avenida Braz Leme", "Zona Norte", 1.25, "29/04/2024", -46.629124, -23.512930, -46.627573, -23.504362],
    ["Avenida Gastão Vidigal", "Av Dr Gastão Vidigal", "Viaduto Miguel Moffarrej", "Zona Oeste", "", "28/05/2024", -46.729130, -23.539586, -46.738418, -23.529430],
    ["Avenida Eliseu de Almeida",	"Rua Tristão de Campos",	"Avenida Caxingui",	"Zona Oeste", "",	"29/05/2024",	-46.727470,	-23.584271,	-46.711900,	-23.574888],
    ["Braz Leme", "Avenida Braz Leme", "Praça Heroi da FAB", "Zona Nort e", "", "29/05/2024", -46.653415, -23.513652, -46.628693, -23.504157],
    ["Avenida Tancredo Neves", "Viaduto Ministro Aliomar Baleeiro", "Rua do Lago", "Zona Sul", "", "01/06/2024", -46.631128, -23.629463, -46.604805, -23.605783],
    ["Av Prof Luiz Ignacio Anhaia Mello", "Ruas Ribeirópolis", "Isaque Valadão de Freitas", "Zona Leste", 2.4, "01/06/2024", -46.554433, -23.582518, -46.557648, -23.581884],
    ["Avenida Cursino", "Avenida Cursino", "Avenida Cursino", "Zona Sul", "", "27/06/2024", -46.619211, -23.618668, -46.619366, -23.625600],
    ["Viaduto Pres Joao Goulart (Minhocão)", "Viaduto Pres Joao Goulart (Minhocão)", "Viaduto Pres Joao Goulart (Minhocão)", "Zona Oeste", "", "27/06/2024", -46.647835, -23.545836, -46.662902, -23.532050],
    ["Avenida Salim Farah Maluf", "Avenida Salim Farah Maluf", "Avenida Salim Farah Maluf", "Zona Leste", "", "01/07/2024", -46.572119, -23.572239, -46.583520, -23.532392],
    ["Avenida Aricanduva", "Avenida Aricanduva", "Avenida Aricanduva", "Zona Leste", "", "01/07/2024", -46.517545, -23.554451, -46.541701, -23.539980],
    ["Av Gov Carvalho Pinto", "Av Calim EID", "Av Gov Carvalho Pinto", "Zona Leste", "", "29/07/2024", -46.484734, -23.536820, -46.547578, -23.514219],
    ["Avenida Inajar de Souza", "Avenida Inajar de Souza", "Avenida Inajar de Souza", "Zona Norte", "", "29/07/2024", -46.688499, -23.504835, -46.674621, -23.481512],
    ["Avenidas Sen. Teotônio Vilela", "Paulo Guilguer Reimberg", "Avenida Atlântica", "Zona Sul", "", "02/09/2024", -46.717383, -23.768390, -46.698818, -23.717922],
    ["Corredor Norte-Sul", "Avenidas Moreira Guimarães", "Rubem Berta", "Zona Sul", 2.1, "02/09/2024",-46.659240,	-23.614882, -46.651005, -23.600327],
    ["Corredor Norte-Sul", "Complexo Viário João Jorge Saad", "Rua Joinville", "Zona Sul", 1.35, "02/09/2024", -46.650637, -23.592029, -46.651229, -23.582367],
    ["Corredor Norte-Sul", "Viaduto Jaceguai", "Passarela dos Piques", "Centro", 1.07, "02/09/2024", -46.637918, -23.557275, -46.638685, -23.549376],
    ["Corredor Norte-Sul", "Passarela dos Piques", "Praça Campo de Bagatelle", "Zona Norte", 4.32, "02/09/2024", -46.638745, -23.549282, -46.629646, -23.516474],
    ["Avenida Escola Politecnica", "Avenida Escola Politecnica", "Avenida Escola Politecnica", "Zona Oeste", "", "02/09/2024", -46.769088, -23.579569, -46.732408, -23.551123],
    ["Avenida Doutor Ricardo Jafet", "Rua Vigário Albernaz", "Rua Engenheiro Guilherme Winter", "Zona Sul", "", "03/10/2024", -46.625772, -23.604363, -46.621779, -23.596238],
    ["Rua Abrão Professor de Moraes", "Rua Vigário Albernaz", "Viaduto Ministro Aliomar Baleeiro", "Zona Sul", "", "03/10/2024", -46.626183, -23.604510, -46.629895, -23.628583],
    ["Avenida Doutor Ricardo Jafet", "Rua Vergueiro", "Rua Paulo Bregaro", "Zona Sul", "", "03/10/2024", -46.620487, -23.592445, -46.614204, -23.582041],
    ["Avenida do Estado",	"Rua David Bigio", "Viaduto Governador Roberto Abreu Sodré", "Centro", 3.8,	"26/03/2025",	-46.636876,	-23.521594,	-46.625547,	-23.553813]

]

# Configuração do logger
logger = get_logger(__name__)

def validar_dados(df):
    # Colunas esperadas
    colunas_esperadas = [
        "Principal", "Origem", "Destino", "Zona de SP", "Extensão (KM)",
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

        # Verificar se a coluna "Extensão (KM)" contém valores numéricos ou está vazia
        if not df["Extensão (KM)"].apply(lambda x: pd.to_numeric(x, errors="coerce") if x != "" else True).all():
            linhas_com_erro = df[~df["Extensão (KM)"].apply(lambda x: pd.to_numeric(x, errors="coerce") if x != "" else True)]
            logging.error(f"Erro encontrado: Valores inválidos encontrados na coluna 'Extensão (KM)' nas linhas:\n{linhas_com_erro}")
            raise ValueError("A coluna 'Extensão (KM)' contém valores inválidos (não numéricos ou não vazios).")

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
    "Principal", "Origem", "Destino", "Zona de SP", "Extensão (KM)",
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