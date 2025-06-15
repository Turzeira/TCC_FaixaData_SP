import streamlit as st
import os
import pandas as pd
import geopandas as gpd
from shapely.geometry import LineString
import folium
from streamlit_folium import st_folium

# Configurações da página
st.set_page_config(
    layout="wide",
    initial_sidebar_state="collapsed",  # Esconder o menu lateral por padrão
    menu_items={}  # Remover itens do menu
)

# Estilizar o menu lateral
st.markdown("""
    <style>
        /* Estilo do menu lateral */
        section[data-testid="stSidebar"] {
            background-color: #2C3E50;
        }
        section[data-testid="stSidebar"] button {
            background-color: #34495E !important;
            color: white !important;
            border: none !important;
            border-radius: 5px !important;
            padding: 10px 15px !important;
            margin: 5px 0 !important;
            width: 100% !important;
            text-align: left !important;
            transition: all 0.3s ease !important;
        }
        section[data-testid="stSidebar"] button:hover {
            background-color: #3498DB !important;
        }
        /* Esconder elementos desnecessários */
        div[data-testid="stSidebarNav"] {
            display: none !important;
        }
        div[data-testid="stSidebarContent"] {
            padding: 20px !important;
        }
    </style>
""", unsafe_allow_html=True)

# Caminhos base para os dados geográficos
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
GEODATA_DIR = os.path.join(BASE_DIR, 'geodata')

# Importar funções necessárias
from data_processing import load_geodataframes, preprocess_existing_data, preprocess_future_data, aggregate_extensions
from pages.1_Admin import carregar_todas_faixas

def criar_mapa_interativo():
    """Cria um mapa interativo com todas as faixas"""
    # Criar mapa base
    m = folium.Map(location=[-23.5505, -46.6333], zoom_start=12)
    
    try:
        # Carregar todas as faixas
        gdf_existing, gdf_future = carregar_todas_faixas()
        
        if gdf_existing is not None:
            # Adicionar faixas existentes ao mapa
            for idx, row in gdf_existing.iterrows():
                try:
                    # Criar popup com informações disponíveis
                    popup_info = []
                    if 'Zona' in row:
                        popup_info.append(f"Zona: {row['Zona']}")
                    if 'Rua' in row:
                        popup_info.append(f"Rua: {row['Rua']}")
                    if 'Extensao' in row:
                        popup_info.append(f"Extensão: {row['Extensao']}m")
                    if 'Fonte' in row:
                        popup_info.append(f"Fonte: {row['Fonte']}")
                    
                    # Converter a geometria para coordenadas
                    if hasattr(row.geometry, 'coords'):
                        coords = list(row.geometry.coords)
                        # Adicionar a linha ao mapa
                        folium.PolyLine(
                            locations=[[coord[0], coord[1]] for coord in coords],
                            color='blue',
                            weight=2,
                            opacity=0.8,
                            popup='<br>'.join(popup_info) if popup_info else "Faixa existente"
                        ).add_to(m)
                except Exception as e:
                    st.error(f"Erro ao adicionar faixa {idx} ao mapa: {str(e)}")
        
        if gdf_future is not None:
            # Adicionar faixas futuras ao mapa
            for idx, row in gdf_future.iterrows():
                try:
                    # Criar popup com informações disponíveis
                    popup_info = []
                    if 'Zona' in row:
                        popup_info.append(f"Zona: {row['Zona']}")
                    if 'Rua' in row:
                        popup_info.append(f"Rua: {row['Rua']}")
                    if 'Extensao' in row:
                        popup_info.append(f"Extensão: {row['Extensao']}m")
                    
                    # Converter a geometria para coordenadas
                    if hasattr(row.geometry, 'coords'):
                        coords = list(row.geometry.coords)
                        # Adicionar a linha ao mapa
                        folium.PolyLine(
                            locations=[[coord[0], coord[1]] for coord in coords],
                            color='purple',
                            weight=2,
                            opacity=0.8,
                            popup='<br>'.join(popup_info) if popup_info else "Faixa futura"
                        ).add_to(m)
                except Exception as e:
                    st.error(f"Erro ao adicionar faixa futura {idx} ao mapa: {str(e)}")
    
    except Exception as e:
        st.error(f"Erro ao carregar faixas: {str(e)}")
    
    # Exibir o mapa usando st_folium
    st_folium(m, width=800, height=600)

# Menu lateral
with st.sidebar:
    st.title("Menu")
    if st.button("🏠 Página Principal"):
        st.switch_page("app.py")
    if st.button("🔒 Área do Administrador"):
        st.switch_page("pages/1_Admin.py")

# Título da página
st.title("Mapa de Faixas")

# Criar e exibir o mapa
criar_mapa_interativo() 