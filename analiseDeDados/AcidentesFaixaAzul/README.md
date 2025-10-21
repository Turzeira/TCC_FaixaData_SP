# AcidentesFaixaAzul - Análise Preliminar e Exploração de Dados

## 📋 Descrição

Esta pasta contém uma **análise exploratória e preliminar** dos dados de acidentes relacionados às faixas azuis na cidade de São Paulo. O objetivo principal é **compreender melhor os dados disponibilizados** e realizar uma **análise preliminar** através do script `analise_efetividade_faixas_azuis_V2.py`.

> **⚠️ Nota Importante**: Esta pasta representa um **teste exploratório** para entender a estrutura e qualidade dos dados antes de implementar análises mais robustas. Os resultados aqui apresentados devem ser considerados como **análises preliminares** e **insights exploratórios**.

## 🎯 Objetivos da Análise

### 1. **Exploração de Dados**
- Compreender a estrutura dos dados de acidentes
- Identificar padrões e tendências preliminares
- Avaliar a qualidade e completude dos dados
- Explorar a relação entre acidentes e faixas azuis

### 2. **Análise Preliminar de Efetividade**
- Realizar uma primeira avaliação da efetividade das faixas azuis
- Identificar indicadores preliminares de redução de acidentes
- Explorar metodologias de análise espacial e temporal
- Gerar insights iniciais para análises futuras

### 3. **Validação de Metodologias**
- Testar abordagens de análise espacial
- Validar métodos de atribuição de acidentes às faixas
- Explorar diferentes períodos de análise
- Refinar técnicas de visualização

## 🗂️ Estrutura de Arquivos

```
AcidentesFaixaAzul/
├── README.md                                    # Este arquivo
├── analise_efetividade_faixas_azuis_V2.py      # 🔍 Análise principal
├── analisar_tipo_vitima_V2.py                  # 👥 Análise por tipo de vítima
├── analise_fatalidade.py                       # ⚠️ Análise de fatalidades
├── cache/                                      # 💾 Cache de dados processados
│   ├── dados_processados_completo.pkl          # Cache 
│   └── dados_processados.pkl                   # Cache
├── Dados-Faixa-Azul/                           # 📁 Dados das faixas azuis
│   ├── dados_rotas_sentido_1.csv              # Dados sentido 1
│   └── dados_rotas_sentido_2.csv              # Dados sentido 2
└── ShapeFile-Faixas_Azuis/                     # 🗺️ Geometrias das faixas
    ├── faixas_mapa.cpg                         # Codificação
    ├── faixas_mapa.dbf                         # Tabela de atributos
    ├── faixas_mapa.prj                         # Projeção
    ├── faixas_mapa.shp                         # Geometrias
    └── faixas_mapa.shx                         # Índice espacial
```

## 🔍 Scripts de Análise Exploratória

### `analise_efetividade_faixas_azuis_V2.py`
**Análise preliminar principal de efetividade**

- **Objetivo**: Análise preliminar com melhorias metodológicas
- **Melhorias**: 
  - Metodologia mais robusta
  - Análises estatísticas mais detalhadas
  - Visualizações aprimoradas
- **Saídas**: 
  - Análise mais precisa da efetividade
  - Gráficos e mapas melhorados
  - Relatório preliminar detalhado


### `analisar_tipo_vitima_V2.py`
**Versão melhorada da análise por tipo de vítima**

- **Objetivo**: Análise mais robusta da efetividade por tipo de vítima
- **Melhorias**: 
  - Metodologia refinada
  - Análises estatísticas mais rigorosas
  - Visualizações aprimoradas
- **Saídas**: 
  - Análise detalhada por categoria
  - Gráficos comparativos melhorados
  - Relatório específico por tipo de vítima

### `analise_fatalidade.py`
**Exploração específica de fatalidades**

- **Objetivo**: Compreender os padrões de acidentes fatais
- **Metodologia Exploratória**: 
  - Análise específica de acidentes com vítimas fatais
  - Identificação de padrões de fatalidade
  - Exploração de fatores de risco
- **Saídas**: 
  - Gráficos de fatalidades
  - Análise de tendências
  - Insights sobre redução de fatalidades

## 🚀 Como Usar (Análise Exploratória)

### 1. Execução da Análise Principal

```bash
# Navegar para a pasta
cd analiseDeDados/AcidentesFaixaAzul

# Análise preliminar principal
python analise_efetividade_faixas_azuis_V2.py
```

### 2. Análises Específicas

```bash
# Análise por tipo de vítima
python analisar_tipo_vitima_V2.py


# Análise de fatalidades
python analise_fatalidade.py
```

### 3. Uso Programático para Exploração

```python
# Análise exploratória principal
import analise_efetividade_faixas_azuis
analise_efetividade_faixas_azuis.carregar_dados()
analise_efetividade_faixas_azuis.gerar_grafico_efetividade()

# Exploração por tipo de vítima
import analisar_tipo_vitima_efetividade
analisar_tipo_vitima_efetividade.analisar_por_tipo()
```

## 📊 Metodologia Exploratória

### 1. **Exploração de Dados**
- **Carregamento**: Verificação da integridade dos dados
- **Limpeza**: Identificação e tratamento de inconsistências
- **Estrutura**: Compreensão da organização dos dados
- **Qualidade**: Avaliação da completude e precisão

