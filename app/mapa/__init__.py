"""
Módulo de funcionalidades relacionadas ao mapa.
Contém geração, cache, otimização e gerenciamento de estado do mapa.
"""

from .map_generation import create_and_display_map, create_minimalist_legend
from .map_cache import get_map_cache
from .map_optimizer import MapOptimizer, get_optimized_marker_size, optimize_popup_content
from .map_state_manager import get_map_state_manager, create_map_data_dict

__all__ = [
    'create_and_display_map',
    'create_minimalist_legend',
    'get_map_cache',
    'MapOptimizer',
    'get_optimized_marker_size',
    'optimize_popup_content',
    'get_map_state_manager',
    'create_map_data_dict'
]
