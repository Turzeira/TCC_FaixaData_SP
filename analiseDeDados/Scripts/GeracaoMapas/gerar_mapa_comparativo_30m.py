# -*- coding: utf-8 -*-
"""
Gerador de Mapa - Comparativo (Buffer 30m)
==========================================

Este script gera um mapa das faixas azuis coloridas de acordo com a evolução 
no número de acidentes (ANTES vs DEPOIS), utilizando dados do buffer de 30m.

ESPECIFICAÇÕES:
- Verde: diminuição de acidentes
- Laranja: neutra (sem alteração significativa)
- Vermelho: aumento de acidentes
- Baseado nos dados do CSV híbrido com buffer 30m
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

class GeradorMapaComparativo30m:
    """Classe para gerar mapa comparativo com buffer 30m"""
    
    def __init__(self):
        """Inicializa o gerador de mapa"""
        self.base_dir = "../../AcidentesFaixaAzul"
        self.shapefile_dir = f"{self.base_dir}/ShapeFile-Faixas_Azuis"
        
        # Arquivo CSV com dados de 30m
        self.csv_file = "../GeracaoCSV/acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv"
        
        # Dados carregados
        self.df_acidentes = None
        self.gdf_faixas = None
        self.estatisticas_comparativas = None
        
    def carregar_dados(self):
        """Carrega todos os dados necessários"""
        print("🔄 Carregando dados para mapa comparativo (30m)...")
        
        # 1. Carregar CSV de acidentes
        print("   📁 Carregando CSV de acidentes (30m)...")
        self.df_acidentes = pd.read_csv(self.csv_file)
        print(f"   ✅ {len(self.df_acidentes)} acidentes carregados")
        
        # 2. Carregar shapefile das faixas
        print("   🗺️ Carregando shapefile das faixas...")
        self._carregar_shapefile_faixas()
        
        # 3. Calcular estatísticas comparativas por faixa
        print("   📊 Calculando estatísticas comparativas por faixa...")
        self._calcular_estatisticas_comparativas()
        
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
    
    def _calcular_estatisticas_comparativas(self):
        """Calcula estatísticas comparativas ANTES vs DEPOIS por faixa"""
        # Separar períodos
        acidentes_antes = self.df_acidentes[self.df_acidentes['periodo_relativo'] == 'ANTES']
        acidentes_depois = self.df_acidentes[self.df_acidentes['periodo_relativo'] == 'DEPOIS']
        
        # Agrupar por faixa e contar acidentes ANTES
        stats_antes = acidentes_antes.groupby('nome_faixa_azul').agg({
            'id_sinistro': 'count',
            'vitimas_fatais': 'sum',
            'vitimas_graves': 'sum',
            'vitimas_leves': 'sum',
            'vitimas_nao_disponivel': 'sum'
        }).reset_index()
        
        stats_antes.columns = ['nome_faixa', 'acidentes_antes', 'vitimas_fatais_antes', 
                              'vitimas_graves_antes', 'vitimas_leves_antes', 'vitimas_nao_disponivel_antes']
        
        # Agrupar por faixa e contar acidentes DEPOIS
        stats_depois = acidentes_depois.groupby('nome_faixa_azul').agg({
            'id_sinistro': 'count',
            'vitimas_fatais': 'sum',
            'vitimas_graves': 'sum',
            'vitimas_leves': 'sum',
            'vitimas_nao_disponivel': 'sum'
        }).reset_index()
        
        stats_depois.columns = ['nome_faixa', 'acidentes_depois', 'vitimas_fatais_depois', 
                               'vitimas_graves_depois', 'vitimas_leves_depois', 'vitimas_nao_disponivel_depois']
        
        # Fazer merge das estatísticas
        self.estatisticas_comparativas = pd.merge(stats_antes, stats_depois, on='nome_faixa', how='outer')
        
        # Preencher valores NaN com 0
        self.estatisticas_comparativas = self.estatisticas_comparativas.fillna(0)
        
        # Calcular variações
        self.estatisticas_comparativas['variacao_absoluta'] = (
            self.estatisticas_comparativas['acidentes_depois'] - 
            self.estatisticas_comparativas['acidentes_antes']
        )
        
        # Calcular variação percentual
        def calcular_variacao_percentual(antes, depois):
            if antes == 0:
                return 100 if depois > 0 else 0
            return ((depois - antes) / antes) * 100
        
        self.estatisticas_comparativas['variacao_percentual'] = self.estatisticas_comparativas.apply(
            lambda row: calcular_variacao_percentual(row['acidentes_antes'], row['acidentes_depois']), 
            axis=1
        )
        
        # Classificar evolução
        def classificar_evolucao(variacao_absoluta, variacao_percentual):
            if variacao_absoluta < 0:
                return "Diminuição"
            elif variacao_absoluta > 0:
                return "Aumento"
            else:
                return "Neutro"
        
        self.estatisticas_comparativas['evolucao'] = self.estatisticas_comparativas.apply(
            lambda row: classificar_evolucao(row['variacao_absoluta'], row['variacao_percentual']), 
            axis=1
        )
        
        # Calcular totais de vítimas
        self.estatisticas_comparativas['total_vitimas_antes'] = (
            self.estatisticas_comparativas['vitimas_fatais_antes'] + 
            self.estatisticas_comparativas['vitimas_graves_antes'] + 
            self.estatisticas_comparativas['vitimas_leves_antes'] + 
            self.estatisticas_comparativas['vitimas_nao_disponivel_antes']
        )
        
        self.estatisticas_comparativas['total_vitimas_depois'] = (
            self.estatisticas_comparativas['vitimas_fatais_depois'] + 
            self.estatisticas_comparativas['vitimas_graves_depois'] + 
            self.estatisticas_comparativas['vitimas_leves_depois'] + 
            self.estatisticas_comparativas['vitimas_nao_disponivel_depois']
        )
        
        print(f"   ✅ Estatísticas comparativas calculadas para {len(self.estatisticas_comparativas)} faixas")
        
        # Imprimir resumo
        evolucao_counts = self.estatisticas_comparativas['evolucao'].value_counts()
        print(f"   📊 Resumo da evolução:")
        for evolucao, count in evolucao_counts.items():
            print(f"      • {evolucao}: {count} faixas")
        
        return self.estatisticas_comparativas
    
    def _obter_cor_evolucao(self, evolucao):
        """Retorna a cor baseada na evolução dos acidentes"""
        cores = {
            'Diminuição': '#4CAF50',  # Verde
            'Neutro': '#FF9800',      # Laranja
            'Aumento': '#F44336'      # Vermelho
        }
        return cores.get(evolucao, '#9E9E9E')  # Cinza como padrão
    
    def gerar_mapa_comparativo(self, arquivo_saida="mapa_comparativo_30m.html"):
        """Gera mapa comparativo com buffer 30m"""
        print("\n🗺️ Gerando mapa comparativo (30m)...")
        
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
        
        # Adicionar faixas coloridas por evolução
        self._adicionar_faixas_coloridas(mapa)
        
        # Adicionar legenda
        self._adicionar_legenda(mapa)
        
        # Adicionar controles
        self._adicionar_controles(mapa)
        
        # Adicionar informações estatísticas
        self._adicionar_informacoes_estatisticas(mapa)
        
        # Salvar mapa
        mapa.save(arquivo_saida)
        
        print(f"\n✅ Mapa comparativo (30m) gerado com sucesso!")
        print(f"   📁 Arquivo: {arquivo_saida}")
        print(f"   📊 Total de faixas: {len(self.estatisticas_comparativas)}")
        
        # Imprimir estatísticas finais
        evolucao_counts = self.estatisticas_comparativas['evolucao'].value_counts()
        print(f"   🎨 Distribuição de cores:")
        for evolucao, count in evolucao_counts.items():
            cor = self._obter_cor_evolucao(evolucao)
            print(f"      • {evolucao}: {count} faixas ({cor})")
        
        return mapa
    
    def _adicionar_faixas_coloridas(self, mapa):
        """Adiciona faixas coloridas por evolução dos acidentes"""
        grupo_faixas = folium.FeatureGroup(name="🛣️ Faixas Azuis (Evolução)", show=True)
        
        for idx, faixa_shapefile in self.gdf_faixas.iterrows():
            nome_faixa = faixa_shapefile.get('Principal', f'Faixa {idx}')
            
            # Buscar estatísticas da faixa
            stats_faixa = self.estatisticas_comparativas[
                self.estatisticas_comparativas['nome_faixa'] == nome_faixa
            ]
            
            if len(stats_faixa) > 0:
                stats = stats_faixa.iloc[0]
                evolucao = stats['evolucao']
                acidentes_antes = int(stats['acidentes_antes'])
                acidentes_depois = int(stats['acidentes_depois'])
                variacao_absoluta = int(stats['variacao_absoluta'])
                variacao_percentual = round(stats['variacao_percentual'], 1)
                
                # Obter cor baseada na evolução
                cor = self._obter_cor_evolucao(evolucao)
                
                # Criar popup com informações detalhadas
                popup_text = f"""
                <div style="font-family: Arial; width: 280px;">
                    <h4 style="color: {cor}; margin: 0 0 10px 0;">{nome_faixa}</h4>
                    <p style="margin: 5px 0;"><strong>Evolução:</strong> {evolucao}</p>
                    <hr style="margin: 8px 0;">
                    <p style="margin: 5px 0;"><strong>Acidentes ANTES:</strong> {acidentes_antes}</p>
                    <p style="margin: 5px 0;"><strong>Acidentes DEPOIS:</strong> {acidentes_depois}</p>
                    <p style="margin: 5px 0;"><strong>Variação Absoluta:</strong> {variacao_absoluta:+d}</p>
                    <p style="margin: 5px 0;"><strong>Variação Percentual:</strong> {variacao_percentual:+.1f}%</p>
                    <hr style="margin: 8px 0;">
                    <p style="margin: 5px 0;"><strong>Buffer:</strong> 30m</p>
                    <p style="margin: 5px 0;"><strong>Total Vítimas ANTES:</strong> {int(stats['total_vitimas_antes'])}</p>
                    <p style="margin: 5px 0;"><strong>Total Vítimas DEPOIS:</strong> {int(stats['total_vitimas_depois'])}</p>
                </div>
                """
            else:
                # Faixa sem dados
                cor = '#9E9E9E'  # Cinza
                evolucao = "Sem dados"
                
                popup_text = f"""
                <div style="font-family: Arial; width: 250px;">
                    <h4 style="color: #666; margin: 0 0 10px 0;">{nome_faixa}</h4>
                    <p style="margin: 5px 0;"><strong>Evolução:</strong> Sem dados</p>
                    <p style="margin: 5px 0;"><strong>Buffer:</strong> 30m</p>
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
                    popup=folium.Popup(popup_text, max_width=350)
                ).add_to(grupo_faixas)
        
        grupo_faixas.add_to(mapa)
    
    def _adicionar_legenda(self, mapa):
        """Adiciona legenda explicando as cores de evolução"""
        # Criar texto da legenda
        legenda_html = """
        <div style="position: fixed; 
                    bottom: 50px; 
                    left: 50px; 
                    width: 220px; 
                    background-color: white; 
                    border: 2px solid #ccc; 
                    border-radius: 5px; 
                    padding: 10px; 
                    font-family: Arial; 
                    font-size: 12px; 
                    z-index: 1000;
                    box-shadow: 0 0 10px rgba(0,0,0,0.3);">
            <h4 style="margin: 0 0 10px 0; color: #333;">📊 Evolução dos Acidentes (30m)</h4>
        """
        
        # Adicionar cores de evolução
        evolucoes = [
            ('Diminuição', '#4CAF50'),
            ('Neutro', '#FF9800'),
            ('Aumento', '#F44336')
        ]
        
        for evolucao, cor in evolucoes:
            legenda_html += f"""
            <div style="margin: 5px 0;">
                <span style="display: inline-block; width: 20px; height: 15px; background-color: {cor}; border: 1px solid #333; margin-right: 8px;"></span>
                <span>{evolucao}</span>
            </div>
            """
        
        legenda_html += """
            <hr style="margin: 10px 0;">
            <p style="margin: 5px 0; font-size: 10px; color: #666;">
                🛣️ Comparação ANTES vs DEPOIS da implementação
            </p>
        </div>
        """
        
        # Adicionar ao mapa
        mapa.get_root().html.add_child(folium.Element(legenda_html))
    
    def _adicionar_controles(self, mapa):
        """Adiciona controles ao mapa"""
        # Adicionar controle de camadas posicionado à esquerda
        layer_control = folium.LayerControl(collapsed=False)
        
        # CSS personalizado para posicionar o controle à esquerda
        layer_control_css = """
        <style>
        .leaflet-control-layers {
            position: fixed !important;
            top: 10px !important;
            left: 10px !important;
            right: auto !important;
            z-index: 1000 !important;
        }
        .leaflet-control-layers-toggle {
            background-color: white !important;
            border: 2px solid #ccc !important;
            border-radius: 5px !important;
            box-shadow: 0 0 10px rgba(0,0,0,0.3) !important;
        }
        </style>
        """
        mapa.get_root().html.add_child(folium.Element(layer_control_css))
        
        layer_control.add_to(mapa)
        
        # Adicionar plugin de medição
        plugins.MeasureControl().add_to(mapa)
    
    def _adicionar_informacoes_estatisticas(self, mapa):
        """Adiciona informações estatísticas ao mapa"""
        total_antes = self.estatisticas_comparativas['acidentes_antes'].sum()
        total_depois = self.estatisticas_comparativas['acidentes_depois'].sum()
        variacao_total = total_depois - total_antes
        variacao_percentual_total = ((total_depois - total_antes) / total_antes * 100) if total_antes > 0 else 0
        
        evolucao_counts = self.estatisticas_comparativas['evolucao'].value_counts()
        
        stats_text = f"""
        <div style="position: fixed; 
                    top: 10px; 
                    right: 10px; 
                    width: 320px; 
                    height: 280px; 
                    background-color: white; 
                    border: 2px solid #ccc; 
                    border-radius: 5px; 
                    padding: 15px; 
                    font-family: Arial; 
                    font-size: 12px; 
                    z-index: 1000;
                    box-shadow: 0 0 10px rgba(0,0,0,0.3);
                    overflow-y: auto;">
            <h4 style="margin: 0 0 15px 0; color: #333;">📊 Estatísticas Comparativas (30m)</h4>
            <p style="margin: 8px 0;"><strong>Total ANTES:</strong> {int(total_antes)}</p>
            <p style="margin: 8px 0;"><strong>Total DEPOIS:</strong> {int(total_depois)}</p>
            <p style="margin: 8px 0;"><strong>Variação Total:</strong> {int(variacao_total):+d}</p>
            <p style="margin: 8px 0;"><strong>Variação %:</strong> {variacao_percentual_total:+.1f}%</p>
            <hr style="margin: 12px 0;">
            <p style="margin: 8px 0;"><strong>Distribuição por Evolução:</strong></p>
            <p style="margin: 5px 0; font-size: 11px;">🟢 Diminuição: {evolucao_counts.get('Diminuição', 0)} faixas</p>
            <p style="margin: 5px 0; font-size: 11px;">🟠 Neutro: {evolucao_counts.get('Neutro', 0)} faixas</p>
            <p style="margin: 5px 0; font-size: 11px;">🔴 Aumento: {evolucao_counts.get('Aumento', 0)} faixas</p>
        </div>
        """
        
        # Adicionar ao mapa
        mapa.get_root().html.add_child(folium.Element(stats_text))

