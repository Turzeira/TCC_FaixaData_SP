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
    """
    # Preparar dados para legenda
    if gdf_sinistros_filtrados is not None and not gdf_sinistros_filtrados.empty:
        total_sinistros = len(gdf_sinistros_filtrados)
        sinistros_antes = len(gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'ANTES'])
        sinistros_depois = len(gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'DEPOIS'])
    else:
        total_sinistros = 0
        sinistros_antes = 0
        sinistros_depois = 0

    # Preparar dados das faixas apenas se devem ser mostradas
    if mostrar_faixas:
        gdf_map_data = gdf_filtered_existing.copy()
        gdf_map_data["Fonte"] = "Existente"

        if show_future_checkbox and not gdf_filtered_future.empty:
            gdf_filtered_future_copy = gdf_filtered_future.copy()
            gdf_filtered_future_copy["Fonte"] = "Futura"
            gdf_map_data = pd.concat([gdf_map_data, gdf_filtered_future_copy], ignore_index=True)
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

    # Plotar faixas existentes (apenas se devem ser mostradas)
    if mostrar_faixas:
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

                # Cor padrão para todas as faixas
                color = 'blue'

                folium.PolyLine(
                    coords,
                    color=color,
                    weight=5,
                    opacity=0.8,
                    popup=folium.Popup(popup_text, max_width=300)
                ).add_to(m)

    # Plotar faixas futuras (apenas se devem ser mostradas)
    if mostrar_faixas and show_future_checkbox and not gdf_filtered_future.empty:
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
                    color='#79BFD9',
                    weight=5,
                    opacity=0.8,
                    popup=folium.Popup(popup_text, max_width=300)
                ).add_to(m)

    # Plotar sinistros se disponíveis com otimizações de performance
    if gdf_sinistros_filtrados is not None and not gdf_sinistros_filtrados.empty:
        # Exibir TODOS os sinistros para análise completa (sem limitações)
        sinistros_antes = gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'ANTES']
        sinistros_depois = gdf_sinistros_filtrados[gdf_sinistros_filtrados['periodo_relativo'] == 'DEPOIS']
        
        # Criar grupos de marcadores simples (sem clustering)
        grupo_antes = folium.FeatureGroup(name=f"Sinistros Antes ({len(sinistros_antes)} exibidos)")
        grupo_depois = folium.FeatureGroup(name=f"Sinistros Depois ({len(sinistros_depois)} exibidos)")
        
        # Função para criar marcadores otimizados com cores específicas
        def create_optimized_marker(row, periodo_type):
            """Cria um marcador otimizado com cores específicas por período"""
            # Cores específicas conforme solicitado
            if periodo_type == 'antes':
                # Vermelho escuro para sinistros antes da implementação
                marker_color = '#C42C1A'  # Vermelho escuro personalizado
            else:  # depois
                # Verde para sinistros depois da implementação (diferente do verde das faixas futuras)
                marker_color = '#2E9431'  # Verde personalizado
            
            # Tamanho uniforme para todos os sinistros (sem diferenciação por gravidade)
            marker_size = 4  # Tamanho único para todos
            
            # Popup otimizado para melhor performance
            popup_text = (
                f"<div style='font-size: 14px;'>"
                f"<b>Sinistro ID:{row['id_sinistro']}</b><br>"
                f"<b>Faixa:</b> {row['nome_faixa_azul']}<br>"
                f"<b>Data Sinistro:</b> {row['data_acidente'].strftime('%d/%m/%Y')}<br>"
                f"<b>Período:</b> {row['periodo_descricao']}<br>"
                f"<b>Gravidade:</b> {row['gravidade']}<br>"
                f"<b>Vítimas:</b> Fatais: {row['vitimas_fatais']}, "
                f"Graves: {row['vitimas_graves']}, Leves: {row['vitimas_leves']}	, Não Disponível: {row['vitimas_nao_disponivel']}"
                f"</div>"
            )
            
            # Usar CircleMarker otimizado com cores específicas
            return folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=marker_size,
                popup=folium.Popup(popup_text, max_width=200),
                color=marker_color,
                fill=True,
                fillColor=marker_color,
                fillOpacity=0.8,
                weight=1,
                opacity=0.9
            )
        
        # Adicionar sinistros aos grupos com cores específicas
        for _, row in sinistros_antes.iterrows():
            if row.geometry and row.geometry.geom_type == 'Point':
                marker = create_optimized_marker(row, 'antes')  # Roxo escuro
                marker.add_to(grupo_antes)
        
        for _, row in sinistros_depois.iterrows():
            if row.geometry and row.geometry.geom_type == 'Point':
                marker = create_optimized_marker(row, 'depois')  # Marrom claro
                marker.add_to(grupo_depois)
        
        # Adicionar grupos ao mapa
        grupo_antes.add_to(m)
        grupo_depois.add_to(m)
        
        # Adicionar controle de camadas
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