### 2. **Análise Preliminar de Efetividade**
- **Comparação Temporal**: Antes vs. depois da implementação
- **Análise Espacial**: Distribuição geográfica dos acidentes
- **Identificação de Padrões**: Tendências e comportamentos
- **Validação de Metodologias**: Teste de abordagens de análise

### 3. **Exploração por Categorias**
- **Tipo de Vítima**: Motorista, passageiro, pedestre
- **Gravidade**: Fatal, ferido, danos materiais
- **Período**: Análise temporal detalhada
- **Localização**: Padrões espaciais específicos

## 📈 Resultados Exploratórios Esperados

### Análise Principal de Efetividade
- **Indicadores Preliminares**: Redução percentual de acidentes
- **Padrões Temporais**: Tendências antes/depois
- **Distribuição Espacial**: Concentração de acidentes
- **Insights Iniciais**: Primeiras conclusões sobre efetividade

### Análise por Tipo de Vítima
- **Efetividade Diferenciada**: Variação por categoria
- **Padrões Específicos**: Comportamentos por tipo
- **Proteção Relativa**: Níveis de proteção diferentes
- **Recomendações Preliminares**: Direcionamentos iniciais


## 🔧 Configurações Exploratórias

### Parâmetros de Exploração
```python
# Configurações para análise exploratória
PERIODO_ANTES = "2018-2019"  # Período antes da implementação
PERIODO_DEPOIS = "2020-2022" # Período depois da implementação
BUFFER_DISTANCIA = 10  # Metros para análise espacial

# Configurações de visualização
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
```

### Configurações de Cache
```python
# Cache para dados processados (acelera exploração)
CACHE_DIR = "cache"
CACHE_ENABLED = True
CACHE_EXPIRY = 3600  # 1 hora em segundos
```

## 📋 Dependências para Exploração

### Bibliotecas Principais
```python
pandas          # Manipulação de dados
geopandas       # Análise espacial
matplotlib      # Visualizações exploratórias
numpy           # Computação numérica
shapely         # Geometrias espaciais
folium          # Mapas interativos
seaborn         # Visualizações estatísticas
```

### Instalação
```bash
pip install pandas geopandas matplotlib numpy shapely folium seaborn
```

## 🔍 Interpretação dos Resultados Exploratórios

### ⚠️ **Importante: Natureza Exploratória**
Os resultados desta pasta devem ser interpretados como:
- **Insights Preliminares**: Primeiras observações sobre os dados
- **Indicações Iniciais**: Direcionamentos para análises futuras
- **Validação de Metodologias**: Teste de abordagens de análise
- **Base para Desenvolvimento**: Fundação para análises mais robustas

### Análise de Efetividade Preliminar
- **Redução Percentual**: Primeira estimativa de efetividade
- **Padrões Identificados**: Tendências observadas
- **Áreas de Foco**: Regiões que merecem atenção
- **Limitações**: Aspectos que precisam de análise mais profunda

### Análise por Tipo de Vítima
- **Diferenças Observadas**: Variações por categoria
- **Padrões Específicos**: Comportamentos únicos
- **Níveis de Proteção**: Efetividade diferenciada
- **Direcionamentos**: Focos para análises futuras


## 🚨 Solução de Problemas Exploratórios

### Erro: "Dados não encontrados"
- Verificar estrutura de pastas
- Confirmar presença dos arquivos CSV
- Verificar permissões de acesso

### Erro: "Shapefile corrompido"
- Verificar integridade dos arquivos .shp, .dbf, .shx
- Regenerar shapefile se necessário
- Usar dados alternativos se disponível

### Erro: "Cache inválido"
- Limpar pasta de cache
- Regenerar dados processados
- Verificar configurações de cache

### Gráficos não aparecem
- Configurar backend do matplotlib
- Verificar dependências de visualização
- Usar modo não-interativo se necessário

## 📞 Suporte para Análise Exploratória

Para dúvidas sobre a análise exploratória:
1. Verificar estrutura de arquivos
2. Consultar logs de erro
3. Verificar dependências instaladas
4. Executar testes de configuração
5. Consultar documentação principal do projeto

## 📚 Referências para Exploração

- **Metodologia Exploratória**: Análise de dados exploratória (EDA)
- **Análise Espacial**: Geopandas, Shapely
- **Visualização**: Matplotlib, Seaborn, Folium
- **Estatística Descritiva**: Pandas, NumPy

## 🎯 Próximos Passos

### Baseado nos Resultados Exploratórios:
1. **Refinamento Metodológico**: Melhorar abordagens de análise
2. **Análise Mais Robusta**: Implementar controles estatísticos
3. **Validação de Resultados**: Confirmar insights preliminares
4. **Desenvolvimento de Ferramentas**: Criar análises mais sofisticadas

### Recomendações para Análises Futuras:
- Implementar controles de variáveis
- Refinar metodologia espacial
- Adicionar análises estatísticas mais rigorosas
- Desenvolver visualizações mais sofisticadas

---

**⚠️ Lembrete**: Esta pasta contém análises exploratórias e preliminares. Os resultados devem ser interpretados com cautela e servem como base para análises mais robustas e metodologicamente rigorosas.

**Desenvolvido para exploração e análise preliminar dos dados de efetividade das faixas azuis**