def main():
    """Função principal para gerar o mapa comparativo (30m)"""
    print("🚀 Gerador de Mapa - Comparativo (Buffer 30m)")
    print("="*60)
    print("🔧 Objetivo: Visualizar evolução dos acidentes ANTES vs DEPOIS")
    print("📍 Estratégia: Faixas coloridas por evolução")
    print("🎨 Visualização:")
    print("   • Verde: diminuição de acidentes")
    print("   • Laranja: neutra (sem alteração)")
    print("   • Vermelho: aumento de acidentes")
    print("📊 Classes: Baseadas na variação absoluta")
    print("="*60)
    
    # Criar instância do gerador
    gerador = GeradorMapaComparativo30m()
    
    try:
        # 1. Carregar dados
        gerador.carregar_dados()
        
        # 2. Gerar mapa
        mapa = gerador.gerar_mapa_comparativo()
        
        print("\n🎉 Mapa comparativo (30m) gerado com sucesso!")
        print("\n📋 O mapa contém:")
        print("   • Faixas coloridas por evolução dos acidentes")
        print("   • Verde: diminuição")
        print("   • Laranja: neutra")
        print("   • Vermelho: aumento")
        print("   • Legenda explicando as cores")
        print("   • Informações estatísticas detalhadas")
        print("   • Controles de camadas e medição")
        print("\n🔍 Este mapa mostra:")
        print("   • Evolução dos acidentes ANTES vs DEPOIS")
        print("   • Distribuição espacial da efetividade")
        print("   • Identificação visual de faixas mais/menos efetivas")
        
    except Exception as e:
        print(f"\n❌ Erro durante a geração do mapa: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

