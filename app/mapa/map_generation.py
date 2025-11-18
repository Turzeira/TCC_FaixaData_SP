import folium
from streamlit_folium import st_folium
import streamlit as st
import pandas as pd
import geopandas as gpd  # Importar geopandas para manipulação de geometria



def create_minimalist_legend(total_sinistros, sinistros_antes, sinistros_depois, raio_atribuicao=None):
    """
    Cria uma legenda minimalista e elegante para o mapa.
    
    Args:
        total_sinistros: Total de sinistros exibidos
        sinistros_antes: Quantidade de sinistros antes da implementação
        sinistros_depois: Quantidade de sinistros depois da implementação
        raio_atribuicao: Raio de atribuição selecionado (ex: '10m', '30m', '50m')
    """
    with st.container():
        # Container para organizar a legenda
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("**Faixas:**")
            st.markdown('<span style="color: #4169E1;">——</span> Existentes', unsafe_allow_html=True)
            st.markdown('<span style="color: #79BFD9;">——</span> Futuras *(necessário ativar opção no filtro)*', unsafe_allow_html=True)

        with col2:
            st.markdown("**Sinistros:**")
            st.markdown('<span style="color: #C42C1A;">●</span> Antes da Implementação', unsafe_allow_html=True)
            st.markdown('<span style="color: #2E9431;">●</span> Depois da Implementação', unsafe_allow_html=True)
        
        # Estatísticas resumidas com percentuais e diferença
        st.markdown("---")
        st.markdown(f"**📊 Total:** {total_sinistros} sinistros")
        
        if total_sinistros > 0:
            # Calcular percentuais
            perc_antes = (sinistros_antes / total_sinistros) * 100
            perc_depois = (sinistros_depois / total_sinistros) * 100
            
            # Calcular diferença
            diferenca = sinistros_depois - sinistros_antes
            perc_diferenca = (diferenca / sinistros_antes) * 100 if sinistros_antes > 0 else 0
            
            # Formatar diferença com sinal
            sinal_diferenca = "+" if diferenca >= 0 else ""
            sinal_perc = "+" if perc_diferenca >= 0 else ""
            
            st.markdown(f"**📈 Antes:** {sinistros_antes} ({perc_antes:.0f}%) | **📉 Depois:** {sinistros_depois} ({perc_depois:.0f}%) | **Diferença:** {sinal_diferenca}{diferenca} ({sinal_perc}{perc_diferenca:.0f}%)")
        else:
            st.markdown(f"**📈 Antes:** {sinistros_antes} | **📉 Depois:** {sinistros_depois}")
        
        # Exibir raio de atribuição se disponível (depois das estatísticas)
        if raio_atribuicao:
            st.markdown(f"**📏 Raio de Atribuição:** {raio_atribuicao}")


