# Scripts - Ferramentas de Análise e Geração de Dados

## 📋 Descrição

Esta pasta contém **scripts organizados e especializados** para análise de dados, geração de CSVs e criação de mapas relacionados às faixas azuis na cidade de São Paulo. Os scripts estão organizados em três categorias principais, seguindo uma **metodologia híbrida inclusiva** para análise espacial.

## 🗂️ Estrutura de Arquivos

```
Scripts/
├── README.md                                    # Este arquivo
├── Analise/                                     # 📊 Scripts de Análise
│   ├── analise_graficos_csv_hibrido.py         # Análise geral
│   ├── analise_graficos_csv_hibrido_10m.py     # Análise com buffer 10m
│   ├── analise_graficos_csv_hibrido_30m.py     # Análise com buffer 30m
│   └── analise_graficos_csv_hibrido_50m.py     # Análise com buffer 50m
├── GeracaoCSV/                                  # 📁 Geração de Dados
│   ├── gerar_csv_acidentes_atribuidos_inclusivo_hibrido.py
│   ├── gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m.py
│   ├── gerar_csv_acidentes_atribuidos_inclusivo_hibrido_30m.py
│   ├── gerar_csv_acidentes_atribuidos_inclusivo_hibrido_50m.py
│   └── acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv
└── GeracaoMapas/                                # 🗺️ Geração de Mapas
    ├── gerar_mapa_acidentes_antes_10m.py
    ├── gerar_mapa_acidentes_antes_30m.py
    ├── gerar_mapa_acidentes_antes_50m.py
    ├── gerar_mapa_acidentes_depois_10m.py
    ├── gerar_mapa_acidentes_depois_30m.py
    ├── gerar_mapa_acidentes_depois_50m.py
    ├── gerar_mapa_comparativo_10m.py
    ├── gerar_mapa_comparativo_30m.py
    ├── gerar_mapa_comparativo_50m.py
    ├── gerar_mapa_comparativo_versoes.py
    ├── gerar_mapa_comparativo_versoes_10m.py
    ├── gerar_mapa_comparativo_versoes_30m.py
    ├── gerar_mapa_comparativo_versoes_50m.py
    ├── gerar_mapa_sinistros_funcional.py
    └── gerar_todos_os_mapas.py
```

## 🔧 Metodologia Híbrida Inclusiva

### **Estratégia de Atribuição Espacial**

Os scripts implementam uma **metodologia híbrida inclusiva** que balanceia precisão espacial com captura de dados:

#### 1. **Filtragem por Logradouro**
- Primeiro filtro baseado no nome da rua/avenida
- Validação quando dados de logradouro estão disponíveis
- Método mais preciso quando aplicável

#### 2. **Validação Espacial Específica por Faixa**
- **MINHOCÃO**: Apenas logradouro (sem validação espacial)
- **CORREDOR NORTE-SUL**: Estratégia inclusiva (logradouro + buffer como fallback)
- **OUTRAS FAIXAS**: Buffer maior (50m) para validação espacial

#### 3. **Buffers Diferenciados**
- **Buffer 50m**: Para acidentes com logradouro correspondente
- **Buffer 10m**: Para acidentes sem logradouro ou logradouro não correspondente
- **Validação Combinada**: Ambos os métodos com rastreabilidade

#### 4. **Tratamento de Exceções**
- **Minhocão**: Exclusão de coordenadas específicas problemáticas
- **Corredor Norte-Sul**: Exclusão de IDs específicos muito distantes
- **Eliminação de Duplicatas**: Mantém apenas um registro por sinistro

## 📊 Pasta Analise - Scripts de Análise

### **Objetivo Geral**
Gerar análises estatísticas e gráficos baseados nos CSVs gerados, fornecendo insights sobre a efetividade das faixas azuis.

### **Scripts Disponíveis**

#### `analise_graficos_csv_hibrido.py`
- **Buffer**: Configurável
- **Análises**: 
  - Distribuição de acidentes por período (antes/depois)
  - Efetividade por faixa azul
  - Análise por tipo de vítima
  - Análise por gravidade dos acidentes

