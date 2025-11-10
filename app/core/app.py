import streamlit as st
import os
import pandas as pd
import geopandas as gpd

# Importar funções dos novos módulos organizados
import sys
import os

# Adicionar o diretório pai ao path para importações
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from faixas import (
    load_geodataframes, preprocess_existing_data, preprocess_future_data, aggregate_extensions,
    setup_sidebar_filters, filter_geodataframes, display_summaries, export_shapefile
)
from mapa import (
    create_and_display_map, get_map_state_manager, create_map_data_dict
)
from sinistros import (
    load_sinistros_data, preprocess_sinistros_data, apply_sinistros_filters_with_cache,
    setup_sinistros_filters, apply_sinistros_filters, display_sinistros_summary,
    display_sinistros_analytics, get_cache_manager
)
try:
    # Quando executado como pacote (ex.: streamlit run app/main.py)
    from .performance_monitor import get_performance_monitor
except ImportError:
    # Quando executado diretamente (ex.: streamlit run app/core/app.py)
    from core.performance_monitor import get_performance_monitor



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
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))  # Subir 3 níveis: app/core -> app -> raiz
GEODATA_DIR = os.path.join(BASE_DIR, 'geodata')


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
        
        # Informações sobre cache e performance
        st.markdown("---")
        st.subheader("⚡ Performance")
        
        # Mostrar informações do cache
        from sinistros import get_cache_manager
        cache_manager = get_cache_manager()
        cache_info = cache_manager.get_cache_info()
        
        st.info(f"""
        **Cache de Sinistros:**
        - Arquivos: {cache_info['cache_files']}
        - Tamanho: {cache_info['total_size_mb']} MB
        
        **Otimizações Ativas:**
        - ✅ Cache inteligente (2h TTL)
        - ✅ Marcadores otimizados
        - ✅ Tipos de dados otimizados
        - ✅ Processamento em lote
        """)
        
        # Monitor de performance
        performance_monitor = get_performance_monitor()
        performance_monitor.display_performance_widget()
        
        if st.button("🗑️ Limpar Cache"):
            cache_manager.clear_cache()
            st.rerun()
        
        # Controles específicos do mapa
        st.markdown("---")
        st.subheader("🗺️ Controles do Mapa")
        
        if st.button("🔄 Forçar Regeneração do Mapa"):
            map_state_manager = get_map_state_manager()
            map_state_manager.clear_map_state()
            st.rerun()
        
        if st.button("💾 Limpar Estado do Mapa"):
            map_state_manager = get_map_state_manager()
            map_state_manager.clear_map_state()
            st.success("Estado do mapa limpo!")
        
        if st.button("🚀 Limpar Todos os Caches"):
            cache_manager.clear_cache()
            map_state_manager = get_map_state_manager()
            map_state_manager.clear_map_state()
            st.success("Todos os caches limpos!")

    # Carregar e pré-processar dados das faixas
    gdf_existing, gdf_future = load_geodataframes(GEODATA_DIR)
    gdf_existing = preprocess_existing_data(gdf_existing)
    gdf_future = preprocess_future_data(gdf_future)


    aggregated_existing, aggregated_future = aggregate_extensions(gdf_existing, gdf_future)

    # Carregar dados de sinistros (com cache otimizado)
    with st.spinner("Carregando dados de sinistros..."):
        sinistros_data = load_sinistros_data()

    # Inicializar variáveis de sinistros
    gdf_sinistros_filtrados = pd.DataFrame()

    # Layout principal - título centralizado
    st.markdown("""
    <div style="
        text-align: center; 
        margin: 10px 0;
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    ">
        <h1 style="
            color: white;
            font-size: 2.4rem;
            font-weight: 700;
            margin: 0;
            text-shadow: 1px 1px 2px rgba(0,0,0,0.5);
            text-align: center;
            width: 100%;
        ">
            FaixaData - Sistema de Análise das Faixas Azuis de São Paulo
    </div>
    """, unsafe_allow_html=True)
    
    # Linha divisória
    st.markdown("---")
    
    # NOVO LAYOUT: Primeira linha - Filtros de Faixas | Mapa (mais espaço para o mapa)
    col_filtros_faixas, spacer1, col_mapa = st.columns([1.9, 0.6, 1.9])
    
    with col_filtros_faixas:
        # Configurar e obter filtros das faixas
        zona_selecionada, rua_selecionada, exibir_futuras, mostrar_faixas = setup_sidebar_filters(gdf_existing)

        # Filtrar dados com base nas seleções do usuário
        gdf_filtered_existing, gdf_filtered_future = filter_geodataframes(
            gdf_existing, gdf_future, zona_selecionada, rua_selecionada
        )

        # Exibir resumos das faixas
        display_summaries(gdf_filtered_existing, gdf_filtered_future, st.session_state["mostrar_resumo"],
                        exibir_futuras)

        # Exportação
        st.markdown("---")
        st.subheader("Exportação das Faixas Selecionadas")

        # Prepare the GeoDataFrame for download
        gdf_for_download = gdf_filtered_existing.copy()
        gdf_for_download["Fonte"] = "Existente"
        if exibir_futuras and not gdf_filtered_future.empty:
            gdf_future_copy_for_download = gdf_future.copy()
            gdf_future_copy_for_download["Fonte"] = "Futura"
            gdf_for_download = pd.concat([gdf_for_download, gdf_future_copy_for_download], ignore_index=True)

        if st.button("📁 Download do mapa selecionado (shapefile)"):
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
        st.markdown("---")

    with spacer1:
        st.markdown("")  # Espaçamento entre colunas

    # NOVO LAYOUT: Segunda linha - Filtros de Sinistros | Legenda
    col_filtros_sinistros, spacer2, col_legenda = st.columns([1.9, 0.6, 1.9])
    
    with col_filtros_sinistros:
        # Seção de filtros de sinistros
        (
            raio_selecionado, faixas_selecionadas, periodo_selecionado, 
            gravidades_selecionadas, tipos_vitima_selecionados,
            tipos_analise_selecionados, gdf_sinistros_base, mostrar_sinistros
        ) = setup_sinistros_filters(sinistros_data, gdf_existing)
        
        # Aplicar filtros aos dados de sinistros com cache otimizado
        if gdf_sinistros_base is not None and not gdf_sinistros_base.empty and mostrar_sinistros:
            gdf_sinistros_filtrados = apply_sinistros_filters_with_cache(
                gdf_sinistros_base, faixas_selecionadas, periodo_selecionado,
                gravidades_selecionadas, tipos_vitima_selecionados,
                tipos_analise_selecionados
            )
        else:
            gdf_sinistros_filtrados = pd.DataFrame()

        # Verificar se foi solicitado download de sinistros filtrados
        if st.session_state.get("download_sinistros", False):
            st.session_state["download_sinistros"] = False  # Reset flag
            
            if gdf_sinistros_filtrados is not None and not gdf_sinistros_filtrados.empty:
                # Verificar se há filtros aplicados
                filtros_aplicados = (
                    faixas_selecionadas or 
                    periodo_selecionado or 
                    gravidades_selecionadas or 
                    tipos_vitima_selecionados or 
                    tipos_analise_selecionados
                )
                
                if filtros_aplicados:
                    # Exportar apenas dados filtrados
                    from sinistros import export_sinistros_to_csv
                    csv_data = export_sinistros_to_csv(gdf_sinistros_filtrados, raio_selecionado, True)
                    filename = "sinistros_filtrados.csv"
                    st.download_button(
                        label="📥 Baixar Sinistros Filtrados (CSV)",
                        data=csv_data,
                        file_name=filename,
                        mime="text/csv",
                        key="download_sinistros_filtrados"
                    )
                else:
                    # Exportar todos os sinistros do raio selecionado
                    from sinistros import export_sinistros_to_csv
                    csv_data = export_sinistros_to_csv(gdf_sinistros_filtrados, raio_selecionado, False)
                    filename = f"todos_sinistros_raio_{raio_selecionado}.csv"
                    st.download_button(
                        label="📥 Baixar Todos os Sinistros (CSV)",
                        data=csv_data,
                        file_name=filename,
                        mime="text/csv",
                        key="download_todos_sinistros"
                    )
            else:
                st.warning("⚠️ Não há dados de sinistros para exportar.")

    with spacer2:
        st.markdown("")  # Espaçamento entre colunas

    with col_legenda:
        st.subheader("📋 Legenda")
        
        # Preparar dados para legenda
        if gdf_sinistros_filtrados is not None and not gdf_sinistros_filtrados.empty:
            total_sinistros = len(gdf_sinistros_filtrados)
            sinistros_antes = len(gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'ANTES'])
            sinistros_depois = len(gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'DEPOIS'])
        else:
            total_sinistros = 0
            sinistros_antes = 0
            sinistros_depois = 0
        
        # Criar legenda minimalista com raio de atribuição
        from mapa import create_minimalist_legend
        create_minimalist_legend(total_sinistros, sinistros_antes, sinistros_depois, raio_selecionado)

    # NOVA SEÇÃO: Estatísticas - separada dos filtros
    st.markdown("---")  # Linha divisória
    st.subheader("📊 Estatísticas")
    
    # Botões de controle das estatísticas
    col_stats1, col_stats2 = st.columns(2)
    
    with col_stats1:
        if not st.session_state.get("mostrar_analise_sinistros", False):
            if st.button("📊 Exibir Análise", key="exibir_analise_sinistros_btn"):
                st.session_state["mostrar_analise_sinistros"] = True
                st.rerun()
    
    with col_stats2:
        if st.session_state.get("mostrar_analise_sinistros", False):
            if st.button("❌ Fechar Análise", key="fechar_analise_sinistros_btn"):
                st.session_state["mostrar_analise_sinistros"] = False
                st.rerun()

    # Seção do mapa - agora com dados de sinistros já processados
    with col_mapa:
        # Seção do mapa
        st.header("🗺️ Mapa das Faixas Azuis e Sinistros")
        
        # Sistema otimizado para resposta rápida aos filtros
        create_and_display_map(gdf_filtered_existing, gdf_filtered_future, exibir_futuras, 
                             aggregated_existing, aggregated_future, gdf_sinistros_filtrados, mostrar_faixas)

    # NOVO LAYOUT: Terceira linha - Estatísticas (se habilitada)
    if st.session_state.get("mostrar_analise_sinistros", False) and not gdf_sinistros_filtrados.empty:
        st.markdown("---")
        display_sinistros_analytics(gdf_sinistros_filtrados, raio_selecionado, gdf_existing)


if __name__ == "__main__":
    main()