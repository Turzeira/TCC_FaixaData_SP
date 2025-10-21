# -*- coding: utf-8 -*-
"""
Gerador de Mapa - Acidentes ANTES (Buffer 10m)
==============================================

Este script gera um mapa das faixas azuis coloridas de acordo com a quantidade 
de acidentes ANTES da implementação, utilizando dados do buffer de 10m.

ESPECIFICAÇÕES:
- Faixas coloridas por quantidade de acidentes ANTES
- Paleta: Vermelho Neon → Laranja → Amarelo (mais → menos acidentes)
- Baseado nos dados do CSV híbrido com buffer 10m
"""

import pandas as pd
import geopandas as gpd
import folium
from folium import plugins
import numpy as np
from datetime import datetime
from shapely.geometry import Point
import warnings
warnings.filterwarnings('ignore')

class GeradorMapaAcidentesAntes10m:
    """Classe para gerar mapa de acidentes ANTES com buffer 10m"""
    
    def __init__(self):
        """Inicializa o gerador de mapa"""
        self.base_dir = "../../AcidentesFaixaAzul"
        self.shapefile_dir = f"{self.base_dir}/ShapeFile-Faixas_Azuis"
        
        # Arquivo CSV com dados de 10m
        self.csv_file = "../GeracaoCSV/acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv"
        
        # Dados carregados
        self.df_acidentes = None
        self.gdf_faixas = None
        self.estatisticas_faixas = None
        
    def carregar_dados(self):
        """Carrega todos os dados necessários"""
        print("🔄 Carregando dados para mapa de acidentes ANTES (10m)...")
        
        # 1. Carregar CSV de acidentes
        print("   📁 Carregando CSV de acidentes (10m)...")
        self.df_acidentes = pd.read_csv(self.csv_file)
        print(f"   ✅ {len(self.df_acidentes)} acidentes carregados")
        
        # 2. Carregar shapefile das faixas
        print("   🗺️ Carregando shapefile das faixas...")
        self._carregar_shapefile_faixas()
        
        # 3. Calcular estatísticas por faixa
        print("   📊 Calculando estatísticas por faixa...")
        self._calcular_estatisticas_faixas()
        
        print("✅ Dados carregados com sucesso!")
        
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
    
    def _calcular_estatisticas_faixas(self):
        """Calcula estatísticas de acidentes ANTES por faixa"""
        # Filtrar apenas acidentes ANTES
        acidentes_antes = self.df_acidentes[self.df_acidentes['periodo_relativo'] == 'ANTES']
        
        # Agrupar por faixa e contar acidentes
        estatisticas = acidentes_antes.groupby('nome_faixa_azul').agg({
            'id_sinistro': 'count',
            'vitimas_fatais': 'sum',
            'vitimas_graves': 'sum',
            'vitimas_leves': 'sum',
            'vitimas_nao_disponivel': 'sum'
        }).reset_index()
        
        estatisticas.columns = ['nome_faixa', 'total_acidentes', 'vitimas_fatais', 
                               'vitimas_graves', 'vitimas_leves', 'vitimas_nao_disponivel']
        
        # Calcular total de vítimas
        estatisticas['total_vitimas'] = (estatisticas['vitimas_fatais'] + 
                                        estatisticas['vitimas_graves'] + 
                                        estatisticas['vitimas_leves'] + 
                                        estatisticas['vitimas_nao_disponivel'])
        
        self.estatisticas_faixas = estatisticas
        
        print(f"   ✅ Estatísticas calculadas para {len(estatisticas)} faixas")
        print(f"   📊 Total de acidentes ANTES: {estatisticas['total_acidentes'].sum()}")
        
        return estatisticas
    
    def _criar_classes_acidentes(self):
        """Cria 5 classes de intensidade baseadas na quantidade de acidentes - VERSÃO CORRIGIDA"""
        if self.estatisticas_faixas is None or len(self.estatisticas_faixas) == 0:
            return None
        
        # Verificar se há dados válidos
        if self.estatisticas_faixas['total_acidentes'].sum() == 0:
            print("   ⚠️ Nenhum acidente encontrado, criando classes padrão")
            return [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0)]
        
        # Usar quantis para criar 5 classes
        quantis = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
        limites = self.estatisticas_faixas['total_acidentes'].quantile(quantis).tolist()
        
        # Garantir que os limites sejam únicos e crescentes
        limites_unicos = []
        for limite in limites:
            if limite not in limites_unicos:
                limites_unicos.append(limite)
        
        # Se houver menos de 5 classes únicas, ajustar
        if len(limites_unicos) < 5:
            max_acidentes = self.estatisticas_faixas['total_acidentes'].max()
            if max_acidentes == 0:
                limites_unicos = [0, 0, 0, 0, 0]
            else:
                limites_unicos = [0, max_acidentes/4, max_acidentes/2, 3*max_acidentes/4, max_acidentes]
        
        # Criar classes de forma mais robusta
        classes = []
        n_classes = min(5, len(limites_unicos))
        
        for i in range(n_classes):
            if i == 0:
                # Primeira classe: de 0 até o primeiro limite
                classes.append((0, limites_unicos[i+1] if i+1 < len(limites_unicos) else limites_unicos[i]))
            elif i < len(limites_unicos) - 1:
                # Classes intermediárias: entre limites consecutivos
                classes.append((limites_unicos[i], limites_unicos[i+1]))
            else:
                # Última classe: do último limite até o máximo
                classes.append((limites_unicos[i], limites_unicos[i]))
        
        # Se ainda não temos 5 classes, completar com a última classe
        while len(classes) < 5:
            if len(classes) > 0:
                ultima_classe = classes[-1]
                classes.append((ultima_classe[1], ultima_classe[1]))
            else:
                classes.append((0, 0))
        
        print(f"   📊 Classes criadas: {classes}")
        return classes
    
    def _obter_cor_classe(self, num_acidentes, classes):
        """Retorna a cor baseada na classe de acidentes"""
        # Escala personalizada: Vermelho escuro → Amarelo claro (mais acidentes → menos acidentes)
        # ORDEM INVERTIDA: índice 0 = menos acidentes, índice 4 = mais acidentes
        cores = [
            '#FFDE59',  # Amarelo claro (menos acidentes)
            '#FFBD59',  # Amarelo médio (poucos acidentes)
            '#FF751F',  # Laranja (acidentes moderados)
            '#FF3131',  # Vermelho médio (muitos acidentes)
            '#AB2323'   # Vermelho escuro (mais acidentes)
        ]
        
        for i, (min_val, max_val) in enumerate(classes):
            if min_val <= num_acidentes <= max_val:
                return cores[i]
        
        # Se não encontrar classe, usar a última cor
        return cores[-1]
    
    def gerar_mapa_acidentes_antes(self, arquivo_saida="mapa_acidentes_antes_10m.html"):
        """Gera mapa de acidentes ANTES com buffer 10m"""
        print("\n🗺️ Gerando mapa de acidentes ANTES (10m)...")
        
        # Criar classes de acidentes
        classes = self._criar_classes_acidentes()
        
        # Calcular centro do mapa baseado nas faixas
        bounds = self.gdf_faixas.total_bounds
        lat_center = (bounds[1] + bounds[3]) / 2
        lon_center = (bounds[0] + bounds[2]) / 2
        
        # Criar mapa base
        mapa = folium.Map(
            location=[lat_center, lon_center],
            zoom_start=11,
            tiles='OpenStreetMap'
        )
        
        # Adicionar faixas coloridas por quantidade de acidentes ANTES
        self._adicionar_faixas_coloridas(mapa, classes)
        
        # Adicionar legenda
        self._adicionar_legenda(mapa, classes)
        
        # Adicionar controles
        self._adicionar_controles(mapa)
        
        # Adicionar informações estatísticas
        self._adicionar_informacoes_estatisticas(mapa)
        
        # Salvar mapa
        mapa.save(arquivo_saida)
        
        print(f"\n✅ Mapa de acidentes ANTES (10m) gerado com sucesso!")
        print(f"   📁 Arquivo: {arquivo_saida}")
        print(f"   📊 Total de faixas: {len(self.estatisticas_faixas)}")
        print(f"   🚨 Total de acidentes ANTES: {self.estatisticas_faixas['total_acidentes'].sum()}")
        
        return mapa
    
    def _adicionar_faixas_coloridas(self, mapa, classes):
        """Adiciona faixas coloridas por quantidade de acidentes ANTES"""
        grupo_faixas = folium.FeatureGroup(name="🛣️ Faixas Azuis (Acidentes ANTES)", show=True)
        
        for idx, faixa_shapefile in self.gdf_faixas.iterrows():
            nome_faixa = faixa_shapefile.get('Principal', f'Faixa {idx}')
            
            # Buscar estatísticas da faixa
            stats_faixa = self.estatisticas_faixas[
                self.estatisticas_faixas['nome_faixa'] == nome_faixa
            ]
            
            if len(stats_faixa) > 0:
                num_acidentes = stats_faixa.iloc[0]['total_acidentes']
                total_vitimas = stats_faixa.iloc[0]['total_vitimas']
                vitimas_fatais = stats_faixa.iloc[0]['vitimas_fatais']
                
                # Obter cor baseada na classe
                cor = self._obter_cor_classe(num_acidentes, classes)
                
                # Criar popup com informações
                popup_text = f"""
                <div style="font-family: Arial; width: 250px;">
                    <h4 style="color: #1976D2; margin: 0 0 10px 0;">{nome_faixa}</h4>
                    <p style="margin: 5px 0;"><strong>Acidentes ANTES:</strong> {num_acidentes}</p>
                    <p style="margin: 5px 0;"><strong>Total Vítimas:</strong> {total_vitimas}</p>
                    <p style="margin: 5px 0;"><strong>Vítimas Fatais:</strong> {vitimas_fatais}</p>
                    <p style="margin: 5px 0;"><strong>Buffer:</strong> 10m</p>
                    <p style="margin: 5px 0;"><strong>Período:</strong> ANTES da implementação</p>
                </div>
                """
            else:
                # Faixa sem acidentes ANTES
                cor = '#F5F5F5'  # Cinza claro
                num_acidentes = 0
                
                popup_text = f"""
                <div style="font-family: Arial; width: 250px;">
                    <h4 style="color: #666; margin: 0 0 10px 0;">{nome_faixa}</h4>
                    <p style="margin: 5px 0;"><strong>Acidentes ANTES:</strong> 0</p>
                    <p style="margin: 5px 0;"><strong>Buffer:</strong> 10m</p>
                    <p style="margin: 5px 0;"><strong>Período:</strong> ANTES da implementação</p>
                </div>
                """
            
            # Adicionar geometria da faixa
            if faixa_shapefile.geometry.geom_type == 'LineString':
                coords = [[point[1], point[0]] for point in faixa_shapefile.geometry.coords]
                folium.PolyLine(
                    coords,
                    color=cor,
                    weight=6,
                    opacity=0.8,
                    popup=folium.Popup(popup_text, max_width=300)
                ).add_to(grupo_faixas)
        
        grupo_faixas.add_to(mapa)
    
    def _adicionar_legenda(self, mapa, classes):
        """Adiciona legenda explicando as classes de cores"""
        # Criar texto da legenda
        legenda_html = """
        <div style="position: fixed; 
                    bottom: 50px; 
                    left: 50px; 
                    width: 200px; 
                    background-color: white; 
                    border: 2px solid #ccc; 
                    border-radius: 5px; 
                    padding: 10px; 
                    font-family: Arial; 
                    font-size: 12px; 
                    z-index: 1000;
                    box-shadow: 0 0 10px rgba(0,0,0,0.3);">
            <h4 style="margin: 0 0 10px 0; color: #333;">📊 Acidentes ANTES (10m)</h4>
        """
        
        # Adicionar classes
        cores = ['#FFDE59', '#FFBD59', '#FF751F', '#FF3131', '#AB2323']
        for i, (min_val, max_val) in enumerate(classes):
            cor = cores[i]
            legenda_html += f"""
            <div style="margin: 5px 0;">
                <span style="display: inline-block; width: 20px; height: 15px; background-color: {cor}; border: 1px solid #333; margin-right: 8px;"></span>
                <span>{min_val:.0f} - {max_val:.0f} acidentes</span>
            </div>
            """
        
        legenda_html += """
            <hr style="margin: 10px 0;">
            <p style="margin: 5px 0; font-size: 10px; color: #666;">
                🛣️ Intensidade baseada na quantidade de acidentes ANTES da implementação
            </p>
        </div>
        """
        
        # Adicionar ao mapa
        mapa.get_root().html.add_child(folium.Element(legenda_html))
    
    def _adicionar_controles(self, mapa):
        """Adiciona controles ao mapa"""
        # Adicionar apenas plugin de medição (controle de camadas removido)
        plugins.MeasureControl().add_to(mapa)
    
    def _adicionar_informacoes_estatisticas(self, mapa):
        """Adiciona informações estatísticas ao mapa"""
        total_acidentes = self.estatisticas_faixas['total_acidentes'].sum()
        
        stats_text = f"""
        <div style="position: fixed; 
                    top: 10px; 
                    right: 10px; 
                    width: 250px; 
                    height: 100px; 
                    background-color: white; 
                    border: 2px solid #ccc; 
                    border-radius: 5px; 
                    padding: 10px; 
                    font-family: Arial; 
                    font-size: 12px; 
                    z-index: 1000;
                    box-shadow: 0 0 10px rgba(0,0,0,0.3);">
            <h4 style="margin: 0 0 10px 0; color: #333;">📊 Estatísticas ANTES (10m)</h4>
            <p style="margin: 5px 0;"><strong>Total Acidentes:</strong> {total_acidentes}</p>
            <p style="margin: 5px 0;"><strong>Buffer:</strong> 10m</p>
        </div>
        """
        
        # Adicionar ao mapa
        mapa.get_root().html.add_child(folium.Element(stats_text))

