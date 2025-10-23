"""
Resumos e Visualizações de Estatísticas

Este módulo contém as funções de exibição e apresentação das estatísticas
calculadas pelos outros módulos do pacote de estatísticas.
"""

import streamlit as st
import pandas as pd
import geopandas as gpd
from typing import Dict, Any, Optional

from .sinistros_stats import (
    get_sinistros_summary,
    calculate_period_comparison,
    calculate_gravidade_stats,
    calculate_tipo_vitima_stats,
    calculate_faixas_comparison_stats,
    calculate_temporal_stats,
    calculate_effectiveness_metrics
)

from .faixas_stats import (
    get_faixas_summary,
    calculate_extensions_stats,
    calculate_implementation_stats,
    calculate_zona_coverage_stats,
    calculate_rua_coverage_stats
)


def display_sinistros_summary(gdf_sinistros_filtrados: gpd.GeoDataFrame, raio_selecionado: str):
    """
    Exibe um resumo dos sinistros filtrados com percentuais.
    
    Args:
        gdf_sinistros_filtrados: GeoDataFrame com sinistros filtrados
        raio_selecionado: Raio de atribuição selecionado
    """
    if gdf_sinistros_filtrados.empty:
        st.info("Nenhum sinistro encontrado com os filtros aplicados.")
        return
    
    st.subheader(f"📈 Resumo dos Sinistros (Raio: {raio_selecionado})")
    
    # Calcular estatísticas básicas
    summary = get_sinistros_summary(gdf_sinistros_filtrados)
    period_stats = calculate_period_comparison(gdf_sinistros_filtrados)
    
    # Estatísticas gerais - apenas total de sinistros
    st.metric("Total de Sinistros", summary['total_sinistros'])
    
    # Distribuição por período com diferença e percentual
    st.subheader("📊 Distribuição por Período")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Antes da Implementação", period_stats['antes'])
    
    with col2:
        st.metric("Depois da Implementação", period_stats['depois'])
    
    with col3:
        # Determinar cor baseada no resultado
        if period_stats['status_variacao'] == 'reducao':
            cor_css = "color: #00C851;"  # Verde para redução (positivo)
        elif period_stats['status_variacao'] == 'aumento':
            cor_css = "color: #FF4444;"  # Vermelho para aumento (negativo)
        else:
            cor_css = "color: #666666;"  # Cinza para sem alteração
        
        # Usar HTML para aplicar a cor
        st.markdown(f"""
        <div style="text-align: center;">
            <div style="font-size: 14px; color: #666666; margin-bottom: 4px;">Variação</div>
            <div style="font-size: 24px; font-weight: bold; {cor_css}">
                {period_stats['diferenca']} ({period_stats['percentual_variacao']:+.1f}%)
            </div>
        </div>
        """, unsafe_allow_html=True)


