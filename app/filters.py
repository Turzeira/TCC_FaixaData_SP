import streamlit as st
import pandas as pd
# Remova a linha abaixo se você a adicionou, pois não é mais necessária para esta versão.
# from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, DataReturnMode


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
        "filtros_aplicados_anterior": False,
        # Removido 'selected_principal_base' e 'selected_source' do st.session_state aqui
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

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
            # Removido o st.rerun() aqui, pois a seleção de linha não existe mais.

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
        # Voltou a usar st.dataframe
        st.dataframe(df_existing_display)

        if not df_existing_display.empty:
            total_extension_existing = gdf_filtered_existing["Extensão (KM)"].sum()
            st.success(f"Extensão total das faixas existentes exibidas: **{total_extension_existing:.1f} km**")

    if show_future_summary and not gdf_filtered_future.empty:
        st.subheader("🟩 Resumo das Faixas Futuras Filtradas")
        df_future_display = gdf_filtered_future[
            ["Principal Base", "Zona de SP", "Extensao KM Estimada"]
        ].copy()
        df_future_display["Extensao KM Estimada"] = df_future_display["Extensao KM Estimada"].apply(
            lambda x: f"{round(x, 1)}")
        df_future_display = df_future_display.rename(columns={"Extensao KM Estimada": "Extensão (KM) Estimada"})
        df_future_display["Data de Implementação"] = "Em análise" # Mantém essa melhoria
        # Voltou a usar st.dataframe
        st.dataframe(df_future_display)

        if not df_future_display.empty:
            total_extension_future = gdf_filtered_future["Extensao KM Estimada"].sum()
            st.info(f"Extensão total estimada das faixas futuras: **{total_extension_future:.1f} km**")

    if show_existing_summary and show_future_summary and not gdf_filtered_future.empty:
        total_general = total_extension_existing + total_extension_future
        st.warning(f"📊 **Extensão total combinada (existentes + futuras): {total_general:.2f} km**")