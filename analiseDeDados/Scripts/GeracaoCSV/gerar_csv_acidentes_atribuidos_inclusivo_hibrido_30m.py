# -*- coding: utf-8 -*-
"""
Gerador de CSV com Acidentes Atribuidos as Faixas Azuis - VERSÃO INCLUSIVA HÍBRIDA
=================================================================================

Este script gera um CSV detalhado com todos os acidentes atribuidos a cada faixa azul,
usando uma estratégia INCLUSIVA HÍBRIDA que balanceia precisão espacial e captura de dados.

NOVA NOMENCLATURA DE GRAVIDADE:
- Utiliza a coluna 'gravidade_lesao' da base original
- Conta todas as opções disponíveis para o mesmo sinistro:
  * vitimas_fatais: vítimas com gravidade FATAL
  * vitimas_graves: vítimas com gravidade GRAVE  
  * vitimas_leves: vítimas com gravidade LEVE
  * vitimas_nao_disponivel: vítimas com gravidade NAO DISPONIVEL

ESTRATÉGIA INCLUSIVA HÍBRIDA:
1. PRIMEIRO: Filtrar por logradouro (quando disponível)
2. SEGUNDO: Validar espacialmente com regras específicas por faixa:
   - MINHOCÃO: Apenas logradouro (sem validação espacial)
   - CORREDOR NORTE-SUL: Estratégia inclusiva anterior (logradouro + buffer)
   - Avenida Jacu Pêssego: Estratégia inclusiva similar ao Corredor Norte-Sul (logradouro + buffer)
   - OUTRAS FAIXAS: Buffer maior (30m) para validação espacial
3. TERCEIRO: Usar buffer menor (10m) para acidentes sem logradouro ou logradouro não correspondente
4. COMBINAR: Ambos os métodos com validação espacial específica por faixa
5. ELIMINAR: Duplicatas mantendo apenas um registro por sinistro
6. RASTREABILIDADE: Métodos específicos por tipo de faixa
7. EXCEÇÕES IMPLEMENTADAS:
   - Minhocão: Sem validação espacial (apenas logradouro)
   - Minhocão: Exclusão de coordenadas específicas (lat/lon exatas)
   - Corredor Norte-Sul: Estratégia inclusiva anterior (logradouro + buffer)
   - Corredor Norte-Sul: Exclusão de IDs específicos (localizados muito longe das faixas)
   - Corredor Norte-Sul: Exclusão de coordenadas específicas (lat/lon exatas)
   - Avenida Jacu Pêssego: Estratégia inclusiva similar ao Corredor Norte-Sul (logradouro + buffer)
   - Avenida Jacu Pêssego: Logradouros específicos (AVENIDA JACU PÊSSEGO, etc.)
   - Avenida Jacu Pêssego: Exclusão de IDs específicos (localizados muito longe das faixas)

PRINCIPAIS MELHORIAS:
- Buffer maior (30m) para acidentes por logradouro
- Buffer menor (10m) para acidentes sem logradouro
- Balanceia precisão espacial com captura de dados
- Evita perda excessiva de acidentes importantes
- Mantém rastreabilidade do método de atribuição
"""

import pandas as pd
import geopandas as gpd
import numpy as np
from datetime import datetime, timedelta
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import warnings
import os
import re
warnings.filterwarnings('ignore')

