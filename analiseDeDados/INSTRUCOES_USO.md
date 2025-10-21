# Instruções de Uso - Análise de Faixas Azuis

## 🚀 Início Rápido

### 1. Verificar Estrutura
```bash
python config.py
```

### 2. Executar Análise Completa
```bash
python executar_analise_completa.py
```

### 3. Executar Passo a Passo

#### Passo 1: Gerar CSVs de Acidentes
```bash
cd Scripts/GeracaoCSV
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_10m.py
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_30m.py
python gerar_csv_acidentes_atribuidos_inclusivo_hibrido_50m.py
```

#### Passo 2: Executar Análises
```bash
cd ../Analise
python analise_graficos_csv_hibrido_10m.py
python analise_graficos_csv_hibrido_30m.py
python analise_graficos_csv_hibrido_50m.py
```

#### Passo 3: Gerar Mapas
```bash
cd ../GeracaoMapas
python gerar_todos_os_mapas.py
```

## 📁 Estrutura de Arquivos

### Dados de Entrada
- `base_motocicleta_filtrada (5).csv` - Base de acidentes
- `AcidentesFaixaAzul/Dados-Faixa-Azul/` - Dados das faixas
- `AcidentesFaixaAzul/ShapeFile-Faixas_Azuis/` - Geometrias das faixas

### Scripts Organizados
- `Scripts/GeracaoCSV/` - Geração de CSVs
- `Scripts/Analise/` - Análises e gráficos
- `Scripts/GeracaoMapas/` - Geração de mapas

### Arquivos de Saída
- `acidentes_atribuidos_faixas_azuis_inclusivo_hibrido_[buffer]m.csv`
- `estatisticas_csv_hibrido_[buffer]m.csv`
- `mapa_[tipo]_[buffer]m.html`

## 🔧 Configurações

### Buffers Disponíveis
- **10m**: Análise mais restritiva
- **30m**: Análise intermediária
- **50m**: Análise mais inclusiva

### Tipos de Análise
- **Distribuição por período**: Antes vs depois
- **Efetividade**: Redução, aumento ou neutro
- **Tipo de vítima**: Análise por gravidade
- **Variação percentual**: Por faixa azul
- **Top 5**: Maiores reduções e aumentos

### Mapas Gerados
- **ANTES**: Intensidade de acidentes antes
- **DEPOIS**: Intensidade de acidentes depois
- **COMPARATIVO**: Evolução (verde=redução, vermelho=aumento)

## 🎯 Estratégia de Atribuição

### Métodos Utilizados
1. **LOGRADOURO_MINHAOCAO**: Minhocão (apenas logradouro)
2. **LOGRADOURO_CORREDOR**: Corredor Norte-Sul (logradouro)
3. **BUFFER_CORREDOR**: Corredor Norte-Sul (buffer)
4. **LOGRADOURO_HIBRIDO**: Outras faixas (logradouro + validação)
5. **BUFFER_HIBRIDO**: Buffer geral
6. **NEUTRO**: Faixas sem acidentes

### Validações Específicas
- **Minhocão**: Sem validação espacial
- **Corredor Norte-Sul**: Estratégia inclusiva anterior
- **Outras faixas**: Validação espacial com buffer

## 📊 Interpretação dos Resultados

### CSVs de Acidentes
- Cada linha = 1 acidente atribuído
- Campos: ID, faixa, período, coordenadas, vítimas, método
- Informações sobre período de análise

### Estatísticas
- Resumo quantitativo por faixa
- Variações percentuais
- Classificação de efetividade

### Mapas
- Visualização espacial das faixas
- Cores indicam intensidade ou evolução
- Popups com informações detalhadas

## 🚨 Solução de Problemas

### Erro: Arquivo não encontrado
- Verificar se está na pasta correta
- Executar `python config.py` para verificar estrutura

### Erro: Dependências
- Instalar: `pip install -r requirements.txt`

### Erro: Memória
- Executar scripts um por vez
- Usar buffer menor (10m) primeiro

### Erro: Caminhos
- Verificar se todos os arquivos de dados estão presentes
- Confirmar estrutura de pastas

## 📈 Próximos Passos

1. **Análise dos Resultados**
   - Abrir mapas HTML no navegador
   - Analisar CSVs em Excel ou similar
   - Interpretar estatísticas

2. **Visualização**
   - Mapas interativos com Folium
   - Gráficos com Matplotlib
   - Análises estatísticas

3. **Relatórios**
   - Documentar descobertas
   - Identificar faixas mais/menos efetivas
   - Propor melhorias

## 🔍 Dicas de Uso

### Para Análise Rápida
- Use buffer 10m para precisão
- Execute apenas scripts essenciais
- Foque nas faixas com mais acidentes

### Para Análise Completa
- Execute todos os buffers
- Gere todos os mapas
- Compare resultados entre buffers

### Para Publicação
- Use resultados do buffer 30m ou 50m
- Inclua mapas comparativos
- Documente metodologia

## 📞 Suporte

Para dúvidas ou problemas:
1. Verificar este arquivo
2. Consultar `README.md`
3. Verificar `config.py`
4. Executar testes de estrutura
