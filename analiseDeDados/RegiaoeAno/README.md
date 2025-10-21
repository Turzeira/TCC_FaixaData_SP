# RegiaoeAno - Análise Regional e Temporal de Acidentes

## 📋 Descrição

Esta pasta contém scripts e dados para análise da distribuição espacial e temporal dos acidentes de trânsito em São Paulo, com foco nas 5 regiões administrativas da cidade e na evolução temporal dos acidentes por ano.

## 🗂️ Estrutura de Arquivos

```
RegiaoeAno/
├── README.md                                    # Este arquivo
├── analiseRegiao.py                            # 📊 Análise por região
├── analiseRegiaoProporcional.py               # 📈 Análise proporcional
├── analiseAno.py                              # 📅 Análise temporal
├── base_motocicleta_filtrada (5).csv          # 🚨 Base de acidentes
├── SIRGAS_REGIAO5.shp                         # 🗺️ Shapefile das regiões
├── SIRGAS_REGIAO5.dbf                         # 📋 Tabela de atributos
└── SIRGAS_REGIAO5.shx                         # 🔍 Índice espacial
```

## 🗺️ Dados Geográficos

### Shapefile das Regiões
Contém as geometrias das 5 regiões administrativas de São Paulo:

#### Arquivos do Shapefile
- **`SIRGAS_REGIAO5.shp`**: Geometrias das regiões (polígonos)
- **`SIRGAS_REGIAO5.dbf`**: Tabela de atributos das regiões
- **`SIRGAS_REGIAO5.shx`**: Índice espacial

#### Informações das Regiões
- **Sistema de Coordenadas**: SIRGAS 2000 (EPSG:31983)
- **Projeção**: UTM Zone 23S
- **Geometria**: Polygon (polígonos representando as regiões)
- **Total de Regiões**: 5 regiões administrativas

#### Regiões Administrativas
1. **Centro**: Região central da cidade
2. **Leste**: Região leste de São Paulo
3. **Norte**: Região norte de São Paulo
4. **Oeste**: Região oeste de São Paulo
5. **Sul**: Região sul de São Paulo

### Base de Dados
- **`base_motocicleta_filtrada (5).csv`**: Base de acidentes com motocicletas
- **Total de Acidentes**: ~187.000 registros
- **Período**: Anos disponíveis na base de dados
- **Campos**: Coordenadas, data, tipo de vítima, gravidade, etc.

## 🔍 Scripts de Análise

### `analiseRegiao.py`
**Análise de distribuição por região administrativa**

- **Objetivo**: Analisar a distribuição espacial dos acidentes por região
- **Metodologia**: 
  - Spatial join entre pontos de acidentes e geometrias das regiões
  - Contagem de acidentes por região
  - Geração de gráfico de barras comparativo
- **Saídas**: 
  - Gráfico de barras com acidentes por região
  - Estatísticas de distribuição
  - Informações detalhadas das regiões

#### Funcionalidades
- Carregamento automático do shapefile
- Verificação de colunas disponíveis
- Fallback para nomes padrão das regiões
- Configuração automática do CRS
- Geração de gráfico comparativo

### `analiseRegiaoProporcional.py`
**Análise proporcional e densidade por região**

- **Objetivo**: Analisar densidade e proporções de acidentes por região
- **Metodologia**: 
  - Cálculo de acidentes por km²
  - Análise proporcional considerando área
  - Normalização por área das regiões
- **Saídas**: 
  - Gráfico de densidade por região
  - Análise proporcional
  - Comparação normalizada

#### Métricas Calculadas
- **Densidade**: Acidentes por km²
- **Proporção**: Percentual de acidentes por região
- **Área**: Área de cada região em km²
- **Concentração**: Nível de concentração de acidentes

### `analiseAno.py`
**Análise temporal dos acidentes**

- **Objetivo**: Analisar a evolução temporal dos acidentes
- **Metodologia**: 
  - Agrupamento por ano
  - Análise de tendências temporais
  - Identificação de padrões sazonais
- **Saídas**: 
  - Gráfico de evolução temporal
  - Estatísticas por ano
  - Análise de tendências

#### Funcionalidades
- Busca automática do arquivo de dados
- Múltiplos caminhos de busca
- Processamento de datas
- Geração de gráfico temporal
- Análise de tendências

## 🚀 Como Usar

### 1. Execução Individual de Scripts

```bash
# Navegar para a pasta
cd analiseDeDados/RegiaoeAno

# Análise por região
python analiseRegiao.py

# Análise proporcional
python analiseRegiaoProporcional.py

# Análise temporal
python analiseAno.py
```

### 2. Execução a partir da Raiz

```bash
# A partir do diretório raiz do projeto
python analiseDeDados/RegiaoeAno/analiseRegiao.py
python analiseDeDados/RegiaoeAno/analiseRegiaoProporcional.py
python analiseDeDados/RegiaoeAno/analiseAno.py
```

### 3. Uso Programático

```python
# Análise por região
import analiseRegiao
analiseRegiao.carregar_dados()
analiseRegiao.gerar_grafico()

# Análise temporal
import analiseAno
analiseAno.carregar_dados()
analiseAno.gerar_grafico_temporal()
```

## 📈 Metodologia de Análise

### 1. Análise Espacial
- **Spatial Join**: Cruzamento entre pontos de acidentes e geometrias das regiões
- **Contagem**: Número de acidentes por região
- **Densidade**: Acidentes por km²
- **Proporção**: Percentual de acidentes por região

### 2. Análise Temporal
- **Agrupamento**: Por ano de ocorrência
- **Tendências**: Identificação de crescimento/redução
- **Padrões**: Análise de sazonalidade
- **Evolução**: Mudanças ao longo do tempo

