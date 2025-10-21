"""
Análise de Acidentes por Região - São Paulo
Gera gráfico de barras com distribuição espacial dos acidentes por região administrativa
"""

import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from shapely.geometry import Point

# Configuração para exibir gráficos em português
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

def carregar_dados():
    """Carrega o shapefile das regiões e a base de acidentes"""
    
    # Carrega o shapefile das regiões de São Paulo
    shapefile_path = 'SIRGAS_REGIAO5.shp'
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
    
    # Carrega a base de acidentes
    df_acidentes = pd.read_csv('base_motocicleta_filtrada (5).csv', sep=';')
    
    return gdf_regioes, df_acidentes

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

def gerar_grafico_barras(gdf_joined):
    """Gera gráfico de barras com quantidade de acidentes por região"""
    
    # Conta acidentes por região
    regiao_counts = gdf_joined['regiao'].value_counts().reset_index()
    regiao_counts.columns = ['regiao', 'quantidade']
    
    # Ordena por quantidade (maior para menor)
    regiao_counts = regiao_counts.sort_values('quantidade', ascending=False)
    
    # Calcula porcentagens
    total_acidentes = regiao_counts['quantidade'].sum()
    regiao_counts['porcentagem'] = (regiao_counts['quantidade'] / total_acidentes) * 100
    
    # Cria o gráfico
    plt.figure(figsize=(12, 8))
    
    # Uma cor só para todas as barras
    cor_unica = '#2E86AB'  # Azul moderno
    
    bars = plt.bar(regiao_counts['regiao'], regiao_counts['quantidade'], 
                   color=cor_unica, alpha=0.8)
    
    # Adiciona valores e porcentagens nas barras
    for bar in bars:
        height = bar.get_height()
        idx = bars.index(bar)
        quantidade = regiao_counts.iloc[idx]['quantidade']
        porcentagem = regiao_counts.iloc[idx]['porcentagem']
        
        # Texto com quantidade e porcentagem ao lado
        texto = f'{int(quantidade):,} ({int(porcentagem)}%)'
        
        plt.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                texto, ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.title('Quantidade de Acidentes por Região - São Paulo', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('')
    plt.ylabel('')
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    
    # Adiciona total no canto superior direito
    plt.figtext(0.95, 0.95, f'Total de Acidentes: {total_acidentes:,}', 
                fontsize=10, style='italic', ha='right', va='top')
    
    plt.tight_layout()
    plt.show()
    
    return regiao_counts

def exibir_estatisticas(regiao_counts):
    """Exibe estatísticas detalhadas"""
    
    print("\n" + "="*60)
    print(" ESTATÍSTICAS DE ACIDENTES POR REGIÃO - SÃO PAULO")
    print("="*60)
    
    total_acidentes = regiao_counts['quantidade'].sum()
    print(f"\n🟢 Total geral de acidentes únicos: {total_acidentes:,}")
    
    print("\n🔹 Acidentes por região:")
    for idx, row in regiao_counts.iterrows():
        percentual = (row['quantidade'] / total_acidentes) * 100
        print(f"   {row['regiao']}: {row['quantidade']:,} ({percentual:.1f}%)")
    
    # Região com mais acidentes
    regiao_mais_acidentes = regiao_counts.iloc[0]
    print(f"\n Região com mais acidentes: {regiao_mais_acidentes['regiao']} ({regiao_mais_acidentes['quantidade']:,})")
    
    # Região com menos acidentes
    regiao_menos_acidentes = regiao_counts.iloc[-1]
    print(f"🟢 Região com menos acidentes: {regiao_menos_acidentes['regiao']} ({regiao_menos_acidentes['quantidade']:,})")
    
    # Calcula diferença entre maior e menor
    diferenca = regiao_mais_acidentes['quantidade'] - regiao_menos_acidentes['quantidade']
    print(f"\n📈 Diferença entre maior e menor: {diferenca:,} acidentes")
    
    print("="*60)

def main():
    """Função principal"""
    
    try:
        print("🚀 Iniciando análise de acidentes por região...")
        
        # 1. Carrega os dados
        print("📁 Carregando dados...")
        gdf_regioes, df_acidentes = carregar_dados()
        print(f"✅ Shapefile carregado: {len(gdf_regioes)} regiões")
        print(f"✅ Base de acidentes carregada: {len(df_acidentes)} registros")
        
        # 2. Processa coordenadas
        print("📍 Processando coordenadas...")
        df_acidentes = processar_coordenadas(df_acidentes)
        if df_acidentes is None:
            return
        print(f"✅ Coordenadas válidas: {len(df_acidentes)} registros")
        
        # 3. Cria GeoDataFrame dos acidentes
        print("🗺️ Criando GeoDataFrame dos acidentes...")
        gdf_acidentes = criar_geodataframe_acidentes(df_acidentes)
        
        # 4. Faz spatial join
        print("🔗 Fazendo spatial join...")
        gdf_joined = fazer_spatial_join(gdf_acidentes, gdf_regioes)
        
        # 5. Gera gráfico de barras por região
        print(" Gerando gráfico de barras por região...")
        regiao_counts = gerar_grafico_barras(gdf_joined)
        
        # 6. Exibe estatísticas
        exibir_estatisticas(regiao_counts)
        
        print("\n�� Análise por região concluída com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro durante a execução: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()