class GeradorCSVAcidentesAtribuidosInclusivoHibrido:
    """Classe para gerar CSV com acidentes atribuidos as faixas azuis - VERSÃO INCLUSIVA HÍBRIDA"""
    
    def __init__(self):
        """Inicializa o gerador"""
        self.base_dir = "../../AcidentesFaixaAzul"
        self.dados_faixas_dir = f"{self.base_dir}/Dados-Faixa-Azul"
        self.shapefile_dir = f"{self.base_dir}/ShapeFile-Faixas_Azuis"
        self.acidentes_file = "../../base_motocicleta_filtrada (5).csv"
        
        # Parâmetros de análise - HÍBRIDOS
        self.raio_analise_logradouro = 30  # metros para acidentes por logradouro (LOGRADOURO_HIBRIDO)
        self.raio_analise_buffer = 10  # metros para acidentes apenas por buffer (BUFFER_HIBRIDO - sempre 10m)
        self.raio_analise_corredor = 10  # metros para Corredor Norte-Sul
        self.raio_analise_jacu = 10  # metros para Avenida Jacu Pêssego
        self.periodo_ideal = 365  # 1 ano (ideal)
        self.periodo_minimo = 90  # 3 meses (mínimo aceitável)
        
        # Critérios específicos para o Minhocão (apenas logradouro)
        self.logradouros_minhocao = [
            'ELEVADO PRESIDENTE JOÃO GOULART',
            'ELEVADO PRESIDENTE JOAO GOULART',
            'VIA ELEVADO PRESIDENTE JOÃO GOULART',
            'VIA ELEVADO PRESIDENTE JOAO GOULART'
        ]
        
        # Critérios específicos para o Corredor Norte-Sul
        self.logradouros_corredor_norte_sul = [
            'CORREDOR NORTE-SUL',
            'AVENIDA 23 DE MAIO',
            'AVENIDA TIRADENTES',
            'AVENIDA RUBEM BERTA',
            'AVENIDA PRESTE MAIA',
            'AVENIDA SANTOS DUMONT'
        ]
        
        # Critérios específicos para a Avenida Jacu Pêssego
        self.logradouros_jacu_pessego = [
            'AVENIDA JACU PÊSSEGO',
            'AVENIDA VICEPRESIDENTE JOSÉ ALENCAR GOMES DA SILV',
            'AVENIDA JACU PESSEGO NOVA TRABALHADORES',
            'AVENIDA JOSÉ ALENCAR GOMES DA SILVA',
            'JACU PÊSSEGO AVENIDA JACUPÊSSEGO VILA JACUÍ',
            'AVENIDA JACU-PÊSSEGO'
        ]
        
        # IDs de sinistros a serem excluídos do Corredor Norte-Sul (localizados muito longe das faixas)
        self.ids_excluidos_corredor_norte_sul = [
            2204218, 2405039, 2140298, 2464772, 2337102, 2060015, 2372647, 1613675, 2461294,
            2442298, 2463993, 2449664, 2337603, 2091910, 2328711, 2441223, 2446112, 2415530,
            1966297, 1381762, 2232401, 2442597, 2348636, 2380145, 2389675, 2431278, 1340067,
            2455724, 1432197, 1572662, 2420896, 2389610, 2187494, 2074523, 2456043, 2450124,
            2227357, 1557394, 2388051, 2337834, 1215106, 1993763, 2254460, 1264366, 2413999,
            2346726, 1530173, 2186056, 2072314, 2385175, 1706202, 2091961, 1371991, 1693165,
            2337434, 2416351, 1392752, 2035005, 1418758, 2436735, 2423715, 2451038, 1655525,
            1614208, 2357581, 2413295, 1731955, 2424292, 1441777, 2302379, 2152953, 2366752,
            2372319, 2139180, 2424698, 1657079, 2395889, 1456201, 2377534, 1934046, 2359641,
            2336649, 1882815, 2092922, 2143336, 2402936, 2442146, 2176936, 2023284, 1317449, 
            2322875, 2455644, 1572662, 2403677, 2273075, 2036681, 2029488, 2129753, 2449852,
            2460953, 2386275, 2283404, 2120708, 1446580, 2414166, 2388718, 1776076, 1370133,
            2354542, 2333225, 2303211, 2341105, 2461652, 1603441, 1860363, 1975647, 2268167,
            2116910, 1708251, 2415882, 1543698, 2450663, 1572662, 2390068, 2426082, 2141366,
            2443333, 2361351, 1315106, 1308108, 1905701, 2106316, 1541281, 2057173, 2264741,
            1702100, 1819832, 2449686, 1572662, 1899396, 2375882, 2438847, 1786962, 1836895,
            1433103, 1895301, 1912256, 2151557, 1566210, 2449245, 1572662, 2264357, 2029488,
            2419953, 1289252, 1274333, 1964670, 2448199, 1572662, 2412305, 1688488, 2445576,
            1572662, 2385051, 1261325, 2442092, 1572662, 1694905, 2353941, 2430393, 1572662,
            2267999, 2427338, 2131642, 2421470, 2031436, 2420686, 1907079, 1994619, 2002485,
            1730444

        ]
        
        # IDs de sinistros a serem excluídos da Avenida Jacu Pêssego (localizados muito longe das faixas)
        self.ids_excluidos_jacu_pessego = [
            2478422, 2463801, 2463984, 2466393, 2324963, 2336902, 2365028, 2396935, 2407728, 2394326
        ]
        
        # Coordenadas específicas a serem excluídas do Corredor Norte-Sul
        self.coordenadas_excluidas_corredor_norte_sul = [
            {'latitude': -23.5644132, 'longitude': -46.6408405},
            {'latitude': -23.5348821, 'longitude': -46.6329627},
            {'latitude': -23.564413, 'longitude': -46.64084}
        ]
        
        # Coordenadas específicas a serem excluídas do Minhocão
        self.coordenadas_excluidas_minhocao = [
            {'latitude': -23.5573694, 'longitude': -46.6383264}

        ]
        
        
        # Dados carregados
        self.df_acidentes = None
        self.gdf_acidentes = None
        self.gdf_faixas = None
        self.df_faixas = None
        
    def carregar_dados(self):
        """Carrega todos os dados necessários"""
        print("🔄 Carregando dados para geração do CSV de acidentes atribuidos (VERSÃO INCLUSIVA HÍBRIDA)...")
        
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
    
    def _obter_geometria_faixa_logradouro(self, faixa):
        """Obtém a geometria de uma faixa específica com buffer maior para logradouro"""
        try:
            nome_faixa = faixa.get('Principal', '')
            
            if self.gdf_faixas is not None and len(self.gdf_faixas) > 0:
                # Buscar por nome da rota principal
                faixa_shapefile = self.gdf_faixas[
                    self.gdf_faixas['Principal'].str.contains(nome_faixa, case=False, na=False)
                ]
                
                if len(faixa_shapefile) > 0:
                    geometria = faixa_shapefile.iloc[0].geometry
                    return geometria.buffer(self.raio_analise_logradouro / 100000)
                
                # Se não encontrar, usar a primeira geometria disponível
                geometria = self.gdf_faixas.iloc[0].geometry
                return geometria.buffer(self.raio_analise_logradouro / 100000)
            
            return None
            
        except Exception as e:
            print(f"      ⚠️ Erro ao obter geometria para {nome_faixa}: {e}")
            return None
    
    def _obter_geometria_faixa_buffer(self, faixa):
        """Obtém a geometria de uma faixa específica com buffer menor para buffer"""
        try:
            nome_faixa = faixa.get('Principal', '')
            
            if self.gdf_faixas is not None and len(self.gdf_faixas) > 0:
                # Buscar por nome da rota principal
                faixa_shapefile = self.gdf_faixas[
                    self.gdf_faixas['Principal'].str.contains(nome_faixa, case=False, na=False)
                ]
                
                if len(faixa_shapefile) > 0:
                    geometria = faixa_shapefile.iloc[0].geometry
                    return geometria.buffer(self.raio_analise_buffer / 100000)
                
                # Se não encontrar, usar a primeira geometria disponível
                geometria = self.gdf_faixas.iloc[0].geometry
                return geometria.buffer(self.raio_analise_buffer / 100000)
            
            return None
            
        except Exception as e:
            print(f"      ⚠️ Erro ao obter geometria para {nome_faixa}: {e}")
            return None
    
    def _obter_geometria_faixa_corredor(self, faixa):
        """Obtém a geometria de uma faixa específica com buffer de 30m para Corredor Norte-Sul"""
        try:
            nome_faixa = faixa.get('Principal', '')
            
            if self.gdf_faixas is not None and len(self.gdf_faixas) > 0:
                # Buscar por nome da rota principal
                faixa_shapefile = self.gdf_faixas[
                    self.gdf_faixas['Principal'].str.contains(nome_faixa, case=False, na=False)
                ]
                
                if len(faixa_shapefile) > 0:
                    geometria = faixa_shapefile.iloc[0].geometry
                    return geometria.buffer(self.raio_analise_corredor / 100000)
                
                # Se não encontrar, usar a primeira geometria disponível
                geometria = self.gdf_faixas.iloc[0].geometry
                return geometria.buffer(self.raio_analise_corredor / 100000)
            
            return None
            
        except Exception as e:
            print(f"      ⚠️ Erro ao obter geometria para {nome_faixa}: {e}")
            return None
    
    def _gerar_padroes_logradouro(self, nome_faixa):
        """Gera padrões de busca para logradouro baseado no nome da faixa"""
        # Limpar e normalizar o nome da faixa
        nome_limpo = nome_faixa.upper().strip()
        
        # Remover palavras comuns que podem variar
        palavras_remover = ['AVENIDA', 'RUA', 'VIA', 'ESTRADA', 'ALAMEDA', 'PRAÇA', 'LARGO']
        nome_base = nome_limpo
        for palavra in palavras_remover:
            nome_base = nome_base.replace(palavra, '').strip()
        
        # Gerar padrões de busca
        padroes = []
        
        # Padrão 1: Nome completo com AVENIDA
        padroes.append(f"AVENIDA {nome_base}")
        
        # Padrão 2: Nome completo com RUA
        padroes.append(f"RUA {nome_base}")
        
        # Padrão 3: Nome completo com VIA
        padroes.append(f"VIA {nome_base}")
        
        # Padrão 4: Apenas o nome base (sem prefixo)
        padroes.append(nome_base)
        
        # Padrão 5: Nome original completo
        padroes.append(nome_limpo)
        
        # Para casos especiais como Braz Leme
        if 'BRAZ LEME' in nome_limpo:
            padroes.extend(['BRAZ LEME', 'AVENIDA BRAZ LEME'])
        
        # Remover duplicatas e padrões vazios
        padroes = list(set([p for p in padroes if p.strip()]))
        
        return padroes
    
    def _filtrar_acidentes_por_logradouro(self, acidentes_periodo, nome_faixa):
        """Filtra acidentes por logradouro similar ao nome da faixa"""
        if len(acidentes_periodo) == 0:
            return acidentes_periodo
        
        # Verificar se existe coluna logradouro
        if 'logradouro' not in acidentes_periodo.columns:
            return acidentes_periodo
        
        # Casos especiais primeiro
        if 'Minhocão' in nome_faixa or 'Viaduto Pres Joao Goulart' in nome_faixa:
            # Para o Minhocão, usar critérios específicos
            acidentes_logradouro = acidentes_periodo[
                acidentes_periodo['logradouro'].str.contains(
                    '|'.join(self.logradouros_minhocao), 
                    case=False, 
                    na=False
                )
            ]
            return acidentes_logradouro
        
        if 'Corredor Norte-Sul' in nome_faixa:
            # Para o Corredor Norte-Sul, usar critérios específicos
            acidentes_logradouro = acidentes_periodo[
                acidentes_periodo['logradouro'].str.contains(
                    '|'.join(self.logradouros_corredor_norte_sul), 
                    case=False, 
                    na=False
                )
            ]
            return acidentes_logradouro
        
        if 'Jacu Pessego' in nome_faixa or 'Avenida Jacu Pessego' in nome_faixa:
            # Para a Avenida Jacu Pêssego, usar critérios específicos
            acidentes_logradouro = acidentes_periodo[
                acidentes_periodo['logradouro'].str.contains(
                    '|'.join(self.logradouros_jacu_pessego), 
                    case=False, 
                    na=False
                )
            ]
            return acidentes_logradouro
        
        # Para outras faixas, gerar padrões baseados no nome
        padroes = self._gerar_padroes_logradouro(nome_faixa)
        
        # Criar expressão regular para busca
        regex_pattern = '|'.join([re.escape(padrao) for padrao in padroes])
        
        # Filtrar acidentes
        acidentes_logradouro = acidentes_periodo[
            acidentes_periodo['logradouro'].str.contains(
                regex_pattern, 
                case=False, 
                na=False,
                regex=True
            )
        ]
        
        return acidentes_logradouro
    
    def _filtrar_acidentes_por_buffer(self, acidentes_periodo, geometria_faixa):
        """Filtra acidentes por buffer de 10 metros"""
        if len(acidentes_periodo) == 0:
            return acidentes_periodo
        
        # Filtrar acidentes dentro do buffer
        acidentes_buffer = acidentes_periodo[acidentes_periodo.geometry.within(geometria_faixa)]
        
        return acidentes_buffer
    
    def _filtrar_ids_excluidos_corredor_norte_sul(self, acidentes, nome_faixa):
        """Filtra IDs de sinistros que devem ser excluídos do Corredor Norte-Sul"""
        if 'Corredor Norte-Sul' not in nome_faixa:
            return acidentes
        
        if len(acidentes) == 0:
            return acidentes
        
        # Filtrar acidentes excluindo os IDs específicos
        acidentes_filtrados = acidentes[~acidentes['id_sinistro'].isin(self.ids_excluidos_corredor_norte_sul)]
        
        # Contar quantos foram excluídos
        acidentes_excluidos = len(acidentes) - len(acidentes_filtrados)
        if acidentes_excluidos > 0:
            print(f"         🚫 Excluídos {acidentes_excluidos} sinistros específicos do Corredor Norte-Sul")
        
        return acidentes_filtrados
    
    def _filtrar_coordenadas_excluidas_corredor_norte_sul(self, acidentes, nome_faixa):
        """Filtra acidentes com coordenadas específicas que devem ser excluídos do Corredor Norte-Sul"""
        if 'Corredor Norte-Sul' not in nome_faixa:
            return acidentes
        
        if len(acidentes) == 0:
            return acidentes
        
        # Criar máscara para coordenadas a serem excluídas
        mascara_exclusao = pd.Series([False] * len(acidentes), index=acidentes.index)
        
        # Verificar cada coordenada específica
        for coord_excluida in self.coordenadas_excluidas_corredor_norte_sul:
            lat_excluida = coord_excluida['latitude']
            lon_excluida = coord_excluida['longitude']
            
            # Criar máscara para esta coordenada específica
            mascara_coord = (
                (acidentes['latitude'] == lat_excluida) & 
                (acidentes['longitude'] == lon_excluida)
            )
            
            # Adicionar à máscara geral de exclusão
            mascara_exclusao = mascara_exclusao | mascara_coord
        
        # Filtrar acidentes excluindo as coordenadas específicas
        acidentes_filtrados = acidentes[~mascara_exclusao]
        
        # Contar quantos foram excluídos
        acidentes_excluidos = len(acidentes) - len(acidentes_filtrados)
        if acidentes_excluidos > 0:
            print(f"         🚫 Excluídos {acidentes_excluidos} acidentes com coordenadas específicas do Corredor Norte-Sul")
        
        return acidentes_filtrados
    
    def _filtrar_ids_excluidos_jacu_pessego(self, acidentes, nome_faixa):
        """Filtra IDs de sinistros que devem ser excluídos da Avenida Jacu Pêssego"""
        if 'Jacu Pêssego' not in nome_faixa and 'Avenida Jacu Pessego' not in nome_faixa:
            return acidentes
        
        if len(acidentes) == 0:
            return acidentes
        
        # Filtrar acidentes excluindo os IDs específicos
        acidentes_filtrados = acidentes[~acidentes['id_sinistro'].isin(self.ids_excluidos_jacu_pessego)]
        
        # Contar quantos foram excluídos
        acidentes_excluidos = len(acidentes) - len(acidentes_filtrados)
        if acidentes_excluidos > 0:
            print(f"         🚫 Excluídos {acidentes_excluidos} sinistros específicos da Avenida Jacu Pêssego")
        
        return acidentes_filtrados
    
    def _filtrar_coordenadas_excluidas_minhocao(self, acidentes, nome_faixa):
        """Filtra acidentes com coordenadas específicas que devem ser excluídos do Minhocão"""
        if 'Minhocão' not in nome_faixa and 'Viaduto Pres Joao Goulart (Minhocão)' not in nome_faixa:
            return acidentes
        
        if len(acidentes) == 0:
            return acidentes
        
        # Criar máscara para coordenadas a serem excluídas
        mascara_exclusao = pd.Series([False] * len(acidentes), index=acidentes.index)
        
        # Verificar cada coordenada específica
        for coord_excluida in self.coordenadas_excluidas_minhocao:
            lat_excluida = coord_excluida['latitude']
            lon_excluida = coord_excluida['longitude']
            
            # Criar máscara para esta coordenada específica
            mascara_coord = (
                (acidentes['latitude'] == lat_excluida) & 
                (acidentes['longitude'] == lon_excluida)
            )
            
            # Adicionar à máscara geral de exclusão
            mascara_exclusao = mascara_exclusao | mascara_coord
        
        # Filtrar acidentes excluindo as coordenadas específicas
        acidentes_filtrados = acidentes[~mascara_exclusao]
        
        # Contar quantos foram excluídos
        acidentes_excluidos = len(acidentes) - len(acidentes_filtrados)
        if acidentes_excluidos > 0:
            print(f"         🚫 Excluídos {acidentes_excluidos} acidentes com coordenadas específicas do Minhocão")
        
        return acidentes_filtrados
    
    def _validar_acidentes_logradouro_espacialmente_hibrido(self, acidentes_logradouro, geometria_faixa_logradouro, geometria_faixa_buffer, geometria_faixa_corredor, nome_faixa):
        """Valida espacialmente os acidentes encontrados por logradouro com regras específicas por faixa"""
        if len(acidentes_logradouro) == 0:
            return acidentes_logradouro
        
        # CASO ESPECIAL 1: Minhocão - Apenas logradouro (sem validação espacial)
        if 'Minhocão' in nome_faixa or 'Viaduto Pres Joao Goulart' in nome_faixa:
            print(f"         🏗️ Minhocão: Apenas logradouro (sem validação espacial)")
            # Aplicar filtro de coordenadas específicas para o Minhocão
            acidentes_logradouro = self._filtrar_coordenadas_excluidas_minhocao(acidentes_logradouro, nome_faixa)
            return acidentes_logradouro
        
        # CASO ESPECIAL 2: Corredor Norte-Sul - Logradouros específicos + buffer 10m como validação
        if 'Corredor Norte-Sul' in nome_faixa:
            print(f"         🛣️ Corredor Norte-Sul: Logradouros específicos + buffer 10m como validação")
            # Para o Corredor Norte-Sul, usar buffer de 10m como validação espacial
            acidentes_logradouro_validados = acidentes_logradouro[
                acidentes_logradouro.geometry.within(geometria_faixa_corredor)
            ]
            # Aplicar filtro de IDs excluídos
            acidentes_logradouro_validados = self._filtrar_ids_excluidos_corredor_norte_sul(acidentes_logradouro_validados, nome_faixa)
            return acidentes_logradouro_validados
        
        # CASO ESPECIAL 3: Avenida Jacu Pêssego - Logradouros específicos + buffer 10m como validação
        if 'Jacu Pêssego' in nome_faixa or 'Avenida Jacu Pessego' in nome_faixa:
            print(f"         🛣️ Avenida Jacu Pêssego: Logradouros específicos + buffer 10m como validação")
            # Para a Avenida Jacu Pêssego, usar buffer de 10m como validação espacial (mesmo que Corredor Norte-Sul)
            acidentes_logradouro_validados = acidentes_logradouro[
                acidentes_logradouro.geometry.within(geometria_faixa_corredor)
            ]
            # Aplicar filtro de IDs excluídos
            acidentes_logradouro_validados = self._filtrar_ids_excluidos_jacu_pessego(acidentes_logradouro_validados, nome_faixa)
            return acidentes_logradouro_validados
        
        # CASO GERAL: Outras faixas - Buffer maior (30m) para validação espacial
        print(f"         🛣️ {nome_faixa}: Buffer maior (30m) para validação espacial")
        acidentes_logradouro_validados = acidentes_logradouro[
            acidentes_logradouro.geometry.within(geometria_faixa_logradouro)
        ]
        
        return acidentes_logradouro_validados
    
    def _determinar_raio_atribuicao(self, metodo_atribuicao):
        """Determina o raio de atribuição baseado no método"""
        if metodo_atribuicao == 'LOGRADOURO_MINHAOCAO':
            return 'LOGRADOURO'  # Minhocão: apenas logradouro (sem validação espacial)
        elif metodo_atribuicao == 'LOGRADOURO_CORREDOR':
            return 'LOGRADOURO'  # Corredor Norte-Sul: logradouro (com validação espacial 10m)
        elif metodo_atribuicao == 'BUFFER_CORREDOR':
            return self.raio_analise_buffer  # 10m para Corredor Norte-Sul (buffer como fallback)
        elif metodo_atribuicao == 'LOGRADOURO_JACU_PESSEGO':
            return 'LOGRADOURO'  # Avenida Jacu Pêssego: logradouro (com validação espacial 10m)
        elif metodo_atribuicao == 'BUFFER_JACU_PESSEGO':
            return self.raio_analise_buffer  # 10m para Avenida Jacu Pêssego (buffer como fallback)
        elif metodo_atribuicao == 'LOGRADOURO_HIBRIDO':
            return self.raio_analise_logradouro  # 30m para outras faixas
        else:  # BUFFER_HIBRIDO
            return self.raio_analise_buffer  # 10m para buffer
    
    def _processar_acidentes_corredor_norte_sul(self, geometria_faixa_buffer, acidentes_periodo, nome_faixa, periodo_relativo, data_implementacao, periodos):
        """Processa acidentes do Corredor Norte-Sul usando estratégia inclusiva anterior (logradouro + buffer como fallback)"""
        lista_acidentes = []
        
        # MÉTODO 1: Filtrar por logradouro específico do Corredor Norte-Sul
        acidentes_logradouro = self._filtrar_acidentes_por_logradouro(acidentes_periodo, nome_faixa)
        
        # MÉTODO 2: Filtrar por buffer (para todos os acidentes)
        acidentes_buffer = self._filtrar_acidentes_por_buffer(acidentes_periodo, geometria_faixa_buffer)
        
        # FILTRO ESPECÍFICO: Excluir IDs específicos do Corredor Norte-Sul
        acidentes_logradouro = self._filtrar_ids_excluidos_corredor_norte_sul(acidentes_logradouro, nome_faixa)
        acidentes_buffer = self._filtrar_ids_excluidos_corredor_norte_sul(acidentes_buffer, nome_faixa)
        
        # FILTRO ESPECÍFICO: Excluir coordenadas específicas do Corredor Norte-Sul
        acidentes_logradouro = self._filtrar_coordenadas_excluidas_corredor_norte_sul(acidentes_logradouro, nome_faixa)
        acidentes_buffer = self._filtrar_coordenadas_excluidas_corredor_norte_sul(acidentes_buffer, nome_faixa)
        
        # COMBINAR AMBOS OS MÉTODOS (evitar duplicatas) - ESTRATÉGIA INCLUSIVA ANTERIOR
        # Criar conjunto de IDs únicos de cada método
        ids_logradouro = set(acidentes_logradouro['id_sinistro'].unique())
        ids_buffer = set(acidentes_buffer['id_sinistro'].unique())
        
        # IDs únicos de cada método
        ids_apenas_logradouro = ids_logradouro - ids_buffer
        ids_apenas_buffer = ids_buffer - ids_logradouro
        ids_ambos = ids_logradouro & ids_buffer
        
        # Estatísticas da estratégia inclusiva anterior para Corredor Norte-Sul
        total_logradouro = len(ids_apenas_logradouro)
        total_buffer = len(ids_apenas_buffer)
        total_ambos = len(ids_ambos)
        total_geral = total_logradouro + total_buffer + total_ambos
        
        print(f"      🔍 Estratégia INCLUSIVA ANTERIOR (Corredor Norte-Sul):")
        print(f"         📝 Apenas logradouro: {total_logradouro} acidentes")
        print(f"         📍 Apenas buffer (10m): {total_buffer} acidentes")
        print(f"         🔄 Ambos métodos: {total_ambos} acidentes")
        print(f"         📊 Total único: {total_geral} acidentes")
        
        # Processar acidentes encontrados apenas por logradouro
        if total_logradouro > 0:
            acidentes_logradouro_unicos = acidentes_logradouro[acidentes_logradouro['id_sinistro'].isin(ids_apenas_logradouro)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_logradouro_unicos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'LOGRADOURO_CORREDOR'
            ))
        
        # Processar acidentes encontrados apenas por buffer
        if total_buffer > 0:
            acidentes_buffer_unicos = acidentes_buffer[acidentes_buffer['id_sinistro'].isin(ids_apenas_buffer)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_buffer_unicos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'BUFFER_CORREDOR'
            ))
        
        # Processar acidentes encontrados por ambos os métodos (priorizar logradouro)
        if total_ambos > 0:
            acidentes_ambos = acidentes_logradouro[acidentes_logradouro['id_sinistro'].isin(ids_ambos)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_ambos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'LOGRADOURO_CORREDOR'
            ))
        
        return lista_acidentes
    
    def _processar_acidentes_jacu_pessego(self, geometria_faixa_buffer, acidentes_periodo, nome_faixa, periodo_relativo, data_implementacao, periodos):
        """Processa acidentes da Avenida Jacu Pêssego usando estratégia inclusiva similar ao Corredor Norte-Sul"""
        lista_acidentes = []
        
        # MÉTODO 1: Filtrar por logradouro específico da Avenida Jacu Pêssego
        acidentes_logradouro = self._filtrar_acidentes_por_logradouro(acidentes_periodo, nome_faixa)
        
        # MÉTODO 2: Filtrar por buffer (para todos os acidentes)
        acidentes_buffer = self._filtrar_acidentes_por_buffer(acidentes_periodo, geometria_faixa_buffer)
        
        # FILTRO ESPECÍFICO: Excluir IDs específicos da Avenida Jacu Pêssego
        acidentes_logradouro = self._filtrar_ids_excluidos_jacu_pessego(acidentes_logradouro, nome_faixa)
        acidentes_buffer = self._filtrar_ids_excluidos_jacu_pessego(acidentes_buffer, nome_faixa)
        
        # COMBINAR AMBOS OS MÉTODOS (evitar duplicatas) - ESTRATÉGIA INCLUSIVA SIMILAR AO CORREDOR NORTE-SUL
        # Criar conjunto de IDs únicos de cada método
        ids_logradouro = set(acidentes_logradouro['id_sinistro'].unique())
        ids_buffer = set(acidentes_buffer['id_sinistro'].unique())
        
        # IDs únicos de cada método
        ids_apenas_logradouro = ids_logradouro - ids_buffer
        ids_apenas_buffer = ids_buffer - ids_logradouro
        ids_ambos = ids_logradouro & ids_buffer
        
        # Estatísticas da estratégia inclusiva para Avenida Jacu Pêssego
        total_logradouro = len(ids_apenas_logradouro)
        total_buffer = len(ids_apenas_buffer)
        total_ambos = len(ids_ambos)
        total_geral = total_logradouro + total_buffer + total_ambos
        
        print(f"      🔍 Estratégia INCLUSIVA (Avenida Jacu Pêssego):")
        print(f"         📝 Apenas logradouro: {total_logradouro} acidentes")
        print(f"         📍 Apenas buffer (10m): {total_buffer} acidentes")
        print(f"         🔄 Ambos métodos: {total_ambos} acidentes")
        print(f"         📊 Total único: {total_geral} acidentes")
        
        # Processar acidentes encontrados apenas por logradouro
        if total_logradouro > 0:
            acidentes_logradouro_unicos = acidentes_logradouro[acidentes_logradouro['id_sinistro'].isin(ids_apenas_logradouro)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_logradouro_unicos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'LOGRADOURO_JACU_PESSEGO'
            ))
        
        # Processar acidentes encontrados apenas por buffer
        if total_buffer > 0:
            acidentes_buffer_unicos = acidentes_buffer[acidentes_buffer['id_sinistro'].isin(ids_apenas_buffer)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_buffer_unicos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'BUFFER_JACU_PESSEGO'
            ))
        
        # Processar acidentes encontrados por ambos os métodos (priorizar logradouro)
        if total_ambos > 0:
            acidentes_ambos = acidentes_logradouro[acidentes_logradouro['id_sinistro'].isin(ids_ambos)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_ambos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'LOGRADOURO_JACU_PESSEGO'
            ))
        
        return lista_acidentes
    
    def _processar_acidentes_inclusivo_hibrido(self, geometria_faixa_logradouro, geometria_faixa_buffer, geometria_faixa_corredor, acidentes_periodo, nome_faixa, periodo_relativo, data_implementacao, periodos):
        """Processa acidentes usando estratégia inclusiva híbrida (buffer maior para logradouro, menor para buffer)"""
        
        if 'Corredor Norte-Sul' in nome_faixa:
            return self._processar_acidentes_corredor_norte_sul(
                geometria_faixa_buffer, acidentes_periodo, nome_faixa, periodo_relativo, data_implementacao, periodos
            )
        
        if 'Jacu Pêssego' in nome_faixa or 'Avenida Jacu Pessego' in nome_faixa:
            return self._processar_acidentes_jacu_pessego(
                geometria_faixa_buffer, acidentes_periodo, nome_faixa, periodo_relativo, data_implementacao, periodos
            )
        
        lista_acidentes = []
        
        # MÉTODO 1: Filtrar por logradouro (quando disponível)
        acidentes_logradouro = self._filtrar_acidentes_por_logradouro(acidentes_periodo, nome_faixa)
        
        # VALIDAÇÃO ESPACIAL HÍBRIDA: Verificar se acidentes por logradouro estão dentro do buffer apropriado
        acidentes_logradouro_validados = self._validar_acidentes_logradouro_espacialmente_hibrido(
            acidentes_logradouro, geometria_faixa_logradouro, geometria_faixa_buffer, geometria_faixa_corredor, nome_faixa
        )
        
        # MÉTODO 2: Filtrar por buffer menor (10m) para todos os acidentes
        acidentes_buffer = self._filtrar_acidentes_por_buffer(acidentes_periodo, geometria_faixa_buffer)
        
        # ESTRATÉGIA HÍBRIDA: COMBINAR DE FORMA INCLUSIVA COM BUFFERS DIFERENTES
        # Criar conjunto de IDs únicos de cada método
        ids_logradouro_validado = set(acidentes_logradouro_validados['id_sinistro'].unique())
        ids_buffer = set(acidentes_buffer['id_sinistro'].unique())
        
        # IDs únicos de cada método
        ids_apenas_logradouro = ids_logradouro_validado - ids_buffer
        ids_apenas_buffer = ids_buffer - ids_logradouro_validado
        ids_ambos = ids_logradouro_validado & ids_buffer
        
        # Estatísticas da estratégia inclusiva híbrida
        total_logradouro = len(ids_apenas_logradouro)
        total_buffer = len(ids_apenas_buffer)
        total_ambos = len(ids_ambos)
        total_geral = total_logradouro + total_buffer + total_ambos
        
        # Contar acidentes rejeitados por validação espacial
        acidentes_rejeitados_espacial = len(acidentes_logradouro) - len(acidentes_logradouro_validados)
        
        print(f"      🔍 Estratégia INCLUSIVA HÍBRIDA:")
        if 'Minhocão' in nome_faixa or 'Viaduto Pres Joao Goulart' in nome_faixa:
            print(f"         📝 Apenas logradouro (sem validação): {total_logradouro} acidentes")
        else:
            print(f"         📝 Apenas logradouro (30m): {total_logradouro} acidentes")
        print(f"         📍 Apenas buffer (10m): {total_buffer} acidentes")
        print(f"         🔄 Ambos métodos: {total_ambos} acidentes")
        print(f"         📊 Total único: {total_geral} acidentes")
        print(f"         ❌ Rejeitados por validação espacial: {acidentes_rejeitados_espacial} acidentes")
        
        # Processar acidentes encontrados apenas por logradouro (com validação específica por faixa)
        if total_logradouro > 0:
            acidentes_logradouro_unicos = acidentes_logradouro_validados[acidentes_logradouro_validados['id_sinistro'].isin(ids_apenas_logradouro)]
            # Determinar método de atribuição baseado na faixa
            if 'Minhocão' in nome_faixa or 'Viaduto Pres Joao Goulart' in nome_faixa:
                metodo_logradouro = 'LOGRADOURO_MINHAOCAO'
                # Aplicar filtro de coordenadas específicas para o Minhocão
                acidentes_logradouro_unicos = self._filtrar_coordenadas_excluidas_minhocao(acidentes_logradouro_unicos, nome_faixa)
            else:
                metodo_logradouro = 'LOGRADOURO_HIBRIDO'
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_logradouro_unicos, nome_faixa, periodo_relativo, data_implementacao, periodos, metodo_logradouro
            ))
        
        # Processar acidentes encontrados apenas por buffer (buffer menor)
        if total_buffer > 0:
            acidentes_buffer_unicos = acidentes_buffer[acidentes_buffer['id_sinistro'].isin(ids_apenas_buffer)]
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_buffer_unicos, nome_faixa, periodo_relativo, data_implementacao, periodos, 'BUFFER_HIBRIDO'
            ))
        
        # Processar acidentes encontrados por ambos os métodos (priorizar logradouro com validação específica)
        if total_ambos > 0:
            acidentes_ambos = acidentes_logradouro_validados[acidentes_logradouro_validados['id_sinistro'].isin(ids_ambos)]
            # Determinar método de atribuição baseado na faixa
            if 'Minhocão' in nome_faixa or 'Viaduto Pres Joao Goulart' in nome_faixa:
                metodo_logradouro = 'LOGRADOURO_MINHAOCAO'
                # Aplicar filtro de coordenadas específicas para o Minhocão
                acidentes_ambos = self._filtrar_coordenadas_excluidas_minhocao(acidentes_ambos, nome_faixa)
            else:
                metodo_logradouro = 'LOGRADOURO_HIBRIDO'
            lista_acidentes.extend(self._processar_lista_acidentes(
                acidentes_ambos, nome_faixa, periodo_relativo, data_implementacao, periodos, metodo_logradouro
            ))
        
        return lista_acidentes
    
    def _processar_lista_acidentes(self, acidentes, nome_faixa, periodo_relativo, data_implementacao, periodos, metodo_atribuicao):
        """Processa uma lista de acidentes e retorna dados formatados"""
        if len(acidentes) == 0:
            return []
        
        # Pegar apenas um registro por sinistro (evitar duplicatas)
        sinistros_unicos = acidentes.groupby('id_sinistro').first().reset_index()
        
        # Preparar dados para o CSV
        lista_acidentes = []
        
        for idx, acidente in sinistros_unicos.iterrows():
            # Informações básicas do acidente
            acidente_info = {
                'id_sinistro': acidente.get('id_sinistro', ''),
                'nome_faixa_azul': nome_faixa,
                'periodo_relativo': periodo_relativo,
                'data_acidente': acidente.get('data_acidente', ''),
                'data_implementacao_faixa': data_implementacao.strftime('%d/%m/%Y'),
                'tipo_analise_periodo': periodos['tipo_analise'],
                'periodo_antes_dias': periodos['periodo_antes'],
                'periodo_depois_dias': periodos['periodo_depois'],
                'latitude': acidente.get('latitude', ''),
                'longitude': acidente.get('longitude', ''),
                'raio_atribuicao_metros': self._determinar_raio_atribuicao(metodo_atribuicao),
                'metodo_atribuicao': metodo_atribuicao,
            }
            
            # Informações detalhadas do acidente
            if 'tipo_de vítima' in sinistros_unicos.columns:
                acidente_info['tipo_vitima'] = acidente.get('tipo_de vítima', '')
            else:
                acidente_info['tipo_vitima'] = ''
            
            # Contar vítimas por gravidade de lesão usando gravidade_lesao
            if 'gravidade_lesao' in sinistros_unicos.columns:
                # Obter todos os registros do mesmo sinistro para contar gravidades
                registros_sinistro = sinistros_unicos[sinistros_unicos['id_sinistro'] == acidente['id_sinistro']]
                
                # Contar cada tipo de gravidade
                acidente_info['vitimas_fatais'] = len(registros_sinistro[registros_sinistro['gravidade_lesao'] == 'FATAL'])
                acidente_info['vitimas_graves'] = len(registros_sinistro[registros_sinistro['gravidade_lesao'] == 'GRAVE'])
                acidente_info['vitimas_leves'] = len(registros_sinistro[registros_sinistro['gravidade_lesao'] == 'LEVE'])
                acidente_info['vitimas_nao_disponivel'] = len(registros_sinistro[registros_sinistro['gravidade_lesao'] == 'NAO DISPONIVEL'])
            else:
                acidente_info['vitimas_fatais'] = 0
                acidente_info['vitimas_graves'] = 0
                acidente_info['vitimas_leves'] = 0
                acidente_info['vitimas_nao_disponivel'] = 0
            
            # Informações adicionais se disponíveis (excluindo colunas solicitadas)
            campos_adicionais = [
                'logradouro', 'municipio'
            ]
            
            for campo in campos_adicionais:
                if campo in sinistros_unicos.columns:
                    acidente_info[campo] = acidente.get(campo, '')
                else:
                    acidente_info[campo] = ''
            
            # Calcular distância da data de implementação
            if pd.notna(acidente.get('data_acidente')):
                dias_da_implementacao = (acidente['data_acidente'] - data_implementacao).days
                acidente_info['dias_da_implementacao'] = dias_da_implementacao
            else:
                acidente_info['dias_da_implementacao'] = ''
            
            lista_acidentes.append(acidente_info)
        
        return lista_acidentes
    
    def _adicionar_faixa_sem_acidentes(self, lista_acidentes_atribuidos, nome_principal, data_implementacao_media, periodos):
        """Adiciona registros neutros para uma faixa que não teve acidentes em nenhum período"""
        print(f"      📝 Adicionando registros neutros para {nome_principal} (0 acidentes em ambos os períodos)")
        
        # Adicionar registro neutro para ANTES
        self._adicionar_registro_neutro(lista_acidentes_atribuidos, nome_principal, "ANTES", data_implementacao_media, periodos)
        
        # Adicionar registro neutro para DEPOIS
        self._adicionar_registro_neutro(lista_acidentes_atribuidos, nome_principal, "DEPOIS", data_implementacao_media, periodos)
    
    def _adicionar_registro_neutro(self, lista_acidentes_atribuidos, nome_principal, periodo_relativo, data_implementacao_media, periodos):
        """Adiciona um registro neutro (0 acidentes) para uma faixa em um período específico"""
        registro_neutro = {
            'id_sinistro': 'NEUTRO_REGISTRO',  # Identificador especial para registros neutros
            'nome_faixa_azul': nome_principal,
            'periodo_relativo': periodo_relativo,
            'data_acidente': 'N/A',  # Identificador especial para registros neutros
            'data_implementacao_faixa': data_implementacao_media.strftime('%d/%m/%Y'),
            'tipo_analise_periodo': periodos['tipo_analise'],
            'periodo_antes_dias': periodos['periodo_antes'],
            'periodo_depois_dias': periodos['periodo_depois'],
            'latitude': 'N/A',  # Identificador especial para registros neutros
            'longitude': 'N/A',  # Identificador especial para registros neutros
            'raio_atribuicao_metros': 'N/A',  # Não aplicável para registros neutros
            'metodo_atribuicao': 'NEUTRO',  # Método especial para registros neutros
            'tipo_vitima': 'N/A',  # Identificador especial para registros neutros
            'vitimas_fatais': 0,
            'vitimas_graves': 0,
            'vitimas_leves': 0,
            'vitimas_nao_disponivel': 0,
            'logradouro': 'N/A',  # Identificador especial para registros neutros
            'municipio': 'N/A',  # Identificador especial para registros neutros
            'dias_da_implementacao': 'N/A'  # Identificador especial para registros neutros
        }
        
        lista_acidentes_atribuidos.append(registro_neutro)
    
    
    def gerar_csv_acidentes_atribuidos(self, arquivo_saida="acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv"):
        """Gera CSV com todos os acidentes atribuidos a cada faixa azul - VERSÃO INCLUSIVA HÍBRIDA"""
        print("\n🔍 Gerando CSV com acidentes atribuidos as faixas azuis (VERSÃO INCLUSIVA HÍBRIDA)...")
        print("🔧 ESTRATÉGIA: Inclusiva Híbrida (buffer 30m para logradouro, 10m para buffer)")
        print("📍 Objetivo: Balancear precisão espacial com captura de dados")
        print("🔄 Processo:")
        print("   1. Tentar filtrar por logradouro (quando disponível)")
        print("   2. Validar espacialmente com regras específicas por faixa:")
        print("      • Minhocão: Apenas logradouro (sem validação espacial)")
        print("      • Corredor Norte-Sul: Estratégia inclusiva anterior (logradouro + buffer como fallback)")
        print("      • Outras faixas: Buffer 30m para validação (logradouro), 10m para buffer")
        print("   3. Usar buffer 10m para acidentes sem logradouro")
        print("   4. Combinar ambos os métodos com validação específica por faixa")
        print("   5. EXCEÇÕES IMPLEMENTADAS:")
        print("      • Minhocão: Sem validação espacial (apenas logradouro)")
        print("      • Minhocão: Exclusão de coordenadas específicas (lat/lon exatas)")
        print("      • Corredor Norte-Sul: Estratégia inclusiva anterior (logradouro + buffer como fallback)")
        print("      • Corredor Norte-Sul: Exclusão de IDs específicos (localizados muito longe das faixas)")
        print("      • Corredor Norte-Sul: Exclusão de coordenadas específicas (lat/lon exatas)")
        print("      • Avenida Jacu Pêssego: Estratégia inclusiva similar ao Corredor Norte-Sul")
        print("      • Avenida Jacu Pêssego: Logradouros específicos (AVENIDA JACU PÊSSEGO, etc.)")
        print("      • Avenida Jacu Pêssego: Exclusão de IDs específicos (localizados muito longe das faixas)")
        print("   6. INCLUIR TODAS AS FAIXAS: Mesmo faixas com 0 acidentes serão incluídas como neutras")
        print("   7. REGISTROS NEUTROS: Faixas sem acidentes recebem registros especiais:")
        print("      • id_sinistro: 'NEUTRO_REGISTRO'")
        print("      • data_acidente: 'N/A'")
        print("      • latitude/longitude: 'N/A'")
        print("      • metodo_atribuicao: 'NEUTRO'")
        print("      • Todas as vítimas: 0")
        print("      • Mantidos para análise completa de todas as faixas")
        
        lista_acidentes_atribuidos = []
        faixas_processadas = []  # Para rastrear quais faixas foram processadas
        
        # Agrupar faixas por Principal
        grupos_principal = self.df_faixas.groupby('Principal')
        
        for nome_principal, grupo_faixas in grupos_principal:
            print(f"   📊 Processando: {nome_principal} ({len(grupo_faixas)} segmentos)")
            
            # Calcular data média de implementação
            data_implementacao_media = grupo_faixas['Data de Implementação'].mean()
            
            # Calcular períodos adaptativos
            periodos = self._calcular_periodos_adaptativos(data_implementacao_media)
            
            # Definir períodos de análise
            periodo_antes_inicio = data_implementacao_media - timedelta(days=periodos['periodo_antes'])
            periodo_antes_fim = data_implementacao_media
            periodo_depois_inicio = data_implementacao_media
            periodo_depois_fim = data_implementacao_media + timedelta(days=periodos['periodo_depois'])
            
            # Consolidar geometrias com buffers diferentes
            geometrias_logradouro = []
            geometrias_buffer = []
            geometrias_corredor = []
            for idx, faixa in grupo_faixas.iterrows():
                geometria_logradouro = self._obter_geometria_faixa_logradouro(faixa)
                geometria_buffer_faixa = self._obter_geometria_faixa_buffer(faixa)
                geometria_corredor_faixa = self._obter_geometria_faixa_corredor(faixa)
                if geometria_logradouro is not None:
                    geometrias_logradouro.append(geometria_logradouro)
                if geometria_buffer_faixa is not None:
                    geometrias_buffer.append(geometria_buffer_faixa)
                if geometria_corredor_faixa is not None:
                    geometrias_corredor.append(geometria_corredor_faixa)
            
            if not geometrias_logradouro or not geometrias_buffer or not geometrias_corredor:
                print(f"      ⚠️ Nenhuma geometria válida para {nome_principal}")
                # Mesmo sem geometria válida, vamos incluir a faixa com 0 acidentes
                self._adicionar_faixa_sem_acidentes(lista_acidentes_atribuidos, nome_principal, data_implementacao_media, periodos)
                faixas_processadas.append(nome_principal)
                continue
            
            # Unir geometrias com buffers diferentes
            geometria_consolidada_logradouro = unary_union(geometrias_logradouro)
            geometria_consolidada_buffer = unary_union(geometrias_buffer)
            geometria_consolidada_corredor = unary_union(geometrias_corredor)
            
            # Processar acidentes ANTES da implementação (INCLUSIVO HÍBRIDO)
            acidentes_antes_periodo = self.gdf_acidentes[
                (self.gdf_acidentes['data_acidente'] >= periodo_antes_inicio) &
                (self.gdf_acidentes['data_acidente'] <= periodo_antes_fim)
            ].copy()
            
            acidentes_antes = self._processar_acidentes_inclusivo_hibrido(
                geometria_consolidada_logradouro, geometria_consolidada_buffer, geometria_consolidada_corredor, acidentes_antes_periodo, nome_principal, 
                "ANTES", data_implementacao_media, periodos
            )
            lista_acidentes_atribuidos.extend(acidentes_antes)
            
            # Processar acidentes DEPOIS da implementação (INCLUSIVO HÍBRIDO)
            acidentes_depois_periodo = self.gdf_acidentes[
                (self.gdf_acidentes['data_acidente'] >= periodo_depois_inicio) &
                (self.gdf_acidentes['data_acidente'] <= periodo_depois_fim)
            ].copy()
            
            acidentes_depois = self._processar_acidentes_inclusivo_hibrido(
                geometria_consolidada_logradouro, geometria_consolidada_buffer, geometria_consolidada_corredor, acidentes_depois_periodo, nome_principal, 
                "DEPOIS", data_implementacao_media, periodos
            )
            lista_acidentes_atribuidos.extend(acidentes_depois)
            
            # Verificar se a faixa teve acidentes em ambos os períodos
            tem_acidentes_antes = len(acidentes_antes) > 0
            tem_acidentes_depois = len(acidentes_depois) > 0
            
            # Se não teve acidentes em algum período, adicionar registro neutro
            if not tem_acidentes_antes:
                print(f"      📝 Adicionando registro neutro ANTES para {nome_principal} (0 acidentes)")
                self._adicionar_registro_neutro(lista_acidentes_atribuidos, nome_principal, "ANTES", data_implementacao_media, periodos)
            
            if not tem_acidentes_depois:
                print(f"      📝 Adicionando registro neutro DEPOIS para {nome_principal} (0 acidentes)")
                self._adicionar_registro_neutro(lista_acidentes_atribuidos, nome_principal, "DEPOIS", data_implementacao_media, periodos)
            
            faixas_processadas.append(nome_principal)
        
        # Criar DataFrame final
        df_acidentes_atribuidos = pd.DataFrame(lista_acidentes_atribuidos)
        
        # Salvar CSV
        df_acidentes_atribuidos.to_csv(arquivo_saida, index=False, encoding='utf-8-sig')
        
        print(f"\n✅ CSV INCLUSIVO HÍBRIDO gerado com sucesso!")
        print(f"   📁 Arquivo: {arquivo_saida}")
        print(f"   📊 Total de acidentes atribuidos: {len(df_acidentes_atribuidos)}")
        print(f"   🗺️ Faixas processadas: {len(grupos_principal)}")
        
        # Estatísticas resumidas
        self._imprimir_estatisticas_csv(df_acidentes_atribuidos)
        
        return df_acidentes_atribuidos
    
    def _imprimir_estatisticas_csv(self, df_acidentes):
        """Imprime estatísticas do CSV gerado"""
        print(f"\n📊 ESTATÍSTICAS DO CSV INCLUSIVO HÍBRIDO:")
        print(f"   • Total de acidentes: {len(df_acidentes)}")
        
        # Estatísticas por período
        acidentes_antes = len(df_acidentes[df_acidentes['periodo_relativo'] == 'ANTES'])
        acidentes_depois = len(df_acidentes[df_acidentes['periodo_relativo'] == 'DEPOIS'])
        
        print(f"   • Acidentes ANTES da implementação: {acidentes_antes}")
        print(f"   • Acidentes DEPOIS da implementação: {acidentes_depois}")
        
        # Estatísticas por faixa
        faixas_com_acidentes = df_acidentes['nome_faixa_azul'].nunique()
        print(f"   • Faixas com acidentes atribuidos: {faixas_com_acidentes}")
        
        # Estatísticas por método de atribuição
        metodo_minhocao = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'LOGRADOURO_MINHAOCAO'])
        metodo_corredor_logradouro = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'LOGRADOURO_CORREDOR'])
        metodo_corredor_buffer = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'BUFFER_CORREDOR'])
        metodo_jacu_pessego_logradouro = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'LOGRADOURO_JACU_PESSEGO'])
        metodo_jacu_pessego_buffer = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'BUFFER_JACU_PESSEGO'])
        metodo_logradouro_hibrido = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'LOGRADOURO_HIBRIDO'])
        metodo_buffer_hibrido = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'BUFFER_HIBRIDO'])
        metodo_neutro = len(df_acidentes[df_acidentes['metodo_atribuicao'] == 'NEUTRO'])
        
        print(f"   • Acidentes por logradouro (Minhocão): {metodo_minhocao}")
        print(f"   • Acidentes por logradouro (Corredor Norte-Sul): {metodo_corredor_logradouro}")
        print(f"   • Acidentes por buffer (Corredor Norte-Sul): {metodo_corredor_buffer}")
        print(f"   • Acidentes por logradouro (Avenida Jacu Pêssego): {metodo_jacu_pessego_logradouro}")
        print(f"   • Acidentes por buffer (Avenida Jacu Pêssego): {metodo_jacu_pessego_buffer}")
        print(f"   • Acidentes por logradouro (30m): {metodo_logradouro_hibrido}")
        print(f"   • Acidentes por buffer (10m): {metodo_buffer_hibrido}")
        print(f"   • Registros neutros (0 acidentes): {metodo_neutro}")
        
        # Top 5 faixas com mais acidentes
        top_faixas = df_acidentes['nome_faixa_azul'].value_counts().head(5)
        print(f"\n   🏆 TOP 5 FAIXAS COM MAIS ACIDENTES:")
        for i, (faixa, count) in enumerate(top_faixas.items(), 1):
            print(f"      {i}. {faixa}: {count} acidentes")

