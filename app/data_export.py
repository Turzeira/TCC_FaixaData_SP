import geopandas as gpd
import streamlit as st
import tempfile
import zipfile
from io import BytesIO
import os


def export_shapefile(gdf):
    """
    Exporta um GeoDataFrame para um arquivo shapefile compactado em .zip.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        shapefile_path = os.path.join(tmpdir, "faixas_mapa.shp")
        # Ensure the GeoDataFrame has a CRS defined before exporting
        if gdf.crs is None:
            gdf = gdf.set_crs(epsg=4326, allow_override=True) # Assume WGS84 if not set
        gdf.to_file(shapefile_path)

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zipf:
            for filename in os.listdir(tmpdir):
                file_path = os.path.join(tmpdir, filename)
                zipf.write(file_path, arcname=filename)
        zip_buffer.seek(0)
        return zip_buffer