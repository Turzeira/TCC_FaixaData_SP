# Análise de Dados - Faixas Azuis de São Paulo

Este repositório contém todos os scripts e dados necessários para analisar a efetividade das faixas azuis de São Paulo.

## Estrutura do Projeto

```
analiseDeDados/
├── AcidentesFaixaAzul/           # Dados principais das faixas azuis
│   ├── Dados-Faixa-Azul/         # Dados CSV das faixas
│   ├── ShapeFile-Faixas_Azuis/   # Arquivos shapefile das geometrias
│   └── cache/                    # Cache de dados processados
├── Scripts/                      # Scripts organizados por categoria
│   ├── Analise/                  # Scripts de análise e gráficos
│   ├── GeracaoCSV/               # Scripts para gerar CSVs de acidentes
│   └── GeracaoMapas/             # Scripts para gerar mapas
├── base_motocicleta_filtrada (5).csv  # Base de dados de acidentes
├── requirements.txt              # Dependências Python
└── README.md                     # Este arquivo
```

## Instalação

1. Certifique-se de ter Python 3.8+ instalado
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Como Usar

### 1. Gerar CSVs de Acidentes Atribuídos

Primeiro, gere os CSVs com acidentes atribuídos às faixas azuis:

```bash
# Para buffer de 10m
cd Scripts/GeracaoCSV
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m.py

# Para buffer de 30m
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_30m.py

# Para buffer de 50m
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_50m.py
```

### 2. Gerar Análises e Gráficos

Após gerar os CSVs, execute as análises:

```bash
# Para buffer de 10m
cd ../Analise
python analise_graficos_csv_hibrido_10m.py

# Para buffer de 30m
python analise_graficos_csv_hibrido_30m.py

# Para buffer de 50m
python analise_graficos_csv_hibrido_50m.py
```

### 3. Gerar Mapas

Para gerar os mapas de visualização:

```bash
# Para gerar todos os mapas de uma vez
cd ../GeracaoMapas
python gerar_todos_os_mapas.py

# Ou gerar mapas individuais
python gerar_mapa_acidentes_antes_10m.py
python gerar_mapa_comparativo_10m.py
# ... outros mapas
```

## Tipos de Análise

### CSVs Gerados
- **Buffer 10m**: Análise com buffer de 10 metros
- **Buffer 30m**: Análise com buffer de 30 metros  
- **Buffer 50m**: Análise com buffer de 50 metros

### Mapas Gerados
- **Mapas ANTES**: Visualização de acidentes antes da implementação
- **Mapas DEPOIS**: Visualização de acidentes depois da implementação
- **Mapas Comparativos**: Comparação antes vs depois (verde=redução, vermelho=aumento)

### Análises Disponíveis
- Distribuição de acidentes por período
- Efetividade por faixa azul
- Análise por tipo de vítima
- Análise por gravidade dos acidentes
- Variação percentual por faixa
- Top 5 faixas com maior redução/aumento

## Estratégia de Atribuição

O sistema usa uma estratégia **INCLUSIVA HÍBRIDA**:

1. **Primeiro**: Filtrar por logradouro (quando disponível)
2. **Segundo**: Validar espacialmente com regras específicas por faixa:
   - **Minhocão**: Apenas logradouro (sem validação espacial)
   - **Corredor Norte-Sul**: Estratégia inclusiva anterior
   - **Outras faixas**: Buffer para validação espacial
3. **Terceiro**: Usar buffer para acidentes sem logradouro
4. **Combinar**: Ambos os métodos com validação específica

## Dependências Principais

- pandas
- geopandas
- folium
- matplotlib
- numpy
- shapely
- scipy

## Arquivos de Saída

Os scripts geram:
- **CSVs**: `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_[buffer]m.csv`
- **Mapas HTML**: `mapa_[tipo]_[buffer]m.html`
- **Estatísticas**: `estatisticas_csv_hibrido_[buffer]m.csv`

## Suporte

Para dúvidas ou problemas, verifique:
1. Se todos os arquivos de dados estão presentes
2. Se as dependências foram instaladas corretamente
3. Se os caminhos dos arquivos estão corretos

## Notas Importantes

- Execute sempre os scripts de geração de CSV antes das análises
- Os mapas são salvos em formato HTML e podem ser visualizados no navegador
- Os CSVs contêm informações detalhadas sobre cada acidente atribuído
- O sistema mantém rastreabilidade do método de atribuição usado
