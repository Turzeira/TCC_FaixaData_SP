# 📚 Documentação Completa - Sistema FaixaData

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Arquitetura do Sistema](#arquitetura-do-sistema)
3. [Funcionalidades Principais](#funcionalidades-principais)
4. [Módulos do Sistema](#módulos-do-sistema)
5. [Análises Implementadas](#análises-implementadas)
6. [Tratamento de Exceções](#tratamento-de-exceções)
7. [Otimizações de Performance](#otimizações-de-performance)
8. [Fluxo de Dados](#fluxo-de-dados)
9. [Dependências e Tecnologias](#dependências-e-tecnologias)

---

## 🎯 Visão Geral

O **FaixaData** é um sistema web interativo desenvolvido em Python utilizando Streamlit para análise e visualização de dados relacionados às **Faixas Azuis de São Paulo**. O sistema permite avaliar a efetividade das faixas azuis na redução de acidentes de trânsito, especialmente envolvendo motocicletas.

### Objetivo Principal

Avaliar a **efetividade das faixas azuis** na redução de acidentes de trânsito através de análises comparativas entre períodos anteriores e posteriores à implementação das faixas.

### Funcionalidades Principais

- **Visualização geográfica** de faixas azuis existentes e futuras em mapa interativo
- **Análise de sinistros** (acidentes) relacionados às faixas azuis
- **Comparação temporal** (antes vs depois da implementação)
- **Filtros interativos** por zona, rua, período, gravidade, tipo de vítima
- **Estatísticas detalhadas** e visualizações gráficas interativas
- **Exportação de dados** em formatos CSV e Shapefile

---

## 🏗️ Arquitetura do Sistema

### Padrão Arquitetural

O sistema segue uma **arquitetura modular** baseada em separação de responsabilidades, organizando o código em módulos específicos para facilitar manutenção e escalabilidade.

```
┌─────────────────────────────────────────────────┐
│           Streamlit Application                 │
│         (Interface Web Interativa)              │
└─────────────────┬───────────────────────────────┘
                  │
      ┌───────────┼───────────┐
      │           │           │
┌─────▼─────┐ ┌──▼──────┐ ┌──▼──────────┐
│  Faixas   │ │ Mapa    │ │  Sinistros  │
│  Module   │ │ Module  │ │  Module     │
└───────────┘ └─────────┘ └─────────────┘
      │           │           │
      └───────────┼───────────┘
                  │
         ┌────────▼────────┐
         │  Cache System   │
         │  Performance    │
         └─────────────────┘
```

### Componentes Principais

1. **Interface Web (Streamlit)**: Camada de apresentação responsável pela interação com o usuário
2. **Módulos de Negócio**: Lógica específica por domínio (faixas, sinistros, mapas)
3. **Sistema de Cache**: Otimização de performance para carregamento rápido de dados
4. **Processamento de Dados**: Transformação e análise de dados geoespaciais
5. **Visualizações**: Mapas interativos e gráficos estatísticos

---

## 📁 Módulos do Sistema

### 1. Módulo Core (`app/core/`)

**Responsabilidade**: Orquestração principal da aplicação

**Funcionalidades**:
- Coordena o fluxo principal da aplicação
- Gerencia a interface do usuário
- Integra todos os módulos do sistema
- Monitora performance e uso de recursos

**Arquivos Principais**:
- `app.py`: Aplicação principal Streamlit que orquestra todo o fluxo
- `performance_monitor.py`: Sistema de monitoramento de performance em tempo real
- `performance_config.py`: Configurações de otimização e limites de performance

### 2. Módulo Faixas (`app/faixas/`)

**Responsabilidade**: Gerenciamento de dados das faixas azuis

**Funcionalidades**:
- Carrega dados geoespaciais das faixas azuis (existentes e futuras)
- Processa e otimiza dados para melhor performance
- Aplica filtros por zona e rua
- Calcula extensões totais das faixas
- Exporta dados filtrados em formato Shapefile

**Arquivos**:
- `data_processing.py`: Carregamento e pré-processamento de dados geoespaciais
- `filters.py`: Sistema de filtros interativos (zona, rua, faixas futuras)
- `data_export.py`: Exportação de dados para Shapefile

**Processamento de Dados**:
- Carrega arquivos GeoJSON das faixas azuis
- Separa automaticamente faixas existentes e futuras
- Otimiza tipos de dados para reduzir uso de memória
- Calcula extensões totais por faixa
- Agrega dados de múltiplas implementações da mesma faixa

**Otimizações Implementadas**:
- Conversão de colunas de texto para categoria (reduz memória)
- Otimização de tipos numéricos (float64 → float32)
- Cache de dados carregados por 2 horas


### 3. Módulo Sinistros (`app/sinistros/`)

**Responsabilidade**: Processamento e análise de dados de sinistros (acidentes)

**Funcionalidades**:
- Carrega dados de sinistros de arquivos CSV
- Processa e converte dados para formato geoespacial
- Aplica filtros complexos (raio, período, gravidade, tipo de vítima)
- Categoriza sinistros por gravidade e período relativo
- Calcula métricas estatísticas e comparações

**Arquivos**:
- `sinistros_processing.py`: Carregamento e processamento de dados de sinistros
- `sinistros_filters.py`: Sistema de filtros interativos para sinistros
- `sinistros_visualizations.py`: Visualizações e gráficos estatísticos
- `sinistros_cache_manager.py`: Gerenciamento inteligente de cache

**Processamento de Dados**:
- Carrega dados de sinistros de três raios diferentes (10m, 30m, 50m)
- Converte coordenadas para geometria geoespacial
- Trata múltiplos formatos de data (dd/mm/YYYY, ISO)
- Categoriza sinistros por gravidade (Fatal, Grave, Leve)
- Calcula período relativo (ANTES/DEPOIS da implementação)
- Otimiza tipos de dados para reduzir uso de memória em 91.2%

**Filtros Disponíveis**:
- **Raio de atribuição**: 10m, 30m ou 50m
- **Faixas azuis**: Seleção de faixas específicas
- **Período relativo**: Antes ou depois da implementação
- **Gravidade**: Fatal, Grave, Leve, Não Disponível
- **Tipo de vítima**: Condutor, Pedestre, Passageiro, etc.
- **Tipo de análise**: Períodos específicos de análise

### 4. Módulo Mapa (`app/mapa/`)

**Responsabilidade**: Geração e exibição de mapas interativos

**Funcionalidades**:
- Gera mapas interativos usando Folium
- Exibe faixas azuis existentes e futuras
- Plota sinistros no mapa com cores diferenciadas
- Cria grupos de marcadores para melhor organização
- Implementa controles de camadas para mostrar/ocultar elementos

**Arquivos**:
- `map_generation.py`: Geração de mapas Folium interativos
- `map_cache.py`: Sistema de cache para mapas
- `map_optimizer.py`: Otimizações de renderização
- `map_state_manager.py`: Gerenciamento de estado do mapa

**Visualizações no Mapa**:
- **Faixas existentes**: Linhas azuis representando as faixas implementadas
- **Faixas futuras**: Linhas verdes claras representando faixas planejadas
- **Sinistros antes**: Marcadores vermelhos para acidentes antes da implementação
- **Sinistros depois**: Marcadores verdes para acidentes depois da implementação
- **Popups informativos**: Detalhes de cada faixa e sinistro ao clicar

**Otimizações**:
- Uso de canvas para melhor performance
- Limitação de marcadores quando necessário
- Cache de mapas gerados
- Renderização otimizada de geometrias

### 5. Módulo Estatísticas (`app/estatisticas/`)

**Responsabilidade**: Cálculos estatísticos e análises comparativas

**Funcionalidades**:
- Calcula estatísticas comparativas entre períodos
- Analisa efetividade por faixa azul
- Compara desempenho entre zonas de São Paulo
- Identifica tendências temporais
- Gera métricas de redução de acidentes

**Arquivos**:
- `comparative_stats.py`: Estatísticas comparativas entre períodos
- `faixas_stats.py`: Estatísticas específicas das faixas
- `sinistros_stats.py`: Estatísticas dos sinistros
- `summary_stats.py`: Estatísticas resumidas gerais

---

## 📊 Funcionalidades Principais

### 1. Visualização Geográfica

O sistema permite visualizar as faixas azuis de São Paulo em um mapa interativo, incluindo:

- **Faixas existentes**: Todas as faixas azuis já implementadas na cidade
- **Faixas futuras**: Faixas planejadas para implementação futura
- **Sinistros**: Localização geográfica de todos os acidentes relacionados às faixas
- **Filtros espaciais**: Filtragem por zona de São Paulo e rua específica

**Características**:
- Mapa interativo com zoom
- Controles de camadas para mostrar/ocultar elementos
- Popups informativos com detalhes de cada elemento
- Legenda clara e intuitiva

### 2. Sistema de Filtros Interativos

O sistema oferece filtros interativos em duas categorias:

#### Filtros de Faixas
- **Zona de SP**: Filtro por zona geográfica (Centro, Norte, Sul, Leste, Oeste)
- **Avenida/Rua**: Filtro por logradouro específico
- **Faixas futuras**: Opção para exibir ou ocultar faixas planejadas
- **Reset de filtros**: Botão para limpar todos os filtros aplicados

#### Filtros de Sinistros
- **Raio de atribuição**: Seleção entre 10m, 30m ou 50m de distância da faixa
- **Faixas azuis**: Seleção de faixas específicas para análise
- **Período relativo**: Antes ou depois da implementação
- **Gravidade**: Filtro por severidade do acidente
- **Tipo de vítima**: Filtro por categoria de vítima
- **Tipo de análise**: Períodos específicos de análise

**Características dos Filtros**:
- Filtros dinâmicos que se atualizam automaticamente
- Filtros interdependentes (seleção de zona afeta ruas disponíveis)
- Validação de valores para evitar erros
- Feedback visual imediato ao aplicar filtros

### 3. Análises Estatísticas

O sistema oferece diversas análises estatísticas:

#### Análise Comparativa Antes vs Depois
- Comparação de número de sinistros entre períodos
- Cálculo de redução percentual por faixa
- Identificação de faixas mais efetivas
- Análise de variação absoluta e percentual

#### Análise Temporal
- Evolução dos sinistros ao longo do tempo
- Gráficos de linha temporal
- Identificação de tendências
- Análise por mês e dia da semana

#### Análise por Gravidade
- Distribuição de sinistros por gravidade
- Comparação de gravidade entre períodos
- Identificação de padrões de severidade

#### Análise por Tipo de Vítima
- Distribuição por categoria de vítima
- Comparação entre períodos
- Identificação de grupos mais afetados

#### Análise por Região
- Comparação entre zonas de São Paulo
- Taxa de acidentes por 10.000 habitantes
- Identificação de regiões com maior incidência

   ### 4. Visualizações Gráficas

   O sistema gera diversos tipos de visualizações:

   #### Gráficos Interativos (Plotly)
   - **Gráfico de linha temporal**: Evolução dos sinistros ao longo do tempo
   - **Gráfico de pizza**: Distribuição por gravidade
   - **Gráfico de barras**: Comparação antes vs depois por faixa
   - **Gráfico de barras agrupadas**: Top 5 faixas com maior redução/aumento
   - **Mapa de calor**: Sinistros por faixa e período

   #### Mapas Interativos (Folium)
   - **Mapa principal**: Visualização completa das faixas e sinistros
   - **Mapa comparativo**: Faixas coloridas por evolução dos sinistros
   - **Mapa geográfico**: Distribuição espacial dos sinistros

   **Características das Visualizações**:
   - Interatividade 
   - Cores diferenciadas para melhor compreensão
   - Anotações com métricas importantes
   - Exportação de gráficos

   ### 5. Exportação de Dados

   O sistema permite exportar dados em diferentes formatos:

   #### Exportação de Faixas
   - **Formato**: Shapefile (.zip)
   - **Conteúdo**: Faixas filtradas com todas as informações
   - **Uso**: Análise em softwares GIS (QGIS, ArcGIS)

   #### Exportação de Sinistros
   - **Formato**: CSV
   - **Conteúdo**: Sinistros filtrados com todas as informações
   - **Uso**: Análise em planilhas ou outros sistemas

   **Características**:
   - Exportação apenas dos dados filtrados
   - Preservação de todas as colunas de informação
   - Formato compatível com ferramentas padrão

   ---

   ## 📈 Análises Implementadas

   ### 1. Análise Comparativa Antes vs Depois

   **Objetivo**: Avaliar a efetividade das faixas azuis comparando o número de sinistros antes e depois da implementação.

   **Metodologia**:
   - Separação dos sinistros em dois períodos: ANTES e DEPOIS da implementação
   - Cálculo de variação absoluta e percentual por faixa
   - Identificação de faixas com maior redução de acidentes
   - Análise de faixas com aumento de acidentes

   **Métricas Calculadas**:
   - Número de sinistros antes da implementação
   - Número de sinistros depois da implementação
   - Variação absoluta (diferença numérica)
   - Variação percentual (percentual de mudança)
   - Taxa de redução por faixa

   **Critérios Rigorosos**:
   - **Top 5 Redução**: Apenas faixas com mínimo de 3 acidentes antes
   - **Top 5 Aumento**: Apenas faixas com mínimo de 2 acidentes antes
   - Objetivo: Garantir comparações mais justas e significativas

   **Tratamento de Casos Especiais**:
   - Se antes = 0 e depois > 0: aumento de 100% (apareceu um novo acidente)
   - Se antes > 0 e depois = 0: redução de 100% (eliminação completa)
   - Se antes = 0 e depois = 0: variação de 0% (sem dados)

   ### 2. Análise Temporal

   **Objetivo**: Identificar tendências temporais nos sinistros relacionados às faixas azuis.

   **Metodologia**:
   - Agrupamento de sinistros por mês e período relativo
   - Criação de gráficos de linha temporal
   - Identificação de padrões sazonais
   - Análise de tendências de longo prazo

   **Visualizações**:
   - Gráfico de linha temporal mostrando evolução mensal
   - Comparação entre períodos antes e depois
   - Identificação de picos e vales

   ### 3. Análise por Gravidade

   **Objetivo**: Avaliar a distribuição de sinistros por gravidade e identificar mudanças após a implementação.

   **Metodologia**:
   - Categorização de sinistros por gravidade (Fatal, Grave, Leve)
   - Contagem de sinistros por categoria
   - Comparação entre períodos
   - Identificação de padrões de severidade

   **Categorias de Gravidade**:
   - **Fatal**: Sinistros com vítimas fatais
   - **Grave**: Sinistros com vítimas graves
   - **Leve**: Sinistros com vítimas leves
   - **Não Disponível**: Sinistros sem informação de gravidade

   ### 4. Análise por Tipo de Vítima

   **Objetivo**: Identificar quais tipos de vítimas são mais afetadas e como isso mudou após a implementação.

   **Metodologia**:
   - Categorização de sinistros por tipo de vítima
   - Contagem de sinistros por categoria
   - Comparação entre períodos
   - Identificação de grupos mais afetados

   **Tipos de Vítima**:
   - Condutor
   - Pedestre
   - Passageiro
   - Outros

   ### 5. Análise por Região

   **Objetivo**: Comparar a efetividade das faixas azuis entre diferentes zonas de São Paulo.

   **Metodologia**:
   - Agrupamento de sinistros por zona geográfica
   - Cálculo de taxas de acidentes por 10.000 habitantes
   - Comparação entre regiões
   - Identificação de regiões com maior/menor efetividade

   **Regiões Analisadas**:
   - Centro
   - Norte
   - Sul
   - Leste
   - Oeste

   **Métricas**:
   - Número absoluto de acidentes por região
   - Taxa de acidentes por 10.000 habitantes
   - Comparação entre regiões
   - Identificação de desigualdades regionais

   ### 6. Análise Ampla (Anos 2019-2025)

   **Objetivo**: Análise ampla dos acidentes envolvendo motocicletas em São Paulo.

   **Metodologia**:
   - Análise de todos os acidentes com pelo menos uma motocicleta envolvida
   - Período de 2019 a 2025 (dados de 2015-2018 desconsiderados por baixa disponibilidade)
   - Análise por ano com filtros interativos
   - Comparação entre anos selecionados

   **Funcionalidades**:
   - Filtros interativos de anos
   - Gráficos comparativos entre anos
   - Análise de variação entre períodos
   - Estatísticas resumidas

   **Observações**:
   - Ano de 2025 não incluído em comparações devido a menor disponibilidade de dados
   - Anos de 2015-2018 desconsiderados devido à baixa disponibilidade de dados

---

## ⚠️ Tratamento de Exceções

O sistema implementa tratamento robusto de exceções para garantir estabilidade e confiabilidade.

### 1. Tratamento de Dados Faltantes

**Problema**: Dados podem conter valores faltantes (NaN) em colunas importantes.

**Solução**:
- Verificação de existência de colunas antes de processar
- Remoção de linhas com coordenadas inválidas
- Validação de dados antes de criar geometrias
- Mensagens informativas ao usuário quando dados estão faltando

**Exemplo de Tratamento**:
```python
# Verifica se colunas existem antes de processar
if 'latitude' not in df.columns or 'longitude' not in df.columns:
    st.warning("Colunas de coordenadas não encontradas.")
    return gpd.GeoDataFrame()

# Remove linhas com valores NaN
df_clean = df.dropna(subset=['latitude', 'longitude'])
```

### 2. Tratamento de Cache Corrompido

**Problema**: Arquivos de cache podem ficar corrompidos ou desatualizados.

**Solução**:
- Verificação de idade do arquivo (TTL de 2 horas)
- Remoção automática de cache antigo
- Tratamento de erros ao carregar cache
- Regeneração automática de cache corrompido

**Características**:
- Cache expira após 2 horas automaticamente
- Cache corrompido é removido e regenerado
- Falhas silenciosas não interrompem a aplicação

### 3. Tratamento de Parsing de Datas

**Problema**: Datas podem estar em formatos diferentes (dd/mm/YYYY, ISO, etc.).

**Solução**:
- Tentativa de parsing em múltiplos formatos
- Tratamento de erros de formato
- Conversão automática para formato padrão
- Preservação de dados mesmo com formatos diferentes

**Metodologia**:
1. Tenta formato dd/mm/YYYY primeiro
2. Se falhar, tenta formato ISO
3. Preenche valores faltantes com conversão alternativa
4. Retorna datas em formato padronizado

### 4. Tratamento de Arquivos Não Encontrados

**Problema**: Arquivos de dados podem não estar disponíveis.

**Solução**:
- Verificação de existência antes de carregar
- Mensagens informativas ao usuário
- Retorno de estruturas vazias quando arquivo não existe
- Continuação da aplicação mesmo sem alguns dados

### 5. Tratamento de Erros em Visualizações

**Problema**: Gráficos podem falhar ao gerar por dados insuficientes ou inválidos.

**Solução**:
- Verificação de dados antes de gerar gráficos
- Mensagens informativas quando dados são insuficientes
- Tratamento de exceções específicas
- Fallback para visualizações alternativas

### 6. Tratamento de Erros em Mapas

**Problema**: Mapas podem falhar ao renderizar por problemas de geometria ou dados.

**Solução**:
- Validação de geometrias antes de plotar
- Tratamento de geometrias inválidas
- Fallback para arquivos temporários
- Limpeza automática de arquivos temporários

---

## 💾 Sistema de Cache

### Para que Serve o Cache

O sistema de cache foi desenvolvido para **otimizar a performance da aplicação** e melhorar significativamente a experiência do usuário. O cache armazena dados já processados em memória ou em arquivos temporários, evitando reprocessamento desnecessário quando o usuário interage com a aplicação.

**Principais benefícios do cache**:
- **Redução drástica do tempo de carregamento**: Dados já processados são recuperados instantaneamente
- **Menor uso de recursos**: Evita reprocessamento repetido dos mesmos dados
- **Melhor responsividade**: A aplicação responde mais rapidamente às interações do usuário
- **Economia de processamento**: Reduz carga no servidor e uso de CPU

### Por que Foi Desenvolvido

O sistema de cache foi desenvolvido para resolver problemas de **performance e lentidão** identificados durante o desenvolvimento da aplicação. Os principais problemas que motivaram a implementação foram:

1. **Carregamento lento de dados**: O carregamento inicial de faixas azuis e sinistros levava 10-15 segundos
2. **Reprocessamento desnecessário**: Dados eram reprocessados a cada interação do usuário, mesmo sem mudanças
3. **Travamento durante zoom no mapa**: O mapa travava ao fazer zoom devido ao reprocessamento de dados
4. **Uso excessivo de memória**: Dados eram carregados múltiplas vezes sem otimização
5. **Experiência do usuário ruim**: Longos tempos de espera frustravam os usuários

### Como Foi Desenvolvido

O sistema de cache foi desenvolvido em **duas camadas principais**:

#### 1. Cache de Funções com Streamlit

O Streamlit oferece um sistema nativo de cache através do decorador `@st.cache_data`, que foi utilizado para cachear funções de carregamento de dados.

**Características**:
- **TTL (Time To Live)**: Cache expira após 2 horas (7200 segundos)
- **Cache baseado em parâmetros**: Diferentes parâmetros geram diferentes caches
- **Invalidação automática**: Cache é invalidado quando dados mudam
- **Transparente**: Funciona automaticamente sem intervenção manual

**Exemplo de uso**:
```python
@st.cache_data(ttl=7200)  # Cache por 2 horas
def load_sinistros_data():
    # Carrega dados de sinistros
    # Retorna dados processados
    return sinistros_data
```

**Funções com cache**:
- Carregamento de faixas azuis (GeoJSON)
- Carregamento de sinistros (CSV)
- Processamento de dados geoespaciais
- Cálculos estatísticos complexos

#### 2. Cache Inteligente de Filtros

Para otimizar ainda mais, foi desenvolvido um **sistema de cache customizado** que armazena resultados de filtros aplicados aos dados de sinistros.

**Características**:
- **Chave única baseada em filtros**: Cada combinação de filtros gera uma chave única
- **Armazenamento em arquivos**: Cache é salvo em arquivos `.pkl` no diretório `cache/`
- **Verificação de idade**: Cache expira após 2 horas automaticamente
- **Limpeza automática**: Cache antigo é removido automaticamente

**Como funciona**:
1. **Geração de chave**: Cria uma chave única baseada nos dados e filtros aplicados
2. **Verificação de cache**: Verifica se existe cache válido para aquela chave
3. **Recuperação ou processamento**: Se existe cache válido, recupera; caso contrário, processa
4. **Armazenamento**: Salva o resultado processado no cache para uso futuro

**Exemplo de geração de chave**:
```python
def generate_cache_key(sinistros_data, filters):
    # Cria hash baseado em dados e filtros
    data_hash = hashlib.md5()
    data_hash.update(str(sinistros_data.shape).encode())
    data_hash.update(str(filters).encode())
    return data_hash.hexdigest()
```

**Estratégia de cache**:
- **Cache por combinação de filtros**: Cada combinação única de filtros gera um cache separado
- **Cache por raio de atribuição**: Diferentes raios (10m, 30m, 50m) têm caches separados
- **Cache por período**: Diferentes períodos de análise têm caches separados
- **Cache por faixas selecionadas**: Diferentes seleções de faixas têm caches separados

### Estrutura do Sistema de Cache

O sistema de cache é composto por:

1. **Cache Manager** (`SinistrosCacheManager`): Gerencia o cache de sinistros
   - Gera chaves únicas baseadas em dados e filtros
   - Armazena e recupera dados do cache
   - Gerencia expiração e limpeza de cache

2. **Cache de Mapas** (`MapCache`): Gerencia o cache de mapas gerados
   - Armazena mapas já renderizados
   - Evita regeneração desnecessária de mapas

3. **Cache de Funções Streamlit**: Cache nativo do Streamlit
   - Cache automático de funções decoradas
   - Invalidação automática quando necessário

### Funcionamento Detalhado

**Fluxo de cache para sinistros**:

1. **Usuário aplica filtros** (raio, período, gravidade, etc.)
2. **Sistema gera chave única** baseada nos filtros aplicados
3. **Sistema verifica cache**:
   - Se existe cache válido (< 2 horas): **Recupera dados do cache** (rápido)
   - Se não existe ou está expirado: **Processa dados** (mais lento)
4. **Sistema salva resultado** no cache para uso futuro
5. **Sistema retorna dados** ao usuário

**Fluxo de cache para mapas**:

1. **Sistema prepara dados** para o mapa (faixas e sinistros filtrados)
2. **Sistema gera chave única** baseada nos dados do mapa
3. **Sistema verifica cache**:
   - Se existe cache válido: **Recupera mapa do cache**
   - Se não existe: **Gera novo mapa**
4. **Sistema salva mapa** no cache para uso futuro
5. **Sistema exibe mapa** ao usuário

### Otimizações Implementadas

**TTL (Time To Live) de 2 horas**:
- Cache expira após 2 horas para garantir dados atualizados
- Balanceia entre performance e atualização de dados
- Permite atualização periódica sem perder performance

**Limpeza automática**:
- Cache antigo é removido automaticamente
- Evita acúmulo de arquivos de cache
- Mantém o sistema limpo e eficiente

**Validação de cache**:
- Verifica idade do arquivo antes de usar
- Remove cache corrompido automaticamente
- Regenera cache quando necessário

**Monitoramento de performance**:
- Sistema monitora hits e misses do cache
- Calcula eficiência do cache em tempo real
- Exibe métricas na interface do usuário

### Resultados Obtidos

Com a implementação do sistema de cache, foram obtidos os seguintes resultados:

- **Redução de 70-80% no tempo de carregamento** após primeira execução
- **Tempo de carregamento inicial**: De 10-15 segundos para 2-3 segundos
- **Tempo de resposta aos filtros**: De 5-8 segundos para menos de 1 segundo
- **Eficiência do cache**: 85-95% de hits em uso normal
- **Melhor experiência do usuário**: Interface mais responsiva e fluida

### Manutenção do Cache

O sistema de cache é **autogerenciado** e não requer intervenção manual:

- **Limpeza automática**: Cache antigo é removido automaticamente
- **Regeneração automática**: Cache expirado é regenerado quando necessário
- **Validação automática**: Cache corrompido é detectado e removido
- **Monitoramento automático**: Métricas são coletadas automaticamente

**Limpeza manual** (opcional):
- Usuário pode limpar cache manualmente através da interface
- Botão "Limpar Cache" disponível no menu lateral
- Útil quando dados são atualizados externamente

---

## ⚡ Otimizações de Performance

O sistema implementa diversas otimizações para garantir performance adequada mesmo com grandes volumes de dados.

### 1. Otimização de Tipos de Dados

**Objetivo**: Reduzir uso de memória mantendo precisão dos dados.

**Implementação**:
- Conversão de int64 para int32 (IDs) e int8 (contadores)
- Conversão de float64 para float32 (coordenadas)
- Conversão de object para category (textos repetitivos)
- Remoção de colunas desnecessárias

**Resultados**:
- **Redução de 91.2% no uso de memória**
- Mantém precisão suficiente para análises
- Melhora performance de processamento

**Exemplo de Otimização**:
```python
# Antes: int64 (8 bytes por valor)
# Depois: int8 (1 byte por valor) - 87.5% de redução

# Antes: float64 (8 bytes por valor)
# Depois: float32 (4 bytes por valor) - 50% de redução

# Antes: object (variável)
# Depois: category (fixo) - redução significativa
```

### 2. Processamento em Lote

**Objetivo**: Processar grandes volumes de dados de forma eficiente.

**Implementação**:
- Processamento de dados em lotes de 1000 registros
- Redução de uso de memória
- Melhor controle de processamento
- Possibilidade de progresso incremental

### 3. Monitoramento de Performance

**Objetivo**: Acompanhar performance do sistema em tempo real.

**Implementação**:
- Monitor de cache (hits/misses)
- Monitor de tempo de processamento
- Monitor de uso de memória
- Widget de performance na interface

**Métricas Monitoradas**:
- Eficiência do cache (%)
- Tempo médio de processamento
- Uso de memória atual
- Total de dados carregados
- Número de operações realizadas

**Visualização**:
- Widget expansível na interface
- Métricas atualizadas em tempo real
- Gráfico de evolução de memória
- Informações detalhadas de performance

---

## 🔄 Fluxo de Dados

### Fluxo Principal da Aplicação

1. **Inicialização**
   - Carregamento de dados de faixas (arquivos GeoJSON)
   - Carregamento de dados de sinistros (arquivos CSV)
   - Inicialização do sistema de cache
   - Configuração da interface do usuário

2. **Processamento**
   - Pré-processamento de faixas existentes
   - Pré-processamento de faixas futuras
   - Conversão de sinistros para formato geoespacial
   - Aplicação de otimizações de memória
   - Cálculo de métricas agregadas

3. **Filtros**
   - Aplicação de filtros de faixas (zona, rua)
   - Aplicação de filtros de sinistros (raio, período, gravidade, tipo de vítima)
   - Validação de filtros aplicados
   - Atualização de dados filtrados

4. **Visualização**
   - Geração de mapa interativo
   - Adição de marcadores de sinistros
   - Criação de gráficos estatísticos
   - Exibição de análises comparativas

5. **Exportação**
   - Exportação de faixas filtradas (Shapefile)
   - Exportação de sinistros filtrados (CSV)
   - Validação de dados exportados

### Fluxo de Processamento de Sinistros

1. **Leitura de CSV**
   - Leitura de arquivos CSV com tratamento de encoding
   - Parse de datas em múltiplos formatos
   - Validação de estrutura de dados

2. **Conversão para GeoDataFrame**
   - Validação de coordenadas (latitude/longitude)
   - Remoção de valores NaN
   - Criação de geometria (Point) a partir de coordenadas
   - Definição de sistema de coordenadas (EPSG:4326)

3. **Pré-processamento**
   - Categorização de gravidade
   - Cálculo de total de vítimas
   - Cálculo de período relativo (ANTES/DEPOIS)
   - Cálculo de dias desde implementação

4. **Otimização**
   - Conversão de tipos de dados (int64 → int32/int8)
   - Conversão de tipos de dados (float64 → float32)
   - Conversão de tipos de dados (object → category)
   - Remoção de colunas desnecessárias

5. **Cache**
   - Geração de chave única baseada em dados e filtros
   - Verificação de cache existente
   - Salvamento em cache (TTL: 2 horas)
   - Retorno de dados otimizados

### Fluxo de Geração de Mapas

1. **Preparação de Dados**
   - Filtragem de faixas e sinistros
   - Separação de sinistros por período (ANTES/DEPOIS)
   - Preparação de geometrias para plotagem

2. **Criação do Mapa Base**
   - Inicialização do mapa Folium
   - Configuração de centro e zoom
   - Seleção de tiles (CartoDB positron)

3. **Adição de Elementos**
   - Plotagem de faixas existentes (linhas azuis)
   - Plotagem de faixas futuras (linhas verdes claras)
   - Adição de marcadores de sinistros (vermelho/verde)
   - Criação de grupos de marcadores

4. **Controles e Legenda**
   - Adição de controle de camadas
   - Criação de legenda explicativa
   - Adição de popups informativos

5. **Renderização**
   - Geração de HTML do mapa
   - Exibição no Streamlit
   - Atualização quando filtros mudam

---

## 🔧 Dependências e Tecnologias

### Bibliotecas Principais

- **Streamlit** (1.45.1): Framework web para aplicações Python interativas
- **Streamlit Folium** (0.25.0): Integração do Folium com Streamlit
- **GeoPandas** (1.1.0): Manipulação de dados geoespaciais
- **Pandas** (2.2.3): Manipulação e análise de dados
- **Folium** (0.19.5): Criação de mapas interativos
- **Plotly** (5.17.0): Criação de gráficos interativos
- **NumPy** (2.2.5): Computação numérica
- **Shapely** (2.1.0): Operações geométricas
- **PyProj** (3.7.1): Projeções cartográficas
- **psutil** (7.0.0): Monitoramento de sistema

### Tecnologias Utilizadas

1. **Streamlit**: Framework web para criação de aplicações interativas
2. **Folium**: Biblioteca para criação de mapas interativos baseados em Leaflet
3. **GeoPandas**: Extensão do Pandas para trabalhar com dados geoespaciais
4. **Plotly**: Biblioteca para criação de gráficos interativos
5. **Pandas**: Biblioteca fundamental para manipulação de dados
6. **NumPy**: Biblioteca para computação numérica eficiente
7. **Shapely**: Biblioteca para operações geométricas
8. **PyProj**: Biblioteca para projeções cartográficas

### Estrutura de Dados

#### GeoDataFrame de Faixas

**Colunas Principais**:
- `Principal`: Nome completo da faixa azul
- `Principal Base`: Nome base (sem numeração de implementação)
- `Zona de SP`: Zona geográfica de São Paulo
- `Extensão (KM)`: Extensão total em quilômetros
- `Data de Implementação`: Data de implementação da faixa
- `geometry`: Geometria da faixa (LineString)

#### GeoDataFrame de Sinistros

**Colunas Principais**:
- `id_sinistro`: Identificador único do sinistro
- `nome_faixa_azul`: Nome da faixa azul relacionada
- `data_acidente`: Data do acidente
- `data_implementacao_faixa`: Data de implementação da faixa
- `periodo_relativo`: Período relativo (ANTES ou DEPOIS)
- `gravidade`: Gravidade do acidente (Fatal, Grave, Leve, Não Disponível)
- `tipo_vitima`: Tipo de vítima (Condutor, Pedestre, Passageiro, etc.)
- `vitimas_fatais`: Número de vítimas fatais
- `vitimas_graves`: Número de vítimas graves
- `vitimas_leves`: Número de vítimas leves
- `latitude`: Latitude do acidente
- `longitude`: Longitude do acidente
- `geometry`: Geometria do acidente (Point)

---

## 📝 Notas Finais

### Exceções Especiais Implementadas

O sistema implementa exceções especiais para diferentes faixas azuis:

1. **Minhocão**: Sem validação espacial (apenas logradouro)
2. **Corredor Norte-Sul**: Estratégia inclusiva (logradouro + buffer)
3. **Avenida Jacu Pêssego**: Estratégia inclusiva similar ao Corredor Norte-Sul
4. **Outras faixas**: Buffer para validação espacial

### Métricas de Performance

- **Redução de memória**: 91.2% (com otimização de tipos)
- **TTL do cache**: 2 horas (7200 segundos)
- **Tempo de carregamento**: 2-3 segundos (com cache ativo)
- **Eficiência do cache**: Monitorada em tempo real

### Melhorias Futuras Sugeridas

1. **Clustering de marcadores**: Para áreas com muitos sinistros
2. **Compressão de dados**: Para reduzir tamanho de arquivos
3. **Plataforma disponivel na web**: Deixar a plataforma disponivel na web
4. **Banco de Dados Escalável**: Desenvolvimento de um banco de dados relacional ou geoespacial mais robusto, capacitado a armazenar grandes volumes de registros, permitindo consultas otimizadas e geração de insights de forma contínua.
5. **Módulo Administrativo**: Criação de uma interface dedicada a administradores, permitindo inserir novas informações de faixas, atualizar dados existentes e recalcular análises automaticamente. Esse módulo possibilitará que o sistema se mantenha atualizado e gere novos indicadores sem necessidade de ajustes manuais no código.