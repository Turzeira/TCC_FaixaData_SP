"""
Análise Detalhada dos Tipos de Vítima V2 - Períodos Adaptativos
===============================================================

Esta versão aprimorada adapta automaticamente o período de análise para cada faixa,
maximizando o uso dos dados disponíveis e analisando TODOS os tipos de vítima por sinistro:

- Para faixas com dados suficientes: análise de 1 ano completo
- Para faixas com dados limitados: período máximo disponível de forma equilibrada
- Análise completa: considera todos os tipos de vítima envolvidos em cada sinistro
- Períodos adaptativos: igual ao analise_efetividade_faixas_azuis_V2
"""

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import seaborn as sns
import warnings
import os
warnings.filterwarnings('ignore')

# Configuração para exibir gráficos em português
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

class AnaliseTipoVitimaV2:
    """Classe para análise detalhada de tipos de vítima com períodos adaptativos"""
    
    def __init__(self):
        """Inicializa a análise com períodos adaptativos"""
        self.base_dir = "analiseDeDados/AcidentesFaixaAzul"
        self.dados_faixas_dir = f"{self.base_dir}/Dados-Faixa-Azul"
        self.shapefile_dir = f"{self.base_dir}/ShapeFile-Faixas_Azuis"
        self.acidentes_file = "analiseDeDados/base_motocicleta_filtrada (5).csv"
        
        # Períodos de análise adaptativos
        self.periodo_ideal = 365  # 1 ano (ideal)
        self.periodo_minimo = 90  # 3 meses (mínimo aceitável)
        self.raio_analise = 10  # metros
        
        # Dados carregados
        self.df_acidentes = None
        self.gdf_faixas = None
        self.df_faixas = None
        self.resultados_analise = None
        self.contador_faixas = 0
        
        # Estatísticas da análise
        self.estatisticas_analise = {
            'faixas_1ano': 0,
            'faixas_adaptativas': 0,
            'faixas_insuficientes': 0,
            'periodo_medio_antes': 0,
            'periodo_medio_depois': 0
        }
        
        print("🔍 ANÁLISE DETALHADA DOS TIPOS DE VÍTIMA V2 (PERÍODOS ADAPTATIVOS)")
        print("="*70)
        print(f"📊 Período ideal: {self.periodo_ideal} dias")
        print(f"📊 Período mínimo: {self.periodo_minimo} dias")
        print(f"📍 Raio de análise: {self.raio_analise} metros")
        print(f"🎯 Foco: Análise completa de TODOS os tipos de vítima por sinistro")
        
    def carregar_dados(self):
        """Carrega todos os dados necessários para a análise"""
        print("\n🔄 Carregando dados para análise V2 (períodos adaptativos)...")
        
        # 1. Carregar dados das faixas azuis
        print("   📁 Carregando dados das faixas azuis...")
        self._carregar_dados_faixas()
        
        # 2. Carregar shapefile das faixas
        print("   🗺️ Carregando shapefile das faixas...")
        self._carregar_shapefile_faixas()
        
        # 3. Carregar dados de acidentes
        print("   🚨 Carregando dados de acidentes...")
        self._carregar_dados_acidentes()
        
        print("✅ Dados carregados com sucesso!")
        
    def _carregar_dados_faixas(self):
        """Carrega os dados CSV das faixas azuis"""
        try:
            # Carregar dados do sentido 1
            df_sentido1 = pd.read_csv(f"{self.dados_faixas_dir}/dados_rotas_sentido_1.csv")
            df_sentido1['sentido'] = 'Sentido 1'
            
            # Carregar dados do sentido 2 (se existir)
            arquivo2 = f"{self.dados_faixas_dir}/dados_rotas_sentido_2.csv"
            if os.path.exists(arquivo2):
                df_sentido2 = pd.read_csv(arquivo2)
                df_sentido2['sentido'] = 'Sentido 2'
                self.df_faixas = pd.concat([df_sentido1, df_sentido2], ignore_index=True)
            else:
                self.df_faixas = df_sentido1
            
            # Processar datas
            if 'Data de Implementação' in self.df_faixas.columns:
                self.df_faixas['Data de Implementação'] = pd.to_datetime(
                    self.df_faixas['Data de Implementação'], 
                    format='%d/%m/%Y', 
                    errors='coerce'
                )
            
            # Remover registros sem data válida
            self.df_faixas = self.df_faixas.dropna(subset=['Data de Implementação'])
            
            print(f"   📊 {len(self.df_faixas)} faixas com data válida carregadas")
            
        except Exception as e:
            print(f"   ❌ Erro ao carregar dados das faixas: {e}")
            raise
    
    def _carregar_shapefile_faixas(self):
        """Carrega o shapefile das faixas azuis"""
        try:
            shapefile_path = f"{self.shapefile_dir}/faixas_mapa.shp"
            self.gdf_faixas = gpd.read_file(shapefile_path)
            
            # Verificar e definir CRS
            if self.gdf_faixas.crs is None:
                self.gdf_faixas.set_crs(epsg=31983, inplace=True)
            
            # Reprojeta para WGS84
            self.gdf_faixas = self.gdf_faixas.to_crs(epsg=4326)
            
            print(f"   ✅ Shapefile carregado: {len(self.gdf_faixas)} geometrias")
            
        except Exception as e:
            print(f"   ❌ Erro ao carregar shapefile: {e}")
            raise
    
    def _carregar_dados_acidentes(self):
        """Carrega e processa os dados de acidentes"""
        try:
            # Carregar dados de acidentes
            self.df_acidentes = pd.read_csv(self.acidentes_file, sep=';')
            
            # Processar coordenadas
            self._processar_coordenadas_acidentes()
            
            # Criar GeoDataFrame dos acidentes
            self._criar_geodataframe_acidentes()
            
            print(f"   ✅ {len(self.df_acidentes)} acidentes carregados")
            
        except Exception as e:
            print(f"   ❌ Erro ao carregar dados de acidentes: {e}")
            raise
    
    def _processar_coordenadas_acidentes(self):
        """Processa e valida as coordenadas dos acidentes"""
        # Converter coordenadas para float
        self.df_acidentes['latitude'] = self.df_acidentes['latitude'].astype(str).str.replace(',', '.').astype(float)
        self.df_acidentes['longitude'] = self.df_acidentes['longitude'].astype(str).str.replace(',', '.').astype(float)
        
        # Remover coordenadas inválidas
        self.df_acidentes = self.df_acidentes.dropna(subset=['latitude', 'longitude'])
        
        # Filtrar coordenadas dentro dos limites de São Paulo
        self.df_acidentes = self.df_acidentes[
            (self.df_acidentes['latitude'] >= -24.0) & (self.df_acidentes['latitude'] <= -23.0) &
            (self.df_acidentes['longitude'] >= -47.0) & (self.df_acidentes['longitude'] <= -46.0)
        ]
        
        # Converter data do acidente
        if 'data_sinistro' in self.df_acidentes.columns:
            self.df_acidentes['data_acidente'] = pd.to_datetime(
                self.df_acidentes['data_sinistro'], 
                format='%d/%m/%Y', 
                errors='coerce'
            )
        else:
            # Se não houver data_sinistro, criar data a partir de ano, mês e dia
            if all(col in self.df_acidentes.columns for col in ['ano_sinistro', 'mes_sinistro', 'dia_sinistro']):
                self.df_acidentes['data_acidente'] = pd.to_datetime(
                    self.df_acidentes[['ano_sinistro', 'mes_sinistro', 'dia_sinistro']], 
                    errors='coerce'
                )
    
    def _criar_geodataframe_acidentes(self):
        """Cria GeoDataFrame com os pontos dos acidentes"""
        geometry = [Point(xy) for xy in zip(self.df_acidentes['longitude'], self.df_acidentes['latitude'])]
        self.gdf_acidentes = gpd.GeoDataFrame(self.df_acidentes, geometry=geometry, crs='EPSG:4326')
    
    def _calcular_periodos_adaptativos(self, data_implementacao):
        """Calcula períodos adaptativos baseados na disponibilidade de dados"""
        # Data atual (última data disponível na base)
        data_fim_dados = self.gdf_acidentes['data_acidente'].max()
        data_inicio_dados = self.gdf_acidentes['data_acidente'].min()
        
        # Calcular períodos disponíveis
        dias_antes_disponivel = (data_implementacao - data_inicio_dados).days
        dias_depois_disponivel = (data_fim_dados - data_implementacao).days
        
        # Determinar período de análise
        if dias_antes_disponivel >= self.periodo_ideal and dias_depois_disponivel >= self.periodo_ideal:
            # Caso ideal: 1 ano completo disponível
            periodo_antes = self.periodo_ideal
            periodo_depois = self.periodo_ideal
            tipo_analise = "1 ano completo"
            
        elif dias_antes_disponivel >= self.periodo_minimo and dias_depois_disponivel >= self.periodo_minimo:
            # Caso adaptativo: usar período máximo disponível de forma equilibrada
            periodo_maximo = min(dias_antes_disponivel, dias_depois_disponivel)
            periodo_antes = periodo_maximo
            periodo_depois = periodo_maximo
            meses_maximo = round(periodo_maximo / 30.44)  # Arredondar para meses inteiros
            tipo_analise = f"adaptativo ({meses_maximo} meses)"
            
        else:
            # Caso insuficiente: dados insuficientes
            periodo_antes = max(dias_antes_disponivel, 0)
            periodo_depois = max(dias_depois_disponivel, 0)
            tipo_analise = "insuficiente"
        
        return {
            'periodo_antes': periodo_antes,
            'periodo_depois': periodo_depois,
            'tipo_analise': tipo_analise,
            'dias_antes_disponivel': dias_antes_disponivel,
            'dias_depois_disponivel': dias_depois_disponivel
        }
    
    def analisar_tipo_vitima_adaptativo(self):
        """Realiza análise de tipos de vítima com períodos adaptativos"""
        print("\n🔍 Iniciando análise de tipos de vítima adaptativa...")
        
        resultados = []
        
        # Agrupar faixas por Principal
        grupos_principal = self.df_faixas.groupby('Principal')
        
        for nome_principal, grupo_faixas in grupos_principal:
            print(f"   📊 Analisando: {nome_principal} ({len(grupo_faixas)} segmentos)")
            
            # Calcular data média de implementação
            data_implementacao_media = grupo_faixas['Data de Implementação'].mean()
            
            # Calcular períodos adaptativos
            periodos = self._calcular_periodos_adaptativos(data_implementacao_media)
            
            # Atualizar estatísticas
            if periodos['tipo_analise'] == "1 ano completo":
                self.estatisticas_analise['faixas_1ano'] += 1
            elif periodos['tipo_analise'].startswith("adaptativo"):
                self.estatisticas_analise['faixas_adaptativas'] += 1
            else:
                self.estatisticas_analise['faixas_insuficientes'] += 1
            
            # Definir períodos de análise
            periodo_antes_inicio = data_implementacao_media - timedelta(days=periodos['periodo_antes'])
            periodo_antes_fim = data_implementacao_media
            periodo_depois_inicio = data_implementacao_media
            periodo_depois_fim = data_implementacao_media + timedelta(days=periodos['periodo_depois'])
            
            # Consolidar geometrias
            geometrias_consolidadas = []
            for idx, faixa in grupo_faixas.iterrows():
                geometria_faixa = self._obter_geometria_faixa(faixa)
                if geometria_faixa is not None:
                    geometrias_consolidadas.append(geometria_faixa)
            
            if not geometrias_consolidadas:
                print(f"   ⚠️ Nenhuma geometria válida para {nome_principal}")
                continue
            
            # Unir geometrias
            geometria_consolidada = unary_union(geometrias_consolidadas)
            
            # Analisar tipos de vítima
            analise_antes = self._analisar_tipos_vitima_periodo(
                geometria_consolidada, periodo_antes_inicio, periodo_antes_fim
            )
            analise_depois = self._analisar_tipos_vitima_periodo(
                geometria_consolidada, periodo_depois_inicio, periodo_depois_fim
            )
            
            # Calcular estatísticas
            resultado = self._calcular_estatisticas_tipo_vitima(
                nome_principal, grupo_faixas, analise_antes, analise_depois, periodos
            )
            
            resultados.append(resultado)
            self.contador_faixas += 1
        
        self.resultados_analise = pd.DataFrame(resultados)
        
        # Calcular estatísticas finais
        self._calcular_estatisticas_finais()
        
        print(f"\n✅ Análise adaptativa concluída! {len(self.resultados_analise)} faixas analisadas")
        self._imprimir_estatisticas_analise()
    
    def _obter_geometria_faixa(self, faixa):
        """Obtém a geometria de uma faixa específica"""
        try:
            if self.gdf_faixas is not None and len(self.gdf_faixas) > 0:
                nome_faixa = faixa.get('Principal', '')
                
                # Buscar por nome da rota principal
                faixa_shapefile = self.gdf_faixas[
                    self.gdf_faixas['Principal'].str.contains(nome_faixa, case=False, na=False)
                ]
                
                if len(faixa_shapefile) > 0:
                    geometria = faixa_shapefile.iloc[0].geometry
                    return geometria.buffer(self.raio_analise / 100000)
                
                # Se não encontrar, usar a primeira geometria disponível
                geometria = self.gdf_faixas.iloc[0].geometry
                return geometria.buffer(self.raio_analise / 100000)
            
            return None
            
        except Exception as e:
            return None
    
    def _analisar_tipos_vitima_periodo(self, geometria_faixa, data_inicio, data_fim):
        """Analisa tipos de vítima em um período específico"""
        # Filtrar acidentes por período
        acidentes_periodo = self.gdf_acidentes[
            (self.gdf_acidentes['data_acidente'] >= data_inicio) &
            (self.gdf_acidentes['data_acidente'] <= data_fim)
        ].copy()
        
        if len(acidentes_periodo) == 0:
            return {
                'total_acidentes': 0,
                'acidentes_proximos': 0,
                'sinistros_unicos': 0,
                'tipos_vitima_por_sinistro': {},
                'tipos_vitima_consolidados': {
                    'CONDUTOR': 0,
                    'PEDESTRE': 0,
                    'PASSAGEIRO': 0,
                    'NAO_DISPONIVEL': 0,
                    'OUTROS': 0
                }
            }
        
        # Filtrar acidentes dentro do raio da faixa
        acidentes_proximos = acidentes_periodo[acidentes_periodo.geometry.within(geometria_faixa)]
        
        if len(acidentes_proximos) == 0:
            return {
                'total_acidentes': len(acidentes_periodo),
                'acidentes_proximos': 0,
                'sinistros_unicos': 0,
                'tipos_vitima_por_sinistro': {},
                'tipos_vitima_consolidados': {
                    'CONDUTOR': 0,
                    'PEDESTRE': 0,
                    'PASSAGEIRO': 0,
                    'NAO_DISPONIVEL': 0,
                    'OUTROS': 0
                }
            }
        
        # NOVA ABORDAGEM: Analisar TODOS os tipos de vítima por sinistro
        tipos_vitima_por_sinistro = {}
        tipos_vitima_consolidados = {
            'CONDUTOR': 0,
            'PEDESTRE': 0,
            'PASSAGEIRO': 0,
            'NAO_DISPONIVEL': 0,
            'OUTROS': 0
        }
        
        # Agrupar por sinistro e analisar todos os tipos de vítima
        for id_sinistro, grupo_sinistro in acidentes_proximos.groupby('id_sinistro'):
            tipos_no_sinistro = []
            
            # Verificar se a coluna existe
            if 'tipo_de vítima' in grupo_sinistro.columns:
                # Tratar valores vazios
                grupo_sinistro['tipo_de vítima'] = grupo_sinistro['tipo_de vítima'].fillna('NAO DISPONIVEL')
                
                # Coletar todos os tipos de vítima neste sinistro
                tipos_unicos = grupo_sinistro['tipo_de vítima'].unique()
                
                for tipo in tipos_unicos:
                    if pd.notna(tipo) and tipo.strip():
                        tipos_no_sinistro.append(tipo.strip())
                        
                        # Contar no consolidado
                        if 'CONDUTOR' in tipo.upper():
                            tipos_vitima_consolidados['CONDUTOR'] += 1
                        elif 'PEDESTRE' in tipo.upper():
                            tipos_vitima_consolidados['PEDESTRE'] += 1
                        elif 'PASSAGEIRO' in tipo.upper():
                            tipos_vitima_consolidados['PASSAGEIRO'] += 1
                        elif 'NAO DISPONIVEL' in tipo.upper():
                            tipos_vitima_consolidados['NAO_DISPONIVEL'] += 1
                        else:
                            tipos_vitima_consolidados['OUTROS'] += 1
            
            # Armazenar tipos por sinistro
            tipos_vitima_por_sinistro[id_sinistro] = tipos_no_sinistro
        
        return {
            'total_acidentes': len(acidentes_periodo),
            'acidentes_proximos': len(acidentes_proximos),
            'sinistros_unicos': len(tipos_vitima_por_sinistro),
            'tipos_vitima_por_sinistro': tipos_vitima_por_sinistro,
            'tipos_vitima_consolidados': tipos_vitima_consolidados
        }
    
    def _calcular_estatisticas_tipo_vitima(self, nome_principal, grupo_faixas, analise_antes, analise_depois, periodos):
        """Calcula estatísticas de tipos de vítima adaptativas"""
        # Calcular variação percentual
        def calcular_variacao(antes, depois):
            if antes == 0:
                return 100 if depois > 0 else 0
            return ((depois - antes) / antes) * 100
        
        # Calcular estatísticas do grupo
        data_implementacao_media = grupo_faixas['Data de Implementação'].mean()
        sentidos_unicos = grupo_faixas['sentido'].unique()
        num_segmentos = len(grupo_faixas)
        
        resultado = {
            'id_faixa': self.contador_faixas,
            'nome_rota': nome_principal,
            'sentidos': ', '.join(sentidos_unicos),
            'num_segmentos': num_segmentos,
            'data_implementacao_media': data_implementacao_media,
            'tipo_analise': periodos['tipo_analise'],
            'periodo_antes_dias': periodos['periodo_antes'],
            'periodo_depois_dias': periodos['periodo_depois'],
            
            # Dados antes da implementação
            'total_acidentes_antes': analise_antes['total_acidentes'],
            'acidentes_proximos_antes': analise_antes['acidentes_proximos'],
            'sinistros_unicos_antes': analise_antes['sinistros_unicos'],
            'condutores_antes': analise_antes['tipos_vitima_consolidados'].get('CONDUTOR', 0),
            'pedestres_antes': analise_antes['tipos_vitima_consolidados'].get('PEDESTRE', 0),
            'passageiros_antes': analise_antes['tipos_vitima_consolidados'].get('PASSAGEIRO', 0),
            'nao_disponivel_antes': analise_antes['tipos_vitima_consolidados'].get('NAO_DISPONIVEL', 0),
            'outros_antes': analise_antes['tipos_vitima_consolidados'].get('OUTROS', 0),
            
            # Dados depois da implementação
            'total_acidentes_depois': analise_depois['total_acidentes'],
            'acidentes_proximos_depois': analise_depois['acidentes_proximos'],
            'sinistros_unicos_depois': analise_depois['sinistros_unicos'],
            'condutores_depois': analise_depois['tipos_vitima_consolidados'].get('CONDUTOR', 0),
            'pedestres_depois': analise_depois['tipos_vitima_consolidados'].get('PEDESTRE', 0),
            'passageiros_depois': analise_depois['tipos_vitima_consolidados'].get('PASSAGEIRO', 0),
            'nao_disponivel_depois': analise_depois['tipos_vitima_consolidados'].get('NAO_DISPONIVEL', 0),
            'outros_depois': analise_depois['tipos_vitima_consolidados'].get('OUTROS', 0),
            
            # Variações percentuais
            'variacao_total_acidentes': calcular_variacao(analise_antes['total_acidentes'], analise_depois['total_acidentes']),
            'variacao_sinistros_unicos': calcular_variacao(analise_antes['sinistros_unicos'], analise_depois['sinistros_unicos']),
            'variacao_condutores': calcular_variacao(analise_antes['tipos_vitima_consolidados'].get('CONDUTOR', 0), analise_depois['tipos_vitima_consolidados'].get('CONDUTOR', 0)),
            'variacao_pedestres': calcular_variacao(analise_antes['tipos_vitima_consolidados'].get('PEDESTRE', 0), analise_depois['tipos_vitima_consolidados'].get('PEDESTRE', 0)),
            'variacao_passageiros': calcular_variacao(analise_antes['tipos_vitima_consolidados'].get('PASSAGEIRO', 0), analise_depois['tipos_vitima_consolidados'].get('PASSAGEIRO', 0)),
            'variacao_nao_disponivel': calcular_variacao(analise_antes['tipos_vitima_consolidados'].get('NAO_DISPONIVEL', 0), analise_depois['tipos_vitima_consolidados'].get('NAO_DISPONIVEL', 0)),
            'variacao_outros': calcular_variacao(analise_antes['tipos_vitima_consolidados'].get('OUTROS', 0), analise_depois['tipos_vitima_consolidados'].get('OUTROS', 0))
        }
        
        return resultado
    
    def _calcular_estatisticas_finais(self):
        """Calcula estatísticas finais da análise"""
        if self.resultados_analise is not None:
            self.estatisticas_analise['periodo_medio_antes'] = self.resultados_analise['periodo_antes_dias'].mean()
            self.estatisticas_analise['periodo_medio_depois'] = self.resultados_analise['periodo_depois_dias'].mean()
    
    def _imprimir_estatisticas_analise(self):
        """Imprime estatísticas da análise"""
        print(f"\n📊 ESTATÍSTICAS DA ANÁLISE ADAPTATIVA:")
        print(f"   • Faixas com 1 ano completo: {self.estatisticas_analise['faixas_1ano']}")
        print(f"   • Faixas com período adaptativo: {self.estatisticas_analise['faixas_adaptativas']}")
        print(f"   • Faixas com dados insuficientes: {self.estatisticas_analise['faixas_insuficientes']}")
        print(f"   • Período médio antes: {round(self.estatisticas_analise['periodo_medio_antes']/30.44)} meses")
        print(f"   • Período médio depois: {round(self.estatisticas_analise['periodo_medio_depois']/30.44)} meses")
    
    def gerar_relatorio_adaptativo(self):
        """Gera relatório da análise adaptativa"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        print("\n" + "="*80)
        print(" RELATÓRIO DE ANÁLISE DE TIPOS DE VÍTIMA V2 (PERÍODOS ADAPTATIVOS)")
        print("="*80)
        
        # Estatísticas gerais
        total_faixas = len(self.resultados_analise)
        
        print(f"\n📊 ESTATÍSTICAS GERAIS:")
        print(f"   • Total de faixas analisadas: {total_faixas}")
        
        # Análise por tipo de período
        print(f"\n📅 ANÁLISE POR TIPO DE PERÍODO:")
        for tipo in self.resultados_analise['tipo_analise'].unique():
            faixas_tipo = self.resultados_analise[self.resultados_analise['tipo_analise'] == tipo]
            print(f"   • {tipo}: {len(faixas_tipo)} faixas")
        
        # Médias de variação por tipo de vítima
        print(f"\n📈 MÉDIAS DE VARIAÇÃO POR TIPO DE VÍTIMA:")
        print(f"   • Variação total de acidentes: {self.resultados_analise['variacao_total_acidentes'].mean():.1f}%")
        print(f"   • Variação sinistros únicos: {self.resultados_analise['variacao_sinistros_unicos'].mean():.1f}%")
        print(f"   • Variação condutores: {self.resultados_analise['variacao_condutores'].mean():.1f}%")
        print(f"   • Variação pedestres: {self.resultados_analise['variacao_pedestres'].mean():.1f}%")
        print(f"   • Variação passageiros: {self.resultados_analise['variacao_passageiros'].mean():.1f}%")
        print(f"   • Variação não disponível: {self.resultados_analise['variacao_nao_disponivel'].mean():.1f}%")
        print(f"   • Variação outros: {self.resultados_analise['variacao_outros'].mean():.1f}%")
        
        print("="*80)
    
    def gerar_graficos_adaptativos(self):
        """Gera gráficos da análise adaptativa"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        print("\n📊 Gerando gráficos adaptativos...")
        
        # Gráfico 1: Distribuição por tipo de análise
        self._gerar_grafico_tipo_analise()
        
        # Gráfico 2: Comparação de tipos de vítima
        self._gerar_grafico_comparacao_tipos_vitima()
        
        # Gráfico 3: Variação percentual por tipo de vítima
        self._gerar_grafico_variacao_tipos_vitima()
        
        print("✅ Gráficos adaptativos gerados!")
    
    def _gerar_grafico_tipo_analise(self):
        """Gera gráfico da distribuição por tipo de análise"""
        plt.figure(figsize=(12, 6))
        
        tipos_analise = self.resultados_analise['tipo_analise'].value_counts()
        cores = ['#2ECC71', '#F39C12', '#E74C3C']
        
        bars = plt.bar(tipos_analise.index, tipos_analise.values, color=cores, alpha=0.8)
        plt.title('Distribuição por Tipo de Análise\n(Períodos Adaptativos)', fontsize=16, fontweight='bold')
        plt.ylabel('Número de Faixas', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Análise', fontsize=14, fontweight='bold')
        plt.tick_params(axis='x', rotation=45)
        plt.grid(True, alpha=0.3)
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, tipos_analise.values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(valor), ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_comparacao_tipos_vitima(self):
        """Gera gráfico de comparação de tipos de vítima"""
        plt.figure(figsize=(16, 8))
        
        # Consolidar dados por tipo de vítima
        tipos_vitima = ['CONDUTOR', 'PEDESTRE', 'PASSAGEIRO', 'NAO_DISPONIVEL', 'OUTROS']
        
        antes_total = []
        depois_total = []
        
        for tipo in tipos_vitima:
            # Mapear os tipos para os nomes corretos das colunas
            if tipo == 'CONDUTOR':
                antes_total.append(self.resultados_analise['condutores_antes'].sum())
                depois_total.append(self.resultados_analise['condutores_depois'].sum())
            elif tipo == 'PEDESTRE':
                antes_total.append(self.resultados_analise['pedestres_antes'].sum())
                depois_total.append(self.resultados_analise['pedestres_depois'].sum())
            elif tipo == 'PASSAGEIRO':
                antes_total.append(self.resultados_analise['passageiros_antes'].sum())
                depois_total.append(self.resultados_analise['passageiros_depois'].sum())
            elif tipo == 'NAO_DISPONIVEL':
                antes_total.append(self.resultados_analise['nao_disponivel_antes'].sum())
                depois_total.append(self.resultados_analise['nao_disponivel_depois'].sum())
            elif tipo == 'OUTROS':
                antes_total.append(self.resultados_analise['outros_antes'].sum())
                depois_total.append(self.resultados_analise['outros_depois'].sum())
        
        x = np.arange(len(tipos_vitima))
        width = 0.35
        
        bars1 = plt.bar(x - width/2, antes_total, width, label='Antes da Implementação', 
                       color='#3498DB', alpha=0.8)
        bars2 = plt.bar(x + width/2, depois_total, width, label='Depois da Implementação', 
                       color='#E74C3C', alpha=0.8)
        
        plt.title('Comparação de Tipos de Vítima - ANTES vs DEPOIS\n(Análise Adaptativa)', fontsize=16, fontweight='bold')
        plt.ylabel('Número de Vítimas', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Vítima', fontsize=14, fontweight='bold')
        plt.xticks(x, tipos_vitima, rotation=45, ha='right')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars1, antes_total):
            if valor > 0:
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(antes_total)*0.01, 
                        str(valor), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        for bar, valor in zip(bars2, depois_total):
            if valor > 0:
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(depois_total)*0.01, 
                        str(valor), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_variacao_tipos_vitima(self):
        """Gera gráfico de variação percentual por tipo de vítima"""
        plt.figure(figsize=(14, 8))
        
        tipos_vitima = ['CONDUTOR', 'PEDESTRE', 'PASSAGEIRO', 'NAO_DISPONIVEL', 'OUTROS']
        variacoes = []
        
        for tipo in tipos_vitima:
            # Mapear os tipos para os nomes corretos das colunas de variação
            if tipo == 'CONDUTOR':
                variacoes.append(self.resultados_analise['variacao_condutores'].mean())
            elif tipo == 'PEDESTRE':
                variacoes.append(self.resultados_analise['variacao_pedestres'].mean())
            elif tipo == 'PASSAGEIRO':
                variacoes.append(self.resultados_analise['variacao_passageiros'].mean())
            elif tipo == 'NAO_DISPONIVEL':
                variacoes.append(self.resultados_analise['variacao_nao_disponivel'].mean())
            elif tipo == 'OUTROS':
                variacoes.append(self.resultados_analise['variacao_outros'].mean())
        
        cores = []
        for x in variacoes:
            if x < 0:
                cores.append('#2ECC71')  # Verde para redução
            elif x > 0:
                cores.append('#E74C3C')  # Vermelho para aumento
            else:
                cores.append('#F39C12')  # Amarelo para neutro
        
        bars = plt.bar(tipos_vitima, variacoes, color=cores, alpha=0.8)
        plt.title('Variação Percentual por Tipo de Vítima\n(Análise Adaptativa)', fontsize=16, fontweight='bold')
        plt.ylabel('Variação (%)', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Vítima', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        
        # Linha de referência
        plt.axhline(y=0, color='black', linestyle='-', alpha=0.5, linewidth=1)
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, variacoes):
            valor_arredondado = round(valor)
            plt.text(bar.get_x() + bar.get_width()/2, 
                    bar.get_height() + (1 if valor >= 0 else -1), 
                    f'{valor_arredondado}%', ha='center', va='bottom' if valor >= 0 else 'top', 
                    fontweight='bold', fontsize=10)
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def salvar_resultados(self, arquivo_saida="resultados_tipo_vitima_V2.csv"):
        """Salva os resultados da análise em arquivo CSV"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        try:
            self.resultados_analise.to_csv(arquivo_saida, index=False, encoding='utf-8-sig')
            print(f"✅ Resultados salvos em: {arquivo_saida}")
        except Exception as e:
            print(f"❌ Erro ao salvar resultados: {e}")

def main():
    """Função principal para executar a análise V2"""
    print("🚀 Iniciando Análise de Tipos de Vítima V2 (Períodos Adaptativos)")
    print("="*80)
    
    # Criar instância da análise V2
    analise = AnaliseTipoVitimaV2()
    
    try:
        # 1. Carregar dados
        analise.carregar_dados()
        
        # 2. Realizar análise adaptativa
        analise.analisar_tipo_vitima_adaptativo()
        
        # 3. Gerar relatório
        analise.gerar_relatorio_adaptativo()
        
        # 4. Gerar gráficos
        analise.gerar_graficos_adaptativos()
        
        # 5. Salvar resultados
        analise.salvar_resultados()
        
        print("\n🎉 Análise V2 concluída com sucesso!")
        
    except Exception as e:
        print(f"\n❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
