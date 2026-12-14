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
    # Obter tema atual para ajustar cores do texto
    try:
        try:
            from app.core.theme_manager import get_theme
        except ImportError:
            from app.core.theme_manager import get_theme
        theme = get_theme()
        text_color = '#1f1f1f' if theme == 'light' else '#ffffff'
    except Exception:
        text_color = '#1f1f1f'
    
    # CSS específico para proteger cores da legenda
    legend_css = f"""
    <style>
        .legend-color-faixa-existente {{
            color: #4169E1 !important;
            font-weight: bold;
            font-size: 18px;
        }}
        .legend-color-faixa-futura {{
            color: #79BFD9 !important;
            font-weight: bold;
            font-size: 18px;
        }}
        .legend-color-sinistro-antes {{
            color: #C42C1A !important;
            font-size: 18px;
            font-weight: bold;
        }}
        .legend-color-sinistro-depois {{
            color: #2E9431 !important;
            font-size: 18px;
            font-weight: bold;
        }}
        .legend-text {{
            color: {text_color} !important;
        }}
    </style>
    """
    
    with st.container():
        # Injetar CSS específico
        st.markdown(legend_css, unsafe_allow_html=True)
        
        # Container para organizar a legenda
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown(f'<p class="legend-text" style="margin: 0;"><strong>Faixas:</strong></p>', unsafe_allow_html=True)
            st.markdown(f'<div class="legend-text"><span class="legend-color-faixa-existente">——</span> <span class="legend-text">Existentes</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="legend-text"><span class="legend-color-faixa-futura">——</span> <span class="legend-text">Futuras</span> <span class="legend-text" style="font-style: italic;">(necessário ativar opção no filtro)</span></div>', unsafe_allow_html=True)

        with col2:
            st.markdown(f'<p class="legend-text" style="margin: 0;"><strong>Sinistros:</strong></p>', unsafe_allow_html=True)
            st.markdown(f'<div class="legend-text"><span class="legend-color-sinistro-antes">●</span> <span class="legend-text">Antes da Implementação</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="legend-text"><span class="legend-color-sinistro-depois">●</span> <span class="legend-text">Depois da Implementação</span></div>', unsafe_allow_html=True)
        
        # Estatísticas resumidas com percentuais e diferença
        st.markdown("---")
        st.markdown(f'<p class="legend-text"><strong>📊 Total:</strong> {total_sinistros} sinistros</p>', unsafe_allow_html=True)
        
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
            
            st.markdown(f'<p class="legend-text"><strong>📈 Antes:</strong> {sinistros_antes} ({perc_antes:.0f}%) | <strong>📉 Depois:</strong> {sinistros_depois} ({perc_depois:.0f}%) | <strong>Diferença:</strong> {sinal_diferenca}{diferenca} ({sinal_perc}{perc_diferenca:.0f}%)</p>', unsafe_allow_html=True)
        else:
            st.markdown(f'<p class="legend-text"><strong>📈 Antes:</strong> {sinistros_antes} | <strong>📉 Depois:</strong> {sinistros_depois}</p>', unsafe_allow_html=True)
        
        # Exibir raio de atribuição se disponível (depois das estatísticas)
        if raio_atribuicao:
            st.markdown(f'<p class="legend-text"><strong>📏 Raio de Atribuição:</strong> {raio_atribuicao}</p>', unsafe_allow_html=True)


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
        tiles='OpenStreetMap',  # Mapa base OpenStreetMap
        control_scale=True,
        # Configurações para evitar reruns
        zoom_control_position='bottomright',
        attribution_control=True  # Creditos cartograficos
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
        
        # OTIMIZAÇÃO: Função auxiliar para criar marcadores de forma mais eficiente
        def _create_markers_batch(gdf_points, grupo, color, marker_size):
            """Cria marcadores em lote com otimizações."""
            if gdf_points.empty:
                return
            
            # OTIMIZAÇÃO: Formatar datas de uma vez usando operação vetorizada (mais rápido)
            if 'data_acidente' in gdf_points.columns:
                dates_formatted = gdf_points['data_acidente'].dt.strftime('%d/%m/%Y').fillna('N/A')
            else:
                dates_formatted = pd.Series(['N/A'] * len(gdf_points), index=gdf_points.index)
            
            # OTIMIZAÇÃO: Criar marcadores de forma otimizada
            for idx, row in gdf_points.iterrows():
                # Obter coordenadas da geometria ou lat/lng
                location = None
                if 'geometry' in gdf_points.columns and row['geometry'] is not None:
                    geom = row['geometry']
                    if hasattr(geom, 'y') and hasattr(geom, 'x'):
                        location = [geom.y, geom.x]
                elif 'latitude' in gdf_points.columns and 'longitude' in gdf_points.columns:
                    lat, lon = row.get('latitude'), row.get('longitude')
                    if pd.notna(lat) and pd.notna(lon):
                        location = [float(lat), float(lon)]
                
                if location is None:
                    continue  # Pular se não houver coordenadas válidas
                
                # Obter data formatada
                data_str = dates_formatted.loc[idx] if idx in dates_formatted.index else 'N/A'
                
                # OTIMIZAÇÃO: Obter valores das colunas com fallback seguro
                id_sinistro = row.get('id_sinistro', 'N/A') if isinstance(row, pd.Series) else 'N/A'
                nome_faixa = row.get('nome_faixa_azul', 'N/A') if isinstance(row, pd.Series) else 'N/A'
                periodo = row.get('periodo_descricao', 'N/A') if isinstance(row, pd.Series) else 'N/A'
                gravidade = row.get('gravidade', 'N/A') if isinstance(row, pd.Series) else 'N/A'
                vit_fatais = int(row.get('vitimas_fatais', 0)) if isinstance(row, pd.Series) else 0
                vit_graves = int(row.get('vitimas_graves', 0)) if isinstance(row, pd.Series) else 0
                vit_leves = int(row.get('vitimas_leves', 0)) if isinstance(row, pd.Series) else 0
                vit_nao_disp = int(row.get('vitimas_nao_disponivel', 0)) if isinstance(row, pd.Series) else 0
                
                # OTIMIZAÇÃO: Criar popup apenas quando necessário
                popup_text = (
                    f"<div style='font-size: 14px;'>"
                    f"<b>Sinistro ID:{id_sinistro}</b><br>"
                    f"<b>Faixa:</b> {nome_faixa}<br>"
                    f"<b>Data Sinistro:</b> {data_str}<br>"
                    f"<b>Período:</b> {periodo}<br>"
                    f"<b>Gravidade:</b> {gravidade}<br>"
                    f"<b>Vítimas:</b> Fatais: {vit_fatais}, "
                    f"Graves: {vit_graves}, Leves: {vit_leves}, "
                    f"Não Disponível: {vit_nao_disp}"
                    f"</div>"
                )
                
                folium.CircleMarker(
                    location=location,
                    radius=marker_size,
                    popup=folium.Popup(popup_text, max_width=200),
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.8,
                    weight=1,
                    opacity=0.9
                ).add_to(grupo)
        
        # Processar sinistros "antes" em lote - ULTRA-OTIMIZADO
        if not sinistros_antes_gdf.empty:
            # Filtrar apenas Points de uma vez (vetorizado)
            points_antes = sinistros_antes_gdf[
                sinistros_antes_gdf.geometry.notna() & 
                (sinistros_antes_gdf.geometry.geom_type == 'Point')
            ]
            _create_markers_batch(points_antes, grupo_antes, COLOR_ANTES, MARKER_SIZE)
        
        # Processar sinistros "depois" em lote - ULTRA-OTIMIZADO
        if not sinistros_depois_gdf.empty:
            # Filtrar apenas Points de uma vez (vetorizado)
            points_depois = sinistros_depois_gdf[
                sinistros_depois_gdf.geometry.notna() & 
                (sinistros_depois_gdf.geometry.geom_type == 'Point')
            ]
            _create_markers_batch(points_depois, grupo_depois, COLOR_DEPOIS, MARKER_SIZE)
        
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