"""
Análise de Efetividade das Faixas Azuis V2 - Períodos Adaptativos
================================================================

Esta versão aprimorada adapta automaticamente o período de análise para cada faixa,
maximizando o uso dos dados disponíveis:

- Para faixas com dados suficientes: análise de 1 ano completo
- Para faixas com dados limitados: período máximo disponível de forma equilibrada
- Exemplo: faixa implementada em 03/10/2024 com dados até maio/2025 = 7 meses antes e 7 meses depois
"""

import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use('TkAgg')  # Usar backend TkAgg para gráficos interativos no Windows
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import seaborn as sns
from scipy import stats
import warnings
import os
import folium
from folium import plugins
warnings.filterwarnings('ignore')

# Configuração para exibir gráficos em português
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

class AnaliseEfetividadeFaixasAzuisV2:
    """Classe para análise de efetividade com períodos adaptativos"""
    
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
            'faixas_recentes': 0,
            'faixas_insuficientes': 0,
            'periodo_medio_antes': 0,
            'periodo_medio_depois': 0
        }
        
    def carregar_dados(self):
        """Carrega todos os dados necessários para a análise"""
        print("🔄 Carregando dados para análise V2 (períodos adaptativos)...")
        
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
            
        elif dias_antes_disponivel >= 364 and dias_depois_disponivel >= 364:
            # Caso especial: 12 meses (364 dias) também é considerado 1 ano completo
            periodo_antes = 364
            periodo_depois = 364
            tipo_analise = "1 ano completo"
            
        elif dias_antes_disponivel >= self.periodo_minimo and dias_depois_disponivel >= self.periodo_minimo:
            # Caso adaptativo: usar período máximo disponível de forma equilibrada
            periodo_maximo = min(dias_antes_disponivel, dias_depois_disponivel)
            periodo_antes = periodo_maximo
            periodo_depois = periodo_maximo
            meses_maximo = round(periodo_maximo / 30.44)  # Arredondar para meses inteiros
            tipo_analise = f"adaptativo ({meses_maximo} meses)"
            
        elif dias_antes_disponivel >= 30 and dias_depois_disponivel >= 30:
            # Caso especial: faixas implementadas recentemente (mínimo 1 mês de dados)
            periodo_antes = dias_antes_disponivel
            periodo_depois = dias_depois_disponivel
            meses_antes = round(periodo_antes / 30.44)
            meses_depois = round(periodo_depois / 30.44)
            tipo_analise = f"recente ({meses_antes} meses antes, {meses_depois} meses depois)"
            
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
    
    def analisar_efetividade_adaptativa(self):
        """Realiza análise de efetividade com períodos adaptativos"""
        print("\n🔍 Iniciando análise de efetividade adaptativa...")
        
        resultados = []
        
        # Agrupar faixas por Principal
        grupos_principal = self.df_faixas.groupby('Principal')
        
        for nome_principal, grupo_faixas in grupos_principal:
            print(f"   📊 Analisando: {nome_principal} ({len(grupo_faixas)} segmentos)")
            
            # Calcular data média de implementação
            data_implementacao_media = grupo_faixas['Data de Implementação'].mean()
            
            # Calcular períodos adaptativos
            periodos = self._calcular_periodos_adaptativos(data_implementacao_media)
            
            # Mostrar detalhes do período calculado
            print(f"      📅 Data implementação: {data_implementacao_media.strftime('%d/%m/%Y')}")
            print(f"      ⏰ Período calculado: {periodos['tipo_analise']}")
            print(f"      📊 Antes: {periodos['periodo_antes']} dias ({round(periodos['periodo_antes']/30.44, 1)} meses)")
            print(f"      📊 Depois: {periodos['periodo_depois']} dias ({round(periodos['periodo_depois']/30.44, 1)} meses)")
            print(f"      📊 Total: {periodos['periodo_antes'] + periodos['periodo_depois']} dias ({round((periodos['periodo_antes'] + periodos['periodo_depois'])/30.44, 1)} meses)")
            
            # Atualizar estatísticas
            if periodos['tipo_analise'] == "1 ano completo":
                self.estatisticas_analise['faixas_1ano'] += 1
            elif periodos['tipo_analise'].startswith("adaptativo"):
                self.estatisticas_analise['faixas_adaptativas'] += 1
            elif periodos['tipo_analise'].startswith("recente"):
                self.estatisticas_analise['faixas_recentes'] += 1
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
            
            # Analisar acidentes
            acidentes_antes = self._analisar_acidentes_periodo(
                geometria_consolidada, periodo_antes_inicio, periodo_antes_fim
            )
            acidentes_depois = self._analisar_acidentes_periodo(
                geometria_consolidada, periodo_depois_inicio, periodo_depois_fim
            )
            
            # Calcular estatísticas
            resultado = self._calcular_estatisticas_adaptativas(
                nome_principal, grupo_faixas, acidentes_antes, acidentes_depois, periodos
            )
            
            resultados.append(resultado)
            self.contador_faixas += 1
        
        self.resultados_analise = pd.DataFrame(resultados)
        
        # Calcular estatísticas finais
        self._calcular_estatisticas_finais()
        
        print(f"\n✅ Análise adaptativa concluída! {len(self.resultados_analise)} faixas analisadas")
        self._imprimir_estatisticas_analise()
        self._imprimir_detalhes_periodos()
    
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
    
    def _analisar_acidentes_periodo(self, geometria_faixa, data_inicio, data_fim):
        """Analisa acidentes em um período específico"""
        # Filtrar acidentes por período
        acidentes_periodo = self.gdf_acidentes[
            (self.gdf_acidentes['data_acidente'] >= data_inicio) &
            (self.gdf_acidentes['data_acidente'] <= data_fim)
        ].copy()
        
        if len(acidentes_periodo) == 0:
            return {
                'total_acidentes': 0,
                'acidentes_condutor': 0,
                'acidentes_pedestre': 0,
                'acidentes_passageiro': 0,
                'acidentes_nao_disponivel': 0,
                'vítimas_fatais': 0,
                'vítimas_feridas': 0
            }
        
        # Filtrar acidentes dentro do raio da faixa
        acidentes_proximos = acidentes_periodo[acidentes_periodo.geometry.within(geometria_faixa)]
        
        # Pegar apenas um registro por sinistro (evitar duplicatas)
        sinistros_unicos = acidentes_proximos.groupby('id_sinistro').first().reset_index()
        
        # Contar por tipo de vítima
        resultado = {
            'total_acidentes': len(sinistros_unicos),
            'acidentes_condutor': 0,
            'acidentes_pedestre': 0,
            'acidentes_passageiro': 0,
            'acidentes_nao_disponivel': 0,
            'vítimas_fatais': 0,
            'vítimas_feridas': 0
        }
        
        if 'tipo_de vítima' in sinistros_unicos.columns:
            sinistros_unicos['tipo_de vítima'] = sinistros_unicos['tipo_de vítima'].fillna('NAO DISPONIVEL')
            
            resultado['acidentes_condutor'] = len(sinistros_unicos[
                sinistros_unicos['tipo_de vítima'].str.contains('CONDUTOR', case=False, na=False)
            ])
            resultado['acidentes_pedestre'] = len(sinistros_unicos[
                sinistros_unicos['tipo_de vítima'].str.contains('PEDESTRE', case=False, na=False)
            ])
            resultado['acidentes_passageiro'] = len(sinistros_unicos[
                sinistros_unicos['tipo_de vítima'].str.contains('PASSAGEIRO', case=False, na=False)
            ])
            resultado['acidentes_nao_disponivel'] = len(sinistros_unicos[
                sinistros_unicos['tipo_de vítima'].str.contains('NAO DISPONIVEL', case=False, na=False)
            ])
        
        # Contar por gravidade
        if 'gravidade_fatal' in sinistros_unicos.columns:
            gravidade_fatal = pd.to_numeric(sinistros_unicos['gravidade_fatal'].astype(str).str.replace(',', '.'), errors='coerce')
            resultado['vítimas_fatais'] = gravidade_fatal.sum()
        if 'gravidade_grave' in sinistros_unicos.columns:
            gravidade_grave = pd.to_numeric(sinistros_unicos['gravidade_grave'].astype(str).str.replace(',', '.'), errors='coerce')
            resultado['vítimas_feridas'] = gravidade_grave.sum()
        
        return resultado
    
    def _calcular_estatisticas_adaptativas(self, nome_principal, grupo_faixas, acidentes_antes, acidentes_depois, periodos):
        """Calcula estatísticas de efetividade adaptativas"""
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
            'acidentes_antes_total': acidentes_antes['total_acidentes'],
            'acidentes_antes_condutor': acidentes_antes['acidentes_condutor'],
            'acidentes_antes_pedestre': acidentes_antes['acidentes_pedestre'],
            'acidentes_antes_passageiro': acidentes_antes['acidentes_passageiro'],
            'acidentes_antes_nao_disponivel': acidentes_antes['acidentes_nao_disponivel'],
            'vitimas_fatais_antes': acidentes_antes['vítimas_fatais'],
            'vitimas_feridas_antes': acidentes_antes['vítimas_feridas'],
            
            # Dados depois da implementação
            'acidentes_depois_total': acidentes_depois['total_acidentes'],
            'acidentes_depois_condutor': acidentes_depois['acidentes_condutor'],
            'acidentes_depois_pedestre': acidentes_depois['acidentes_pedestre'],
            'acidentes_depois_passageiro': acidentes_depois['acidentes_passageiro'],
            'acidentes_depois_nao_disponivel': acidentes_depois['acidentes_nao_disponivel'],
            'vitimas_fatais_depois': acidentes_depois['vítimas_fatais'],
            'vitimas_feridas_depois': acidentes_depois['vítimas_feridas'],
            
            # Variações percentuais
            'variacao_total': calcular_variacao(acidentes_antes['total_acidentes'], acidentes_depois['total_acidentes']),
            'variacao_condutor': calcular_variacao(acidentes_antes['acidentes_condutor'], acidentes_depois['acidentes_condutor']),
            'variacao_pedestre': calcular_variacao(acidentes_antes['acidentes_pedestre'], acidentes_depois['acidentes_pedestre']),
            'variacao_passageiro': calcular_variacao(acidentes_antes['acidentes_passageiro'], acidentes_depois['acidentes_passageiro']),
            'variacao_nao_disponivel': calcular_variacao(acidentes_antes['acidentes_nao_disponivel'], acidentes_depois['acidentes_nao_disponivel']),
            'variacao_fatais': calcular_variacao(acidentes_antes['vítimas_fatais'], acidentes_depois['vítimas_fatais']),
            'variacao_feridas': calcular_variacao(acidentes_antes['vítimas_feridas'], acidentes_depois['vítimas_feridas']),
            
            # Classificação de efetividade
            'efetividade_total': self._classificar_efetividade(acidentes_antes['total_acidentes'], acidentes_depois['total_acidentes']),
            'efetividade_condutor': self._classificar_efetividade(acidentes_antes['acidentes_condutor'], acidentes_depois['acidentes_condutor']),
            'efetividade_pedestre': self._classificar_efetividade(acidentes_antes['acidentes_pedestre'], acidentes_depois['acidentes_pedestre']),
            'efetividade_passageiro': self._classificar_efetividade(acidentes_antes['acidentes_passageiro'], acidentes_depois['acidentes_passageiro']),
            'efetividade_fatais': self._classificar_efetividade(acidentes_antes['vítimas_fatais'], acidentes_depois['vítimas_fatais']),
            'efetividade_feridas': self._classificar_efetividade(acidentes_antes['vítimas_feridas'], acidentes_depois['vítimas_feridas'])
        }
        
        return resultado
    
    def _classificar_efetividade(self, antes, depois):
        """Classifica a efetividade baseada na variação percentual"""
        if antes == 0:
            variacao_percentual = 100 if depois > 0 else 0
        else:
            variacao_percentual = ((depois - antes) / antes) * 100
        
        if variacao_percentual == 0:
            return "Neutra"
        elif variacao_percentual < 0:
            return "Redução"
        else:
            return "Aumento"
    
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
        print(f"   • Faixas implementadas recentemente: {self.estatisticas_analise['faixas_recentes']}")
        print(f"   • Faixas com dados insuficientes: {self.estatisticas_analise['faixas_insuficientes']}")
        print(f"   • Período médio antes: {round(self.estatisticas_analise['periodo_medio_antes']/30.44)} meses")
        print(f"   • Período médio depois: {round(self.estatisticas_analise['periodo_medio_depois']/30.44)} meses")
    
    def _imprimir_detalhes_periodos(self):
        """Imprime detalhes dos períodos utilizados para cada faixa"""
        if self.resultados_analise is None:
            return
        
        print(f"\n" + "="*100)
        print(" 📅 DETALHES DOS PERÍODOS DE ANÁLISE POR FAIXA")
        print("="*100)
        
        # Ordenar por tipo de análise e depois por data de implementação
        df_ordenado = self.resultados_analise.sort_values(['tipo_analise', 'data_implementacao_media'])
        
        # Agrupar por tipo de análise
        for tipo_analise in df_ordenado['tipo_analise'].unique():
            faixas_tipo = df_ordenado[df_ordenado['tipo_analise'] == tipo_analise]
            
            print(f"\n🔍 TIPO: {tipo_analise.upper()} ({len(faixas_tipo)} faixas)")
            print("-" * 80)
            
            for idx, faixa in faixas_tipo.iterrows():
                nome_rota = faixa['nome_rota']
                data_impl = faixa['data_implementacao_media']
                periodo_antes = faixa['periodo_antes_dias']
                periodo_depois = faixa['periodo_depois_dias']
                
                # Converter dias para meses
                meses_antes = round(periodo_antes / 30.44, 1)
                meses_depois = round(periodo_depois / 30.44, 1)
                
                # Calcular datas de início e fim dos períodos
                data_inicio_antes = data_impl - timedelta(days=periodo_antes)
                data_fim_depois = data_impl + timedelta(days=periodo_depois)
                
                print(f"   📍 {nome_rota}")
                print(f"      📅 Data implementação: {data_impl.strftime('%d/%m/%Y')}")
                print(f"      ⏰ Período ANTES: {periodo_antes} dias ({meses_antes} meses)")
                print(f"         📆 De: {data_inicio_antes.strftime('%d/%m/%Y')} até: {data_impl.strftime('%d/%m/%Y')}")
                print(f"      ⏰ Período DEPOIS: {periodo_depois} dias ({meses_depois} meses)")
                print(f"         📆 De: {data_impl.strftime('%d/%m/%Y')} até: {data_fim_depois.strftime('%d/%m/%Y')}")
                print(f"      📊 Total período: {periodo_antes + periodo_depois} dias ({round((periodo_antes + periodo_depois)/30.44, 1)} meses)")
                print()
        
        # Resumo por tipo
        print(f"\n📋 RESUMO POR TIPO DE ANÁLISE:")
        print("-" * 50)
        for tipo_analise in df_ordenado['tipo_analise'].unique():
            faixas_tipo = df_ordenado[df_ordenado['tipo_analise'] == tipo_analise]
            periodo_medio_antes = faixas_tipo['periodo_antes_dias'].mean()
            periodo_medio_depois = faixas_tipo['periodo_depois_dias'].mean()
            
            print(f"   • {tipo_analise}:")
            print(f"     - Faixas: {len(faixas_tipo)}")
            print(f"     - Período médio antes: {round(periodo_medio_antes/30.44, 1)} meses")
            print(f"     - Período médio depois: {round(periodo_medio_depois/30.44, 1)} meses")
            print(f"     - Período médio total: {round((periodo_medio_antes + periodo_medio_depois)/30.44, 1)} meses")
        
        print("="*100)
    
    def gerar_relatorio_adaptativo(self):
        """Gera relatório da análise adaptativa"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        print("\n" + "="*80)
        print(" RELATÓRIO DE EFETIVIDADE ADAPTATIVA DAS FAIXAS AZUIS V2")
        print("="*80)
        
        # Estatísticas gerais
        total_faixas = len(self.resultados_analise)
        faixas_reducao = len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Redução'])
        faixas_aumento = len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Aumento'])
        faixas_neutras = len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Neutra'])
        
        print(f"\n📊 ESTATÍSTICAS GERAIS:")
        print(f"   • Total de faixas analisadas: {total_faixas}")
        print(f"   • Faixas com redução de acidentes: {faixas_reducao} ({faixas_reducao/total_faixas*100:.1f}%)")
        print(f"   • Faixas com aumento de acidentes: {faixas_aumento} ({faixas_aumento/total_faixas*100:.1f}%)")
        print(f"   • Faixas neutras: {faixas_neutras} ({faixas_neutras/total_faixas*100:.1f}%)")
        
        # Análise por tipo de período
        print(f"\n📅 ANÁLISE POR TIPO DE PERÍODO:")
        for tipo in self.resultados_analise['tipo_analise'].unique():
            faixas_tipo = self.resultados_analise[self.resultados_analise['tipo_analise'] == tipo]
            variacao_media = faixas_tipo['variacao_total'].mean()
            print(f"   • {tipo}: {len(faixas_tipo)} faixas (variação média: {variacao_media:.1f}%)")
        
        # Médias de variação
        print(f"\n📈 MÉDIAS DE VARIAÇÃO:")
        print(f"   • Variação total de acidentes: {self.resultados_analise['variacao_total'].mean():.1f}%")
        print(f"   • Variação acidentes condutores: {self.resultados_analise['variacao_condutor'].mean():.1f}%")
        print(f"   • Variação acidentes pedestres: {self.resultados_analise['variacao_pedestre'].mean():.1f}%")
        print(f"   • Variação acidentes passageiros: {self.resultados_analise['variacao_passageiro'].mean():.1f}%")
        print(f"   • Variação vítimas fatais: {self.resultados_analise['variacao_fatais'].mean():.1f}%")
        
        print("="*80)
    
    def gerar_graficos_adaptativos(self):
        """Gera gráficos da análise adaptativa"""
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        print("\n📊 Gerando gráficos adaptativos...")
        
        # Gráfico 1: Distribuição por tipo de análise
        self._gerar_grafico_tipo_analise()
        
        # Gráfico 2: Comparação de efetividade
        self._gerar_grafico_efetividade()
        
        # Gráfico 3: Análise por período
        self._gerar_grafico_por_periodo()
        
        # Gráfico 4: Variação percentual
        self._gerar_grafico_variacao_percentual()
        
        # Gráfico 5: Top 5 faixas com maior redução
        self._gerar_grafico_top5_reducao()
        
        # Gráfico 6: Top 5 faixas com maior aumento
        self._gerar_grafico_top5_aumento()
        
        print("✅ Gráficos adaptativos gerados!")
    
    def gerar_mapa_efetividade_v2(self):
        """Gera mapa HTML interativo mostrando a distribuição espacial das faixas por efetividade V2"""
        print("🗺️ Gerando mapa HTML interativo de efetividade V2...")
        
        if self.gdf_faixas is None:
            print("❌ Shapefile das faixas não carregado!")
            return
        
        if self.resultados_analise is None:
            print("❌ Execute a análise primeiro!")
            return
        
        # Calcular centro do mapa baseado nas geometrias das faixas
        bounds = self.gdf_faixas.total_bounds
        center_lat = (bounds[1] + bounds[3]) / 2
        center_lon = (bounds[0] + bounds[2]) / 2
        
        # Criar mapa base com provedor alternativo para evitar bloqueios
        mapa = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=11,
            tiles='CartoDB positron'
        )
        
        # Preparar dados para o mapa
        gdf_mapa = self.gdf_faixas.copy()
        
        # Adicionar informações de efetividade ao GeoDataFrame
        efetividade_map = {}
        detalhes_map = {}
        
        for _, row in self.resultados_analise.iterrows():
            nome_rota = row['nome_rota']
            efetividade = row['efetividade_total']
            variacao = row['variacao_total']
            acidentes_antes = row['acidentes_antes_total']
            acidentes_depois = row['acidentes_depois_total']
            tipo_analise = row['tipo_analise']
            periodo_antes = row['periodo_antes_dias']
            periodo_depois = row['periodo_depois_dias']
            
            efetividade_map[nome_rota] = efetividade
            detalhes_map[nome_rota] = {
                'variacao': variacao,
                'acidentes_antes': acidentes_antes,
                'acidentes_depois': acidentes_depois,
                'tipo_analise': tipo_analise,
                'periodo_antes': periodo_antes,
                'periodo_depois': periodo_depois
            }
        
        # Mapear efetividade para cada geometria
        gdf_mapa['efetividade'] = gdf_mapa['Principal'].map(efetividade_map)
        gdf_mapa['detalhes'] = gdf_mapa['Principal'].map(detalhes_map)
        
        # Definir cores mais escuras e elegantes
        cores = {
            'Redução': '#228B22',    # Verde escuro (Forest Green)
            'Aumento': '#FF0000',    # Vermelho vivo
            'Neutra': '#FF8C00'      # Laranja escuro (Dark Orange)
        }
        
        icones = {
            'Redução': 'check-circle',
            'Aumento': 'times-circle',
            'Neutra': 'minus-circle'
        }
        
        # Adicionar faixas ao mapa (igual à versão 1)
        for _, faixa in gdf_mapa.iterrows():
            efetividade = faixa['efetividade']
            nome_principal = faixa['Principal']
            
            if pd.isna(efetividade):
                # Faixas sem dados
                cor = '#95A5A6'
                icone = 'question-circle'
                popup_text = f"""
                <b>{nome_principal}</b><br>
                <i>Sem dados de análise</i>
                """
            else:
                cor = cores[efetividade]
                icone = icones[efetividade]
                detalhes = detalhes_map.get(nome_principal, {})
                
                # Obter informações do período
                tipo_analise = detalhes.get('tipo_analise', 'N/A')
                periodo_antes = detalhes.get('periodo_antes', 0)
                periodo_depois = detalhes.get('periodo_depois', 0)
                
                # Se não tiver tipo_analise, tentar calcular a partir dos períodos
                if tipo_analise == 'N/A' and periodo_antes > 0 and periodo_depois > 0:
                    if periodo_antes >= 365 and periodo_depois >= 365:
                        tipo_analise = "1 ano completo"
                    elif periodo_antes >= 364 and periodo_depois >= 364:
                        tipo_analise = "1 ano completo"
                    else:
                        meses_antes = round(periodo_antes / 30.44, 1)
                        meses_depois = round(periodo_depois / 30.44, 1)
                        tipo_analise = f"adaptativo ({meses_antes:.0f} meses antes, {meses_depois:.0f} meses depois)"
                
                popup_text = f"""
                <b>{nome_principal}</b><br>
                <b>Período Analisado:</b> {tipo_analise}<br>
                <b>Legenda:</b> {efetividade}<br>
                <b>Variação:</b> {detalhes.get('variacao', 0):.1f}%<br>
                <b>Acidentes ANTES:</b> {detalhes.get('acidentes_antes', 0)}<br>
                <b>Acidentes DEPOIS:</b> {detalhes.get('acidentes_depois', 0)}
                """
            
            # Converter geometria para coordenadas (igual à versão 1)
            if hasattr(faixa.geometry, 'coords'):
                coords = list(faixa.geometry.coords)
                if len(coords) > 1:
                    # Linha (faixa)
                    folium.PolyLine(
                        locations=[[lat, lon] for lon, lat in coords],
                        color=cor,
                        weight=4,
                        opacity=0.8,
                        popup=folium.Popup(popup_text, max_width=300)
                    ).add_to(mapa)
                else:
                    # Ponto
                    folium.CircleMarker(
                        location=[coords[0][1], coords[0][0]],
                        radius=8,
                        color=cor,
                        fill=True,
                        popup=folium.Popup(popup_text, max_width=300)
                    ).add_to(mapa)
        
        # Adicionar legenda personalizada
        legenda_html = """
        <div style="position: fixed; 
                    bottom: 50px; left: 50px; width: 240px; height: 140px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:13px; padding: 15px; border-radius: 5px">
        <p><b>LEGENDA:</b></p>
        <p><i class="fa fa-check-circle" style="color:#228B22"></i> Redução</p>
        <p><i class="fa fa-times-circle" style="color:#FF0000"></i> Aumento</p>
        <p><i class="fa fa-minus-circle" style="color:#FF8C00"></i> Neutra</p>
        </div>
        """
        mapa.get_root().html.add_child(folium.Element(legenda_html))
        
        # Adicionar informações estatísticas
        stats_html = f"""
        <div style="position: fixed; 
                    top: 50px; right: 50px; width: 250px; height: 150px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:12px; padding: 15px; border-radius: 5px">
        <h4 style="margin: 0 0 10px 0; color: #333;">ESTATÍSTICAS</h4>
        <p style="margin: 5px 0;">Total de faixas: {len(self.resultados_analise)}</p>
        <p style="margin: 5px 0;"><span style="color:#228B22">●</span> Redução: {len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Redução'])} ({len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Redução'])/len(self.resultados_analise)*100:.1f}%)</p>
        <p style="margin: 5px 0;"><span style="color:#FF0000">●</span> Aumento: {len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Aumento'])} ({len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Aumento'])/len(self.resultados_analise)*100:.1f}%)</p>
        <p style="margin: 5px 0;"><span style="color:#FF8C00">●</span> Neutras: {len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Neutra'])} ({len(self.resultados_analise[self.resultados_analise['efetividade_total'] == 'Neutra'])/len(self.resultados_analise)*100:.1f}%)</p>
        </div>
        """
        mapa.get_root().html.add_child(folium.Element(stats_html))
        
        # Salvar mapa
        nome_arquivo = "mapa_efetividade_faixas_azuis_V2.html"
        mapa.save(nome_arquivo)
        
        print(f"✅ Mapa HTML V2 salvo em: {nome_arquivo}")
        print(f"🌐 Abra o arquivo no navegador para visualizar o mapa interativo!")
        
        return mapa
    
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
    
    def _gerar_grafico_efetividade(self):
        """Gera gráfico de distribuição de efetividade"""
        plt.figure(figsize=(10, 6))
        
        efetividade_counts = self.resultados_analise['efetividade_total'].value_counts()
        colors = []
        for x in efetividade_counts.index:
            if x == 'Redução':
                colors.append('#2ECC71')
            elif x == 'Aumento':
                colors.append('#E74C3C')
            else:
                colors.append('#F39C12')
        
        bars = plt.bar(efetividade_counts.index, efetividade_counts.values, color=colors, alpha=0.8)
        plt.title('Distribuição de Efetividade das Faixas Azuis V2\n(Análise Adaptativa)', fontsize=16, fontweight='bold')
        plt.ylabel('Número de Faixas', fontsize=14, fontweight='bold')
        plt.xlabel('Tipo de Efetividade', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        # Criar legenda personalizada com as cores corretas
        from matplotlib.patches import Patch
        legend_elements = []
        for i, categoria in enumerate(efetividade_counts.index):
            if categoria == 'Redução':
                legend_elements.append(Patch(facecolor='#2ECC71', label=f'{categoria} ({efetividade_counts[categoria]} faixas)'))
            elif categoria == 'Aumento':
                legend_elements.append(Patch(facecolor='#E74C3C', label=f'{categoria} ({efetividade_counts[categoria]} faixas)'))
            else:
                legend_elements.append(Patch(facecolor='#F39C12', label=f'{categoria} ({efetividade_counts[categoria]} faixas)'))
        
        plt.legend(handles=legend_elements, loc='upper right', 
                  bbox_to_anchor=(0.98, 0.98), frameon=True, 
                  fancybox=True, shadow=True, fontsize=11)
        
        # Adicionar valores nas barras com porcentagens (dentro das barras com texto branco)
        total_faixas = len(self.resultados_analise)
        for bar, valor in zip(bars, efetividade_counts.values):
            porcentagem = (valor / total_faixas) * 100
            # Calcular posição vertical para centralizar o texto dentro da barra
            altura_barra = bar.get_height()
            posicao_y = altura_barra / 2
            
            plt.text(bar.get_x() + bar.get_width()/2, posicao_y, 
                    f'{valor}\n({porcentagem:.1f}%)', ha='center', va='center', 
                    fontweight='bold', fontsize=10, color='white')
        
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_por_periodo(self):
        """Gera gráfico de análise por período"""
        plt.figure(figsize=(14, 8))
        
        # Criar subplot
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Converter dias para meses
        periodo_antes_meses = self.resultados_analise['periodo_antes_dias'] / 30.44
        periodo_depois_meses = self.resultados_analise['periodo_depois_dias'] / 30.44
        
        # Gráfico 1: Período antes vs depois
        ax1.scatter(periodo_antes_meses, 
                   periodo_depois_meses,
                   c=self.resultados_analise['variacao_total'], 
                   cmap='RdYlGn', s=100, alpha=0.7)
        ax1.set_xlabel('Período Antes (meses)', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Período Depois (meses)', fontsize=12, fontweight='bold')
        ax1.set_title('Períodos de Análise por Faixa', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # Adicionar linha de referência (períodos iguais)
        max_periodo = max(periodo_antes_meses.max(), periodo_depois_meses.max())
        ax1.plot([0, max_periodo], [0, max_periodo], 'k--', alpha=0.5, label='Períodos iguais')
        ax1.legend()
        
        # Gráfico 2: Variação por período médio
        periodo_medio_meses = (periodo_antes_meses + periodo_depois_meses) / 2
        
        ax2.scatter(periodo_medio_meses, self.resultados_analise['variacao_total'], 
                   c=self.resultados_analise['variacao_total'], 
                   cmap='RdYlGn', s=100, alpha=0.7)
        ax2.set_xlabel('Período Médio (meses)', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Variação Percentual (%)', fontsize=12, fontweight='bold')
        ax2.set_title('Variação por Período Médio de Análise', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.axhline(y=0, color='black', linestyle='--', alpha=0.7)
        
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_variacao_percentual(self):
        """Gera gráfico de variação percentual por faixa"""
        plt.figure(figsize=(16, 8))
        
        # Ordenar por variação
        df_sorted = self.resultados_analise.sort_values('variacao_total')
        
        x_pos = range(len(df_sorted))
        variacoes = df_sorted['variacao_total']
        cores = []
        for x in variacoes:
            if x < 0:
                cores.append('#2ECC71')
            elif x > 0:
                cores.append('#E74C3C')
            else:
                cores.append('#F39C12')
        
        bars = plt.bar(x_pos, variacoes, color=cores, alpha=0.8)
        plt.title('Variação Percentual de Acidentes por Faixa Azul V2\n(Análise Adaptativa)', fontsize=16, fontweight='bold')
        plt.ylabel('Variação (%)', fontsize=14, fontweight='bold')
        plt.xlabel('Faixas (ordenadas por variação)', fontsize=14, fontweight='bold')
        
        # Linha de referência
        plt.axhline(y=0, color='black', linestyle='-', alpha=0.5, linewidth=1)
        
        # Configurar eixos
        nomes_faixas = []
        for idx, faixa in df_sorted.iterrows():
            nome = faixa.get('nome_rota', f'Faixa {faixa["id_faixa"]}')
            if len(nome) > 35:
                nome = nome[:32] + "..."
            nomes_faixas.append(nome)
        
        plt.xticks(x_pos, nomes_faixas, rotation=45, ha='right')
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, variacoes):
            valor_arredondado = round(valor)
            plt.text(bar.get_x() + bar.get_width()/2, 
                    bar.get_height() + (1 if valor >= 0 else -1), 
                    f'{valor_arredondado}%', ha='center', va='bottom' if valor >= 0 else 'top', 
                    fontweight='bold', fontsize=9)
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_top5_reducao(self):
        """Gera gráfico das 5 faixas com maior redução de acidentes"""
        plt.figure(figsize=(14, 8))
        
        # Filtrar faixas com redução e critérios robustos
        faixas_reducao = self.resultados_analise[
            (self.resultados_analise['variacao_total'] < 0) & 
            (self.resultados_analise['acidentes_antes_total'] >= 3)  # Mínimo 3 acidentes antes
        ].copy()
        
        if len(faixas_reducao) == 0:
            print("   ⚠️ Nenhuma faixa com redução significativa encontrada (mín. 3 acidentes antes)")
            return
        
        # Ordenar por redução absoluta (mais robusto que percentual)
        faixas_reducao['reducao_absoluta'] = faixas_reducao['acidentes_antes_total'] - faixas_reducao['acidentes_depois_total']
        top5_reducao = faixas_reducao.nlargest(5, 'reducao_absoluta')
        
        x = np.arange(len(top5_reducao))
        width = 0.35
        
        antes = top5_reducao['acidentes_antes_total']
        depois = top5_reducao['acidentes_depois_total']
        
        # Obter nomes das faixas consolidadas (apenas nome, sem segmentos)
        nomes_faixas = []
        for idx, faixa in top5_reducao.iterrows():
            nome = faixa.get('nome_rota', f'Faixa {faixa["id_faixa"]}')
            # Truncar nome se for muito longo
            if len(nome) > 40:
                nome = nome[:37] + "..."
            nomes_faixas.append(nome)
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes da Implementação', 
                       color='#3498DB', alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois da Implementação', 
                       color='#2ECC71', alpha=0.8)
        
        plt.title('Top 5 Faixas com Maior Redução de Acidentes V2\n(Análise Adaptativa - Mín. 3 acidentes antes)', fontsize=14, fontweight='bold')
        plt.ylabel('Número de Acidentes')
        plt.xlabel('Faixas Azuis')
        plt.xticks(x, nomes_faixas, rotation=45, ha='right')
        plt.legend()
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars1, antes):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        for bar, valor in zip(bars2, depois):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # Adicionar métricas combinadas (absoluta + percentual)
        for i, (idx, faixa) in enumerate(top5_reducao.iterrows()):
            variacao_percentual = round(faixa['variacao_total'])
            reducao_absoluta = int(faixa['reducao_absoluta'])
            plt.text(i, max(antes.iloc[i], depois.iloc[i]) + 0.5, 
                    f'-{reducao_absoluta} acidentes\n({variacao_percentual}%)', 
                    ha='center', va='bottom', 
                    fontweight='bold', fontsize=9, color='#2ECC71')
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def _gerar_grafico_top5_aumento(self):
        """Gera gráfico das 5 faixas com maior aumento de acidentes"""
        plt.figure(figsize=(14, 8))
        
        # Filtrar faixas com aumento e critérios robustos
        faixas_aumento = self.resultados_analise[
            (self.resultados_analise['variacao_total'] > 0) & 
            (self.resultados_analise['acidentes_antes_total'] >= 2)  # Mínimo 2 acidentes antes
        ].copy()
        
        if len(faixas_aumento) == 0:
            print("   ⚠️ Nenhuma faixa com aumento significativo encontrada (mín. 2 acidentes antes)")
            return
        
        # Ordenar por aumento absoluto (mais robusto que percentual)
        faixas_aumento['aumento_absoluto'] = faixas_aumento['acidentes_depois_total'] - faixas_aumento['acidentes_antes_total']
        top5_aumento = faixas_aumento.nlargest(5, 'aumento_absoluto')
        
        x = np.arange(len(top5_aumento))
        width = 0.35
        
        antes = top5_aumento['acidentes_antes_total']
        depois = top5_aumento['acidentes_depois_total']
        
        # Obter nomes das faixas consolidadas (apenas nome, sem segmentos)
        nomes_faixas = []
        for idx, faixa in top5_aumento.iterrows():
            nome = faixa.get('nome_rota', f'Faixa {faixa["id_faixa"]}')
            # Truncar nome se for muito longo
            if len(nome) > 40:
                nome = nome[:37] + "..."
            nomes_faixas.append(nome)
        
        bars1 = plt.bar(x - width/2, antes, width, label='Antes da Implementação', 
                       color='#3498DB', alpha=0.8)
        bars2 = plt.bar(x + width/2, depois, width, label='Depois da Implementação', 
                       color='#E74C3C', alpha=0.8)
        
        plt.title('Top 5 Faixas com Maior Aumento de Acidentes V2\n(Análise Adaptativa - Mín. 2 acidentes antes)', fontsize=14, fontweight='bold')
        plt.ylabel('Número de Acidentes')
        plt.xlabel('Faixas Azuis')
        plt.xticks(x, nomes_faixas, rotation=45, ha='right')
        plt.legend()
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars1, antes):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        for bar, valor in zip(bars2, depois):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(int(valor)), ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # Adicionar métricas combinadas (absoluta + percentual)
        for i, (idx, faixa) in enumerate(top5_aumento.iterrows()):
            variacao_percentual = round(faixa['variacao_total'])
            aumento_absoluto = int(faixa['aumento_absoluto'])
            plt.text(i, max(antes.iloc[i], depois.iloc[i]) + 0.5, 
                    f'+{aumento_absoluto} acidentes\n(+{variacao_percentual}%)', 
                    ha='center', va='bottom', 
                    fontweight='bold', fontsize=9, color='#E74C3C')
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
    
    def salvar_resultados(self, arquivo_saida="resultados_efetividade_faixas_azuis_V2.csv"):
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
    print("🚀 Iniciando Análise de Efetividade das Faixas Azuis V2 (Períodos Adaptativos)")
    print("="*80)
    
    # Criar instância da análise V2
    analise = AnaliseEfetividadeFaixasAzuisV2()
    
    try:
        # 1. Carregar dados
        analise.carregar_dados()
        
        # 2. Realizar análise adaptativa
        analise.analisar_efetividade_adaptativa()
        
        # 3. Gerar relatório
        analise.gerar_relatorio_adaptativo()
        
        # 4. Gerar gráficos
        analise.gerar_graficos_adaptativos()
        
        # 5. Gerar mapa HTML interativo
        analise.gerar_mapa_efetividade_v2()
        
        # 6. Salvar resultados
        analise.salvar_resultados()
        
        print("\n🎉 Análise V2 concluída com sucesso!")
        
    except Exception as e:
        print(f"\n❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
