"""
Módulo de funcionalidades relacionadas aos sinistros.
Contém processamento, filtros, visualizações e cache de dados de sinistros.
"""

from .sinistros_processing import (
    load_sinistros_data, 
    preprocess_sinistros_data, 
    apply_sinistros_filters_with_cache,
    get_sinistros_summary
)
from .sinistros_filters import (
    setup_sinistros_filters, 
    apply_sinistros_filters, 
    display_sinistros_summary,
    export_sinistros_to_csv
)
from .sinistros_visualizations import display_sinistros_analytics
from .sinistros_cache_manager import get_cache_manager

__all__ = [
    'load_sinistros_data',
    'preprocess_sinistros_data',
    'apply_sinistros_filters_with_cache',
    'get_sinistros_summary',
    'setup_sinistros_filters',
    'apply_sinistros_filters',
    'display_sinistros_summary',
    'export_sinistros_to_csv',
    'display_sinistros_analytics',
    'get_cache_manager'
]
