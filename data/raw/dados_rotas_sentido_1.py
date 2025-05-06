import os
import pandas as pd
import logging
from config.logger_config import get_logger

# Dados iniciais
dados = [
    ["Corredor Norte-Sul", "Praça da Bandeira", "Complexo Viário Jorge João Saad (Cebolinha)", "Centro", 5.5, "25/01/2022", -46.638890, -23.549191, -46.639848, -23.560522],
    ["Corredor Norte-Sul", "Praça da Bandeira", "Complexo Viário Jorge João Saad (Cebolinha)", "Centro", "", "25/01/2022", -46.639971, -23.560872, -46.650859, -23.591632],
    ["Avenida Bandeirantes", "Afonso D'Escragnolle Taunay", "Avenida Bandeirantes", "Zona Sul", 17, "06/10/2022", -46.631312, -23.629332, -46.685917, -23.599238],
    ["Corredor Norte-Sul", "Avenida Tiradentes", "Avenidas Prestes Maia", "Centro", 1.8, "09/10/2023", -46.631731, -23.529316, -46.635420, -23.542987],
    ["Corredor Norte-Sul",	"Avenida Rubem Berta",	"Avenida Moreira Guimarães",	"Zona Sul",	0.9,	"10/10/2023",	-46.651461,	-23.604122, -46.655906,	-23.611168],
    ["Corredor Norte-Sul",	"Avenida Rubem Berta",	"Viaduto 11 de Junho", 	"Zona Sul",	0.7,	"10/10/2023",	-46.650618,	-23.592471,	-46.651006,	-23.599094],
    ["Corredor Norte-Sul",	"Avenida Santos Dummont",	"Avenida Santos Dummont",	"Zona Norte",	1.2,	"10/10/2023",	-46.629999,	-23.517677,	-46.630777,	-23.523538],
    ["Av Sumare", "Av Sumare", "Av Paulo VI", "Zona Oeste", 6, "06/11/2023", -46.675173, -23.533174, -46.682049, -23.555611],
    ["Avenida das Nações Unidas", "Avenida das Nações Unidas", "Avenida das Nações Unidas", "Zona Sul", 5.8, "20/11/2023", -46.720671, -23.654201, -46.701241, -23.673618],
    ["Miguel Yunes", "Miguel Yunes", "Miguel Yunes", "Zona Sul", 4, "20/11/2023", -46.691649, -23.684701, -46.677368, -23.695311],
    ["Avenida Dumont Villares", "Avenida Dumont Vilares", "Avenida Dumont Vilares", "Zona Norte", 5, "04/12/2023", -46.607424, -23.484116, -46.614652, -23.500306],
    ["Avenida Zaki Narchi", "Avenida Zaki Narchi", "Avenida Zaki Narchi", "Zona Norte", 3.6, "04/12/2023", -46.615230, -23.503915, -46.615450, -23.507335],
    ["Avenida Zaki Narchi", "Avenida Zaki Narchi", "Avenida Zaki Narchi", "Zona Norte", "", "04/12/2023", -46.615488, -23.507638, -46.623893, -23.511440],
    ["Avenida Faria Lima", "Avenida Faria Lima", "Avenida Faria Lima", "Zona Sul", 9.2, "04/12/2023", -46.696431, -23.559790, -46.679511, -23.596958],
    ["Avenida do Estado", "Avenida do Estado", "Avenida do Estado", "Centro", 8.2, "18/12/2023", -46.625374, -23.55401, -46.612680, -23.561751],
    ["Avenida do Estado", "Avenida do Estado", "Avenida do Estado", "Centro", "", "18/12/2023", -46.610723, -23.565367, -46.599768, -23.580272],
    ["Avenida Jacu Pessego", "Rodovia Ayrton Senna", "Rua Américo Sugai", "Zona Leste", 5, "18/12/2023", -46.453014, -23.484929, -46.457409, -23.505359],
    ["Avenida Jacu Pessego", "Rua Zituo Karasawa", "Rua Santo André Avelino", "Zona Leste", 15.2, "18/12/2023", -46.442312, -23.581784, -46.456419, -23.641274],
    ["Corredor Norte-Sul",	"Túnel São João Paulo II",	"Túnel São João Paulo II",	"Zona Sul",	1.0,	"01/03/2024",	-46.635518,-23.543061,	-46.639012,	-23.548702],
    ["Tunel Aryton Senna", "Tunel Aryton Senna", "Tunel Aryton Senna", "Zona Sul", 1.7, "22/04/2024", -46.652125, -23.582603, -46.666787, -23.586281],
    ["Corredor Norte-Sul", "Avenida Braz Leme", "Ponte das Bandeiras", "Zona Norte", 1.0, "29/04/2024", -46.628427, -23.504755, -46.629408, -23.513039],
    ["Rua Santa Eulália", "Rua Santa Eulália", "Rua Santa Eulália", "Zona Norte", 0.35, "29/04/2024", -46.625799, -23.511451, -46.628821, -23.511511],
    ["Avenida Washigton Luis", "Avenida Dória",	"Rua Viaza",	"Zona Sul",	3.8,	"29/04/2024",	-46.673256,	-23.639509,	-46.669012,	-23.631668],
    ["Avenida Washigton Luis",	"Avenida Interlagos",	"Rua Lacedemônia",	"Zona Sul",	"",	"29/04/2024",	-46.679435,	-23.652652,	-46.672956,	-23.641801],
    ["Avenida Washigton Luis",	"Rua Vieira de Morais",	"Avenida dos Bandeirantes",	"Zona Sul",	"",	"29/04/2024",		-46.662126,	-23.628112, -46.661952, -23.619709],
    ["Braz Leme", "Praça Heroi da FAB", "Avenida Braz Leme", "Zona Norte", 6.2, "29/05/2024", -46.628480, -23.503976, -46.653716, -23.513774],
    ["Avenida Gastão Vidigal", "Viaduto Miguel Moffarrej", "Av Dr Gastão Vidigal", "Zona Oeste", 3, "28/05/2024", -46.738505, -23.529684, -46.729787, -23.539803],
    ["Avenida Eliseu de Almeida",	"Avenida Caxingui",	"Rua Tristão de Campos",	"Zona Oeste",	4.7,	"29/05/2024",	-46.712068,	-23.574861,	-46.727645,	-23.584196],
    ["Av Prof Luiz Ignacio Anhaia Mello", "Av Prof Luiz Ignacio Anhaia Mello", "Av Prof Luiz Ignacio Anhaia Mello", "Zona Leste", "", "01/06/2024", -46.569879, -23.583018, -46.565086, -23.582695],
    ["Av Prof Luiz Ignacio Anhaia Mello", "Av Prof Luiz Ignacio Anhaia Mello", "Av Prof Luiz Ignacio Anhaia Mello", "Zona Leste", "", "01/06/2024", -46.560149, -23.581906, -46.553192, -23.582968],
    ["Avenida Tancredo Neves", "Rua do Lago", "Viaduto Ministro Aliomar Baleeiro", "Zona Sul", 8.4, "01/06/2024", -46.604645, -23.605432, -46.631127, -23.629303],
    ["Avenida Cursino", "Avenida Cursino", "Avenida Cursino", "Zona Sul", 1.74, "27/06/2024", -46.619178, -23.625837, -46.619339, -23.618912],
    ["Viaduto Pres Joao Goulart (Minhocão)",	"Viaduto Pres Joao Goulart (Minhocão)",	"Viaduto Pres Joao Goulart (Minhocão)",	"Zona Oeste", 5.5,	"27/06/2024", -46.662752,	-23.532167,	-46.647862,	-23.546379],
    ["Avenida Aricanduva", "Avenida Aricanduva", "Avenida Aricanduva", "Zona Leste", 5.9, "01/07/2024", -46.542060, -23.540134, -46.519611, -23.552708],
    ["Avenida Salim Farah Maluf", "Avenida Salim Farah Maluf", "Avenida Salim Farah Maluf", "Zona Leste", 9.7, "01/07/2024", -46.583718, -23.532049, -46.571629, -23.572762],
    ["Avenida Inajar de Souza", "Avenida Inajar de Souza", "Avenida Inajar de Souza", "Zona Norte", 6.92, "29/07/2024", -46.674848, -23.481268, -46.688947, -23.505346],
    ["Av Gov Carvalho Pinto", "Av Gov Carvalho Pinto", "Av Calim EID", "Zona Leste", 15.3, "29/07/2024", -46.547554, -23.514775, -46.485655, -23.536024],
    ["Rua Vergueiro", "Rua Vergueiro", "Rua Vergueiro", "Zona Sul", 0.7, "29/07/2024", -46.629063, -23.593916, -46.632009, -23.588767],
    ["Corredor Norte-Sul", "Viaduto 11 de Junho", "Viaduto 11 de Junho", "Zona Sul", 0.6, "02/09/2024", -46.651025, -23.599437, -46.651340, -23.602941],
    ["Avenidas Sen. Teotônio Vilela", "Avenida Atlântica", "Paulo Guilguer Reimberg", "Zona Sul", 12.5, "02/09/2024", -46.699160, -23.718130, -46.717566, -23.768332],
    ["Avenida Escola Politecnica",	"Avenida Escola Politecnica",	"Avenida Escola Politecnica",	"Zona Oeste",	9.7,	"02/09/2024",	-46.732856,	-23.550439,	-46.769961,	-23.579819],
    ["Avenida Doutor Ricardo Jafet", "Rua Coronel Diogo", "Rua Marcelino Champagnat", "Zona Sul", 5.36, "03/10/2024", -46.614708, -23.582356, -46.620036, -23.588505],
    ["Avenida Doutor Ricardo Jafet", "Rua Pedro Pomponazzi", "Rua Vigário Albernaz", "Zona Sul", "", "03/10/2024", -46.620725, -23.591581, -46.626094, -23.604233],
    ["Avenida Doutor Ricardo Jafet", "Rua Vigário Albernaz", "Rua Engenheiro Guilherme Winter", "Zona Sul", "", "03/10/2024", -46.625772, -23.604363, -46.621779, -23.596238],
    ["Avenida Doutor Ricardo Jafet", "Rua Vergueiro", "Rua Paulo Bregaro", "Zona Sul", "", "03/10/2024", -46.620487, -23.592445, -46.614204, -23.582041],
    ["Rua Sapetuba", "Rua Camargo", "Avenida Professor Francisco Morato", "Zona Oeste", 0.4, "03/10/2024", -46.710142, -23.573772, -46.707900, -23.574659],
    ["Rua Abrão Professor de Moraes", "Viaduto Ministro Aliomar Baleeiro", "Rua Vigário Albernaz", "Zona Sul", 6.14, "03/10/2024", -46.629682, -23.628648, -46.625892, -23.604751],
    ["Avenida das Nações Unidas", "Rua Prof. Campos de Oliveira", "Avenida Interlagos", "Zona Sul", 3, "22/01/2025", -46.700908, -23.674011, -46.691956, -23.683980],
    ["Avenida do Estado",	"Viaduto 25 de Março",	"Avenida Santos Dummont",	"Centro",	2.2, "26/03/2025",	-46.627011,	-23.549410,	-46.630255,	-23.524561]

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