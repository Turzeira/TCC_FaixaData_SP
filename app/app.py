import streamlit as st
import os
import pandas as pd

# Importar funções dos novos módulos
from data_processing import load_geodataframes, preprocess_existing_data, preprocess_future_data, aggregate_extensions
from filters import setup_sidebar_filters, filter_geodataframes, display_summaries
from map_generation import create_and_display_map
from data_export import export_shapefile

# --- 1. Configurações Globais ---
# Definir configurações iniciais da página
st.set_page_config(layout="wide")

# Caminhos base para os dados geográficos
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
GEODATA_DIR = os.path.join(BASE_DIR, 'geodata')


# --- 4. Função Principal da Aplicação ---

def main():
    """
    Função principal que orquestra o fluxo da aplicação Streamlit.
    """
    # Carregar e pré-processar dados
    gdf_existing, gdf_future = load_geodataframes(GEODATA_DIR)

    gdf_existing = preprocess_existing_data(gdf_existing)
    gdf_future = preprocess_future_data(gdf_future)

    aggregated_existing, aggregated_future = aggregate_extensions(gdf_existing, gdf_future)

    # Layout das colunas
    # Definindo 3 colunas: col1 (filtros/resumos), col_spacer (espaço), col2 (mapa)
    col1, col_spacer, col2 = st.columns([1.8, 0.4, 2]) # Ajuste os valores para mais ou menos espaço

    with col1:
        # Configurar e obter filtros
        zona_selecionada, rua_selecionada, exibir_futuras = setup_sidebar_filters(gdf_existing)

    # Filtrar dados com base nas seleções do usuário
    gdf_filtered_existing, gdf_filtered_future = filter_geodataframes(
        gdf_existing, gdf_future, zona_selecionada, rua_selecionada
    )

    with col1:
        # Exibir resumos
        display_summaries(gdf_filtered_existing, gdf_filtered_future, st.session_state["mostrar_resumo"],
                          exibir_futuras)
        st.markdown("---")
        st.subheader("Exportação")

        # Prepare the GeoDataFrame for download based on current filters and "show future" checkbox
        gdf_for_download = gdf_filtered_existing.copy()
        gdf_for_download["Fonte"] = "Existente"
        if exibir_futuras and not gdf_filtered_future.empty:
            gdf_future_copy_for_download = gdf_filtered_future.copy()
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

    # A coluna col_spacer não precisa de um bloco 'with', ela fica vazia por padrão
    with col2:
        # Criar e exibir o mapa
        create_and_display_map(gdf_filtered_existing, gdf_filtered_future, exibir_futuras, aggregated_existing,
                               aggregated_future)


if __name__ == "__main__":
    main()