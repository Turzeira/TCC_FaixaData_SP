# -*- coding: utf-8 -*-
"""
Configurações do Projeto - Análise de Faixas Azuis
==================================================

Este arquivo contém todas as configurações centralizadas do projeto.
"""

import os

class Config:
    """Configurações centralizadas do projeto"""
    
    # Caminhos base
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ACIDENTES_FAIXA_AZUL_DIR = os.path.join(BASE_DIR, "AcidentesFaixaAzul")
    SCRIPTS_DIR = os.path.join(BASE_DIR, "Scripts")
    
    # Caminhos dos dados
    DADOS_FAIXAS_DIR = os.path.join(ACIDENTES_FAIXA_AZUL_DIR, "Dados-Faixa-Azul")
    SHAPEFILE_DIR = os.path.join(ACIDENTES_FAIXA_AZUL_DIR, "ShapeFile-Faixas_Azuis")
    ACIDENTES_FILE = os.path.join(BASE_DIR, "base_motocicleta_filtrada (5).csv")
    
    # Caminhos dos scripts
    ANALISE_DIR = os.path.join(SCRIPTS_DIR, "Analise")
    GERACAO_CSV_DIR = os.path.join(SCRIPTS_DIR, "GeracaoCSV")
    GERACAO_MAPAS_DIR = os.path.join(SCRIPTS_DIR, "GeracaoMapas")
    
    # Parâmetros de análise
    RAIOS_ANALISE = {
        '10m': 10,
        '30m': 30,
        '50m': 50
    }
    
    PERIODO_IDEAL = 365  # 1 ano
    PERIODO_MINIMO = 90  # 3 meses
    
    # Critérios específicos para o Minhocão
    LOGRADOUROS_MINHAOCAO = [
        'ELEVADO PRESIDENTE JOÃO GOULART',
        'ELEVADO PRESIDENTE JOAO GOULART',
        'VIA ELEVADO PRESIDENTE JOÃO GOULART',
        'VIA ELEVADO PRESIDENTE JOAO GOULART'
    ]
    
    # Critérios específicos para o Corredor Norte-Sul
    LOGRADOUROS_CORREDOR_NORTE_SUL = [
        'CORREDOR NORTE-SUL',
        'AVENIDA 23 DE MAIO',
        'AVENIDA TIRADENTES',
        'AVENIDA RUBEM BERTA',
        'AVENIDA PRESTE MAIA',
        'AVENIDA SANTOS DUMONT'
    ]
    
    # IDs de sinistros excluídos do Corredor Norte-Sul
    IDS_EXCLUIDOS_CORREDOR_NORTE_SUL = [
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
        2267999, 2427338, 2131642, 2421470, 2031436, 2420686, 1907079, 1994619, 2002485
    ]
    
    # Coordenadas específicas excluídas
    COORDENADAS_EXCLUIDAS_CORREDOR_NORTE_SUL = [
        {'latitude': -23.5644132, 'longitude': -46.6408405},
        {'latitude': -23.5348821, 'longitude': -46.6329627},
        {'latitude': -23.564413, 'longitude': -46.64084}
    ]
    
    COORDENADAS_EXCLUIDAS_MINHAOCAO = [
        {'latitude': -23.5573694, 'longitude': -46.6383264}
    ]
    
    # Configurações de visualização
    CORES_EFETIVIDADE = {
        'reducao': '#2ECC71',    # Verde
        'aumento': '#E74C3C',    # Vermelho
        'neutro': '#F39C12',     # Laranja
        'antes': '#3498DB',      # Azul
        'depois': '#E74C3C',     # Vermelho
        'logradouro': '#9B59B6', # Roxo
        'buffer': '#1ABC9C'      # Turquesa
    }
    
    CORES_MAPAS = {
        'antes': ['#FFDE59', '#FFBD59', '#FF751F', '#FF3131', '#AB2323'],  # Amarelo → Vermelho
        'depois': ['#FFDE59', '#FFBD59', '#FF751F', '#FF3131', '#AB2323'], # Amarelo → Vermelho
        'comparativo': {
            'diminuicao': '#4CAF50',  # Verde
            'neutro': '#FF9800',      # Laranja
            'aumento': '#F44336'      # Vermelho
        }
    }
    
    # Configurações de arquivos
    ARQUIVOS_SAIDA = {
        'csv_acidentes': 'acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_{buffer}m.csv',
        'estatisticas': 'estatisticas_csv_hibrido_{buffer}m.csv',
        'mapa_antes': 'mapa_acidentes_antes_{buffer}m.html',
        'mapa_depois': 'mapa_acidentes_depois_{buffer}m.html',
        'mapa_comparativo': 'mapa_comparativo_{buffer}m.html'
    }
    
    @classmethod
    def get_caminho_script(cls, categoria, nome_script):
        """Retorna o caminho completo de um script"""
        categoria_dir = getattr(cls, f"{categoria.upper()}_DIR")
        return os.path.join(categoria_dir, nome_script)
    
    @classmethod
    def get_caminho_arquivo_saida(cls, tipo, buffer=None):
        """Retorna o caminho de um arquivo de saída"""
        template = cls.ARQUIVOS_SAIDA.get(tipo)
        if template and buffer:
            return template.format(buffer=buffer)
        return template
    
    @classmethod
    def verificar_estrutura(cls):
        """Verifica se a estrutura de diretórios está correta"""
        diretorios_necessarios = [
            cls.ACIDENTES_FAIXA_AZUL_DIR,
            cls.DADOS_FAIXAS_DIR,
            cls.SHAPEFILE_DIR,
            cls.ANALISE_DIR,
            cls.GERACAO_CSV_DIR,
            cls.GERACAO_MAPAS_DIR
        ]
        
        arquivos_necessarios = [
            cls.ACIDENTES_FILE
        ]
        
        print("🔍 Verificando estrutura do projeto...")
        
        # Verificar diretórios
        for diretorio in diretorios_necessarios:
            if os.path.exists(diretorio):
                print(f"✅ {diretorio}")
            else:
                print(f"❌ {diretorio} - NÃO ENCONTRADO!")
                return False
        
        # Verificar arquivos
        for arquivo in arquivos_necessarios:
            if os.path.exists(arquivo):
                print(f"✅ {arquivo}")
            else:
                print(f"❌ {arquivo} - NÃO ENCONTRADO!")
                return False
        
        print("✅ Estrutura do projeto verificada com sucesso!")
        return True

# Instância global de configuração
config = Config()

if __name__ == "__main__":
    # Testar configurações
    print("🚀 Testando configurações do projeto...")
    print(f"📁 Diretório base: {config.BASE_DIR}")
    print(f"📊 Diretório de dados: {config.DADOS_FAIXAS_DIR}")
    print(f"🗺️ Diretório shapefile: {config.SHAPEFILE_DIR}")
    print(f"🚨 Arquivo de acidentes: {config.ACIDENTES_FILE}")
    
    print("\n🔍 Verificando estrutura...")
    config.verificar_estrutura()
