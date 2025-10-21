"""
Configurações de performance para otimização da aplicação.
"""

# Configurações de cache
CACHE_TTL = 3600  # 1 hora em segundos
CACHE_MAX_ENTRIES = 100

# Configurações para renderização completa do mapa (sem limitações)
MAX_SINISTROS_PER_GROUP = None  # Sem limite - exibir todos os sinistros
MAX_TOTAL_SINISTROS_DISPLAY = None  # Sem limite - análise completa dos dados
ENABLE_ALL_SINISTROS = True  # Habilitar exibição de todos os sinistros

# Configurações de debounce (em milissegundos)
FILTER_DEBOUNCE_MS = 300

# Configurações de zoom do mapa
DEFAULT_ZOOM_LEVEL = 11
MIN_ZOOM_LEVEL = 8
MAX_ZOOM_LEVEL = 18

# Configurações de performance (otimizadas para marcadores simples)
ENABLE_MARKER_CLUSTERING = False  # Desabilitado - usando marcadores individuais simples
ENABLE_LAZY_LOADING = True
ENABLE_PROGRESS_BARS = True
SIMPLE_MARKER_RADIUS = {
    'uniform': 6   # Raio uniforme para todos os sinistros
}

# Configurações de dados
BATCH_SIZE = 1000  # Tamanho do lote para processamento de dados
MEMORY_LIMIT_MB = 512  # Limite de memória para processamento

def get_performance_settings():
    """
    Retorna as configurações de performance atuais.
    """
    return {
        'cache_ttl': CACHE_TTL,
        'max_sinistros_per_group': MAX_SINISTROS_PER_GROUP,
        'max_total_sinistros': MAX_TOTAL_SINISTROS_DISPLAY,
        'enable_lazy_loading': ENABLE_LAZY_LOADING,
        'enable_progress_bars': ENABLE_PROGRESS_BARS,
        'batch_size': BATCH_SIZE
    }
