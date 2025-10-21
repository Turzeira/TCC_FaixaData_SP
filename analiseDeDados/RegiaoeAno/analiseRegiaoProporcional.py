"""
Análise de Acidentes por Região Proporcional - São Paulo
Gera gráfico de barras com taxa de acidentes por habitante por região administrativa
"""

import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from shapely.geometry import Point
import os

# Configuração para exibir gráficos em português
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

def carregar_dados():
    """Carrega o shapefile das regiões e a base de acidentes"""
    
    # Tentar diferentes caminhos possíveis para o shapefile
    shapefile_caminhos = [
        'SIRGAS_REGIAO5.shp',  # Mesmo diretório
        '../SIRGAS_REGIAO5.shp',  # Diretório pai
        '../../analiseDeDados/SIRGAS_REGIAO5.shp',  # Dois níveis acima
        'analiseDeDados/SIRGAS_REGIAO5.shp',  # Caminho relativo
        'analiseDeDados/RegiaoeAno/SIRGAS_REGIAO5.shp'  # Caminho completo
    ]
    
    shapefile_path = None
    for caminho in shapefile_caminhos:
        if os.path.exists(caminho):
            shapefile_path = caminho
            print(f"📁 Shapefile encontrado em: {caminho}")
            break
    
    if shapefile_path is None:
        print("❌ Shapefile não encontrado. Caminhos testados:")
        for caminho in shapefile_caminhos:
            print(f"   - {caminho}")
        raise FileNotFoundError("Arquivo 'SIRGAS_REGIAO5.shp' não encontrado em nenhum dos caminhos testados")
    
    # Carrega o shapefile das regiões de São Paulo
    gdf_regioes = gpd.read_file(shapefile_path)
    
    # MOSTRA AS COLUNAS DISPONÍVEIS
    print("🔍 Colunas disponíveis no shapefile:")
    print(gdf_regioes.columns.tolist())
    print(f"\n Número de regiões: {len(gdf_regioes)}")
    
    # Mostra as informações reais das regiões
    print("\n🔍 Informações das regiões do shapefile:")
    for idx, row in gdf_regioes.iterrows():
        print(f"   ID: {row['ID']}, COD_REG_5: {row['COD_REG_5']}, NOME: {row['NOME']}, AREA: {row['AREA']:.2f}")
    
    # Verifica se a coluna NOME existe e tem dados válidos
    if 'NOME' in gdf_regioes.columns and not gdf_regioes['NOME'].isna().all():
        print("\n✅ Usando nomes das regiões do shapefile")
        # Garante que os nomes estão em string
        gdf_regioes['NOME'] = gdf_regioes['NOME'].astype(str)
    else:
        print("\n⚠️ Coluna NOME não encontrada ou vazia, criando nomes padrão")
        # Fallback: cria nomes baseado no COD_REG_5
        nomes_padrao = {1: 'Centro', 2: 'Leste', 3: 'Norte', 4: 'Oeste', 5: 'Sul'}
        gdf_regioes['NOME'] = gdf_regioes['COD_REG_5'].map(nomes_padrao)
    
    print("\n Regiões finais:")
    for idx, row in gdf_regioes.iterrows():
        print(f"   Região {idx+1}: {row['NOME']} (ID: {row['ID']}, COD: {row['COD_REG_5']})")
    
    # Verifica e define o CRS se necessário
    if gdf_regioes.crs is None:
        gdf_regioes.set_crs(epsg=31983, inplace=True)
    
    # Reprojeta para WGS84 (latitude/longitude)
    gdf_regioes = gdf_regioes.to_crs(epsg=4326)
    
    # Tentar diferentes caminhos possíveis para o arquivo de acidentes
    csv_caminhos = [
        'base_motocicleta_filtrada (5).csv',  # Mesmo diretório
        '../base_motocicleta_filtrada (5).csv',  # Diretório pai
        '../../analiseDeDados/base_motocicleta_filtrada (5).csv',  # Dois níveis acima
        'analiseDeDados/base_motocicleta_filtrada (5).csv',  # Caminho relativo
        'analiseDeDados/RegiaoeAno/base_motocicleta_filtrada (5).csv'  # Caminho completo
    ]
    
    csv_path = None
    for caminho in csv_caminhos:
        if os.path.exists(caminho):
            csv_path = caminho
            print(f"📁 Arquivo CSV encontrado em: {caminho}")
            break
    
    if csv_path is None:
        print("❌ Arquivo CSV não encontrado. Caminhos testados:")
        for caminho in csv_caminhos:
            print(f"   - {caminho}")
        raise FileNotFoundError("Arquivo 'base_motocicleta_filtrada (5).csv' não encontrado em nenhum dos caminhos testados")
    
    # Carrega a base de acidentes
    df_acidentes = pd.read_csv(csv_path, sep=';')
    
    return gdf_regioes, df_acidentes

