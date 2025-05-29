import os
import glob
import geopandas as gpd
import pandas as pd
import folium
from streamlit_folium import st_folium
import streamlit as st
import tempfile
import zipfile
from io import BytesIO

# --- 1. Configurações Globais ---
# Definir configurações iniciais da página
st.set_page_config(layout="wide")

# Caminhos base para os dados geográficos
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
GEODATA_DIR = os.path.join(BASE_DIR, 'geodata')


# --- 2. Funções de Carregamento e Pré-processamento de Dados ---

@st.cache_data
def load_geodataframes(geodata_path):
    """
    Carrega GeoDataFrames de arquivos .geojson no diretório especificado.
    Separa os arquivos em "existentes" e "futuras" com base no nome do arquivo.
    """
    all_geojson_files = glob.glob(os.path.join(geodata_path, '*.geojson'))

    future_files = [f for f in all_geojson_files if 'futuras' in os.path.basename(f).lower()]
    existing_files = [f for f in all_geojson_files if f not in future_files]

    gdfs_existing = [gpd.read_file(f) for f in existing_files]
    gdfs_future = [gpd.read_file(f) for f in future_files]

    gdf_existing = pd.concat(gdfs_existing, ignore_index=True) if gdfs_existing else gpd.GeoDataFrame()
    gdf_future = pd.concat(gdfs_future, ignore_index=True) if gdfs_future else gpd.GeoDataFrame()

    return gdf_existing, gdf_future


def preprocess_existing_data(gdf_existing):
    """
    Realiza o pré-processamento dos dados de faixas existentes.
    Cria a coluna 'Principal Base' e converte 'Extensão (KM)' para numérico.
    """
    if not gdf_existing.empty:
        gdf_existing["Principal Base"] = gdf_existing["Principal"].str.replace(r' - \dª Implementação', '',
                                                                               regex=True).str.strip()
        gdf_existing["Extensão (KM)"] = pd.to_numeric(gdf_existing["Extensão (KM)"], errors='coerce').fillna(0)
    return gdf_existing


def preprocess_future_data(gdf_future):
    """
    Realiza o pré-processamento dos dados de faixas futuras.
    Calcula 'Extensao KM Estimada' e adiciona a coluna 'Fonte'.
    """
    if not gdf_future.empty:
        gdf_future["Principal Base"] = gdf_future["Principal"].str.strip()

        # Reprojetar para um sistema métrico para calcular extensão
        gdf_future = gdf_future.to_crs(epsg=31983)  # SAD69 / UTM zone 23S
        gdf_future["Extensao KM Estimada"] = gdf_future.geometry.length / 1000

        # Voltar para WGS84 para plotar no mapa
        gdf_future = gdf_future.to_crs(epsg=4326)
        gdf_future["Fonte"] = "Futura"
    return gdf_future


def aggregate_extensions(gdf_existing, gdf_future):
    """
    Agrega as extensões das faixas existentes e futuras por 'Principal Base'.
    """
    aggregated_existing = gdf_existing[gdf_existing["Extensão (KM)"] > 0].groupby("Principal Base", as_index=False).agg(
        {
            "Extensão (KM)": "sum",
            "Data de Implementação": "min"
        }) if not gdf_existing.empty else pd.DataFrame()

    aggregated_future = gdf_future.groupby("Principal Base", as_index=False).agg({
        "Extensao KM Estimada": "sum",
        "Data de Implementação": "first"
    }) if not gdf_future.empty else pd.DataFrame()

    return aggregated_existing, aggregated_future


# --- 3. Funções de UI (Streamlit) ---

