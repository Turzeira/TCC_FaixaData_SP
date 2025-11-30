import streamlit as st
import pandas as pd
import geopandas as gpd
# Remova a linha abaixo se você a adicionou, pois não é mais necessária para esta versão.
# from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode, DataReturnMode


def setup_sidebar_filters(gdf_existing):
    """
    Configura e renderiza os filtros de faixas com nova estrutura organizacional.
    Gerencia o estado dos filtros (zona, rua, exibir futuras).
    """
    st.header("Filtros")
    
    # Seção de Filtros de Faixas
    st.subheader("🛣️ Filtros - Faixas")

    # Inicialização do estado, se não existirem
    for key, default_value in {
        "zona_selecionada": [],
        "rua_selecionada": [],
        "exibir_futuras": False,
        "mostrar_resumo": False,
        "filtros_aplicados_anterior": False,
        "reset_filtros_faixas": False,
        "mostrar_faixas": True,
    }.items():
        if key not in st.session_state:
            st.session_state[key] = default_value
    
    # Verificar se houve reset e limpar todos os filtros
    if st.session_state.get("reset_filtros_faixas", False):
        st.session_state["zona_selecionada"] = []
        st.session_state["rua_selecionada"] = []
        st.session_state["exibir_futuras"] = False
        st.session_state["mostrar_resumo"] = False
        st.session_state["reset_filtros_faixas"] = False
        # Incrementar contador para forçar recriação dos componentes
        st.session_state["filtros_faixas_reset_counter"] = st.session_state.get("filtros_faixas_reset_counter", 0) + 1

    # Filtro de Zona com emoji
    st.markdown("**🌆 Zona**")
    # Lógica de restrição cruzada para Zonas
    gdf_temp_zones = gdf_existing.copy()
    if st.session_state["rua_selecionada"]:
        gdf_temp_zones = gdf_temp_zones[gdf_temp_zones["Principal Base"].isin(st.session_state["rua_selecionada"])]
    available_zones = sorted(gdf_temp_zones["Zona de SP"].dropna().unique())

    reset_counter = st.session_state.get("filtros_faixas_reset_counter", 0)
    
    # Usar chave única para evitar conflitos
    zona_key = f"zona_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if zona_key not in st.session_state:
        zona_selecionada_atuais = st.session_state.get("zona_selecionada", [])
        zona_selecionada_validas = [z for z in zona_selecionada_atuais if z in available_zones]
        st.session_state[zona_key] = zona_selecionada_validas
    
    zona_selecionada = st.multiselect(
        "Selecione a Zona",
        available_zones,
        key=zona_key
    )
    st.session_state["zona_selecionada"] = zona_selecionada

    # Espaçamento
    st.markdown("")

    # Filtro de Avenida/Rua com emoji
    st.markdown("**🛣️ Avenida Principal**")
    # Lógica de restrição cruzada para Ruas
    gdf_temp_streets = gdf_existing.copy()
    if zona_selecionada:
        gdf_temp_streets = gdf_temp_streets[gdf_temp_streets["Zona de SP"].isin(zona_selecionada)]
    available_streets = sorted(gdf_temp_streets["Principal Base"].dropna().unique())

    # Usar chave única para evitar conflitos
    rua_key = f"rua_select_{reset_counter}"
    
    # Inicializar com valores válidos apenas na primeira vez
    if rua_key not in st.session_state:
        rua_selecionada_atuais = st.session_state.get("rua_selecionada", [])
        rua_selecionada_validas = [r for r in rua_selecionada_atuais if r in available_streets]
        st.session_state[rua_key] = rua_selecionada_validas
    
    rua_selecionada = st.multiselect(
        "Selecione a Avenida/Rua da Faixa",
        available_streets,
        key=rua_key
    )
    st.session_state["rua_selecionada"] = rua_selecionada

    # Espaçamento
    st.markdown("")

    # Checkbox para faixas futuras
    st.session_state["exibir_futuras"] = st.checkbox(
        "Exibir faixas futuras",
        value=st.session_state["exibir_futuras"],
        key=f"exibir_futuras_{reset_counter}"
    )

    # Espaçamento
    st.markdown("")
    
    # Painel informativo removido para interface mais limpa

    # Espaçamento
    st.markdown("")

    # Botões de controle do resumo e visibilidade
    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        if st.button("📊 Exibir Resumo", key="exibir_resumo_faixas_btn"):
            st.session_state["mostrar_resumo"] = True
    with col_b:
        if st.button("❌ Fechar Resumo", key="fechar_resumo_faixas_btn"):
            st.session_state["mostrar_resumo"] = False
    with col_c:
        if st.button("🔄 Reset Filtros", key="reset_filtros_faixas_btn"):
            # Marcar para reset na próxima execução
            st.session_state["reset_filtros_faixas"] = True
            st.rerun()
    with col_d:
        # Toggle para mostrar/ocultar faixas
        if st.session_state.get("mostrar_faixas", True):
            if st.button("👁️ Ocultar Faixas", key="toggle_faixas_btn"):
                st.session_state["mostrar_faixas"] = False
                st.rerun()
        else:
            if st.button("🙈 Mostrar Faixas", key="toggle_faixas_btn"):
                st.session_state["mostrar_faixas"] = True
                st.rerun()

    # Lógica para abrir resumo automaticamente ao aplicar filtros
    current_filters_applied = bool(zona_selecionada or rua_selecionada)
    if current_filters_applied and not st.session_state["filtros_aplicados_anterior"]:
        st.session_state["mostrar_resumo"] = True
    st.session_state["filtros_aplicados_anterior"] = current_filters_applied

    return zona_selecionada, rua_selecionada, st.session_state["exibir_futuras"], st.session_state["mostrar_faixas"]