def obter_dados_populacao():
    """Retorna os dados populacionais por região segundo o Censo 2022"""
    
    dados_populacao = {
        'Centro': 423536,
        'Oeste': 1029684,
        'Norte': 2208963,
        'Leste': 3735554,
        'Sul': 3991262
    }
    
    print("\n📊 Dados populacionais por região (Censo 2022):")
    for regiao, populacao in dados_populacao.items():
        print(f"   {regiao}: {populacao:,} habitantes")
    
    return dados_populacao

def processar_coordenadas(df_acidentes):
    """Processa e valida as coordenadas dos acidentes"""
    
    print(f" Total de registros originais: {len(df_acidentes):,}")
    
    # Remove duplicatas baseado no id_sinistro (mantém apenas a primeira ocorrência)
    df_acidentes = df_acidentes.drop_duplicates(subset=['id_sinistro'], keep='first').copy()
    print(f" Registros após remoção de duplicatas: {len(df_acidentes):,}")
    
    # Verifica coordenadas antes da conversão
    print(f"\n🔍 Verificação de coordenadas:")
    print(f"   Latitude - valores únicos: {df_acidentes['latitude'].nunique()}")
    print(f"   Longitude - valores únicos: {df_acidentes['longitude'].nunique()}")
    print(f"   Latitude - valores nulos: {df_acidentes['latitude'].isna().sum()}")
    print(f"   Longitude - valores nulos: {df_acidentes['longitude'].isna().sum()}")
    
    # Mostra alguns exemplos de coordenadas
    print(f"\n🔍 Exemplos de coordenadas (primeiras 5 linhas):")
    print(df_acidentes[['latitude', 'longitude']].head())
    
    # Converte coordenadas para float, tratando vírgulas como separador decimal
    try:
        df_acidentes['latitude'] = df_acidentes['latitude'].astype(str).str.replace(',', '.').astype(float)
        df_acidentes['longitude'] = df_acidentes['longitude'].astype(str).str.replace(',', '.').astype(float)
        print(f"\n✅ Conversão de coordenadas realizada com sucesso")
    except Exception as e:
        print(f"\n❌ Erro na conversão de coordenadas: {e}")
        return None
    
    # Remove linhas com coordenadas inválidas
    antes_dropna = len(df_acidentes)
    df_acidentes = df_acidentes.dropna(subset=['latitude', 'longitude']).copy()
    depois_dropna = len(df_acidentes)
    print(f"📊 Registros com coordenadas válidas: {depois_dropna:,} (removidos: {antes_dropna - depois_dropna})")
    
    # Verifica se há coordenadas fora dos limites esperados
    print(f"\n🔍 Verificação de limites:")
    print(f"   Latitude min: {df_acidentes['latitude'].min():.6f}")
    print(f"   Latitude max: {df_acidentes['latitude'].max():.6f}")
    print(f"   Longitude min: {df_acidentes['longitude'].min():.6f}")
    print(f"   Longitude max: {df_acidentes['longitude'].max():.6f}")
    
    # Filtra coordenadas dentro dos limites de São Paulo (aproximadamente)
    antes_filtro = len(df_acidentes)
    df_acidentes = df_acidentes[
        (df_acidentes['latitude'] >= -24.0) & (df_acidentes['latitude'] <= -23.0) &
        (df_acidentes['longitude'] >= -47.0) & (df_acidentes['longitude'] <= -46.0)
    ].copy()
    depois_filtro = len(df_acidentes)
    print(f"📊 Registros dentro dos limites de São Paulo: {depois_filtro:,} (removidos: {antes_filtro - depois_filtro})")
    
    return df_acidentes

