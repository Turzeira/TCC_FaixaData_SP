import folium
from streamlit_folium import st_folium
import streamlit as st
import pandas as pd
import geopandas as gpd  # Importar geopandas para manipulação de geometria


def create_and_display_map(gdf_filtered_existing, gdf_filtered_future, show_future_checkbox, aggregated_existing,
                           aggregated_future):
    """
    Cria e exibe o mapa Folium com as faixas existentes e futuras.
    """
    st.header("Mapa das Faixas")

    gdf_map_data = gdf_filtered_existing.copy()
    gdf_map_data["Fonte"] = "Existente"

    if show_future_checkbox and not gdf_filtered_future.empty:
        gdf_filtered_future_copy = gdf_filtered_future.copy()
        gdf_filtered_future_copy["Fonte"] = "Futura"
        gdf_map_data = pd.concat([gdf_map_data, gdf_filtered_future_copy], ignore_index=True)

    m = folium.Map(location=[-23.57, -46.63], zoom_start=11)

    # Removida toda a lógica de destaque e zoom por seleção
    # selected_principal_base = st.session_state.get("selected_principal_base")
    # selected_source = st.session_state.get("selected_source")
    # ... e todo o bloco 'if selected_principal_base:'

    # Plotar faixas existentes
    for _, row in gdf_filtered_existing.iterrows():
        if row.geometry and row.geometry.geom_type == 'LineString':
            coords = [[lat, lon] for lon, lat in row.geometry.coords]

            # Verificar se é uma faixa administrativa
            is_admin = 'Fonte' in row and row['Fonte'] == 'Admin'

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

            # Escolher a cor baseada na fonte da faixa
            color = '#4169E1' if is_admin else 'blue'  # Azul royal para faixas administrativas

            folium.PolyLine(
                coords,
                color=color,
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

    # Removida a key dinâmica
    # map_key = f"folium_map_{selected_principal_base}_{selected_source}"
    st_folium(m, width=850, height=700) # Sem key dinâmica
    return gdf_map_data