#### `analise_graficos_csv_hibrido_10m.py`
- **Buffer**: 10 metros
- **Foco**: Análise de alta precisão espacial
- **Uso**: Para análises que requerem máxima precisão

#### `analise_graficos_csv_hibrido_30m.py`
- **Buffer**: 30 metros
- **Foco**: Análise balanceada
- **Uso**: Equilíbrio entre precisão e captura de dados

#### `analise_graficos_csv_hibrido_50m.py`
- **Buffer**: 50 metros
- **Foco**: Análise inclusiva
- **Uso**: Para capturar máximo número de acidentes relevantes

### **Principais Análises Geradas**
- 📈 **Distribuição Temporal**: Antes vs. depois da implementação
- 📊 **Efetividade por Faixa**: Redução, aumento ou neutralidade
- 👥 **Análise por Tipo de Vítima**: Motorista, passageiro, pedestre
- ⚠️ **Análise por Gravidade**: Fatal, grave, leve
- 🏆 **Rankings**: Top 5 faixas com maior redução/aumento

## 📁 Pasta GeracaoCSV - Geração de Dados

### **Objetivo Geral**
Processar a base de acidentes e gerar CSVs com acidentes atribuídos às faixas azuis usando diferentes buffers espaciais.

### **Scripts Disponíveis**

#### `gerar_csv_acidentes_atribuidos_inclusivo_hibrido.py`
- **Buffer**: Configurável
- **Metodologia**: Híbrida inclusiva
- **Saída**: CSV com todos os acidentes atribuídos

#### `gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m.py`
- **Buffer**: 10 metros
- **Precisão**: Alta
- **Uso**: Análises de máxima precisão espacial

#### `gerar_csv_acidentes_atribuidos_inclusivo_hibrido_30m.py`
- **Buffer**: 30 metros
- **Balanceamento**: Precisão vs. captura
- **Uso**: Análises equilibradas

#### `gerar_csv_acidentes_atribuidos_inclusivo_hibrido_50m.py`
- **Buffer**: 50 metros
- **Inclusividade**: Máxima captura
- **Uso**: Análises abrangentes

### **Nova Nomenclatura de Gravidade**
- **`vitimas_fatais`**: Vítimas com gravidade FATAL
- **`vitimas_graves`**: Vítimas com gravidade GRAVE
- **`vitimas_leves`**: Vítimas com gravidade LEVE
- **`vitimas_nao_disponivel`**: Vítimas com gravidade NÃO DISPONÍVEL

### **Rastreabilidade**
Cada registro inclui:
- **`metodo_atribuicao`**: Método usado para atribuir o acidente
- **`faixa_azul`**: Nome da faixa azul
- **`buffer_usado`**: Distância do buffer aplicado
- **`validacao_espacial`**: Se passou por validação espacial

## 🗺️ Pasta GeracaoMapas - Criação de Mapas

### **Objetivo Geral**
Gerar mapas interativos HTML mostrando a distribuição espacial dos acidentes e efetividade das faixas azuis.

### **Tipos de Mapas**

#### **Mapas de Acidentes ANTES**
- `gerar_mapa_acidentes_antes_10m.py`
- `gerar_mapa_acidentes_antes_30m.py`
- `gerar_mapa_acidentes_antes_50m.py`

**Características:**
- Faixas coloridas por quantidade de acidentes ANTES
- Paleta: Vermelho Neon → Laranja → Amarelo
- Foco: Situação pré-implementação

#### **Mapas de Acidentes DEPOIS**
- `gerar_mapa_acidentes_depois_10m.py`
- `gerar_mapa_acidentes_depois_30m.py`
- `gerar_mapa_acidentes_depois_50m.py`

**Características:**
- Faixas coloridas por quantidade de acidentes DEPOIS
- Paleta: Verde → Amarelo → Laranja
- Foco: Situação pós-implementação

#### **Mapas Comparativos**
- `gerar_mapa_comparativo_10m.py`
- `gerar_mapa_comparativo_30m.py`
- `gerar_mapa_comparativo_50m.py`

**Características:**
- Comparação lado a lado (antes vs. depois)
- Análise visual da efetividade
- Identificação de padrões espaciais