def create_and_display_map(gdf_filtered_existing, gdf_filtered_future, show_future_checkbox, aggregated_existing,
                           aggregated_future, gdf_sinistros_filtrados=None, mostrar_faixas=True):
    """
    Cria e exibe o mapa Folium com as faixas existentes, futuras e sinistros.
    Versão otimizada com operações vetorizadas e processamento em lote.
    """
    # Preparar dados para legenda - otimizado com operações vetorizadas
    if gdf_sinistros_filtrados is not None and not gdf_sinistros_filtrados.empty:
        total_sinistros = len(gdf_sinistros_filtrados)
        # Usar operação vetorizada em vez de múltiplas filtragens
        periodo_mask = gdf_sinistros_filtrados['periodo_relativo']
        sinistros_antes = (periodo_mask == 'ANTES').sum()
        sinistros_depois = (periodo_mask == 'DEPOIS').sum()
        
        # Pre-filtrar sinistros uma única vez para usar depois
        sinistros_antes_gdf = gdf_sinistros_filtrados[periodo_mask == 'ANTES']
        sinistros_depois_gdf = gdf_sinistros_filtrados[periodo_mask == 'DEPOIS']
    else:
        total_sinistros = 0
        sinistros_antes = 0
        sinistros_depois = 0
        sinistros_antes_gdf = gpd.GeoDataFrame()
        sinistros_depois_gdf = gpd.GeoDataFrame()

    # Preparar dados das faixas apenas se devem ser mostradas - otimizado
    if mostrar_faixas:
        # Evitar cópia desnecessária se não precisar concatenar
        if show_future_checkbox and not gdf_filtered_future.empty:
            gdf_filtered_existing_with_source = gdf_filtered_existing.copy()
            gdf_filtered_existing_with_source["Fonte"] = "Existente"
            gdf_filtered_future_copy = gdf_filtered_future.copy()
            gdf_filtered_future_copy["Fonte"] = "Futura"
            gdf_map_data = pd.concat([gdf_filtered_existing_with_source, gdf_filtered_future_copy], ignore_index=True)
        else:
            gdf_map_data = gdf_filtered_existing.copy()
            gdf_map_data["Fonte"] = "Existente"
    else:
        # Criar DataFrame vazio se faixas devem ser ocultadas
        gdf_map_data = gpd.GeoDataFrame()

    # Criar mapa com configurações ultra-otimizadas para evitar reruns
    m = folium.Map(
        location=[-23.60, -46.6333],  # Centro de São Paulo (Praça da Sé)
        zoom_start=11,
        prefer_canvas=True,  # Usar canvas para melhor performance
        zoom_control=True,
        scrollWheelZoom=True,
        dragging=True,
        touchZoom=True,
        doubleClickZoom=True,
        boxZoom=True,
        keyboard=True,
        min_zoom=8,
        max_zoom=18,
        tiles='CartoDB positron',  # Base OSM em tom cinza
        control_scale=True,
        # Configurações para evitar reruns
        zoom_control_position='bottomright',
        attribution_control=False  # Reduz elementos DOM
    )

    # Removida toda a lógica de destaque e zoom por seleção
    # selected_principal_base = st.session_state.get("selected_principal_base")
    # selected_source = st.session_state.get("selected_source")
    # ... e todo o bloco 'if selected_principal_base:'

    # Plotar faixas existentes (apenas se devem ser mostradas) - OTIMIZADO
    if mostrar_faixas and not gdf_filtered_existing.empty:
        # Filtrar apenas LineStrings de uma vez (vetorizado)
        line_strings = gdf_filtered_existing[
            gdf_filtered_existing.geometry.notna() & 
            (gdf_filtered_existing.geometry.geom_type == 'LineString')
        ].copy()
        
        # Criar dicionário de extensões para lookup rápido (O(1) em vez de O(n))
        extension_dict = dict(zip(
            aggregated_existing["Principal Base"],
            aggregated_existing["Extensão (KM)"]
        )) if not aggregated_existing.empty else {}
        
        # Processar todas as faixas existentes em lote
        for idx, row in line_strings.iterrows():
            principal_base = row['Principal Base']
            coords = [[coord[1], coord[0]] for coord in row.geometry.coords]  # [lat, lon]
            total_extension = extension_dict.get(principal_base, 0.0)
            data_impl = row.get('Data de Implementação', 'Desconhecida')
            
            popup_text = (
                f"<b>{principal_base}</b><br>"
                f"Extensão total: {total_extension:.2f} km<br>"
                f"Data de implementação: {data_impl}"
            )
            
            folium.PolyLine(
                coords,
                color='blue',
                weight=5,
                opacity=0.8,
                popup=folium.Popup(popup_text, max_width=300)
            ).add_to(m)

    # Plotar faixas futuras (apenas se devem ser mostradas) - OTIMIZADO
    if mostrar_faixas and show_future_checkbox and not gdf_filtered_future.empty:
        # Filtrar apenas LineStrings de uma vez (vetorizado)
        line_strings_future = gdf_filtered_future[
            gdf_filtered_future.geometry.notna() & 
            (gdf_filtered_future.geometry.geom_type == 'LineString')
        ].copy()
        
        # Criar dicionário de extensões para lookup rápido
        extension_dict_future = dict(zip(
            aggregated_future["Principal Base"],
            aggregated_future["Extensao KM Estimada"]
        )) if not aggregated_future.empty else {}
        
        # Processar todas as faixas futuras em lote
        for idx, row in line_strings_future.iterrows():
            principal_base = row['Principal Base']
            coords = [[coord[1], coord[0]] for coord in row.geometry.coords]  # [lat, lon]
            total_extension = extension_dict_future.get(principal_base, 0.0)
            
            popup_text = (
                f"<b>{principal_base}</b><br>"
                f"Extensão estimada: {total_extension:.2f} km<br>"
                f"Data de implementação: Em análise"
            )
            
            folium.PolyLine(
                coords,
                color='#79BFD9',
                weight=5,
                opacity=0.8,
                popup=folium.Popup(popup_text, max_width=300)
            ).add_to(m)

    # Plotar sinistros se disponíveis com otimizações de performance - OTIMIZADO
    if gdf_sinistros_filtrados is not None and not gdf_sinistros_filtrados.empty:
        # Criar grupos de marcadores simples (sem clustering)
        grupo_antes = folium.FeatureGroup(name=f"Sinistros Antes ({len(sinistros_antes_gdf)} exibidos)")
        grupo_depois = folium.FeatureGroup(name=f"Sinistros Depois ({len(sinistros_depois_gdf)} exibidos)")
        
        # Cores e configurações pré-definidas
        COLOR_ANTES = '#C42C1A'
        COLOR_DEPOIS = '#2E9431'
        MARKER_SIZE = 4
        
        # Processar sinistros "antes" em lote - OTIMIZADO
        if not sinistros_antes_gdf.empty:
            # Filtrar apenas Points de uma vez (vetorizado)
            points_antes = sinistros_antes_gdf[
                sinistros_antes_gdf.geometry.notna() & 
                (sinistros_antes_gdf.geometry.geom_type == 'Point')
            ]
            
            # Preparar dados em formato de arrays para processamento rápido
            for idx, row in points_antes.iterrows():
                # Preparar popup de forma otimizada
                data_str = row['data_acidente'].strftime('%d/%m/%Y') if pd.notna(row['data_acidente']) else 'N/A'
                popup_text = (
                    f"<div style='font-size: 14px;'>"
                    f"<b>Sinistro ID:{row['id_sinistro']}</b><br>"
                    f"<b>Faixa:</b> {row['nome_faixa_azul']}<br>"
                    f"<b>Data Sinistro:</b> {data_str}<br>"
                    f"<b>Período:</b> {row['periodo_descricao']}<br>"
                    f"<b>Gravidade:</b> {row['gravidade']}<br>"
                    f"<b>Vítimas:</b> Fatais: {row['vitimas_fatais']}, "
                    f"Graves: {row['vitimas_graves']}, Leves: {row['vitimas_leves']}, "
                    f"Não Disponível: {row['vitimas_nao_disponivel']}"
                    f"</div>"
                )
                
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=MARKER_SIZE,
                    popup=folium.Popup(popup_text, max_width=200),
                    color=COLOR_ANTES,
                    fill=True,
                    fillColor=COLOR_ANTES,
                    fillOpacity=0.8,
                    weight=1,
                    opacity=0.9
                ).add_to(grupo_antes)
        
        # Processar sinistros "depois" em lote - OTIMIZADO
        if not sinistros_depois_gdf.empty:
            # Filtrar apenas Points de uma vez (vetorizado)
            points_depois = sinistros_depois_gdf[
                sinistros_depois_gdf.geometry.notna() & 
                (sinistros_depois_gdf.geometry.geom_type == 'Point')
            ]
            
            # Preparar dados em formato de arrays para processamento rápido
            for idx, row in points_depois.iterrows():
                # Preparar popup de forma otimizada
                data_str = row['data_acidente'].strftime('%d/%m/%Y') if pd.notna(row['data_acidente']) else 'N/A'
                popup_text = (
                    f"<div style='font-size: 14px;'>"
                    f"<b>Sinistro ID:{row['id_sinistro']}</b><br>"
                    f"<b>Faixa:</b> {row['nome_faixa_azul']}<br>"
                    f"<b>Data Sinistro:</b> {data_str}<br>"
                    f"<b>Período:</b> {row['periodo_descricao']}<br>"
                    f"<b>Gravidade:</b> {row['gravidade']}<br>"
                    f"<b>Vítimas:</b> Fatais: {row['vitimas_fatais']}, "
                    f"Graves: {row['vitimas_graves']}, Leves: {row['vitimas_leves']}, "
                    f"Não Disponível: {row['vitimas_nao_disponivel']}"
                    f"</div>"
                )
                
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=MARKER_SIZE,
                    popup=folium.Popup(popup_text, max_width=200),
                    color=COLOR_DEPOIS,
                    fill=True,
                    fillColor=COLOR_DEPOIS,
                    fillOpacity=0.8,
                    weight=1,
                    opacity=0.9
                ).add_to(grupo_depois)
        
        # Adicionar grupos ao mapa
        if not sinistros_antes_gdf.empty:
            grupo_antes.add_to(m)
        if not sinistros_depois_gdf.empty:
            grupo_depois.add_to(m)
        
        # Adicionar controle de camadas apenas se houver grupos
        if not sinistros_antes_gdf.empty or not sinistros_depois_gdf.empty:
            folium.LayerControl().add_to(m)

    # Configurações otimizadas para st_folium - mapa menor e alinhado à direita
    map_key = "folium_map_principal"
    
    # Espaçamento entre o mapa e a legenda
    st.markdown(
    """
    <div style="margin-bottom: 0.5px;"></div>
    """,
    unsafe_allow_html=True
    )

    

    # Usar st_folium com dimensões aumentadas para melhor visualização
    map_data = st_folium(
        
        m, 
        height=660,  
        key=map_key,
        returned_objects=[],  # Não retornar objetos para evitar reruns
        width='content'  # Não usar largura total do container
    )
    
    # Retornar dados do mapa e informações para legenda
    return gdf_map_data, total_sinistros, sinistros_antes, sinistros_depois