def filter_geodataframes(gdf_existing, gdf_future, zona_selecionada, rua_selecionada):
    """
    Aplica os filtros de zona e rua aos GeoDataFrames de faixas existentes e futuras.
    Versão ULTRA-OTIMIZADA com sets para busca O(1) e filtros combinados.
    """
    # OTIMIZAÇÃO: Converter listas para sets para busca mais rápida (O(1) em vez de O(n))
    zona_set = set(zona_selecionada) if zona_selecionada else None
    rua_set = set(rua_selecionada) if rua_selecionada else None
    
    # OTIMIZAÇÃO: Verificar se há filtros antes de processar
    has_filters = zona_set is not None or rua_set is not None
    
    # Aplicar filtros de forma otimizada - combinando filtros em uma única operação
    if has_filters and not gdf_existing.empty:
        # Criar máscara combinada para evitar múltiplas filtragens
        mask_existing = pd.Series(True, index=gdf_existing.index, dtype='bool')
        
        # OTIMIZAÇÃO: Usar sets para busca mais rápida
        if zona_set and "Zona de SP" in gdf_existing.columns:
            mask_existing &= gdf_existing["Zona de SP"].isin(zona_set)
        if rua_set and "Principal Base" in gdf_existing.columns:
            mask_existing &= gdf_existing["Principal Base"].isin(rua_set)
        
        # OTIMIZAÇÃO: Evitar cópia desnecessária se todos passam no filtro
        if mask_existing.all():
            filtered_existing = gdf_existing.copy()
        elif not mask_existing.any():
            # Nenhum item passa, retornar GeoDataFrame vazio com mesma estrutura
            filtered_existing = gpd.GeoDataFrame(columns=gdf_existing.columns, crs=gdf_existing.crs)
        else:
            # Aplicar máscara combinada de uma vez
            filtered_existing = gdf_existing.loc[mask_existing].copy()
    else:
        # Sempre retornar cópia para evitar mutações indesejadas
        filtered_existing = gdf_existing.copy()

    # Aplicar os mesmos filtros para faixas futuras
    if not gdf_future.empty:
        if has_filters:
            mask_future = pd.Series(True, index=gdf_future.index, dtype='bool')
            
            # OTIMIZAÇÃO: Usar sets para busca mais rápida
            if zona_set and "Zona de SP" in gdf_future.columns:
                mask_future &= gdf_future["Zona de SP"].isin(zona_set)
            if rua_set and "Principal Base" in gdf_future.columns:
                mask_future &= gdf_future["Principal Base"].isin(rua_set)
            
            # OTIMIZAÇÃO: Evitar cópia desnecessária
            if mask_future.all():
                filtered_future = gdf_future.copy()
            elif not mask_future.any():
                filtered_future = gpd.GeoDataFrame(columns=gdf_future.columns, crs=gdf_future.crs)
            else:
                filtered_future = gdf_future.loc[mask_future].copy()
        else:
            filtered_future = gdf_future.copy()
    else:
        filtered_future = gdf_future

    return filtered_existing, filtered_future


def display_summaries(gdf_filtered_existing, gdf_filtered_future, show_summary, show_future_checkbox):
    """
    Exibe os resumos das faixas existentes e futuras filtradas.
    Esta função mantém a compatibilidade com o código existente.
    """
    show_existing_summary = show_summary
    show_future_summary = show_future_checkbox and show_summary

    total_extension_existing = 0
    total_extension_future = 0

    if show_existing_summary and not gdf_filtered_existing.empty:
        st.subheader("🟦 Resumo das Faixas Existentes Filtradas")
        # Filtrar e formatar de forma mais eficiente
        df_existing_display = gdf_filtered_existing[
            gdf_filtered_existing["Extensão (KM)"] > 0
        ][["Principal Base", "Zona de SP", "Extensão (KM)", "Data de Implementação"]].copy()
        
        # Formatação otimizada com operação vetorizada em vez de apply
        df_existing_display["Extensão (KM)"] = df_existing_display["Extensão (KM)"].round(1).astype(str)
        st.dataframe(df_existing_display)

        if not df_existing_display.empty:
            total_extension_existing = gdf_filtered_existing["Extensão (KM)"].sum()
            st.success(f"Extensão total das faixas existentes exibidas: **{total_extension_existing:.1f} km**")

    if show_future_summary and not gdf_filtered_future.empty:
        st.subheader("🟩 Resumo das Faixas Futuras Filtradas")
        # Formatação otimizada com operação vetorizada
        df_future_display = gdf_filtered_future[
            ["Principal Base", "Zona de SP", "Extensao KM Estimada"]
        ].copy()
        df_future_display["Extensao KM Estimada"] = df_future_display["Extensao KM Estimada"].round(1).astype(str)
        df_future_display = df_future_display.rename(columns={"Extensao KM Estimada": "Extensão (KM) Estimada"})
        df_future_display["Data de Implementação"] = "Em análise"
        st.dataframe(df_future_display)

        if not df_future_display.empty:
            total_extension_future = gdf_filtered_future["Extensao KM Estimada"].sum()
            st.info(f"Extensão total estimada das faixas futuras: **{total_extension_future:.1f} km**")

    if show_existing_summary and show_future_summary and not gdf_filtered_future.empty:
        total_general = total_extension_existing + total_extension_future
        st.warning(f"📊 **Extensão total combinada (existentes + futuras): {total_general:.2f} km**")