#### **Mapas de Versões Comparativas**
- `gerar_mapa_comparativo_versoes.py`
- `gerar_mapa_comparativo_versoes_10m.py`
- `gerar_mapa_comparativo_versoes_30m.py`
- `gerar_mapa_comparativo_versoes_50m.py`

**Características:**
- Comparação entre diferentes buffers
- Análise de sensibilidade espacial
- Validação de resultados

#### **Mapa Funcional de Sinistros**
- `gerar_mapa_sinistros_funcional.py`

**Características:**
- Mapa otimizado para análise funcional
- Foco em sinistros específicos
- Interface simplificada

#### **Gerador de Todos os Mapas**
- `gerar_todos_os_mapas.py`

**Características:**
- Execução automatizada de todos os mapas
- Geração em lote
- Otimização de recursos

## 🚀 Como Usar

### 1. **Execução Sequencial Recomendada**

```bash
# 1. Primeiro: Gerar CSVs
cd analiseDeDados/Scripts/GeracaoCSV
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m.py
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_30m.py
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_50m.py

# 2. Segundo: Gerar Análises
cd ../Analise
python analise_graficos_csv_hibrido_10m.py
python analise_graficos_csv_hibrido_30m.py
python analise_graficos_csv_hibrido_50m.py

# 3. Terceiro: Gerar Mapas
cd ../GeracaoMapas
python gerar_mapa_acidentes_antes_10m.py
python gerar_mapa_acidentes_depois_10m.py
python gerar_mapa_comparativo_10m.py
```

### 2. **Execução Automatizada**

```bash
# Executar análise completa (desde a raiz)
cd analiseDeDados
python executar_analise_completa.py
```

### 3. **Uso Programático**

```python
# Geração de CSV
from Scripts.GeracaoCSV.gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m import GeradorCSVAcidentesAtribuidosInclusivoHibrido

gerador = GeradorCSVAcidentesAtribuidosInclusivoHibrido()
gerador.carregar_dados()
gerador.processar_acidentes()
gerador.salvar_csv()

# Análise de gráficos
from Scripts.Analise.analise_graficos_csv_hibrido_10m import AnaliseGraficosCSVHibrido

analise = AnaliseGraficosCSVHibrido()
analise.carregar_dados()
analise.gerar_todos_graficos()

# Geração de mapas
from Scripts.GeracaoMapas.gerar_mapa_acidentes_antes_10m import GeradorMapaAcidentesAntes10m

gerador_mapa = GeradorMapaAcidentesAntes10m()
gerador_mapa.carregar_dados()
gerador_mapa.gerar_mapa()
```

## ⚙️ Configurações e Parâmetros

### **Buffers Espaciais**
```python
BUFFER_LOGRADOURO = 50  # metros para acidentes com logradouro
BUFFER_FALLBACK = 10    # metros para acidentes sem logradouro
BUFFER_ESPECIAL = 30    # metros para validação específica
```

### **Configurações de Visualização**
```python
# Cores para gráficos
CORES = {
    'antes': '#3498DB',      # Azul
    'depois': '#E74C3C',     # Vermelho
    'reducao': '#2ECC71',    # Verde
    'aumento': '#E74C3C',    # Vermelho
    'neutro': '#95A5A6'      # Cinza
}

# Configurações do matplotlib
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False
```

### **Configurações de Mapas**
```python
# Paletas de cores para mapas
PALETA_ANTES = ['#FF0000', '#FF4500', '#FFD700']  # Vermelho → Laranja → Amarelo
PALETA_DEPOIS = ['#00FF00', '#FFD700', '#FF4500'] # Verde → Amarelo → Laranja
PALETA_COMPARATIVO = ['#FF0000', '#00FF00']       # Vermelho → Verde
```

## 📊 Saídas e Resultados

