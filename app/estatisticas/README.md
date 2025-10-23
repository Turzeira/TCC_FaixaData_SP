# Módulo de Estatísticas - FaixaData

Este módulo é responsável por todas as análises estatísticas e métricas do sistema FaixaData, proporcionando uma estrutura organizada e modular para cálculos estatísticos.

## 📁 Estrutura do Módulo

```
app/estatisticas/
├── __init__.py              # Exposição das funções principais
├── sinistros_stats.py       # Estatísticas de sinistros
├── faixas_stats.py          # Estatísticas de faixas azuis
├── summary_stats.py         # Resumos e visualizações
├── comparative_stats.py     # Análises comparativas
└── README.md               # Esta documentação
```

## 🎯 Funcionalidades

### 📊 Estatísticas de Sinistros (`sinistros_stats.py`)

- **`get_sinistros_summary()`**: Resumo estatístico geral dos sinistros
- **`calculate_period_comparison()`**: Comparação entre períodos (antes vs depois)
- **`calculate_gravidade_stats()`**: Estatísticas por gravidade dos acidentes
- **`calculate_tipo_vitima_stats()`**: Estatísticas por tipo de vítima
- **`calculate_faixas_comparison_stats()`**: Comparação de efetividade por faixa
- **`calculate_temporal_stats()`**: Análises temporais (mensal, diária)
- **`calculate_effectiveness_metrics()`**: Métricas de efetividade das faixas

### 🛣️ Estatísticas de Faixas (`faixas_stats.py`)

- **`get_faixas_summary()`**: Resumo estatístico das faixas azuis
- **`calculate_extensions_stats()`**: Estatísticas de extensões
- **`calculate_implementation_stats()`**: Estatísticas de implementação
- **`calculate_zona_coverage_stats()`**: Cobertura por zona de São Paulo
- **`calculate_rua_coverage_stats()`**: Cobertura por rua/avenida

### 📈 Resumos e Visualizações (`summary_stats.py`)

- **`display_sinistros_summary()`**: Exibição de resumos de sinistros
- **`display_faixas_summary()`**: Exibição de resumos de faixas
- **`display_combined_summary()`**: Resumo combinado
- **`display_detailed_analytics()`**: Análises detalhadas de sinistros
- **`display_faixas_detailed_analytics()`**: Análises detalhadas de faixas

### 🔄 Estatísticas Comparativas (`comparative_stats.py`)

- **`compare_periods_effectiveness()`**: Comparação de efetividade entre períodos
- **`compare_faixas_performance()`**: Comparação de desempenho entre faixas
- **`compare_zona_effectiveness()`**: Comparação de efetividade por zona
- **`compare_gravidade_trends()`**: Comparação de tendências de gravidade
- **`compare_temporal_patterns()`**: Comparação de padrões temporais
- **`generate_comparative_report()`**: Relatório comparativo completo

## 🚀 Como Usar

### Importação Básica

```python
from app.estatisticas import get_sinistros_summary, display_sinistros_summary
```

### Exemplo de Uso

```python
import geopandas as gpd
from app.estatisticas import (
    get_sinistros_summary,
    calculate_period_comparison,
    display_sinistros_summary
)

# Carregar dados de sinistros
gdf_sinistros = gpd.GeoDataFrame(...)

# Calcular estatísticas
summary = get_sinistros_summary(gdf_sinistros)
period_stats = calculate_period_comparison(gdf_sinistros)

# Exibir resumo
display_sinistros_summary(gdf_sinistros, "30m")
```

## 🔧 Benefícios da Refatoração

### ✅ Organização
- **Separação de responsabilidades**: Cada arquivo tem uma função específica
- **Estrutura modular**: Fácil manutenção e extensão
- **Código reutilizável**: Funções podem ser usadas em diferentes contextos

### ✅ Manutenibilidade
- **Funções especializadas**: Cada função tem um propósito claro
- **Documentação integrada**: Docstrings detalhadas em todas as funções
- **Tipagem**: Uso de type hints para melhor clareza

### ✅ Performance
- **Cálculos otimizados**: Funções específicas para cada tipo de análise
- **Cache inteligente**: Integração com sistema de cache existente
- **Processamento eficiente**: Evita recálculos desnecessários

### ✅ Extensibilidade
- **Fácil adição de novas métricas**: Estrutura permite expansão
- **Análises personalizadas**: Funções podem ser combinadas
- **Relatórios customizados**: Geração de relatórios específicos

## 📋 Migração dos Arquivos Originais

### Arquivos Modificados:
- `app/sinistros/sinistros_processing.py` - Removida função `get_sinistros_summary()`
- `app/sinistros/sinistros_filters.py` - Removida função `display_sinistros_summary()`
- `app/faixas/filters.py` - Removida função `display_summaries()`
- `app/sinistros/sinistros_visualizations.py` - Atualizado import
- `app/core/app.py` - Atualizado import

### Funções Migradas:
- ✅ `get_sinistros_summary()` → `estatisticas/sinistros_stats.py`
- ✅ `display_sinistros_summary()` → `estatisticas/summary_stats.py`
- ✅ `display_summaries()` → `estatisticas/summary_stats.py`

## 🎨 Padrões de Design

### Princípios Seguidos:
1. **Single Responsibility**: Cada função tem uma única responsabilidade
2. **DRY (Don't Repeat Yourself)**: Evita duplicação de código
3. **Separation of Concerns**: Separação clara entre cálculo e exibição
4. **Modularity**: Estrutura modular e extensível

### Convenções:
- **Nomes descritivos**: Funções com nomes que indicam claramente sua função
- **Documentação completa**: Docstrings em todas as funções
- **Type hints**: Tipagem para melhor clareza do código
- **Retorno consistente**: Estruturas de retorno padronizadas

## 🔮 Próximos Passos

### Melhorias Futuras:
- [ ] Adicionar testes unitários para todas as funções
- [ ] Implementar cache específico para estatísticas
- [ ] Criar dashboard interativo com métricas em tempo real
- [ ] Adicionar análises estatísticas avançadas (correlações, regressões)
- [ ] Implementar exportação de relatórios em PDF/Excel

### Integrações Possíveis:
- [ ] Integração com APIs externas para dados complementares
- [ ] Sistema de alertas baseado em métricas
- [ ] Análises preditivas usando machine learning
- [ ] Visualizações interativas com Dash/Plotly

---

**Desenvolvido para o projeto FaixaData - Sistema de Análise de Faixas Azuis de São Paulo**


