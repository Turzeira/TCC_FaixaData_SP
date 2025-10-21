"""
Módulo central da aplicação.
Contém a aplicação principal e configurações de performance.
"""

from .app import main
from .performance_config import get_performance_settings

__all__ = [
    'main',
    'get_performance_settings'
]
