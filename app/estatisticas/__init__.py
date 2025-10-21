"""
Módulo de Estatísticas - FaixaData

Este módulo é responsável por todas as análises estatísticas e métricas
do sistema FaixaData, incluindo:

- Estatísticas de sinistros
- Estatísticas de faixas azuis
- Métricas de efetividade
- Análises comparativas
- Resumos e dashboards

Estrutura:
- sinistros_stats.py: Estatísticas específicas de sinistros
- faixas_stats.py: Estatísticas específicas de faixas azuis
- comparative_stats.py: Análises comparativas entre períodos
- summary_stats.py: Resumos e métricas gerais
"""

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

from .summary_stats import (
    display_sinistros_summary,
    display_faixas_summary,
    display_combined_summary,
    display_detailed_analytics,
    display_faixas_detailed_analytics
)

from .comparative_stats import (
    compare_periods_effectiveness,
    compare_faixas_performance,
    compare_zona_effectiveness,
    compare_gravidade_trends,
    compare_temporal_patterns,
    generate_comparative_report
)

__all__ = [
    # Sinistros
    'get_sinistros_summary',
    'calculate_period_comparison',
    'calculate_gravidade_stats',
    'calculate_tipo_vitima_stats',
    'calculate_faixas_comparison_stats',
    'calculate_temporal_stats',
    'calculate_effectiveness_metrics',
    
    # Faixas
    'get_faixas_summary',
    'calculate_extensions_stats',
    'calculate_implementation_stats',
    'calculate_zona_coverage_stats',
    'calculate_rua_coverage_stats',
    
    # Resumos e Visualizações
    'display_sinistros_summary',
    'display_faixas_summary',
    'display_combined_summary',
    'display_detailed_analytics',
    'display_faixas_detailed_analytics',
    
    # Estatísticas Comparativas
    'compare_periods_effectiveness',
    'compare_faixas_performance',
    'compare_zona_effectiveness',
    'compare_gravidade_trends',
    'compare_temporal_patterns',
    'generate_comparative_report'
]
