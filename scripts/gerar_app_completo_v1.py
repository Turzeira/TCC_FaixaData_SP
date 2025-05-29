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

# Configuração da página
st.set_page_config(layout="wide")

# Caminhos
base_dir = os.path.dirname(os.path.dirname(__file__))
geodata_dir = os.path.join(base_dir, 'geodata')

# Função para carregar GeoDataFrames
@st.cache_data
def carregar_geodfs():
    arquivos_gerais = glob.glob(os.path.join(geodata_dir, '*.geojson'))
    arquivos_futuras = [arquivo for arquivo in arquivos_gerais if 'futuras' in os.path.basename(arquivo).lower()]
    arquivos_existentes = [arquivo for arquivo in arquivos_gerais if arquivo not in arquivos_futuras]

    gdfs_existentes = [gpd.read_file(arquivo) for arquivo in arquivos_existentes]
    gdfs_futuras = [gpd.read_file(arquivo) for arquivo in arquivos_futuras]

    gdf_existentes = pd.concat(gdfs_existentes, ignore_index=True) if gdfs_existentes else gpd.GeoDataFrame()
    gdf_futuras = pd.concat(gdfs_futuras, ignore_index=True) if gdfs_futuras else gpd.GeoDataFrame()

    return gdf_existentes, gdf_futuras

# Carregar GeoDataFrames
gdf_existentes, gdf_futuras = carregar_geodfs()

# Preparar dados
if not gdf_existentes.empty:
    gdf_existentes["Principal Base"] = gdf_existentes["Principal"].str.replace(r' - \dª Implementação', '', regex=True).str.strip()
    gdf_existentes["Extensão (KM)"] = pd.to_numeric(gdf_existentes["Extensão (KM)"], errors='coerce').fillna(0)


# Agregar extensão total apenas de faixas com extensão > 0
agregado_extensao = gdf_existentes[gdf_existentes["Extensão (KM)"] > 0].groupby("Principal Base", as_index=False).agg({
    "Extensão (KM)": "sum",
    "Data de Implementação": "min"
})

# Processamento das faixas futuras
if not gdf_futuras.empty:
    gdf_futuras["Principal Base"] = gdf_futuras["Principal"].str.strip()

    # Reprojetar para um sistema métrico (para calcular extensão)
    gdf_futuras = gdf_futuras.to_crs(epsg=31983)  # SAD69 / UTM zone 23S

    gdf_futuras["Extensao KM Estimada"] = gdf_futuras.geometry.length / 1000

    # Agregar extensão estimada por via principal
    agregado_futuro = gdf_futuras.groupby("Principal Base", as_index=False).agg({
        "Extensao KM Estimada": "sum",
        "Data de Implementação": "first"  # pode ser NaN ou "Em análise"
    })

    # Voltar para WGS84 para plotar no mapa
    gdf_futuras = gdf_futuras.to_crs(epsg=4326)

    # Adicionar coluna "Fonte" para diferenciar no mapa
    gdf_futuras["Fonte"] = "Futura"





# Layout da aplicação
col1, col2 = st.columns([1.5, 2.5])


# Inicialização do estado
if "mostrar_resumo" not in st.session_state:
    st.session_state["mostrar_resumo"] = False


# Filtros
with col1:
    st.header("Filtros")

    # Dados únicos de Zona e Principal
    zonas_unicas = gdf_existentes["Zona de SP"].dropna().unique() if "Zona de SP" in gdf_existentes.columns else []
    ruas_unicas = gdf_existentes["Principal Base"].dropna().unique()

    # 🔄 Aplicar restrição cruzada
    gdf_temp = gdf_existentes.copy()

    # Se já selecionou alguma Rua, filtra as zonas possíveis
    if "rua_selecionada" in st.session_state and st.session_state["rua_selecionada"]:
        gdf_temp = gdf_temp[gdf_temp["Principal Base"].isin(st.session_state["rua_selecionada"])]

    zonas_disponiveis = sorted(gdf_temp["Zona de SP"].dropna().unique())

    zona_selecionada = st.multiselect(
        "Selecione a Zona",
        zonas_disponiveis,
        default=st.session_state.get("zona_selecionada", [])
    )
    st.session_state["zona_selecionada"] = zona_selecionada

    # Se selecionou alguma Zona, filtra as ruas possíveis
    gdf_temp2 = gdf_existentes.copy()
    if zona_selecionada:
        gdf_temp2 = gdf_temp2[gdf_temp2["Zona de SP"].isin(zona_selecionada)]

    ruas_disponiveis = sorted(gdf_temp2["Principal Base"].dropna().unique())

    rua_selecionada = st.multiselect(
        "Selecione a Rua Principal",
        ruas_disponiveis,
        default=st.session_state.get("rua_selecionada", [])
    )
    st.session_state["rua_selecionada"] = rua_selecionada

    # Checkbox e botões
    exibir_futuras = st.checkbox("Exibir faixas futuras", value=st.session_state.get("exibir_futuras", False))
    st.session_state["exibir_futuras"] = exibir_futuras

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Exibir Resumo"):
            st.session_state["mostrar_resumo"] = True
    with col_b:
        if st.button("Fechar Resumo"):
            st.session_state["mostrar_resumo"] = False

