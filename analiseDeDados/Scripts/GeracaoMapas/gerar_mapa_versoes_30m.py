# -*- coding: utf-8 -*-
"""
Gerador de Mapa Comparativo entre Versões
=========================================

Este script gera um mapa comparativo entre a versão anterior (inclusiva sem validação rigorosa)
e a versão atual (inclusiva com validação rigorosa de buffer) para visualizar as diferenças
na atribuição de acidentes às faixas azuis.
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

class GeradorMapaComparativoVersoes:
    """Classe para gerar mapa comparativo entre versões"""
    
    def __init__(self):
        """Inicializa o gerador de mapa comparativo"""
        import os
        # Obter o diretório do script atual
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # Navegar para o diretório raiz do projeto
        project_root = os.path.join(script_dir, "..", "..", "..")
        
        self.base_dir = os.path.join(project_root, "analiseDeDados", "AcidentesFaixaAzul")
        self.shapefile_dir = os.path.join(self.base_dir, "ShapeFile-Faixas_Azuis")
        
        # Arquivo CSV da versão anterior
        self.csv_anterior = os.path.join(project_root, "analiseDeDados", "Scripts", "GeracaoCSV", "acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv")
        
        # Dados carregados
        self.df_anterior = None
        self.gdf_faixas = None
        
    def carregar_dados(self):
        """Carrega todos os dados necessários"""
        print("🔄 Carregando dados para mapa da versão anterior...")
        
        # 1. Carregar CSV da versão anterior
        print("   📁 Carregando CSV da versão anterior...")
        self.df_anterior = pd.read_csv(self.csv_anterior)
        print(f"   ✅ {len(self.df_anterior)} acidentes na versão anterior")
        
        # 2. Carregar shapefile das faixas
        print("   🗺️ Carregando shapefile das faixas...")
        self._carregar_shapefile_faixas()
        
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
    
    def _processar_dados_comparacao(self):
        """Processa os dados da versão anterior"""
        print("🔍 Processando dados da versão anterior...")
        
        # Converter coordenadas para float
        self.df_anterior['latitude'] = pd.to_numeric(self.df_anterior['latitude'], errors='coerce')
        self.df_anterior['longitude'] = pd.to_numeric(self.df_anterior['longitude'], errors='coerce')
        
        # Remover coordenadas inválidas
        self.df_anterior = self.df_anterior.dropna(subset=['latitude', 'longitude'])
        
        # Criar GeoDataFrame
        geometry_anterior = [Point(xy) for xy in zip(self.df_anterior['longitude'], self.df_anterior['latitude'])]
        self.gdf_anterior = gpd.GeoDataFrame(self.df_anterior, geometry=geometry_anterior, crs='EPSG:4326')
        
        print(f"   ✅ GeoDataFrame criado:")
        print(f"      📍 Versão anterior: {len(self.gdf_anterior)} pontos")
        
    def _calcular_estatisticas_comparacao(self):
        """Calcula estatísticas da versão anterior"""
        print("📊 Calculando estatísticas da versão anterior...")
        
        # Estatísticas gerais
        total_anterior = len(self.df_anterior)
        
        print(f"   📈 Total de acidentes: {total_anterior}")
        
        # Estatísticas por método de atribuição
        metodo_anterior = self.df_anterior['metodo_atribuicao'].value_counts()
        
        print(f"   🔍 Por método de atribuição:")
        print(f"      📝 Logradouro: {metodo_anterior.get('LOGRADOURO', 0)}")
        print(f"      📍 Buffer: {metodo_anterior.get('BUFFER', 0)}")
        
        # Estatísticas por faixa
        faixas_anterior = self.df_anterior['nome_faixa_azul'].value_counts()
        
        print(f"   🛣️ Top 5 faixas com mais acidentes:")
        for i, (faixa, count) in enumerate(faixas_anterior.head(5).items(), 1):
            print(f"      {i}. {faixa}: {count} acidentes")
        
        return {
            'total_anterior': total_anterior,
            'metodo_atribuicao': metodo_anterior,
            'faixas': faixas_anterior
        }
    
    def gerar_mapa_comparativo(self, arquivo_saida="mapa_versao_30m.html"):
        import os
        # Usar caminho absoluto para o arquivo de saída
        if not os.path.isabs(arquivo_saida):
            script_dir = os.path.dirname(os.path.abspath(__file__))
            arquivo_saida = os.path.join(script_dir, arquivo_saida)
        """Gera mapa da versão anterior"""
        print("\n🗺️ Gerando mapa da versão anterior...")
        
        # Processar dados
        self._processar_dados_comparacao()
        
        # Calcular estatísticas
        stats = self._calcular_estatisticas_comparacao()
        
        # Calcular centro do mapa
        lat_center = self.gdf_anterior.geometry.y.mean()
        lon_center = self.gdf_anterior.geometry.x.mean()
        
        # Criar mapa base
        mapa = folium.Map(
            location=[lat_center, lon_center],
            zoom_start=11,
            tiles='OpenStreetMap'
        )
        
        # Adicionar camada de faixas azuis
        self._adicionar_faixas_azuis(mapa)
        
        # Adicionar acidentes da versão anterior
        self._adicionar_acidentes_versao_anterior(mapa)
        
        # Adicionar controles de camadas
        self._adicionar_controles_camadas(mapa)
        
        # Adicionar informações estatísticas
        self._adicionar_informacoes_estatisticas(mapa, stats)
        
        # Salvar mapa
        print(f"💾 Salvando mapa em: {arquivo_saida}")
        mapa.save(arquivo_saida)
        
        # Verificar se o arquivo foi criado
        import os
        if os.path.exists(arquivo_saida):
            print(f"✅ Arquivo criado com sucesso: {arquivo_saida}")
        else:
            print(f"❌ Erro: Arquivo não foi criado em: {arquivo_saida}")
        
        print(f"\n✅ Mapa da versão anterior gerado com sucesso!")
        print(f"   📁 Arquivo: {arquivo_saida}")
        print(f"   📊 Total de acidentes: {stats['total_anterior']}")
        
        return mapa
    
    def _adicionar_faixas_azuis(self, mapa):
        """Adiciona camada das faixas azuis"""
        # Criar grupo para faixas azuis
        grupo_faixas = folium.FeatureGroup(name="🛣️ Faixas Azuis", show=True)
        
        for idx, faixa in self.gdf_faixas.iterrows():
            nome_faixa = faixa.get('Principal', f'Faixa {idx}')
            
            # Criar popup com informações da faixa
            popup_text = f"""
            <div style="font-family: Arial; width: 200px;">
                <h4 style="color: #1f77b4; margin: 0 0 10px 0;">{nome_faixa}</h4>
                <p style="margin: 5px 0;"><strong>Tipo:</strong> Faixa Azul</p>
                <p style="margin: 5px 0;"><strong>Status:</strong> Implementada</p>
            </div>
            """
            
            # Adicionar geometria da faixa
            if faixa.geometry.geom_type == 'LineString':
                coords = [[point[1], point[0]] for point in faixa.geometry.coords]
                folium.PolyLine(
                    coords,
                    color='#1f77b4',
                    weight=4,
                    opacity=0.8,
                    popup=folium.Popup(popup_text, max_width=250)
                ).add_to(grupo_faixas)
        
        grupo_faixas.add_to(mapa)
    
    def _adicionar_acidentes_versao_anterior(self, mapa):
        """Adiciona acidentes da versão anterior com grupos separados para ANTES e DEPOIS"""
        # Filtrar por período para melhor visualização
        acidentes_antes = self.gdf_anterior[self.gdf_anterior['periodo_relativo'] == 'ANTES']
        acidentes_depois = self.gdf_anterior[self.gdf_anterior['periodo_relativo'] == 'DEPOIS']
        
        # Criar grupo para acidentes ANTES
        grupo_antes = folium.FeatureGroup(name="🔴 Acidentes ANTES", show=True)
        
        # Adicionar acidentes ANTES (vermelho)
        for idx, acidente in acidentes_antes.iterrows():
            # Converter ID para inteiro e formatar data
            id_sinistro = int(float(acidente.get('id_sinistro', 0))) if pd.notna(acidente.get('id_sinistro')) else 'N/A'
            data_acidente = str(acidente.get('data_acidente', 'N/A')).split(' ')[0] if pd.notna(acidente.get('data_acidente')) else 'N/A'
            
            popup_text = f"""
            <div style="font-family: Arial; width: 250px;">
                <h4 style="color: #d62728; margin: 0 0 10px 0;">Acidente ANTES</h4>
                <p style="margin: 5px 0;"><strong>ID:</strong> {id_sinistro}</p>
                <p style="margin: 5px 0;"><strong>Faixa:</strong> {acidente.get('nome_faixa_azul', 'N/A')}</p>
                <p style="margin: 5px 0;"><strong>Data:</strong> {data_acidente}</p>
                <p style="margin: 5px 0;"><strong>Método:</strong> {acidente.get('metodo_atribuicao', 'N/A')}</p>
            </div>
            """
            
            folium.CircleMarker(
                location=[acidente.geometry.y, acidente.geometry.x],
                radius=3,
                popup=folium.Popup(popup_text, max_width=300),
                color='#d62728',
                fillColor='#d62728',
                fillOpacity=0.7,
                weight=1
            ).add_to(grupo_antes)
        
        # Criar grupo para acidentes DEPOIS
        grupo_depois = folium.FeatureGroup(name="🟢 Acidentes DEPOIS", show=True)
        
        # Adicionar acidentes DEPOIS (verde)
        for idx, acidente in acidentes_depois.iterrows():
            # Converter ID para inteiro e formatar data
            id_sinistro = int(float(acidente.get('id_sinistro', 0))) if pd.notna(acidente.get('id_sinistro')) else 'N/A'
            data_acidente = str(acidente.get('data_acidente', 'N/A')).split(' ')[0] if pd.notna(acidente.get('data_acidente')) else 'N/A'
            
            popup_text = f"""
            <div style="font-family: Arial; width: 250px;">
                <h4 style="color: #2ca02c; margin: 0 0 10px 0;">Acidente DEPOIS</h4>
                <p style="margin: 5px 0;"><strong>ID:</strong> {id_sinistro}</p>
                <p style="margin: 5px 0;"><strong>Faixa:</strong> {acidente.get('nome_faixa_azul', 'N/A')}</p>
                <p style="margin: 5px 0;"><strong>Data:</strong> {data_acidente}</p>
                <p style="margin: 5px 0;"><strong>Método:</strong> {acidente.get('metodo_atribuicao', 'N/A')}</p>
            </div>
            """
            
            folium.CircleMarker(
                location=[acidente.geometry.y, acidente.geometry.x],
                radius=3,
                popup=folium.Popup(popup_text, max_width=300),
                color='#2ca02c',
                fillColor='#2ca02c',
                fillOpacity=0.7,
                weight=1
            ).add_to(grupo_depois)
        
        # Adicionar ambos os grupos ao mapa
        grupo_antes.add_to(mapa)
        grupo_depois.add_to(mapa)
    
    
    def _adicionar_controles_camadas(self, mapa):
        """Adiciona controles de camadas ao mapa"""
        # Adicionar controle de camadas
        folium.LayerControl(collapsed=False).add_to(mapa)
        
        # Adicionar plugin de medição
        plugins.MeasureControl().add_to(mapa)
    
    def _adicionar_informacoes_estatisticas(self, mapa, stats):
        """Adiciona informações estatísticas ao mapa"""
        # Criar texto das estatísticas simplificado
        stats_text = f"""
        <div style="position: fixed; 
                    bottom: 10px; 
                    left: 10px; 
                    width: 250px; 
                    background-color: white; 
                    border: 2px solid #ccc; 
                    border-radius: 5px; 
                    padding: 10px; 
                    font-family: Arial; 
                    font-size: 12px; 
                    z-index: 1000;
                    box-shadow: 0 0 10px rgba(0,0,0,0.3);">
            <h4 style="margin: 0 0 10px 0; color: #333;">📊 Buffer 30m</h4>
            <p style="margin: 5px 0;"><strong>Total:</strong> {stats['total_anterior']} acidentes</p>
            <hr style="margin: 10px 0;">
            <p style="margin: 5px 0; font-size: 10px; color: #666;">
                🔴 Vermelho: Acidentes ANTES<br>
                🟢 Verde: Acidentes DEPOIS<br>
                🛣️ Linhas azuis: Faixas Azuis
            </p>
        </div>
        """
        
        # Adicionar ao mapa
        mapa.get_root().html.add_child(folium.Element(stats_text))

def main():
    """Função principal para gerar o mapa da versão anterior"""
    print("🚀 Gerador de Mapa da Versão Anterior")
    print("DEBUG: Função main iniciada")
    print("="*50)
    print("🔧 Objetivo: Visualizar acidentes da versão anterior")
    print("📍 Estratégia inclusiva sem validação rigorosa de buffer")
    print("="*50)
    
    # Criar instância do gerador
    gerador = GeradorMapaComparativoVersoes()
    
    try:
        # 1. Carregar dados
        gerador.carregar_dados()
        
        # 2. Gerar mapa da versão anterior
        mapa = gerador.gerar_mapa_comparativo()
        
        print("\n🎉 Mapa da versão anterior gerado com sucesso!")
        print("\n📋 O mapa contém:")
        print("   • Faixas azuis (linhas azuis)")
        print("   • Acidentes ANTES da implementação (vermelho)")
        print("   • Acidentes DEPOIS da implementação (verde)")
        print("   • Controles de camadas para alternar visualizações")
        print("   • Informações estatísticas no canto superior direito")
        print("\n🔍 Este mapa mostra a estratégia inclusiva anterior:")
        print("   • Combina logradouro + buffer sem validação rigorosa")
        print("   • Não valida se logradouros estão dentro do buffer")
        print("   • Máxima captura de acidentes")
        
    except Exception as e:
        print(f"\n❌ Erro durante a geração do mapa: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
