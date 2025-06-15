import streamlit as st
import os
import pandas as pd
import geopandas as gpd

# Importar funções dos novos módulos
from data_processing import load_geodataframes, preprocess_existing_data, preprocess_future_data, aggregate_extensions
from filters import setup_sidebar_filters, filter_geodataframes, display_summaries
from map_generation import create_and_display_map
from data_export import export_shapefile

# --- 1. Configurações Globais ---
# Definir configurações iniciais da página
st.set_page_config(
    layout="wide",
    initial_sidebar_state=st.session_state.get("sidebar_state", "collapsed"),  # Usar o estado salvo ou "collapsed" por padrão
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

def carregar_faixas_admin():
    """Carrega as faixas adicionadas pelo administrador"""
    arquivo_faixas = os.path.join(GEODATA_DIR, 'faixas_adicionadas_admin.geojson')
    if os.path.exists(arquivo_faixas):
        gdf = gpd.read_file(arquivo_faixas)
        gdf['Fonte'] = 'Admin'  # Marcar como faixa administrativa
        return gdf
    return None

# --- 4. Função Principal da Aplicação ---

def main():
    """
    Função principal que orquestra o fluxo da aplicação Streamlit.
    """
    # Menu lateral
    with st.sidebar:
        st.title("Menu")
        if st.button("🏠 Página Principal"):
            st.session_state.sidebar_state = "collapsed"
            st.switch_page("app.py")
        if st.button("🔒 Área do Administrador"):
            st.session_state.sidebar_state = "collapsed"
            st.switch_page("pages/1_Admin.py")

    # Carregar e pré-processar dados
    gdf_existing, gdf_future = load_geodataframes(GEODATA_DIR)
    gdf_existing = preprocess_existing_data(gdf_existing)
    gdf_future = preprocess_future_data(gdf_future)

    # Carregar faixas administrativas
    gdf_admin = carregar_faixas_admin()
    if gdf_admin is not None:
        gdf_existing = pd.concat([gdf_existing, gdf_admin], ignore_index=True)

    aggregated_existing, aggregated_future = aggregate_extensions(gdf_existing, gdf_future)

    # Layout das colunas
    col1, col_spacer, col2 = st.columns([1.8, 0.4, 2])

    with col1:
        # Configurar e obter filtros
        zona_selecionada, rua_selecionada, exibir_futuras = setup_sidebar_filters(gdf_existing)

        # Filtrar dados com base nas seleções do usuário
        gdf_filtered_existing, gdf_filtered_future = filter_geodataframes(
            gdf_existing, gdf_future, zona_selecionada, rua_selecionada
        )

        # Exibir resumos
        display_summaries(gdf_filtered_existing, gdf_filtered_future, st.session_state["mostrar_resumo"],
                        exibir_futuras)

        # Exportação
        st.markdown("---")
        st.subheader("Exportação")

        # Prepare the GeoDataFrame for download
        gdf_for_download = gdf_filtered_existing.copy()
        gdf_for_download["Fonte"] = "Existente"
        if exibir_futuras and not gdf_filtered_future.empty:
            gdf_future_copy_for_download = gdf_future.copy()
            gdf_future_copy_for_download["Fonte"] = "Futura"
            gdf_for_download = pd.concat([gdf_for_download, gdf_future_copy_for_download], ignore_index=True)

        if st.button("Download do mapa selecionado (shapefile)"):
            if not gdf_for_download.empty:
                zip_buffer = export_shapefile(gdf_for_download)
                st.download_button(
                    label="📁 Baixar Shapefile .zip",
                    data=zip_buffer,
                    file_name="faixas_mapa.zip",
                    mime="application/zip"
                )
            else:
                st.warning("Não há dados para exportar no mapa selecionado.")

    with col2:
        # Criar e exibir o mapa
        create_and_display_map(gdf_filtered_existing, gdf_filtered_future, exibir_futuras, 
                             aggregated_existing, aggregated_future)


if __name__ == "__main__":
    main()