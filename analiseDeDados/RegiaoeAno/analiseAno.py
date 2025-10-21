"""
Análise de Acidentes por Ano - São Paulo
Gera gráfico de barras com evolução temporal dos acidentes
"""

import pandas as pd
import matplotlib.pyplot as plt
import os

# Configuração para exibir gráficos em português
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

def carregar_dados():
    """Carrega a base de acidentes"""
    
    # Tentar diferentes caminhos possíveis para o arquivo
    caminhos_possiveis = [
        'base_motocicleta_filtrada (5).csv',  # Mesmo diretório
        '../base_motocicleta_filtrada (5).csv',  # Diretório pai
        '../../analiseDeDados/base_motocicleta_filtrada (5).csv',  # Dois níveis acima
        'analiseDeDados/base_motocicleta_filtrada (5).csv',  # Caminho relativo
        'analiseDeDados/RegiaoeAno/base_motocicleta_filtrada (5).csv'  # Caminho completo
    ]
    
    for caminho in caminhos_possiveis:
        if os.path.exists(caminho):
            print(f"📁 Arquivo encontrado em: {caminho}")
            df_acidentes = pd.read_csv(caminho, delimiter=';', dtype=str, low_memory=False)
            return df_acidentes
    
    # Se nenhum caminho funcionar, mostrar erro detalhado
    print("❌ Arquivo não encontrado. Caminhos testados:")
    for caminho in caminhos_possiveis:
        print(f"   - {caminho}")
    raise FileNotFoundError("Arquivo 'base_motocicleta_filtrada (5).csv' não encontrado em nenhum dos caminhos testados")

def processar_coordenadas(df_acidentes):
    """Processa e valida as coordenadas dos acidentes"""
    
    print(f" Total de registros originais: {len(df_acidentes):,}")
    
    # Remove duplicatas baseado no id_sinistro (mantém apenas a primeira ocorrência)
    df_acidentes = df_acidentes.drop_duplicates(subset=['id_sinistro'], keep='first').copy()
    print(f" Registros após remoção de duplicatas: {len(df_acidentes):,}")
    
    # Converte coordenadas para float, tratando vírgulas como separador decimal
    df_acidentes['latitude'] = df_acidentes['latitude'].astype(str).str.replace(',', '.').astype(float)
    df_acidentes['longitude'] = df_acidentes['longitude'].astype(str).str.replace(',', '.').astype(float)
    
    # Remove linhas com coordenadas inválidas
    df_acidentes = df_acidentes.dropna(subset=['latitude', 'longitude']).copy()
    print(f"📊 Registros com coordenadas válidas: {len(df_acidentes):,}")
    
    # Filtra coordenadas dentro dos limites de São Paulo (aproximadamente)
    df_acidentes = df_acidentes[
        (df_acidentes['latitude'] >= -24.0) & (df_acidentes['latitude'] <= -23.0) &
        (df_acidentes['longitude'] >= -47.0) & (df_acidentes['longitude'] <= -46.0)
    ].copy()
    print(f"📊 Registros dentro dos limites de São Paulo: {len(df_acidentes):,}")
    
    return df_acidentes

def processar_ano(df_acidentes):
    """Processa a coluna de ano"""
    
    # Converte ano_sinistro para numérico
    df_acidentes['ano_sinistro'] = pd.to_numeric(df_acidentes['ano_sinistro'], errors='coerce')
    
    # Remove registros com ano inválido
    df_acidentes = df_acidentes.dropna(subset=['ano_sinistro']).copy()
    print(f"📊 Registros com ano válido: {len(df_acidentes):,}")
    
    # FILTRA APENAS DADOS A PARTIR DE 2019
    df_acidentes = df_acidentes[df_acidentes['ano_sinistro'] >= 2019].copy()
    print(f" Registros a partir de 2019: {len(df_acidentes):,}")
    
    return df_acidentes

