# Análise de Sinistros - Faixas Azuis de São Paulo

## Visão Geral

Este módulo integra a análise de dados de sinistros (acidentes) relacionados às faixas azuis de São Paulo na aplicação Streamlit existente. A funcionalidade permite analisar a efetividade das faixas azuis através da comparação de acidentes antes e depois da implementação.

## Funcionalidades Implementadas

### 1. Carregamento e Processamento de Dados (`sinistros_processing.py`)

- **Carregamento de dados**: Suporte a três raios de atribuição (10m, 30m, 50m)
- **Processamento**: Conversão de coordenadas para geometria GeoPandas
- **Pré-processamento**: Categorização de gravidade e cálculo de métricas
- **Cache**: Utilização do cache do Streamlit para otimizar performance

### 2. Filtros Interativos (`sinistros_filters.py`)

- **Raio de atribuição**: Seleção entre 10m, 30m e 50m
- **Faixas azuis**: Filtro por faixas específicas
- **Período relativo**: Antes vs depois da implementação
- **Gravidade**: Filtro por tipo de gravidade (Fatal, Grave, Leve, NAO DISPONIVEL)
- **Tipo de vítima**: Filtro por categoria de vítima
- **Período de datas**: Filtro por intervalo de datas dos acidentes

### 3. Visualizações e Análises (`sinistros_visualizations.py`)

- **Timeline**: Gráfico de evolução temporal dos sinistros
- **Distribuição por gravidade**: Gráfico de pizza
- **Tipo de vítima**: Gráfico de barras
- **Comparação por faixa**: Análise antes vs depois com cálculo de redução percentual
- **Mapa geográfico**: Visualização espacial dos sinistros
- **Estatísticas detalhadas**: Distribuição por mês e dia da semana

## Estrutura dos Dados

### Arquivos de Entrada
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv`
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv`
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_50m.csv`

### Colunas Principais
- `id_sinistro`: Identificador único do sinistro
- `nome_faixa_azul`: Nome da faixa azul relacionada
- `periodo_relativo`: ANTES ou DEPOIS da implementação
- `data_acidente`: Data do acidente
- `data_implementacao_faixa`: Data de implementação da faixa
- `tipo_vitima`: Tipo de vítima (CONDUTOR, PEDESTRE, PASSAGEIRO, etc.)
- `vitimas_fatais`, `vitimas_graves`, `vitimas_leves`: Contadores de vítimas
- `latitude`, `longitude`: Coordenadas do acidente

## Interface do Usuário

### Layout Atualizado
1. **Cabeçalho**: Título do sistema
2. **Filtros das faixas** (coluna esquerda): Filtros existentes para faixas azuis
3. **Filtros de sinistros** (coluna direita): Novos filtros para análise de sinistros
4. **Análise de sinistros** (seção expandível): Visualizações e gráficos
5. **Mapa das faixas** (parte inferior): Mapa reposicionado para melhor UX

### Controles de Navegação
- Botão "Exibir Análise": Ativa as visualizações de sinistros
- Botão "Fechar Análise": Desativa as visualizações
- Filtros em tempo real: Atualização automática dos dados

## Métricas Disponíveis

### Resumo Estatístico
- Total de sinistros
- Vítimas fatais, graves e leves
- Distribuição por período (antes/depois)
- Número de faixas afetadas

### Análises Comparativas
- Redução percentual de acidentes por faixa
- Comparação temporal antes vs depois
- Ranking de faixas com mais sinistros

### Visualizações Geográficas
- Mapa interativo com localização dos sinistros
- Diferenciação visual por período (antes/depois)
- Tamanho dos pontos proporcional ao número de vítimas

## Dependências

### Novas Dependências
- `plotly`: Para criação de gráficos interativos
- `geopandas`: Para manipulação de dados geoespaciais (já existente)

### Arquivos Modificados
- `app.py`: Interface principal atualizada
- `requirements.txt`: Adicionada dependência do plotly

## Como Usar

1. **Selecionar raio de atribuição**: Escolha entre 10m, 30m ou 50m
2. **Aplicar filtros**: Use os filtros disponíveis para refinar a análise
3. **Exibir análise**: Clique em "Exibir Análise" para ver os gráficos
4. **Interpretar resultados**: Analise as visualizações e métricas apresentadas
5. **Exportar dados**: Use a funcionalidade de exportação existente

## Benefícios da Implementação

- **Análise integrada**: Dados de faixas e sinistros em uma única interface
- **Filtros dinâmicos**: Navegação intuitiva pelos dados
- **Visualizações ricas**: Gráficos interativos e mapas geográficos
- **Performance otimizada**: Cache e processamento eficiente
- **Interface limpa**: Mapa reposicionado para melhor experiência do usuário

## Considerações Técnicas

- **Cache**: Utilização do `@st.cache_data` para otimizar carregamento
- **Tratamento de erros**: Validação de dados e tratamento de exceções
- **Responsividade**: Interface adaptável a diferentes tamanhos de tela
- **Manutenibilidade**: Código modular e bem estruturado

## Próximos Passos

- Integração com análises estatísticas mais avançadas
- Exportação de relatórios de análise
- Alertas automáticos para padrões anômalos
- Integração com APIs de dados em tempo real