def setup_sidebar_filters(gdf_existing):
    """
    Configura e renderiza os filtros na barra lateral (coluna 1).
    Gerencia o estado dos filtros (zona, rua, exibir futuras).
    """
    st.header("Filtros")

    # Inicialização do estado, se não existirem
    for key, default_value in {
        "zona_selecionada": [],
        "rua_selecionada": [],
        "exibir_futuras": False,
        "mostrar_resumo": False,
        "filtros_aplicados_anterior": False
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

    # Dados únicos para os selects
    unique_zones = gdf_existing["Zona de SP"].dropna().unique() if "Zona de SP" in gdf_existing.columns else []

    # Lógica de restrição cruzada para Zonas
    gdf_temp_zones = gdf_existing.copy()
    if st.session_state["rua_selecionada"]:
        gdf_temp_zones = gdf_temp_zones[gdf_temp_zones["Principal Base"].isin(st.session_state["rua_selecionada"])]
    available_zones = sorted(gdf_temp_zones["Zona de SP"].dropna().unique())

    zona_selecionada = st.multiselect(
        "Selecione a Zona",
        available_zones,
        default=st.session_state["zona_selecionada"]
    )
    st.session_state["zona_selecionada"] = zona_selecionada

    # Lógica de restrição cruzada para Ruas
    gdf_temp_streets = gdf_existing.copy()
    if zona_selecionada:
        gdf_temp_streets = gdf_temp_streets[gdf_temp_streets["Zona de SP"].isin(zona_selecionada)]
    available_streets = sorted(gdf_temp_streets["Principal Base"].dropna().unique())

    rua_selecionada = st.multiselect(
        "Selecione a Rua Principal",
        available_streets,
        default=st.session_state["rua_selecionada"]
    )
    st.session_state["rua_selecionada"] = rua_selecionada

    st.session_state["exibir_futuras"] = st.checkbox(
        "Exibir faixas futuras",
        value=st.session_state["exibir_futuras"]
    )

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Exibir Resumo"):
            st.session_state["mostrar_resumo"] = True
    with col_b:
        if st.button("Fechar Resumo"):
            st.session_state["mostrar_resumo"] = False

    # Lógica para abrir resumo automaticamente ao aplicar filtros
    current_filters_applied = bool(zona_selecionada or rua_selecionada)
    if current_filters_applied and not st.session_state["filtros_aplicados_anterior"]:
        st.session_state["mostrar_resumo"] = True
    st.session_state["filtros_aplicados_anterior"] = current_filters_applied

    return zona_selecionada, rua_selecionada, st.session_state["exibir_futuras"]


def filter_geodataframes(gdf_existing, gdf_future, zona_selecionada, rua_selecionada):
    """
    Aplica os filtros de zona e rua aos GeoDataFrames de faixas existentes e futuras.
    """
    filtered_existing = gdf_existing.copy()
    if zona_selecionada:
        filtered_existing = filtered_existing[filtered_existing["Zona de SP"].isin(zona_selecionada)]
    if rua_selecionada:
        filtered_existing = filtered_existing[filtered_existing["Principal Base"].isin(rua_selecionada)]

    filtered_future = gdf_future.copy()
    if not filtered_future.empty:
        if zona_selecionada:
            filtered_future = filtered_future[filtered_future["Zona de SP"].isin(zona_selecionada)]
        if rua_selecionada:
            filtered_future = filtered_future[filtered_future["Principal Base"].isin(rua_selecionada)]

    return filtered_existing, filtered_future


def display_summaries(gdf_filtered_existing, gdf_filtered_future, show_summary, show_future_checkbox):
    """
    Exibe os resumos das faixas existentes e futuras filtradas.
    """
    show_existing_summary = show_summary
    show_future_summary = show_future_checkbox and show_summary

    total_extension_existing = 0
    total_extension_future = 0

    if show_existing_summary and not gdf_filtered_existing.empty:
        st.subheader("🟦 Resumo das Faixas Existentes Filtradas")
        df_existing_display = gdf_filtered_existing[
            ["Principal Base", "Zona de SP", "Extensão (KM)", "Data de Implementação"]
        ].copy()
        df_existing_display = df_existing_display[df_existing_display["Extensão (KM)"] > 0]
        df_existing_display["Extensão (KM)"] = df_existing_display["Extensão (KM)"].apply(lambda x: f"{round(x, 1)}")
        st.dataframe(df_existing_display)

        if not df_existing_display.empty:
            total_extension_existing = gdf_filtered_existing["Extensão (KM)"].sum()
            st.success(f"Extensão total das faixas existentes exibidas: **{total_extension_existing:.1f} km**")

    if show_future_summary and not gdf_filtered_future.empty:
        st.subheader("🟩 Resumo das Faixas Futuras Filtradas")
        df_future_display = gdf_filtered_future[
            ["Principal Base", "Zona de SP", "Extensao KM Estimada", "Data de Implementação"]
        ].copy()
        df_future_display["Extensao KM Estimada"] = df_future_display["Extensao KM Estimada"].apply(
            lambda x: f"{round(x, 1)}")
        st.dataframe(df_future_display)

        if not df_future_display.empty:
            total_extension_future = gdf_filtered_future["Extensao KM Estimada"].sum()
            st.info(f"Extensão total estimada das faixas futuras: **{total_extension_future:.1f} km**")

    if show_existing_summary and show_future_summary and not gdf_filtered_future.empty:
        total_general = total_extension_existing + total_extension_future
        st.warning(f"📊 **Extensão total combinada (existentes + futuras): {total_general:.2f} km**")


def create_and_display_map(gdf_filtered_existing, gdf_filtered_future, show_future_checkbox, aggregated_existing,
                           aggregated_future):
    """
    Cria e exibe o mapa Folium com as faixas existentes e futuras.
    """
    st.header("Mapa das Faixas")

    gdf_map_data = gdf_filtered_existing.copy()
    gdf_map_data["Fonte"] = "Existente"

    if show_future_checkbox and not gdf_filtered_future.empty:
        gdf_filtered_future_copy = gdf_filtered_future.copy()  # Criar uma cópia para evitar SettingWithCopyWarning
        gdf_filtered_future_copy["Fonte"] = "Futura"
        gdf_map_data = pd.concat([gdf_map_data, gdf_filtered_future_copy], ignore_index=True)

    m = folium.Map(location=[-23.57, -46.63], zoom_start=11)

    # Plotar faixas existentes
    for _, row in gdf_filtered_existing.iterrows():
        if row.geometry and row.geometry.geom_type == 'LineString':
            coords = [[lat, lon] for lon, lat in row.geometry.coords]

            total_extension = aggregated_existing.loc[
                aggregated_existing["Principal Base"] == row["Principal Base"],
                "Extensão (KM)"
            ].values
            total_extension = total_extension[0] if len(total_extension) > 0 else 0.0

            popup_text = (
                f"<b>{row['Principal Base']}</b><br>"
                f"Extensão total: {total_extension:.2f} km<br>"
                f"Data de implementação: {row.get('Data de Implementação', 'Desconhecida')}"
            )
            folium.PolyLine(
                coords,
                color='blue',
                weight=5,
                opacity=0.8,
                popup=folium.Popup(popup_text, max_width=300)
            ).add_to(m)

    # Plotar faixas futuras
    if show_future_checkbox and not gdf_filtered_future.empty:
        for _, row in gdf_filtered_future.iterrows():
            if row.geometry and row.geometry.geom_type == 'LineString':
                coords = [[lat, lon] for lon, lat in row.geometry.coords]

                total_extension = aggregated_future.loc[
                    aggregated_future["Principal Base"] == row["Principal Base"],
                    "Extensao KM Estimada"
                ].values
                total_extension = total_extension[0] if len(total_extension) > 0 else 0.0

                popup_text = (
                    f"<b>{row['Principal Base']}</b><br>"
                    f"Extensão estimada: {total_extension:.2f} km<br>"
                    f"Data de implementação: Em análise"
                )
                folium.PolyLine(
                    coords,
                    color='green',
                    weight=5,
                    opacity=0.8,
                    popup=folium.Popup(popup_text, max_width=300)
                ).add_to(m)

    st_folium(m, width=900, height=600)
    return gdf_map_data  # Retorna o GeoDataFrame usado no mapa para download


def export_shapefile(gdf):
    """
    Exporta um GeoDataFrame para um arquivo shapefile compactado em .zip.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        shapefile_path = os.path.join(tmpdir, "faixas_mapa.shp")
        gdf.to_file(shapefile_path)

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zipf:
            for filename in os.listdir(tmpdir):
                file_path = os.path.join(tmpdir, filename)
                zipf.write(file_path, arcname=filename)
        zip_buffer.seek(0)
        return zip_buffer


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
    col1, col2 = st.columns([1.5, 2.5])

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
        if st.button("Download do mapa selecionado (shapefile)"):
            # O gdf_map_data é o resultado da concatenação no mapa
            # É importante ter certeza que o gdf_map_data usado para download
            # reflete exatamente o que está sendo exibido no mapa
            gdf_for_download = gdf_filtered_existing.copy()
            gdf_for_download["Fonte"] = "Existente"
            if exibir_futuras and not gdf_filtered_future.empty:
                gdf_future_copy_for_download = gdf_filtered_future.copy()
                gdf_future_copy_for_download["Fonte"] = "Futura"
                gdf_for_download = pd.concat([gdf_for_download, gdf_future_copy_for_download], ignore_index=True)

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
        create_and_display_map(gdf_filtered_existing, gdf_filtered_future, exibir_futuras, aggregated_existing,
                               aggregated_future)


if __name__ == "__main__":
    main()