def gerar_grafico_barras(df_acidentes):
    """Gera gráfico de barras com quantidade de acidentes por ano"""
    
    # Agrupa por ano e conta os registros
    acidentes_por_ano = df_acidentes['ano_sinistro'].value_counts().sort_index()
    
    # Converte para DataFrame
    acidentes_df = acidentes_por_ano.reset_index()
    acidentes_df.columns = ['ano', 'quantidade']
    
    # Adiciona asterisco ao ano de 2025
    acidentes_df['ano_label'] = acidentes_df['ano'].astype(str)
    acidentes_df.loc[acidentes_df['ano'] == 2025, 'ano_label'] += '*'
    
    # Cria o gráfico com altura reduzida
    plt.figure(figsize=(12, 6))
    
    # Uma cor só para todas as barras
    cor_unica = '#2E86AB'  # Azul moderno
    
    bars = plt.bar(acidentes_df['ano_label'], acidentes_df['quantidade'], 
                   color=cor_unica, alpha=0.8)
    
    # Adiciona valores nas barras
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{int(height):,}',
                ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.title('Quantidade de Acidentes por Ano - São Paulo (2019-2025)', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('')  
    plt.ylabel('')  
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', linestyle='--', alpha=0.3)
    
    # Calcula total de acidentes
    total_acidentes = acidentes_df['quantidade'].sum()
    
    # Adiciona total ABAIXO DO EIXO X (POSIÇÃO AJUSTADA)
    plt.figtext(0.5, 0.12, f'Total de Acidentes: {total_acidentes:,}', 
                fontsize=10, style='italic', ha='center', va='top',
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8, edgecolor='#2E86AB'))
    
    # Observação sobre 2025 (POSIÇÃO MUITO MAIS BAIXA para não sobrepor o eixo X)
    plt.figtext(0.5, 0.02, "* Dados de 2025 registrados apenas até maio", 
                wrap=True, horizontalalignment='center', fontsize=10, style='italic',
                bbox=dict(boxstyle="round,pad=0.3", facecolor='lightgray', alpha=0.7))
    
    # Ajusta o layout para dar espaço para as legendas
    plt.subplots_adjust(bottom=0.25)
    plt.show()
    
    return acidentes_df

def exibir_estatisticas(ano_counts):
    """Exibe estatísticas detalhadas por ano"""
    
    print("\n" + "="*60)
    print(" ESTATÍSTICAS DE ACIDENTES POR ANO - SÃO PAULO (2019-2025)")
    print("="*60)
    
    total_acidentes = ano_counts['quantidade'].sum()
    print(f"\n🟢 Total geral de acidentes únicos: {total_acidentes:,}")
    
    print("\n🔹 Acidentes por ano:")
    for idx, row in ano_counts.iterrows():
        percentual = (row['quantidade'] / total_acidentes) * 100
        print(f"   {row['ano_label']}: {row['quantidade']:,} ({percentual:.1f}%)")
    
    # Ano com mais acidentes
    ano_mais_acidentes = ano_counts.loc[ano_counts['quantidade'].idxmax()]
    print(f"\n🔥 Ano com mais acidentes: {ano_mais_acidentes['ano_label']} ({ano_mais_acidentes['quantidade']:,})")
    
    # Ano com menos acidentes
    ano_menos_acidentes = ano_counts.loc[ano_counts['quantidade'].idxmin()]
    print(f"🟢 Ano com menos acidentes: {ano_menos_acidentes['ano_label']} ({ano_menos_acidentes['quantidade']:,})")
    
    print("="*60)

def main():
    """Função principal"""
    
    try:
        print("🚀 Iniciando análise de acidentes por ano...")
        
        # 1. Carrega os dados
        print("📁 Carregando dados...")
        df_acidentes = carregar_dados()
        print(f"✅ Base de acidentes carregada: {len(df_acidentes)} registros")
        
        # 2. Processa coordenadas
        print("📍 Processando coordenadas...")
        df_acidentes = processar_coordenadas(df_acidentes)
        
        # 3. Processa ano
        print(" Processando ano...")
        df_acidentes = processar_ano(df_acidentes)
        
        # 4. Gera gráfico de barras por ano
        print(" Gerando gráfico de barras por ano...")
        ano_counts = gerar_grafico_barras(df_acidentes)
        
        # 5. Exibe estatísticas
        exibir_estatisticas(ano_counts)
        
        print("\n🎉 Análise por ano concluída com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro durante a execução: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()