# ========================================
# Lógica de filtragem
# ========================================

# Inicialização do estado de resumo e filtros
if "mostrar_resumo" not in st.session_state:
    st.session_state["mostrar_resumo"] = False
if "filtros_aplicados_anterior" not in st.session_state:
    st.session_state["filtros_aplicados_anterior"] = False

# Checar filtros aplicados atualmente
filtros_aplicados = bool(zona_selecionada or rua_selecionada)

# Se antes não tinha filtro e agora tem, abre o resumo automaticamente
if filtros_aplicados and not st.session_state["filtros_aplicados_anterior"]:
    st.session_state["mostrar_resumo"] = True

# Atualizar o estado anterior
st.session_state["filtros_aplicados_anterior"] = filtros_aplicados



# Filtrar faixas existentes
gdf_filtrado_existentes = gdf_existentes.copy()
if zona_selecionada:
    gdf_filtrado_existentes = gdf_filtrado_existentes[gdf_filtrado_existentes["Zona de SP"].isin(zona_selecionada)]
if rua_selecionada:
    gdf_filtrado_existentes = gdf_filtrado_existentes[gdf_filtrado_existentes["Principal Base"].isin(rua_selecionada)]

# Filtrar faixas futuras
gdf_filtrado_futuras = gdf_futuras.copy()
if not gdf_filtrado_futuras.empty:
    if zona_selecionada:
        gdf_filtrado_futuras = gdf_filtrado_futuras[gdf_filtrado_futuras["Zona de SP"].isin(zona_selecionada)]
    if rua_selecionada:
        gdf_filtrado_futuras = gdf_filtrado_futuras[gdf_filtrado_futuras["Principal Base"].isin(rua_selecionada)]

# Construção do mapa
if exibir_futuras and not gdf_filtrado_futuras.empty:
    gdf_mapa = pd.concat([gdf_filtrado_existentes, gdf_filtrado_futuras], ignore_index=True)
    fonte_atual = "Existente + Futura"
else:
    gdf_mapa = gdf_filtrado_existentes.copy()
    fonte_atual = "Existente"

# ========================================
# Exibir Resumos
# ========================================

