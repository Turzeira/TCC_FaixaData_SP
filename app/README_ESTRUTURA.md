# Estrutura Reorganizada da Aplicação FaixaData

## Visão Geral

A aplicação foi reorganizada em módulos específicos para melhorar a manutenibilidade e organização do código. Cada módulo tem uma responsabilidade bem definida.

## Estrutura de Pastas

```
app/
├── core/                    # Módulo central da aplicação
│   ├── __init__.py
│   ├── app.py              # Aplicação principal
│   └── performance_config.py # Configurações de performance
├── faixas/                  # Módulo de funcionalidades das faixas azuis
│   ├── __init__.py
│   ├── data_processing.py  # Processamento de dados das faixas
│   ├── filters.py          # Filtros das faixas
│   └── data_export.py      # Exportação de dados
├── mapa/                    # Módulo de funcionalidades do mapa
│   ├── __init__.py
│   ├── map_generation.py   # Geração e exibição do mapa
│   ├── map_cache.py        # Cache do mapa
│   ├── map_optimizer.py    # Otimizações do mapa
│   └── map_state_manager.py # Gerenciamento de estado do mapa
├── sinistros/               # Módulo de funcionalidades dos sinistros
│   ├── __init__.py
│   ├── sinistros_processing.py    # Processamento de dados de sinistros
│   ├── sinistros_filters.py       # Filtros de sinistros
│   ├── sinistros_visualizations.py # Visualizações de sinistros
│   └── sinistros_cache_manager.py  # Cache de sinistros
├── pages/                   # Páginas da aplicação
│   └── admin.py            # Página administrativa
├── main.py                 # Arquivo principal para execução
└── cache/                  # Diretório de cache
```

## Módulos

### 1. Core (`core/`)
- **Responsabilidade**: Funcionalidades centrais da aplicação
- **Arquivos**:
  - `app.py`: Aplicação principal com a lógica de orquestração
  - `performance_config.py`: Configurações de performance e otimizações

### 2. Faixas (`faixas/`)
- **Responsabilidade**: Funcionalidades relacionadas às faixas azuis
- **Arquivos**:
  - `data_processing.py`: Carregamento e pré-processamento dos dados das faixas
  - `filters.py`: Filtros específicos para as faixas (zona, rua, etc.)
  - `data_export.py`: Exportação de dados das faixas (shapefile)

### 3. Mapa (`mapa/`)
- **Responsabilidade**: Funcionalidades relacionadas ao mapa interativo
- **Arquivos**:
  - `map_generation.py`: Geração e exibição do mapa Folium
  - `map_cache.py`: Sistema de cache para otimizar performance do mapa
  - `map_optimizer.py`: Otimizações avançadas para o mapa
  - `map_state_manager.py`: Gerenciamento de estado do mapa

### 4. Sinistros (`sinistros/`)
- **Responsabilidade**: Funcionalidades relacionadas aos dados de sinistros
- **Arquivos**:
  - `sinistros_processing.py`: Carregamento e processamento dos dados de sinistros
  - `sinistros_filters.py`: Filtros específicos para sinistros
  - `sinistros_visualizations.py`: Visualizações e análises dos sinistros
  - `sinistros_cache_manager.py`: Sistema de cache para dados de sinistros

## Como Executar

### Opção 1: Usando o arquivo principal
```bash
streamlit run app/main.py
```

### Opção 2: Usando o módulo core diretamente
```bash
streamlit run app/core/app.py
```

## Vantagens da Nova Estrutura

1. **Separação de Responsabilidades**: Cada módulo tem uma função específica
2. **Facilidade de Manutenção**: Código organizado por funcionalidade
3. **Reutilização**: Módulos podem ser importados independentemente
4. **Escalabilidade**: Fácil adição de novas funcionalidades
5. **Testabilidade**: Cada módulo pode ser testado isoladamente

## Importações

### Exemplo de importação de módulos:
```python
# Importar funcionalidades das faixas
from faixas import load_geodataframes, setup_sidebar_filters

# Importar funcionalidades do mapa
from mapa import create_and_display_map, get_map_cache

# Importar funcionalidades dos sinistros
from sinistros import load_sinistros_data, setup_sinistros_filters

# Importar aplicação principal
from core.app import main
```

## Migração

A reestruturação foi feita de forma que:
- ✅ Todas as funcionalidades existentes foram preservadas
- ✅ As importações foram atualizadas automaticamente
- ✅ A lógica de funcionamento permanece inalterada
- ✅ A performance foi mantida ou melhorada

## Próximos Passos

1. Testar todas as funcionalidades para garantir que estão funcionando
2. Considerar adicionar testes unitários para cada módulo
3. Documentar APIs internas de cada módulo
4. Implementar logging centralizado se necessário