def main():
    """Função principal para gerar o CSV de acidentes atribuidos - VERSÃO INCLUSIVA HÍBRIDA"""
    print("Gerador de CSV com Acidentes Atribuidos as Faixas Azuis - VERSAO INCLUSIVA HIBRIDA")
    print("="*100)
    print("ESTRATEGIA: Inclusiva Hibrida (buffer 30m para logradouro e buffer)")
    print("Objetivo: Balancear precisao espacial com captura de dados")
    print("Processo:")
    print("   1. Tentar filtrar por logradouro (quando disponível)")
    print("   2. Validar espacialmente com regras específicas por faixa:")
    print("      • Minhocão: Apenas logradouro (sem validação espacial)")
    print("      • Corredor Norte-Sul: Estratégia inclusiva anterior (logradouro + buffer como fallback)")
    print("      • Outras faixas: Buffer 30m para validação")
    print("   3. Usar buffer 30m para acidentes sem logradouro")
    print("   4. Combinar ambos os métodos com validação específica por faixa")
    print("   5. EXCEÇÕES IMPLEMENTADAS:")
    print("      • Minhocão: Sem validação espacial (apenas logradouro)")
    print("      • Corredor Norte-Sul: Estratégia inclusiva anterior (logradouro + buffer como fallback)")
    print("      • Avenida Jacu Pêssego: Estratégia inclusiva similar ao Corredor Norte-Sul")
    print("      • Avenida Jacu Pêssego: Exclusão de IDs específicos (localizados muito longe das faixas)")
    print("="*100)
    
    # Criar instância do gerador
    gerador = GeradorCSVAcidentesAtribuidosInclusivoHibrido()
    
    try:
        # 1. Carregar dados
        gerador.carregar_dados()
        
        # 2. Gerar CSV inclusivo híbrido
        df_resultado = gerador.gerar_csv_acidentes_atribuidos()
        
        print("\n🎉 CSV INCLUSIVO HÍBRIDO gerado com sucesso!")
        print("\n📋 O arquivo contém as seguintes informações:")
        print("   • ID do sinistro")
        print("   • Nome da faixa azul")
        print("   • Período relativo (ANTES/DEPOIS da implementação)")
        print("   • Data do acidente e data de implementação da faixa")
        print("   • Coordenadas do acidente")
        print("   • Tipo de vítima e gravidade (FATAL, GRAVE, LEVE, NAO DISPONIVEL)")
        print("   • Método de atribuição específico por faixa:")
        print("     - LOGRADOURO_MINHAOCAO: Minhocão (sem validação espacial)")
        print("     - LOGRADOURO_CORREDOR: Corredor Norte-Sul (logradouro + validação espacial 10m)")
        print("     - BUFFER_CORREDOR: Corredor Norte-Sul (buffer como fallback)")
        print("     - LOGRADOURO_JACU_PESSEGO: Avenida Jacu Pêssego (logradouro + validação espacial 10m)")
        print("     - BUFFER_JACU_PESSEGO: Avenida Jacu Pêssego (buffer como fallback)")
        print("     - LOGRADOURO_HIBRIDO: Outras faixas (30m)")
        print("     - BUFFER_HIBRIDO: Buffer (10m)")
        print("     - NEUTRO: Faixas com 0 acidentes (para análise como neutras)")
        print("   • REGISTROS NEUTROS:")
        print("     - id_sinistro: 'NEUTRO_REGISTRO' (identificador especial)")
        print("     - data_acidente: 'N/A' (não aplicável)")
        print("     - latitude/longitude: 'N/A' (não aplicável)")
        print("     - Todas as vítimas: 0 (representa ausência de acidentes)")
        print("     - Sempre incluídos para análise completa de todas as faixas")
        print("   • EXCEÇÕES IMPLEMENTADAS:")
        print("     - Minhocão: Sem validação espacial (apenas logradouro)")
        print("     - Minhocão: Exclusão de coordenadas específicas (lat/lon exatas)")
        print("     - Corredor Norte-Sul: Estratégia inclusiva anterior (logradouro + buffer como fallback)")
        print("     - Corredor Norte-Sul: Exclusão de IDs específicos (localizados muito longe das faixas)")
        print("     - Corredor Norte-Sul: Exclusão de coordenadas específicas (lat/lon exatas)")
        print("     - Avenida Jacu Pêssego: Estratégia inclusiva similar ao Corredor Norte-Sul")
        print("     - Avenida Jacu Pêssego: Logradouros específicos (AVENIDA JACU PÊSSEGO, etc.)")
        print("     - Avenida Jacu Pêssego: Exclusão de IDs específicos (localizados muito longe das faixas)")
        print("   • Raio de atribuição específico por método")
        print("   • Informações sobre o período de análise")
        print("   • Campos adicionais disponíveis na base de dados")
        
    except Exception as e:
        print(f"\n❌ Erro durante a geração do CSV: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