### 3. Análise Proporcional
- **Normalização**: Por área das regiões
- **Comparação**: Entre regiões de diferentes tamanhos
- **Densidade**: Concentração de acidentes
- **Risco**: Nível de risco por região

## 📊 Resultados Esperados

### Análise Regional
- **Gráfico de Barras**: Distribuição de acidentes por região
- **Estatísticas**: Número total por região
- **Ranking**: Regiões com mais/menos acidentes
- **Insights**: Identificação de regiões problemáticas

### Análise Proporcional
- **Gráfico de Densidade**: Acidentes por km²
- **Comparação Normalizada**: Entre regiões
- **Análise de Risco**: Nível de risco relativo
- **Recomendações**: Foco em regiões de alta densidade

### Análise Temporal
- **Gráfico Temporal**: Evolução ano a ano
- **Tendências**: Crescimento/redução ao longo do tempo
- **Padrões**: Identificação de sazonalidade
- **Projeções**: Tendências futuras

## 🔧 Configurações

### Parâmetros Principais
```python
# Configurações de visualização
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

# Sistema de coordenadas
CRS_PADRAO = 'EPSG:31983'  # SIRGAS 2000

# Caminhos de busca
caminhos_possiveis = [
    'base_motocicleta_filtrada (5).csv',
    '../base_motocicleta_filtrada (5).csv',
    '../../analiseDeDados/base_motocicleta_filtrada (5).csv'
]
```

### Configurações de Região
```python
# Nomes padrão das regiões (fallback)
nomes_padrao = {
    1: 'Centro',
    2: 'Leste', 
    3: 'Norte',
    4: 'Oeste',
    5: 'Sul'
}
```

## 📋 Dependências

### Bibliotecas Principais
```python
pandas          # Manipulação de dados
geopandas       # Análise espacial
matplotlib      # Visualizações
numpy           # Computação numérica
shapely         # Geometrias espaciais
```

### Instalação
```bash
pip install pandas geopandas matplotlib numpy shapely
```

## 🔍 Interpretação dos Resultados

### Distribuição Regional
- **Alta Concentração**: Regiões com muitos acidentes
- **Baixa Concentração**: Regiões com poucos acidentes
- **Padrões Espaciais**: Identificação de hotspots

### Análise Proporcional
- **Alta Densidade**: Regiões com muitos acidentes por km²
- **Baixa Densidade**: Regiões com poucos acidentes por km²
- **Risco Relativo**: Comparação entre regiões

### Evolução Temporal
- **Crescimento**: Aumento de acidentes ao longo dos anos
- **Redução**: Diminuição de acidentes ao longo dos anos
- **Estabilidade**: Manutenção dos níveis
- **Sazonalidade**: Padrões recorrentes

## 📊 Exemplos de Saída

### Análise Regional
```
🔍 Colunas disponíveis no shapefile:
['ID', 'COD_REG_5', 'NOME', 'AREA']

🔍 Informações das regiões do shapefile:
   ID: 1, COD_REG_5: 1, NOME: Centro, AREA: 45.23
   ID: 2, COD_REG_5: 2, NOME: Leste, AREA: 123.45
   ID: 3, COD_REG_5: 3, NOME: Norte, AREA: 98.76
   ID: 4, COD_REG_5: 4, NOME: Oeste, AREA: 87.34
   ID: 5, COD_REG_5: 5, NOME: Sul, AREA: 156.78

📊 Distribuição de acidentes por região:
   Centro: 15,432 acidentes
   Leste: 28,765 acidentes
   Norte: 22,341 acidentes
   Oeste: 19,876 acidentes
   Sul: 31,234 acidentes
```

### Análise Temporal
```
📅 Análise temporal dos acidentes:
   2018: 45,234 acidentes
   2019: 47,891 acidentes
   2020: 42,156 acidentes
   2021: 38,765 acidentes
   2022: 41,234 acidentes

📈 Tendência: Redução de 8.8% entre 2019 e 2021
```

## 🚨 Solução de Problemas

### Erro: "Arquivo não encontrado"
- Verificar se o arquivo CSV está presente
- Confirmar caminhos relativos
- O script tenta múltiplos caminhos automaticamente

### Erro: "CRS não definido"
- Sistema define automaticamente como EPSG:31983
- Verificar arquivo `.prj` se necessário

### Erro: "Dependência não encontrada"
- Instalar dependências: `pip install -r requirements.txt`
- Verificar versão do Python (3.8+)

### Gráficos não aparecem
- Configurar backend do matplotlib
- Em ambientes sem display: `plt.switch_backend('Agg')`

### Shapefile corrompido
- Verificar integridade dos arquivos .shp, .dbf, .shx
- Regenerar shapefile se necessário

## 📞 Suporte

Para dúvidas ou problemas:
1. Verificar estrutura de arquivos
2. Consultar logs de erro
3. Verificar dependências instaladas
4. Executar testes de configuração
5. Consultar documentação principal do projeto

## 📚 Referências Técnicas

- **Sistema de Coordenadas**: SIRGAS 2000 (EPSG:31983)
- **Projeção**: UTM Zone 23S
- **Formato de Dados**: CSV, Shapefile
- **Análise Espacial**: Geopandas, Shapely
- **Visualização**: Matplotlib

## 🎯 Objetivos das Análises

### Análise Regional
- Identificar regiões com maior concentração de acidentes
- Comparar distribuição espacial
- Orientar políticas públicas regionais

### Análise Proporcional
- Normalizar comparações entre regiões
- Calcular densidade de acidentes
- Identificar regiões de maior risco

### Análise Temporal
- Identificar tendências temporais
- Avaliar efetividade de políticas
- Projetar cenários futuros

---

**Desenvolvido para análise regional e temporal de acidentes na cidade de São Paulo**
