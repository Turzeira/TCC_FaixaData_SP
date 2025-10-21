# Integração de Sinistros no Mapa das Faixas Azuis

## Visão Geral

Os sinistros (acidentes) agora são exibidos diretamente no mapa principal das faixas azuis, proporcionando uma visualização integrada e completa da relação entre as faixas e os acidentes.

## Funcionalidades Implementadas

### 🗺️ **Marcadores de Sinistros no Mapa**

#### **Cores dos Marcadores:**
- 🔴 **Marcadores Vermelhos**: Sinistros ocorridos **ANTES** da implementação da faixa azul
- 🟢 **Marcadores Verdes**: Sinistros ocorridos **DEPOIS** da implementação da faixa azul

#### **Ícones por Gravidade:**
- ⚠️ **Exclamation Triangle**: Sinistros com vítimas fatais
- ⚠️ **Exclamation**: Sinistros com vítimas graves
- ℹ️ **Info Sign**: Sinistros com vítimas leves ou sem vítimas

### 📊 **Informações dos Popups**

Cada marcador de sinistro exibe um popup detalhado com:
- **ID do Sinistro**: Identificador único
- **Faixa Azul**: Nome da faixa relacionada
- **Data do Acidente**: Data formatada (dd/mm/aaaa)
- **Período**: Antes ou depois da implementação
- **Tipo de Vítima**: Condutor, Pedestre, Passageiro, etc.
- **Gravidade**: Fatal, Grave, Leve, Sem vítimas
- **Detalhes das Vítimas**: Quantidade por tipo (fatais, graves, leves)
- **Logradouro**: Rua onde ocorreu o acidente

### 🎛️ **Controle de Camadas**

O mapa inclui um controle de camadas que permite:
- **Mostrar/Ocultar**: Sinistros antes da implementação
- **Mostrar/Ocultar**: Sinistros depois da implementação
- **Visualização Combinada**: Ver ambos os períodos simultaneamente

### 🔍 **Filtros Integrados**

Os sinistros no mapa respeitam todos os filtros aplicados:
- **Raio de Atribuição**: 10m, 30m ou 50m
- **Faixas Selecionadas**: Apenas sinistros das faixas filtradas
- **Período Relativo**: Antes, depois ou ambos
- **Gravidade**: Por tipo de gravidade do acidente
- **Tipo de Vítima**: Por categoria de vítima
- **Período de Datas**: Por intervalo de datas

## Como Usar

### 1. **Aplicar Filtros**
- Selecione o raio de atribuição desejado (10m, 30m ou 50m)
- Aplique filtros específicos conforme necessário
- Os sinistros no mapa serão atualizados automaticamente

### 2. **Navegar no Mapa**
- Use o controle de camadas para mostrar/ocultar períodos
- Clique nos marcadores para ver detalhes dos sinistros
- Faça zoom para visualizar áreas específicas

### 3. **Interpretar os Dados**
- **Vermelho vs Verde**: Compare a distribuição antes e depois
- **Tamanho dos Ícones**: Identifique sinistros mais graves
- **Concentração**: Observe áreas com maior incidência de acidentes

## Legenda Visual

```
🔵 Linhas Azuis    = Faixas azuis existentes
🟢 Linhas Verdes   = Faixas azuis futuras (se habilitadas)
🔴 Marcadores Vermelhos = Sinistros ANTES da implementação
🟢 Marcadores Verdes = Sinistros DEPOIS da implementação
⚠️ Ícones Grandes = Sinistros com vítimas fatais
⚠️ Ícones Médios = Sinistros com vítimas graves
ℹ️ Ícones Pequenos = Sinistros leves ou sem vítimas
```

## Benefícios da Integração

### 📈 **Análise Visual Imediata**
- Identificação rápida de padrões espaciais
- Comparação visual entre antes e depois
- Localização de pontos críticos

### 🎯 **Tomada de Decisão**
- Evidência visual da efetividade das faixas
- Identificação de áreas que precisam de intervenção
- Suporte para planejamento urbano

### 🔄 **Interatividade**
- Filtros em tempo real
- Popups informativos
- Controle de camadas flexível

## Dados Exibidos

### **Estatísticas por Raio:**
- **10m**: ~467 sinistros em 30 faixas
- **30m**: ~823 sinistros em 30 faixas
- **50m**: ~1.035 sinistros em 30 faixas

### **Distribuição Temporal:**
- Sinistros antes da implementação
- Sinistros depois da implementação
- Análise de redução de acidentes

## Aspectos Técnicos

### **Performance:**
- Renderização otimizada com grupos de marcadores
- Cache de dados para carregamento rápido
- Controle de camadas para melhor performance

### **Compatibilidade:**
- Integração com sistema de filtros existente
- Preservação da funcionalidade original do mapa
- Interface responsiva e intuitiva

### **Manutenibilidade:**
- Código modular e bem documentado
- Fácil adição de novos tipos de marcadores
- Extensibilidade para futuras funcionalidades

## Próximas Melhorias

- [ ] Clustering de marcadores para áreas com muitos sinistros
- [ ] Animações temporais para mostrar evolução
- [ ] Filtros por horário do dia
- [ ] Integração com dados meteorológicos
- [ ] Exportação de mapas personalizados