def criar_geodataframe_acidentes(df_acidentes):
    """Cria GeoDataFrame com os pontos dos acidentes"""
    
    geometry = [Point(xy) for xy in zip(df_acidentes['longitude'], df_acidentes['latitude'])]
    gdf_acidentes = gpd.GeoDataFrame(df_acidentes, geometry=geometry, crs='EPSG:4326')
    
    return gdf_acidentes

def fazer_spatial_join(gdf_acidentes, gdf_regioes):
    """Faz o spatial join entre acidentes e regiões"""
    
    # Faz o join espacial
    gdf_joined = gpd.sjoin(
        gdf_acidentes, 
        gdf_regioes[['NOME', 'geometry']], 
        how='left', 
        predicate='within'
    )
    
    # Renomeia a coluna para melhor compreensão
    gdf_joined.rename(columns={'NOME': 'regiao'}, inplace=True)
    
    return gdf_joined

def calcular_taxa_por_habitante(regiao_counts, dados_populacao):
    """Calcula a taxa de acidentes por habitante para cada região"""
    
    # Cria DataFrame com os dados populacionais
    df_populacao = pd.DataFrame(list(dados_populacao.items()), columns=['regiao', 'populacao'])
    
    # Merge com os dados de acidentes
    df_analise = regiao_counts.merge(df_populacao, on='regiao', how='left')
    
    # Calcula taxa por 100.000 habitantes (padrão epidemiológico)
    df_analise['taxa_por_100k'] = (df_analise['quantidade'] / df_analise['populacao']) * 100000
    
    # Calcula taxa por 10.000 habitantes (para melhor visualização)
    df_analise['taxa_por_10k'] = (df_analise['quantidade'] / df_analise['populacao']) * 10000
    
    # Calcula porcentagem da população total
    populacao_total = df_analise['populacao'].sum()
    df_analise['percentual_populacao'] = (df_analise['populacao'] / populacao_total) * 100
    
    return df_analise

