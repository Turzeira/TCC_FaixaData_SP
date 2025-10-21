"""
Módulo de funcionalidades relacionadas às faixas azuis.
Contém processamento, filtros e exportação de dados das faixas.
"""

from .data_processing import (
    load_geodataframes, 
    preprocess_existing_data, 
    preprocess_future_data, 
    aggregate_extensions
)
from .filters import (
    setup_sidebar_filters, 
    filter_geodataframes,
    display_summaries
)
from .data_export import export_shapefile

__all__ = [
    'load_geodataframes',
    'preprocess_existing_data',
    'preprocess_future_data',
    'aggregate_extensions',
    'setup_sidebar_filters',
    'filter_geodataframes',
    'display_summaries',
    'export_shapefile'
]