def main():
    """Função principal para gerar o mapa de acidentes ANTES (10m)"""
    print("🚀 Gerador de Mapa - Acidentes ANTES (Buffer 10m)")
    print("="*60)
    print("🔧 Objetivo: Visualizar acidentes ANTES da implementação")
    print("📍 Estratégia: Faixas coloridas por quantidade de acidentes")
    print("🎨 Visualização: Vermelho Neon → Laranja → Amarelo")
    print("📊 Classes: 5 classes baseadas em quantis")
    print("="*60)
    
    # Criar instância do gerador
    gerador = GeradorMapaAcidentesAntes10m()
    
    try:
        # 1. Carregar dados
        gerador.carregar_dados()
        
        # 2. Gerar mapa
        mapa = gerador.gerar_mapa_acidentes_antes()
        
        print("\n🎉 Mapa de acidentes ANTES (10m) gerado com sucesso!")
        print("\n📋 O mapa contém:")
        print("   • Faixas coloridas por quantidade de acidentes ANTES (Vermelho→Amarelo)")
        print("   • 5 classes de intensidade (único tom variando)")
        print("   • Legenda explicando as classes")
        print("   • Informações estatísticas no canto superior direito")
        print("   • Controles de camadas e medição")
        print("\n🔍 Este mapa mostra:")
        print("   • Quantidade de acidentes ANTES da implementação")
        print("   • Distribuição espacial dos acidentes")
        print("   • Intensidade visual baseada na quantidade")
        
    except Exception as e:
        print(f"\n❌ Erro durante a geração do mapa: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
