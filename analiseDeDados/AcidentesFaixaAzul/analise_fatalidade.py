"""
Análise de Fatalidade das Faixas Azuis
======================================
Script para analisar especificamente os acidentes fatais (gravidade_fatal) 
antes e depois da implementação das faixas azuis
"""

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
import os
import warnings
warnings.filterwarnings('ignore')

# Configurar backend interativo para visualização
plt.switch_backend('TkAgg')

class AnaliseFatalidade:
    def __init__(self):
        """Inicializa a análise de fatalidade"""
        self.base_dir = "analiseDeDados"
        self.dados_faixas_dir = "data/processed"
        self.shapefile_dir = "shapefiles/faixas_existentes"
        self.acidentes_file = "analiseDeDados/base_motocicleta_filtrada (5).csv"
        
        # Períodos de análise (em dias)
        self.periodo_antes = 365  # 1 ano antes
        self.periodo_depois = 365  # 1 ano depois
        self.raio_analise = 10  # 10 metros de raio
        
        # Dados carregados
        self.dados_faixas = None
        self.shapefile_faixas = None
        self.dados_acidentes = None
        self.resultados_analise = None
        self.contador_faixas = 0
        
        print("🚨 ANÁLISE DE FATALIDADE DAS FAIXAS AZUIS")
        print("="*50)
        print(f"📊 Período de análise: {self.periodo_antes} dias antes e {self.periodo_depois} dias depois")
        print(f"📍 Raio de análise: {self.raio_analise} metros")
        print(f"🎯 Foco: Mortes em acidentes (soma gravidade_fatal)")
        print("="*50)
    
    def carregar_dados(self):
        """Carrega todos os dados necessários"""
        print("📁 Carregando dados...")
        
        # Carregar dados das faixas
        self._carregar_dados_faixas()
        
        # Carregar shapefile das faixas
        self._carregar_shapefile_faixas()
        
        # Carregar dados de acidentes
        self._carregar_dados_acidentes()
        
        print("✅ Dados carregados com sucesso!")
    
    def _carregar_dados_faixas(self):
        """Carrega dados das faixas azuis"""
        print("   📋 Carregando dados das faixas...")
        
        # Carregar dados dos dois sentidos
        df_sentido1 = pd.read_csv(f"{self.dados_faixas_dir}/dados_rotas_sentido_1.csv")
        df_sentido2 = pd.read_csv(f"{self.dados_faixas_dir}/dados_rotas_sentido_2.csv")
        
        # Adicionar coluna de sentido
        df_sentido1['sentido'] = 'Sentido 1'
        df_sentido2['sentido'] = 'Sentido 2'
        
        # Concatenar dados
        self.dados_faixas = pd.concat([df_sentido1, df_sentido2], ignore_index=True)
        
        print(f"      ✅ {len(self.dados_faixas)} faixas carregadas")
    
    def _carregar_shapefile_faixas(self):
        """Carrega shapefile das faixas azuis"""
        print("   🗺️ Carregando shapefile das faixas...")
        
        try:
            self.shapefile_faixas = gpd.read_file(f"{self.shapefile_dir}/faixas_existentes.shp")
            # Reprojetar para WGS84
            self.shapefile_faixas = self.shapefile_faixas.to_crs('EPSG:4326')
            
            # Padronizar nome da coluna de data
            if 'Data de Im' in self.shapefile_faixas.columns:
                self.shapefile_faixas = self.shapefile_faixas.rename(columns={'Data de Im': 'Data de Implementação'})
            
            print(f"      ✅ {len(self.shapefile_faixas)} geometrias carregadas")
        except Exception as e:
            print(f"      ⚠️ Erro ao carregar shapefile: {e}")
            self.shapefile_faixas = None
    
    def _carregar_dados_acidentes(self):
        """Carrega dados de acidentes"""
        print("   🚨 Carregando dados de acidentes...")
        
        self.dados_acidentes = pd.read_csv(self.acidentes_file, sep=';')
        
        # Processar coordenadas
        self._processar_coordenadas_acidentes()
        
        print(f"      ✅ {len(self.dados_acidentes)} acidentes carregados")
    
    def _processar_coordenadas_acidentes(self):
        """Processa coordenadas dos acidentes"""
        print("      🔧 Processando coordenadas...")
        
        # Converter coordenadas para float
        self.dados_acidentes['latitude'] = pd.to_numeric(self.dados_acidentes['latitude'], errors='coerce')
        self.dados_acidentes['longitude'] = pd.to_numeric(self.dados_acidentes['longitude'], errors='coerce')
        
        # Filtrar coordenadas válidas
        coord_validas = (
            (self.dados_acidentes['latitude'].notna()) & 
            (self.dados_acidentes['longitude'].notna()) &
            (self.dados_acidentes['latitude'] != 0) & 
            (self.dados_acidentes['longitude'] != 0)
        )
        
        self.dados_acidentes = self.dados_acidentes[coord_validas].copy()
        
        # Converter data
        self.dados_acidentes['data_sinistro'] = pd.to_datetime(self.dados_acidentes['data_sinistro'], errors='coerce')
        
        # Processar gravidade_fatal (converter vírgula para ponto e depois para numérico)
        self.dados_acidentes['gravidade_fatal'] = self.dados_acidentes['gravidade_fatal'].astype(str).str.replace(',', '.')
        self.dados_acidentes['gravidade_fatal'] = pd.to_numeric(self.dados_acidentes['gravidade_fatal'], errors='coerce')
        
        print(f"         ✅ {len(self.dados_acidentes)} acidentes com coordenadas válidas")
    
    def processar_dados_faixas(self):
        """Processa dados das faixas para análise consolidada"""
        print("🔧 Processando dados das faixas...")
        
        # Converter data de implementação
        self.dados_faixas['Data de Implementação'] = pd.to_datetime(
            self.dados_faixas['Data de Implementação'], errors='coerce'
        )
        
        # Agrupar por nome principal para análise consolidada
        self.dados_faixas['nome_unico'] = self.dados_faixas['Principal'] + ' (' + self.dados_faixas['sentido'] + ')'
        
        print(f"   ✅ {len(self.dados_faixas)} faixas processadas")
    
    def analisar_fatalidade(self):
        """Analisa a efetividade das faixas em relação aos acidentes fatais"""
        print("🚨 Iniciando análise de fatalidade...")
        
        # Processar dados das faixas
        self.processar_dados_faixas()
        
        # Agrupar faixas por nome principal
        faixas_agrupadas = self.dados_faixas.groupby('Principal')
        
        resultados = []
        self.contador_faixas = 0
        
        total_grupos = len(faixas_agrupadas)
        for i, (nome_principal, grupo_faixas) in enumerate(faixas_agrupadas, 1):
            print(f"   🔍 Analisando ({i}/{total_grupos}): {nome_principal}")
            
            # Calcular data média de implementação
            data_implementacao_media = grupo_faixas['Data de Implementação'].mean()
            
            if pd.isna(data_implementacao_media):
                print(f"      ⚠️ Data de implementação não disponível")
                continue
            
            # Consolidar geometrias
            geometrias = []
            for _, faixa in grupo_faixas.iterrows():
                geometria = self._obter_geometria_faixa(faixa)
                if geometria:
                    geometrias.append(geometria)
            
            if not geometrias:
                print(f"      ⚠️ Nenhuma geometria válida encontrada")
                continue
            
            # Unir geometrias
            geometria_consolidada = unary_union(geometrias)
            
            # Analisar acidentes fatais
            resultado = self._analisar_acidentes_fatais_periodo(
                geometria_consolidada, 
                data_implementacao_media,
                nome_principal
            )
            
            if resultado:
                resultados.append(resultado)
                self.contador_faixas += 1
        
        self.resultados_analise = pd.DataFrame(resultados)
        print(f"✅ Análise concluída: {len(self.resultados_analise)} faixas analisadas")
    
    def _obter_geometria_faixa(self, faixa):
        """Obtém geometria da faixa"""
        # Tentar obter do shapefile primeiro
        if self.shapefile_faixas is not None:
            # Buscar por nome similar no shapefile
            nome_faixa = faixa['Principal']
            geometrias_shapefile = self.shapefile_faixas[
                self.shapefile_faixas['Principal'].str.contains(nome_faixa, case=False, na=False)
            ]
            
            if len(geometrias_shapefile) > 0:
                return geometrias_shapefile.geometry.iloc[0]
        
        # Se não encontrar no shapefile, criar buffer a partir das coordenadas
        # Usar coordenadas de origem como referência
        if pd.notna(faixa['Origem Latitude']) and pd.notna(faixa['Origem Longitude']):
            ponto = Point(faixa['Origem Longitude'], faixa['Origem Latitude'])
            return ponto.buffer(self.raio_analise / 111000)  # Conversão aproximada para graus
        
        return None
    
    def _analisar_acidentes_fatais_periodo(self, geometria, data_implementacao, nome_principal):
        """Analisa acidentes fatais antes e depois da implementação"""
        
        # Definir períodos
        data_inicio_antes = data_implementacao - pd.Timedelta(days=self.periodo_antes)
        data_fim_antes = data_implementacao
        data_inicio_depois = data_implementacao
        data_fim_depois = data_implementacao + pd.Timedelta(days=self.periodo_depois)
        
        # Filtrar acidentes por período primeiro (mais eficiente)
        acidentes_periodo = self.dados_acidentes[
            (self.dados_acidentes['data_sinistro'] >= data_inicio_antes) &
            (self.dados_acidentes['data_sinistro'] <= data_fim_depois)
        ].copy()
        
        if len(acidentes_periodo) == 0:
            return None
        
        # Criar buffer da geometria uma única vez
        buffer_raio = self.raio_analise / 111000  # Conversão para graus
        geometria_buffer = geometria.buffer(buffer_raio)
        
        # Filtrar acidentes dentro do raio usando GeoPandas (mais eficiente)
        try:
            # Criar GeoDataFrame dos acidentes
            gdf_acidentes = gpd.GeoDataFrame(
                acidentes_periodo,
                geometry=[Point(row['longitude'], row['latitude']) for _, row in acidentes_periodo.iterrows()],
                crs='EPSG:4326'
            )
            
            # Filtrar acidentes dentro do buffer
            acidentes_proximos = gdf_acidentes[gdf_acidentes.geometry.within(geometria_buffer)]
            
            if len(acidentes_proximos) == 0:
                print(f"      📝 Nenhum acidente próximo encontrado - incluindo como 'Sem alteração'")
                # Retornar resultado com zeros para faixas sem acidentes próximos
                return {
                    'id_faixa': self.contador_faixas + 1,
                    'nome_principal': nome_principal,
                    'data_implementacao_media': data_implementacao,
                    'acidentes_fatais_antes': 0,
                    'acidentes_fatais_depois': 0,
                    'variacao_absoluta_fatais': 0,
                    'variacao_percentual_fatais': 0,
                    'efetividade_fatais': 'Sem alteração',
                    'total_acidentes_antes': 0,
                    'total_acidentes_depois': 0,
                    'observacao': 'Nenhum acidente próximo (raio 10m)'
                }
                
        except Exception as e:
            print(f"      ⚠️ Erro na análise espacial: {e}")
            return None
        
        # Separar períodos
        acidentes_antes = acidentes_proximos[
            (acidentes_proximos['data_sinistro'] >= data_inicio_antes) &
            (acidentes_proximos['data_sinistro'] < data_fim_antes)
        ]
        
        acidentes_depois = acidentes_proximos[
            (acidentes_proximos['data_sinistro'] >= data_inicio_depois) &
            (acidentes_proximos['data_sinistro'] <= data_fim_depois)
        ]
        
        # Contar mortes (somar gravidade_fatal de sinistros únicos)
        acidentes_fatais_antes = 0
        acidentes_fatais_depois = 0
        
        if len(acidentes_antes) > 0:
            # Pegar apenas um registro por sinistro (evitar duplicatas)
            sinistros_unicos_antes = acidentes_antes.groupby('id_sinistro').first().reset_index()
            # Converter gravidade_fatal para numérico e somar
            gravidade_numerica = pd.to_numeric(sinistros_unicos_antes['gravidade_fatal'].astype(str).str.replace(',', '.'), errors='coerce')
            acidentes_fatais_antes = gravidade_numerica.sum()
            if pd.isna(acidentes_fatais_antes):
                acidentes_fatais_antes = 0
        
        if len(acidentes_depois) > 0:
            # Pegar apenas um registro por sinistro (evitar duplicatas)
            sinistros_unicos_depois = acidentes_depois.groupby('id_sinistro').first().reset_index()
            # Converter gravidade_fatal para numérico e somar
            gravidade_numerica = pd.to_numeric(sinistros_unicos_depois['gravidade_fatal'].astype(str).str.replace(',', '.'), errors='coerce')
            acidentes_fatais_depois = gravidade_numerica.sum()
            if pd.isna(acidentes_fatais_depois):
                acidentes_fatais_depois = 0
        
        # Calcular variações
        variacao_absoluta = acidentes_fatais_depois - acidentes_fatais_antes
        variacao_percentual = (variacao_absoluta / acidentes_fatais_antes * 100) if acidentes_fatais_antes > 0 else 0
        
        # Determinar efetividade
        if variacao_absoluta < 0:
            efetividade = "Redução"
        elif variacao_absoluta > 0:
            efetividade = "Aumento"
        else:
            efetividade = "Sem alteração"
        
        return {
            'id_faixa': self.contador_faixas + 1,
            'nome_principal': nome_principal,
            'data_implementacao_media': data_implementacao,
            'acidentes_fatais_antes': acidentes_fatais_antes,
            'acidentes_fatais_depois': acidentes_fatais_depois,
            'variacao_absoluta_fatais': variacao_absoluta,
            'variacao_percentual_fatais': variacao_percentual,
            'efetividade_fatais': efetividade,
            'total_acidentes_antes': len(acidentes_antes),
            'total_acidentes_depois': len(acidentes_depois),
            'observacao': f'Acidentes próximos: {len(acidentes_proximos)} (raio {self.raio_analise}m)'
        }
    
    def gerar_relatorio(self):
        """Gera relatório da análise de fatalidade"""
        if self.resultados_analise is None or len(self.resultados_analise) == 0:
            print("❌ Nenhum resultado disponível para relatório")
            return
        
        print("\n🚨 RELATÓRIO DE ANÁLISE DE FATALIDADE")
        print("="*60)
        
        # Estatísticas gerais
        total_faixas = len(self.resultados_analise)
        faixas_com_reducao = len(self.resultados_analise[self.resultados_analise['efetividade_fatais'] == 'Redução'])
        faixas_com_aumento = len(self.resultados_analise[self.resultados_analise['efetividade_fatais'] == 'Aumento'])
        faixas_sem_alteracao = len(self.resultados_analise[self.resultados_analise['efetividade_fatais'] == 'Sem alteração'])
        
        # Contar faixas sem acidentes próximos
        faixas_sem_acidentes_proximos = len(self.resultados_analise[
            self.resultados_analise['observacao'].str.contains('Nenhum acidente próximo', na=False)
        ])
        
        print(f"📊 RESUMO GERAL:")
        print(f"   • Total de faixas analisadas: {total_faixas}")
        print(f"   • Faixas com redução de acidentes fatais: {faixas_com_reducao}")
        print(f"   • Faixas com aumento de acidentes fatais: {faixas_com_aumento}")
        print(f"   • Faixas sem alteração: {faixas_sem_alteracao}")
        print(f"   • Faixas sem acidentes próximos (raio {self.raio_analise}m): {faixas_sem_acidentes_proximos}")
        
        # Estatísticas de acidentes fatais
        total_fatais_antes = self.resultados_analise['acidentes_fatais_antes'].sum()
        total_fatais_depois = self.resultados_analise['acidentes_fatais_depois'].sum()
        variacao_total = total_fatais_depois - total_fatais_antes
        variacao_percentual_total = (variacao_total / total_fatais_antes * 100) if total_fatais_antes > 0 else 0
        
        print(f"\n🚨 MORTES EM ACIDENTES:")
        print(f"   • Total antes da implementação: {total_fatais_antes}")
        print(f"   • Total depois da implementação: {total_fatais_depois}")
        print(f"   • Variação absoluta: {int(variacao_total):+d}")
        print(f"   • Variação percentual: {variacao_percentual_total:+.1f}%")
        
        # Top 5 reduções (com filtro robusto)
        print(f"\n📈 TOP 5 MAIORES REDUÇÕES DE ACIDENTES FATAIS:")
        reducoes = self.resultados_analise[
            (self.resultados_analise['efetividade_fatais'] == 'Redução') &
            (self.resultados_analise['acidentes_fatais_antes'] >= 1)  # Mínimo 1 acidente fatal antes
        ].nsmallest(5, 'variacao_absoluta_fatais')
        
        for i, (_, faixa) in enumerate(reducoes.iterrows(), 1):
            print(f"   {i}. {faixa['nome_principal']}")
            print(f"      Antes: {int(faixa['acidentes_fatais_antes'])} | Depois: {int(faixa['acidentes_fatais_depois'])} | Variação: {int(faixa['variacao_absoluta_fatais']):+d}")
        
        # Top 5 aumentos (com filtro robusto)
        print(f"\n📉 TOP 5 MAIORES AUMENTOS DE ACIDENTES FATAIS:")
        aumentos = self.resultados_analise[
            (self.resultados_analise['efetividade_fatais'] == 'Aumento') &
            (self.resultados_analise['acidentes_fatais_antes'] >= 0)  # Mínimo 0 acidente fatal antes
        ].nlargest(5, 'variacao_absoluta_fatais')
        
        for i, (_, faixa) in enumerate(aumentos.iterrows(), 1):
            print(f"   {i}. {faixa['nome_principal']}")
            print(f"      Antes: {int(faixa['acidentes_fatais_antes'])} | Depois: {int(faixa['acidentes_fatais_depois'])} | Variação: {int(faixa['variacao_absoluta_fatais']):+d}")
        
        # Listar faixas sem acidentes próximos
        if faixas_sem_acidentes_proximos > 0:
            print(f"\n📝 FAIXAS SEM ACIDENTES PRÓXIMOS (raio {self.raio_analise}m):")
            faixas_sem_proximos = self.resultados_analise[
                self.resultados_analise['observacao'].str.contains('Nenhum acidente próximo', na=False)
            ]
            for i, (_, faixa) in enumerate(faixas_sem_proximos.iterrows(), 1):
                print(f"   {i}. {faixa['nome_principal']}")
                print(f"      Observação: {faixa['observacao']}")
        
        print("="*60)
    
    def gerar_graficos(self):
        """Gera gráficos da análise de fatalidade"""
        if self.resultados_analise is None or len(self.resultados_analise) == 0:
            print("❌ Nenhum resultado disponível para gráficos")
            return
        
        print("📊 Gerando gráficos de fatalidade...")
        
        # Gerar gráficos individuais
        self._gerar_grafico_distribuicao_fatalidade()
        self._gerar_grafico_variacao_percentual_fatais()
        self._gerar_grafico_top5_reducao_fatais()
        self._gerar_grafico_top5_aumento_fatais()
        
        print("✅ Gráficos gerados com sucesso!")
    
    def _gerar_grafico_distribuicao_fatalidade(self):
        """Gera gráfico de distribuição da efetividade em acidentes fatais"""
        plt.figure(figsize=(10, 6))
        
        # Contar efetividade
        contagem = self.resultados_analise['efetividade_fatais'].value_counts()
        
        # Definir cores
        cores = {'Redução': '#2E8B57', 'Aumento': '#DC143C', 'Sem alteração': '#FFD700'}
        valores = [contagem.get(cat, 0) for cat in cores.keys()]
        labels = list(cores.keys())
        
        # Criar gráfico
        bars = plt.bar(labels, valores, color=[cores[cat] for cat in labels])
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, valores):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                    str(valor), ha='center', va='bottom', fontweight='bold')
        
        plt.title('Distribuição da Efetividade das Faixas Azuis\n(Acidentes Fatais)', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Efetividade', fontsize=12)
        plt.ylabel('Número de Faixas', fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        # Ajustar layout e mostrar
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_variacao_percentual_fatais(self):
        """Gera gráfico de variação percentual de acidentes fatais por faixa"""
        plt.figure(figsize=(18, 12))
        
        # Preparar dados - garantir que todas as faixas sejam incluídas
        df_ordenado = self.resultados_analise.sort_values('variacao_percentual_fatais', ascending=True).copy()
        
        print(f"   📊 Gerando gráfico com {len(df_ordenado)} faixas")
        
        # Simplificar nomes das faixas
        nomes_simplificados = []
        for nome in df_ordenado['nome_principal']:
            nome_simplificado = nome.split(' (')[0]  # Remove parte do sentido
            nomes_simplificados.append(nome_simplificado)
        
        # Definir cores baseadas na efetividade (cores mais vibrantes)
        cores = []
        for efetividade in df_ordenado['efetividade_fatais']:
            if efetividade == 'Redução':
                cores.append('#228B22')  # Verde mais vibrante
            elif efetividade == 'Aumento':
                cores.append('#FF0000')  # Vermelho mais vibrante
            else:
                cores.append('#FFA500')  # Laranja para sem alteração
        
        # Criar gráfico com bordas para destacar
        y_positions = range(len(df_ordenado))
        bars = plt.barh(y_positions, df_ordenado['variacao_percentual_fatais'], 
                       color=cores, edgecolor='black', linewidth=0.5, height=0.8)
        
        # Configurar eixo Y com todas as faixas
        plt.yticks(y_positions, nomes_simplificados, fontsize=9)
        
        # Adicionar valores nas barras com melhor posicionamento
        for i, (bar, valor) in enumerate(zip(bars, df_ordenado['variacao_percentual_fatais'])):
            if not pd.isna(valor):
                # Para valores zero, mostrar dentro da barra
                if valor == 0:
                    plt.text(0, bar.get_y() + bar.get_height()/2,
                            '0%', ha='center', va='center', fontweight='bold', 
                            color='black', fontsize=8)
                # Para valores pequenos, mostrar dentro da barra
                elif abs(valor) < 20:
                    plt.text(bar.get_width()/2, bar.get_y() + bar.get_height()/2,
                            f'{valor:.0f}%', ha='center', va='center', fontweight='bold', 
                            color='white', fontsize=8)
                else:
                    plt.text(bar.get_width() + (3 if valor >= 0 else -3), bar.get_y() + bar.get_height()/2,
                            f'{valor:.0f}%', ha='left' if valor >= 0 else 'right', va='center', 
                            fontweight='bold', fontsize=8)
        
        # Adicionar linha de referência mais destacada
        plt.axvline(x=0, color='black', linestyle='-', alpha=0.8, linewidth=2)
        
        # Configurar layout
        plt.title('Variação Percentual de Mortes em Acidentes por Faixa Azul\n' + 
                 '(Verde: Redução | Vermelho: Aumento | Laranja: Sem Alteração)', 
                 fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Variação Percentual (%)', fontsize=14, fontweight='bold')
        plt.ylabel('Faixas Azuis', fontsize=14, fontweight='bold')
        plt.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Criar legenda mais destacada
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#228B22', label='Redução (Verde)'),
            Patch(facecolor='#FF0000', label='Aumento (Vermelho)'),
            Patch(facecolor='#FFA500', label='Sem Alteração (Laranja)')
        ]
        plt.legend(handles=legend_elements, loc='upper right', fontsize=12, 
                  frameon=True, fancybox=True, shadow=True)
        
        # Adicionar informações estatísticas no gráfico
        total_faixas = len(df_ordenado)
        reducoes = len(df_ordenado[df_ordenado['efetividade_fatais'] == 'Redução'])
        aumentos = len(df_ordenado[df_ordenado['efetividade_fatais'] == 'Aumento'])
        sem_alteracao = len(df_ordenado[df_ordenado['efetividade_fatais'] == 'Sem alteração'])
        
        # Adicionar texto informativo
        info_text = f'Total: {total_faixas} faixas | Reduções: {reducoes} | Aumentos: {aumentos} | Sem alteração: {sem_alteracao}'
        plt.figtext(0.5, 0.02, info_text, ha='center', fontsize=10, 
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray", alpha=0.7))
        
        # Ajustar layout e mostrar
        plt.tight_layout()
        plt.subplots_adjust(bottom=0.1, left=0.15)
        plt.show()
    
    def _gerar_grafico_top5_reducao_fatais(self):
        """Gera gráfico das top 5 reduções de acidentes fatais"""
        plt.figure(figsize=(12, 8))
        
        # Filtrar reduções com mínimo de acidentes fatais antes
        reducoes = self.resultados_analise[
            (self.resultados_analise['efetividade_fatais'] == 'Redução') &
            (self.resultados_analise['acidentes_fatais_antes'] >= 1)
        ].nsmallest(5, 'variacao_absoluta_fatais')
        
        if len(reducoes) == 0:
            plt.text(0.5, 0.5, 'Nenhuma redução significativa encontrada', 
                    ha='center', va='center', transform=plt.gca().transAxes, fontsize=14)
            plt.title('Top 5 Maiores Reduções de Acidentes Fatais', fontsize=14, fontweight='bold')
            plt.show()
            return
        
        # Simplificar nomes
        nomes_simplificados = [nome.split(' (')[0] for nome in reducoes['nome_principal']]
        
        # Preparar dados
        antes = reducoes['acidentes_fatais_antes'].values
        depois = reducoes['acidentes_fatais_depois'].values
        
        # Criar gráfico
        x = np.arange(len(nomes_simplificados))
        width = 0.35
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes', color='#FF6B6B', alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois', color='#4ECDC4', alpha=0.8)
        
        # Adicionar valores nas barras
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2, height + 0.01,
                        f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        # Adicionar diferenças absolutas
        for i, (a, d) in enumerate(zip(antes, depois)):
            diferenca = d - a
            plt.text(i, max(a, d) + 0.1, f'{int(diferenca):+d}', 
                    ha='center', va='bottom', fontweight='bold', fontsize=12, color='red')
        
        plt.title('Top 5 Maiores Reduções de Acidentes Fatais', fontsize=14, fontweight='bold')
        plt.xlabel('Faixas Azuis', fontsize=12)
        plt.ylabel('Número de Acidentes Fatais', fontsize=12)
        plt.xticks(x, nomes_simplificados, rotation=45, ha='right')
        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        
        # Ajustar layout e mostrar
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_top5_aumento_fatais(self):
        """Gera gráfico das top 5 aumentos de acidentes fatais"""
        plt.figure(figsize=(12, 8))
        
        # Filtrar aumentos com mínimo de acidentes fatais antes
        aumentos = self.resultados_analise[
            (self.resultados_analise['efetividade_fatais'] == 'Aumento') &
            (self.resultados_analise['acidentes_fatais_antes'] >= 0)
        ].nlargest(5, 'variacao_absoluta_fatais')
        
        if len(aumentos) == 0:
            plt.text(0.5, 0.5, 'Nenhum aumento significativo encontrado', 
                    ha='center', va='center', transform=plt.gca().transAxes, fontsize=14)
            plt.title('Top 5 Maiores Aumentos de Acidentes Fatais', fontsize=14, fontweight='bold')
            plt.show()
            return
        
        # Simplificar nomes
        nomes_simplificados = [nome.split(' (')[0] for nome in aumentos['nome_principal']]
        
        # Preparar dados
        antes = aumentos['acidentes_fatais_antes'].values
        depois = aumentos['acidentes_fatais_depois'].values
        
        # Criar gráfico
        x = np.arange(len(nomes_simplificados))
        width = 0.35
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes', color='#FF6B6B', alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois', color='#4ECDC4', alpha=0.8)
        
        # Adicionar valores nas barras
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2, height + 0.01,
                        f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        
        # Adicionar diferenças absolutas
        for i, (a, d) in enumerate(zip(antes, depois)):
            diferenca = d - a
            plt.text(i, max(a, d) + 0.1, f'{int(diferenca):+d}', 
                    ha='center', va='bottom', fontweight='bold', fontsize=12, color='red')
        
        plt.title('Top 5 Maiores Aumentos de Acidentes Fatais', fontsize=14, fontweight='bold')
        plt.xlabel('Faixas Azuis', fontsize=12)
        plt.ylabel('Número de Acidentes Fatais', fontsize=12)
        plt.xticks(x, nomes_simplificados, rotation=45, ha='right')
        plt.legend()
        plt.grid(axis='y', alpha=0.3)
        
        # Ajustar layout e mostrar
        plt.tight_layout()
        plt.show()
    
    def salvar_resultados(self):
        """Salva resultados da análise"""
        if self.resultados_analise is None:
            print("❌ Nenhum resultado para salvar")
            return
        
        # Criar diretório se não existir
        os.makedirs("analiseDeDados/AcidentesFaixaAzul/resultados", exist_ok=True)
        
        # Salvar resultados
        arquivo_resultados = "analiseDeDados/AcidentesFaixaAzul/resultados/analise_fatalidade_resultados.csv"
        self.resultados_analise.to_csv(arquivo_resultados, index=False, encoding='utf-8-sig')
        
        print(f"💾 Resultados salvos em: {arquivo_resultados}")
    
    def executar_analise_completa(self):
        """Executa análise completa de """
        try:
            # Carregar dados
            self.carregar_dados()
            
            # Executar análise
            self.analisar_fatalidade()
            
            # Gerar relatório
            self.gerar_relatorio()
            
            # Gerar gráficos
            self.gerar_graficos()
            
            # Salvar resultados
            self.salvar_resultados()
            
            print("\n🎉 Análise de fatalidade concluída com sucesso!")
            
        except Exception as e:
            print(f"❌ Erro durante a análise: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    # Executar análise
    analise = AnaliseFatalidade()
    analise.executar_analise_completa()