with col1:
    mostrar_resumo = st.session_state["mostrar_resumo"]
    mostrar_resumo_existentes = mostrar_resumo
    mostrar_resumo_futuras = exibir_futuras and mostrar_resumo

    total_extensao_existente = 0
    total_extensao_futura = 0

    # 🔵 Resumo das faixas existentes filtradas
    if mostrar_resumo_existentes and not gdf_filtrado_existentes.empty:
        st.subheader("🟦 Resumo das Faixas Existentes Filtradas")

        df_existentes_exibicao = gdf_filtrado_existentes[
            ["Principal Base", "Zona de SP", "Extensão (KM)", "Data de Implementação"]
        ].copy()

        df_existentes_exibicao = df_existentes_exibicao[df_existentes_exibicao["Extensão (KM)"] > 0]

        df_existentes_exibicao["Extensão (KM)"] = df_existentes_exibicao["Extensão (KM)"].apply(
            lambda x: f"{round(x, 1)}"
        )

        st.dataframe(df_existentes_exibicao)

        if not df_existentes_exibicao.empty:
            total_extensao_existente = gdf_filtrado_existentes["Extensão (KM)"].sum()
            st.success(f"Extensão total das faixas existentes exibidas: **{total_extensao_existente:.1f} km**")

    # 🟩 Resumo das faixas futuras
    if mostrar_resumo_futuras and not gdf_filtrado_futuras.empty:
        st.subheader("🟩 Resumo das Faixas Futuras Filtradas")

        df_futuras_exibicao = gdf_filtrado_futuras[
            ["Principal Base", "Zona de SP", "Extensao KM Estimada", "Data de Implementação"]
        ].copy()

        df_futuras_exibicao["Extensao KM Estimada"] = df_futuras_exibicao["Extensao KM Estimada"].apply(
            lambda x: f"{round(x, 1)}"
        )

        st.dataframe(df_futuras_exibicao)

        if not df_futuras_exibicao.empty:
            total_extensao_futura = gdf_filtrado_futuras["Extensao KM Estimada"].sum()
            st.info(f"Extensão total estimada das faixas futuras: **{total_extensao_futura:.1f} km**")

    # 📊 Total combinado
    if (
            mostrar_resumo_existentes
            and mostrar_resumo_futuras
            and not gdf_filtrado_futuras.empty
    ):
        total_geral = total_extensao_existente + total_extensao_futura
        st.warning(f"📊 **Extensão total combinada (existentes + futuras): {total_geral:.2f} km**")


# Montar GeoDataFrame para o mapa com os dados filtrados
gdf_mapa = gdf_filtrado_existentes.copy()
gdf_mapa["Fonte"] = "Existente"


if exibir_futuras and not gdf_filtrado_futuras.empty:
    gdf_filtrado_futuras["Fonte"] = "Futura"
    gdf_mapa = pd.concat([gdf_mapa, gdf_filtrado_futuras], ignore_index=True)

# Criar mapa
m = folium.Map(location=[-23.57, -46.63], zoom_start=11)

# Plotar faixas existentes
for _, row in gdf_filtrado_existentes.iterrows():
    if row.geometry and row.geometry.geom_type == 'LineString':
        coords = [[lat, lon] for lon, lat in row.geometry.coords]

        extensao_total = agregado_extensao.loc[
            agregado_extensao["Principal Base"] == row["Principal Base"],
            "Extensão (KM)"
        ].values
        extensao_total = extensao_total[0] if len(extensao_total) > 0 else 0.0

        popup_text = (
            f"<b>{row['Principal Base']}</b><br>"
            f"Extensão total: {extensao_total:.2f} km<br>"
            f"Data de implementação: {row.get('Data de Implementação', 'Desconhecida')}"
        )

        folium.PolyLine(
            coords,
            color='blue',
            weight=5,
            opacity=0.8,
            popup=folium.Popup(popup_text, max_width=300)
        ).add_to(m)

# Plotar faixas futuras filtradas se selecionado
if exibir_futuras and not gdf_filtrado_futuras.empty:
    for _, row in gdf_filtrado_futuras.iterrows():

        if row.geometry and row.geometry.geom_type == 'LineString':
            coords = [[lat, lon] for lon, lat in row.geometry.coords]

            extensao_total = agregado_futuro.loc[
                agregado_futuro["Principal Base"] == row["Principal Base"],
                "Extensao KM Estimada"
            ].values
            extensao_total = extensao_total[0] if len(extensao_total) > 0 else 0.0

            popup_text = (
                f"<b>{row['Principal Base']}</b><br>"
                f"Extensão estimada: {extensao_total:.2f} km<br>"
                f"Data de implementação: Em análise"
            )

            folium.PolyLine(
                coords,
                color='green',
                weight=5,
                opacity=0.8,
                popup=folium.Popup(popup_text, max_width=300)
            ).add_to(m)


# Mostrar mapa
with col2:
    st.header("Mapa das Faixas")
    st_folium(m, width=900, height=600)

# Função para exportar shapefile
def exportar_shapefile(gdf):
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


# Download do mapa
with col1:
    st.markdown("---")
    st.subheader("Exportação")
    if st.button("Download do mapa selecionado (shapefile)"):
        zip_buffer = exportar_shapefile(gdf_mapa)
        st.download_button(
            label="📁 Baixar Shapefile .zip",
            data=zip_buffer,
            file_name="faixas_mapa.zip",
            mime="application/zip"
        )