def gerar_grafico_taxa_por_habitante(df_analise):
    """Gera gráfico de barras com taxa de acidentes por habitante por região"""
    
    # Ordena por taxa (maior para menor)
    df_analise = df_analise.sort_values('taxa_por_10k', ascending=False)
    
    # Gráfico 1: Taxa por 10.000 habitantes
    plt.figure(figsize=(12, 8))
    
    # Cor azul para o primeiro gráfico
    cor_azul = '#3498DB'
    
    bars1 = plt.bar(df_analise['regiao'], df_analise['taxa_por_10k'], 
                    color=cor_azul, alpha=0.8)
    
    # Adiciona valores nas barras
    for bar in bars1:
        height = bar.get_height()
        idx = bars1.index(bar)
        taxa = df_analise.iloc[idx]['taxa_por_10k']
        quantidade = df_analise.iloc[idx]['quantidade']
        populacao = df_analise.iloc[idx]['populacao']
        
        # Texto com taxa e quantidade
        texto = f'{taxa:.1f} por 10k\n({quantidade:,} acidentes)'
        
        # Ajusta a posição do texto para não ultrapassar os limites
        y_pos = height + height*0.01
        plt.text(bar.get_x() + bar.get_width()/2., y_pos,
                texto, ha='center', va='bottom', fontweight='bold', fontsize=9)
    
    # Ajusta os limites do eixo Y para acomodar os textos
    y_max = df_analise['taxa_por_10k'].max()
    plt.ylim(0, y_max * 1.15)  # Aumenta 15% para acomodar os textos
    
    plt.title('Taxa de Acidentes por 10.000 Habitantes por Região - São Paulo', 
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Região', fontsize=12)
    plt.ylabel('Acidentes por 10.000 habitantes', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    
    # Adiciona informações no canto superior direito
    total_acidentes = df_analise['quantidade'].sum()
    total_populacao = df_analise['populacao'].sum()
    taxa_geral = (total_acidentes / total_populacao) * 10000
    
    # Caixa de informações
    info_text = f'Total de Acidentes: {total_acidentes:,}\nTotal de População: {total_populacao:,}\nTaxa Geral: {taxa_geral:.1f} por 10k'
    plt.figtext(0.95, 0.95, info_text, 
                fontsize=9, style='italic', ha='right', va='top',
                bbox=dict(boxstyle="round,pad=0.3", facecolor='lightblue', alpha=0.8))
    
    # Ajusta o layout para evitar que os textos ultrapassem os limites
    plt.subplots_adjust(top=0.85, bottom=0.15, left=0.1, right=0.9)
    plt.show()
    
    # Gráfico 2: Comparação população vs acidentes (percentual do total)
    plt.figure(figsize=(12, 8))
    
    x = range(len(df_analise))
    width = 0.35
    
    # Calcula percentual do total (não normalização)
    populacao_percent = (df_analise['populacao'] / df_analise['populacao'].sum()) * 100
    acidentes_percent = (df_analise['quantidade'] / df_analise['quantidade'].sum()) * 100
    
    # Cores conforme solicitado: azul para população, vermelho para acidentes
    cor_azul = '#3498DB'
    cor_vermelho = '#E74C3C'
    
    bars2_1 = plt.bar([i - width/2 for i in x], populacao_percent, width, 
                      label='População (% do total)', color=cor_azul, alpha=0.8)
    bars2_2 = plt.bar([i + width/2 for i in x], acidentes_percent, width, 
                      label='Acidentes (% do total)', color=cor_vermelho, alpha=0.8)
    
    plt.title('Comparação: População vs Acidentes (% do Total)', 
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Região', fontsize=12)
    plt.ylabel('Percentual do Total (%)', fontsize=12)
    plt.xticks(x, df_analise['regiao'], rotation=45, ha='right')
    plt.legend(fontsize=11)
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    
    # Adiciona valores nas barras do segundo gráfico
    for bar in bars2_1:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    for bar in bars2_2:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                f'{height:.1f}%', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # Ajusta os limites do eixo Y para acomodar os textos
    max_percent = max(populacao_percent.max(), acidentes_percent.max())
    plt.ylim(0, max_percent * 1.1)  # Aumenta 10% para acomodar os textos
    
    # Adiciona interpretação no canto inferior
    interpretacao = "Interpretação:\n• Acidentes > População = Risco Desproporcional\n• Acidentes < População = Risco Menor"
    plt.figtext(0.02, 0.02, interpretacao, 
                fontsize=8, style='italic', ha='left', va='bottom',
                bbox=dict(boxstyle="round,pad=0.3", facecolor='lightyellow', alpha=0.8))
    
    # Ajusta o layout para evitar que os textos ultrapassem os limites
    plt.subplots_adjust(top=0.85, bottom=0.2, left=0.1, right=0.9)
    plt.show()
    
    return df_analise

def exibir_estatisticas_proporcionais(df_analise):
    """Exibe estatísticas detalhadas com análise proporcional"""
    
    print("\n" + "="*80)
    print(" ESTATÍSTICAS DE ACIDENTES POR REGIÃO (ANÁLISE PROPORCIONAL) - SÃO PAULO")
    print("="*80)
    
    total_acidentes = df_analise['quantidade'].sum()
    total_populacao = df_analise['populacao'].sum()
    taxa_geral = (total_acidentes / total_populacao) * 10000
    
    print(f"\n🟢 Total geral:")
    print(f"   Acidentes: {total_acidentes:,}")
    print(f"   População: {total_populacao:,}")
    print(f"   Taxa geral: {taxa_geral:.1f} acidentes por 10.000 habitantes")
    
    print("\n🔹 Análise por região:")
    for idx, row in df_analise.iterrows():
        print(f"\n   {row['regiao']}:")
        print(f"     • Acidentes: {row['quantidade']:,}")
        print(f"     • População: {row['populacao']:,} ({row['percentual_populacao']:.1f}% do total)")
        print(f"     • Taxa: {row['taxa_por_10k']:.1f} acidentes por 10.000 habitantes")
        print(f"     • Taxa por 100k: {row['taxa_por_100k']:.1f} acidentes por 100.000 habitantes")
    
    # Região com maior taxa
    regiao_maior_taxa = df_analise.iloc[0]
    print(f"\n📈 Região com maior taxa: {regiao_maior_taxa['regiao']} ({regiao_maior_taxa['taxa_por_10k']:.1f} por 10k)")
    
    # Região com menor taxa
    regiao_menor_taxa = df_analise.iloc[-1]
    print(f"📉 Região com menor taxa: {regiao_menor_taxa['regiao']} ({regiao_menor_taxa['taxa_por_10k']:.1f} por 10k)")
    
    # Calcula diferença entre maior e menor taxa
    diferenca_taxa = regiao_maior_taxa['taxa_por_10k'] - regiao_menor_taxa['taxa_por_10k']
    print(f"\n📊 Diferença entre maior e menor taxa: {diferenca_taxa:.1f} acidentes por 10.000 habitantes")
    
    # Análise de risco relativo
    print(f"\n🔍 Análise de risco relativo (comparado com a taxa geral):")
    for idx, row in df_analise.iterrows():
        risco_relativo = row['taxa_por_10k'] / taxa_geral
        if risco_relativo > 1:
            print(f"   {row['regiao']}: {risco_relativo:.2f}x maior risco que a média")
        else:
            print(f"   {row['regiao']}: {risco_relativo:.2f}x menor risco que a média")
    
    print("="*80)
    
    # Adiciona explicação sobre a interpretação
    print(f"\n📊 INTERPRETAÇÃO DOS GRÁFICOS:")
    print(f"   • Gráfico 1: Taxa de acidentes por 10.000 habitantes")
    print(f"     - Mostra o risco real por habitante em cada região")
    print(f"     - Valores mais altos = maior risco per capita")
    print(f"   • Gráfico 2: Percentual do total")
    print(f"     - População: % da população total que vive na região")
    print(f"     - Acidentes: % dos acidentes totais que ocorrem na região")
    print(f"     - Se acidentes > população = região tem risco desproporcional")
    print(f"     - Se acidentes < população = região tem risco menor que esperado")
    print("="*80)

def main():
    """Função principal"""
    
    try:
        print("🚀 Iniciando análise proporcional de acidentes por região...")
        
        # 1. Carrega os dados
        print("📁 Carregando dados...")
        gdf_regioes, df_acidentes = carregar_dados()
        print(f"✅ Shapefile carregado: {len(gdf_regioes)} regiões")
        print(f"✅ Base de acidentes carregada: {len(df_acidentes)} registros")
        
        # 2. Obtém dados populacionais
        dados_populacao = obter_dados_populacao()
        
        # 3. Processa coordenadas
        print("📍 Processando coordenadas...")
        df_acidentes = processar_coordenadas(df_acidentes)
        if df_acidentes is None:
            return
        print(f"✅ Coordenadas válidas: {len(df_acidentes)} registros")
        
        # 4. Cria GeoDataFrame dos acidentes
        print("🗺️ Criando GeoDataFrame dos acidentes...")
        gdf_acidentes = criar_geodataframe_acidentes(df_acidentes)
        
        # 5. Faz spatial join
        print("🔗 Fazendo spatial join...")
        gdf_joined = fazer_spatial_join(gdf_acidentes, gdf_regioes)
        
        # 6. Conta acidentes por região
        regiao_counts = gdf_joined['regiao'].value_counts().reset_index()
        regiao_counts.columns = ['regiao', 'quantidade']
        
        # 7. Calcula taxa por habitante
        print("📊 Calculando taxa por habitante...")
        df_analise = calcular_taxa_por_habitante(regiao_counts, dados_populacao)
        
        # 8. Gera gráfico proporcional
        print("📈 Gerando gráfico proporcional...")
        df_analise = gerar_grafico_taxa_por_habitante(df_analise)
        
        # 9. Exibe estatísticas proporcionais
        exibir_estatisticas_proporcionais(df_analise)
        
        print("\n✅ Análise proporcional por região concluída com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro durante a execução: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