def display_faixas_summary(gdf_filtered_existing: gpd.GeoDataFrame, gdf_filtered_future: gpd.GeoDataFrame, 
                          show_summary: bool, show_future_checkbox: bool):
    """
    Exibe os resumos das faixas existentes e futuras filtradas.
    
    Args:
        gdf_filtered_existing: GeoDataFrame com faixas existentes filtradas
        gdf_filtered_future: GeoDataFrame com faixas futuras filtradas
        show_summary: Se deve exibir o resumo
        show_future_checkbox: Se deve exibir faixas futuras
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
            ["Principal Base", "Zona de SP", "Extensao KM Estimada"]
        ].copy()
        df_future_display["Extensao KM Estimada"] = df_future_display["Extensao KM Estimada"].apply(
            lambda x: f"{round(x, 1)}")
        df_future_display = df_future_display.rename(columns={"Extensao KM Estimada": "Extensão (KM) Estimada"})
        df_future_display["Data de Implementação"] = "Em análise"
        st.dataframe(df_future_display)

        if not df_future_display.empty:
            total_extension_future = gdf_filtered_future["Extensao KM Estimada"].sum()
            st.info(f"Extensão total estimada das faixas futuras: **{total_extension_future:.1f} km**")

    if show_existing_summary and show_future_summary and not gdf_filtered_future.empty:
        total_general = total_extension_existing + total_extension_future
        st.warning(f"📊 **Extensão total combinada (existentes + futuras): {total_general:.2f} km**")


def display_combined_summary(gdf_sinistros_filtrados: gpd.GeoDataFrame, gdf_existing: gpd.GeoDataFrame, 
                           gdf_future: gpd.GeoDataFrame, raio_selecionado: str):
    """
    Exibe um resumo combinado de sinistros e faixas.
    
    Args:
        gdf_sinistros_filtrados: GeoDataFrame com sinistros filtrados
        gdf_existing: GeoDataFrame com faixas existentes
        gdf_future: GeoDataFrame com faixas futuras
        raio_selecionado: Raio de atribuição selecionado
    """
    st.subheader("📊 Resumo Combinado")
    
    # Calcular estatísticas
    sinistros_summary = get_sinistros_summary(gdf_sinistros_filtrados)
    faixas_summary = get_faixas_summary(gdf_existing, gdf_future)
    effectiveness = calculate_effectiveness_metrics(gdf_sinistros_filtrados)
    
    # Layout em colunas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total de Sinistros",
            sinistros_summary['total_sinistros'],
            help="Número total de sinistros no período analisado"
        )
    
    with col2:
        st.metric(
            "Faixas Implementadas",
            faixas_summary['total_existentes'],
            help="Número de faixas azuis já implementadas"
        )
    
    with col3:
        st.metric(
            "Extensão Total (km)",
            f"{faixas_summary['extensao_total_geral']:.1f}",
            help="Extensão total das faixas azuis"
        )
    
    with col4:
        st.metric(
            "Taxa de Redução",
            f"{effectiveness['taxa_reducao_geral']:.1f}%",
            help="Taxa de redução de sinistros após implementação"
        )
    
    # Métricas de efetividade
    if effectiveness['taxa_reducao_geral'] != 0:
        st.markdown("---")
        st.subheader("🎯 Métricas de Efetividade")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Faixas Efetivas",
                effectiveness['faixas_efetivas'],
                help="Número de faixas que reduziram sinistros"
            )
        
        with col2:
            st.metric(
                "Índice de Efetividade",
                f"{effectiveness['indice_efetividade']:.1f}%",
                help="Percentual de faixas efetivas"
            )
        
        with col3:
            st.metric(
                "Maior Redução",
                f"{effectiveness['taxa_reducao_geral']:.1f}%",
                help="Maior taxa de redução observada"
            )


def display_detailed_analytics(gdf_sinistros_filtrados: gpd.GeoDataFrame, raio_selecionado: str, gdf_faixas_existentes: gpd.GeoDataFrame = None):
    """
    Exibe análises detalhadas dos sinistros.
    
    Args:
        gdf_sinistros_filtrados: GeoDataFrame com sinistros filtrados
        raio_selecionado: Raio de atribuição selecionado
        gdf_faixas_existentes: GeoDataFrame com todas as faixas existentes (opcional)
    """
    if gdf_sinistros_filtrados.empty:
        st.info("Não há dados de sinistros para análise detalhada.")
        return
    
    st.header(f"📊 Análise Detalhada - Raio {raio_selecionado}")
    
    # Calcular todas as estatísticas
    gravidade_stats = calculate_gravidade_stats(gdf_sinistros_filtrados)
    tipo_vitima_stats = calculate_tipo_vitima_stats(gdf_sinistros_filtrados)
    faixas_comparison = calculate_faixas_comparison_stats(gdf_sinistros_filtrados, gdf_faixas_existentes)
    temporal_stats = calculate_temporal_stats(gdf_sinistros_filtrados)
    
    # Tabs para organizar as análises
    tab1, tab2, tab3, tab4 = st.tabs([
        "🥧 Gravidade", 
        "👥 Tipo de Vítima", 
        "🔄 Comparação Faixas", 
        "📅 Análise Temporal"
    ])
    
    with tab1:
        st.subheader("Distribuição por Gravidade")
        if gravidade_stats['distribuicao']:
            df_gravidade = pd.DataFrame(list(gravidade_stats['distribuicao'].items()), 
                                      columns=['Gravidade', 'Quantidade'])
            df_gravidade['Percentual'] = df_gravidade['Quantidade'] / df_gravidade['Quantidade'].sum() * 100
            df_gravidade['Percentual'] = df_gravidade['Percentual'].round(1)
            st.dataframe(df_gravidade, width='stretch')
    
    with tab2:
        st.subheader("Distribuição por Tipo de Vítima")
        if tipo_vitima_stats['distribuicao']:
            df_tipo_vitima = pd.DataFrame(list(tipo_vitima_stats['distribuicao'].items()), 
                                        columns=['Tipo de Vítima', 'Quantidade'])
            df_tipo_vitima['Percentual'] = df_tipo_vitima['Quantidade'] / df_tipo_vitima['Quantidade'].sum() * 100
            df_tipo_vitima['Percentual'] = df_tipo_vitima['Percentual'].round(1)
            st.dataframe(df_tipo_vitima, width='stretch')
    
    with tab3:
        st.subheader("Comparação por Faixa")
        if faixas_comparison['comparacao_por_faixa']:
            # Preparar dados para exibição
            df_comparacao = pd.DataFrame(faixas_comparison['comparacao_por_faixa']).T
            df_comparacao = df_comparacao.reset_index()
            df_comparacao.columns = ['Faixa Azul', 'Antes', 'Depois', 'Variação (%)']
            
            # Tratar casos especiais de variação percentual
            def format_variation(value):
                """Formata a variação percentual com tratamento de casos especiais"""
                if pd.isna(value) or value == float('inf') or value == float('-inf'):
                    return "N/A"
                elif value > 0:
                    return f"📈 +{value:.1f}%"
                elif value < 0:
                    return f"📉 {value:.1f}%"
                else:
                    return "➡️ 0.0%"
            
            # Aplicar formatação e ordenar
            df_comparacao['Variação'] = df_comparacao['Variação (%)'].apply(format_variation)
            df_comparacao = df_comparacao.sort_values('Variação (%)', ascending=False)
            
            # Exibir apenas as colunas necessárias
            df_display = df_comparacao[['Faixa Azul', 'Antes', 'Depois', 'Variação']]
            st.dataframe(df_display, width='stretch')
    
    with tab4:
        st.subheader("Análise Temporal")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Distribuição por Mês:**")
            if temporal_stats['distribuicao_mensal']:
                df_mes = pd.DataFrame(list(temporal_stats['distribuicao_mensal'].items()), 
                                     columns=['Mês', 'Quantidade'])
                st.dataframe(df_mes, width='stretch')
        
        with col2:
            st.write("**Distribuição por Dia da Semana:**")
            if temporal_stats['distribuicao_diaria']:
                df_dia = pd.DataFrame(list(temporal_stats['distribuicao_diaria'].items()), 
                                    columns=['Dia da Semana', 'Quantidade'])
                st.dataframe(df_dia, width='stretch')


def display_faixas_detailed_analytics(gdf_existing: gpd.GeoDataFrame, gdf_future: gpd.GeoDataFrame):
    """
    Exibe análises detalhadas das faixas azuis.
    
    Args:
        gdf_existing: GeoDataFrame com faixas existentes
        gdf_future: GeoDataFrame com faixas futuras
    """
    st.subheader("📊 Análise Detalhada das Faixas")
    
    # Calcular estatísticas
    extensions_stats = calculate_extensions_stats(gdf_existing, gdf_future)
    implementation_stats = calculate_implementation_stats(gdf_existing)
    zona_stats = calculate_zona_coverage_stats(gdf_existing, gdf_future)
    
    # Tabs para organizar as análises
    tab1, tab2, tab3 = st.tabs([
        "📏 Extensões", 
        "📅 Implementação", 
        "🗺️ Cobertura por Zona"
    ])
    
    with tab1:
        st.subheader("Estatísticas de Extensão")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Faixas Existentes:**")
            if extensions_stats['extensao_existentes']['total'] > 0:
                st.metric("Total", f"{extensions_stats['extensao_existentes']['total']:.1f} km")
                st.metric("Média", f"{extensions_stats['extensao_existentes']['media']:.1f} km")
                st.metric("Máxima", f"{extensions_stats['extensao_existentes']['maxima']:.1f} km")
        
        with col2:
            st.write("**Faixas Futuras:**")
            if extensions_stats['extensao_futuras']['total'] > 0:
                st.metric("Total Estimado", f"{extensions_stats['extensao_futuras']['total']:.1f} km")
                st.metric("Média Estimada", f"{extensions_stats['extensao_futuras']['media']:.1f} km")
                st.metric("Máxima Estimada", f"{extensions_stats['extensao_futuras']['maxima']:.1f} km")
    
    with tab2:
        st.subheader("Estatísticas de Implementação")
        
        if implementation_stats['total_implementadas'] > 0:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Implementadas", implementation_stats['total_implementadas'])
            
            with col2:
                st.metric("Ano Mais Ativo", implementation_stats['ano_mais_implementacoes'])
            
            with col3:
                st.metric("Mês Mais Ativo", implementation_stats['mes_mais_implementacoes'])
            
            # Período de implementação
            periodo = implementation_stats['periodo_implementacao']
            if periodo['inicio'] and periodo['fim']:
                st.info(f"""
                **Período de Implementação:**
                - Início: {periodo['inicio']}
                - Fim: {periodo['fim']}
                - Duração: {periodo['duracao_dias']} dias
                """)
    
    with tab3:
        st.subheader("Cobertura por Zona")
        
        if zona_stats['cobertura_por_zona']:
            # Preparar dados para exibição
            zonas_data = []
            for zona, stats in zona_stats['cobertura_por_zona'].items():
                zonas_data.append({
                    'Zona': zona,
                    'Faixas Existentes': stats['existentes'],
                    'Faixas Futuras': stats['futuras'],
                    'Total Faixas': stats['total_faixas'],
                    'Extensão Total (km)': round(stats['extensao_total'], 1)
                })
            
            df_zonas = pd.DataFrame(zonas_data)
            df_zonas = df_zonas.sort_values('Extensão Total (km)', ascending=False)
            st.dataframe(df_zonas, width='stretch')
            
            # Métricas resumidas
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Zonas Cobertas", zona_stats['zonas_com_faixas'])
            
            with col2:
                st.metric("Zona Mais Coberta", zona_stats['zona_mais_coberta'])
            
            with col3:
                st.metric("Zona Menos Coberta", zona_stats['zona_menos_coberta'])