### **Arquivos CSV Gerados**
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_10m.csv`
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_30m.csv`
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_50m.csv`

**Colunas Principais:**
- `id_sinistro`: Identificador único do sinistro
- `faixa_azul`: Nome da faixa azul
- `metodo_atribuicao`: Método usado para atribuição
- `buffer_usado`: Distância do buffer aplicado
- `periodo`: Antes ou depois da implementação
- `vitimas_fatais`, `vitimas_graves`, `vitimas_leves`: Contagem por gravidade

### **Gráficos Gerados**
- **Distribuição Temporal**: Antes vs. depois
- **Efetividade por Faixa**: Redução percentual
- **Análise por Tipo de Vítima**: Categorias específicas
- **Análise por Gravidade**: Severidade dos acidentes
- **Rankings**: Top 5 faixas com maior impacto

### **Mapas HTML Gerados**
- **Mapas Antes**: Situação pré-implementação
- **Mapas Depois**: Situação pós-implementação
- **Mapas Comparativos**: Análise visual da efetividade
- **Mapas de Versões**: Comparação entre buffers

## 🔧 Dependências

### **Bibliotecas Principais**
```python
pandas          # Manipulação de dados
geopandas       # Análise espacial
matplotlib      # Visualizações
seaborn         # Gráficos estatísticos
folium          # Mapas interativos
numpy           # Computação numérica
shapely         # Geometrias espaciais
scipy           # Estatísticas avançadas
```

### **Instalação**
```bash
pip install pandas geopandas matplotlib seaborn folium numpy shapely scipy
```

## 🔍 Interpretação dos Resultados

### **Análises de Efetividade**
- **Redução Positiva**: Faixas com diminuição de acidentes
- **Aumento**: Faixas com crescimento de acidentes (investigar causas)
- **Neutro**: Faixas sem mudança significativa

### **Análises Espaciais**
- **Alta Concentração**: Regiões com muitos acidentes
- **Baixa Concentração**: Regiões com poucos acidentes
- **Padrões Temporais**: Mudanças ao longo do tempo

### **Análises por Buffer**
- **Buffer 10m**: Máxima precisão, menor captura
- **Buffer 30m**: Equilíbrio entre precisão e captura
- **Buffer 50m**: Máxima captura, menor precisão

## 🚨 Solução de Problemas

### **Erro: "Arquivo CSV não encontrado"**
- Verificar se os scripts de geração de CSV foram executados
- Confirmar caminhos relativos
- Verificar permissões de arquivo

### **Erro: "Shapefile corrompido"**
- Verificar integridade dos arquivos .shp, .dbf, .shx
- Regenerar shapefile se necessário
- Verificar sistema de coordenadas

### **Erro: "Dependência não encontrada"**
- Instalar dependências: `pip install -r requirements.txt`
- Verificar versão do Python (3.8+)
- Atualizar bibliotecas se necessário

### **Gráficos não aparecem**
- Configurar backend do matplotlib
- Em ambientes sem display: `plt.switch_backend('Agg')`
- Verificar configurações de fontes

### **Mapas não carregam**
- Verificar arquivos HTML gerados
- Confirmar caminhos dos arquivos
- Testar em navegador diferente

## 📞 Suporte

Para dúvidas ou problemas:
1. Verificar estrutura de arquivos
2. Consultar logs de erro
3. Verificar dependências instaladas
4. Executar testes de configuração
5. Consultar documentação principal do projeto

## 📚 Referências Técnicas

- **Metodologia Híbrida**: Balanceamento entre precisão e captura
- **Análise Espacial**: Geopandas, Shapely
- **Visualização**: Matplotlib, Seaborn, Folium
- **Sistema de Coordenadas**: SIRGAS 2000 (EPSG:31983)

## 🎯 Objetivos dos Scripts

### **Geração de Dados**
- Processar base de acidentes
- Atribuir acidentes às faixas azuis
- Gerar CSVs estruturados
- Manter rastreabilidade

### **Análise Estatística**
- Calcular efetividade das faixas
- Identificar padrões temporais
- Analisar por categorias
- Gerar insights acionáveis

### **Visualização Espacial**
- Criar mapas interativos
- Mostrar distribuição espacial
- Facilitar análise visual
- Comunicar resultados

---

**Desenvolvido para análise completa e sistemática da efetividade das faixas azuis na cidade de São Paulo**
