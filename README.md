# FaixaData — Sistema de Análise das Faixas Azuis de São Paulo

**Trabalho de Conclusão de Curso | UNESP | Data Analytics & Geospatial Intelligence**

## Visão geral

O FaixaData é uma plataforma interativa de análise de dados
desenvolvida como Trabalho de Conclusão de Curso do Bacharelado
em Sistemas de Informação da Universidade Estadual Paulista (UNESP).

A aplicação integra dados de mobilidade urbana, acidentes de trânsito
e informações geoespaciais para apoiar a avaliação da efetividade
das Faixas Azuis destinadas aos motociclistas na cidade de São Paulo.

O projeto transforma dados científicos em indicadores, mapas
interativos e visualizações analíticas, facilitando a exploração
das informações e apoiando a tomada de decisão baseada em dados.

## Problema

A implementação das Faixas Azuis trouxe a necessidade de compreender
seus impactos sobre a segurança dos motociclistas.

Entretanto, a análise dessas informações envolve diferentes bases
de dados, coordenadas geográficas, períodos de implementação e
critérios de atribuição espacial dos sinistros.

A exploração isolada dessas informações dificulta a identificação
de padrões, a comparação entre corredores e a interpretação dos
resultados.

## Solução

Desenvolvimento de uma plataforma analítica que centraliza o
processamento, a visualização e a interpretação dos dados em
uma interface interativa.

O FaixaData permite analisar as Faixas Azuis individualmente
ou de forma consolidada, aplicar filtros, explorar indicadores
e comparar a quantidade de sinistros antes e depois da
implementação das intervenções.

A aplicação combina técnicas de análise de dados, inteligência
geoespacial, visualização interativa e otimização de desempenho.

## Principais funcionalidades

- Mapeamento das Faixas Azuis existentes e futuras.
- Visualização geográfica dos sinistros de trânsito.
- Filtros por zona, avenida e características dos sinistros.
- Análises espaciais com buffers de 10, 30 e 50 metros.
- Indicadores estatísticos e resumos consolidados.
- Comparação de sinistros antes e depois da implementação.
- Análise por gravidade e tipo de vítima.
- Identificação das faixas com maiores aumentos e reduções.
- Mapas temáticos de evolução dos acidentes.
- Exportação de dados e arquivos geoespaciais.
- Alternância entre temas claro e escuro.
- Mecanismos de cache e otimização de desempenho.

## Resultados

A plataforma permite transformar dados georreferenciados em
informações analíticas acessíveis, facilitando a identificação
de padrões e diferenças entre as Faixas Azuis analisadas.

Na visualização comparativa apresentada, utilizando um buffer
de 30 metros, foram observados os seguintes resultados:

| Indicador | Resultado |
|---|---:|
| Faixas analisadas | 30 |
| Sinistros antes da implementação | 437 |
| Sinistros depois da implementação | 391 |
| Variação absoluta | -46 |
| Variação percentual | -10,5% |
| Faixas com diminuição | 13 |
| Faixas sem variação | 6 |
| Faixas com aumento | 11 |

Os resultados demonstram a importância de avaliar tanto os
indicadores consolidados quanto o comportamento individual
dos corredores analisados.

Esses números correspondem ao recorte e aos critérios utilizados
na visualização apresentada. A comparação antes e depois não
constitui, isoladamente, uma demonstração de causalidade.

## Visualizações da aplicação

### 1. Interface principal

Ambiente integrado de análise, com filtros geográficos,
visualização das Faixas Azuis, distribuição dos sinistros
e funcionalidades de exportação.

![Interface principal do FaixaData](docs/images/01-interface-principal.png)

### 2. Mapa comparativo de efetividade

Visualização espacial da evolução dos sinistros, permitindo
identificar corredores com diminuição, estabilidade ou aumento
de ocorrências.

A análise combina indicadores quantitativos com inteligência
geoespacial para facilitar a interpretação dos resultados.

![Mapa comparativo de efetividade](docs/images/02-mapa-comparativo-faixas.png)

*Dados cartográficos: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).*

### 3. Identificação de pontos críticos

Análise das cinco faixas com maior aumento absoluto de sinistros,
considerando o critério mínimo de dois acidentes anteriores
à implementação.

A visualização permite identificar situações que merecem
investigações adicionais, complementando os resultados
consolidados da pesquisa.

![Top 5 faixas com maior aumento de sinistros](docs/images/03-top5-maior-aumento.png)

## Metodologia

O projeto utiliza técnicas de processamento e integração
de dados georreferenciados para relacionar os sinistros
de trânsito às Faixas Azuis.

O fluxo analítico contempla:

1. Coleta e organização das bases de dados.
2. Limpeza e padronização das informações.
3. Processamento das geometrias e coordenadas.
4. Atribuição espacial dos sinistros às faixas.
5. Separação dos períodos anteriores e posteriores.
6. Consolidação dos indicadores estatísticos.
7. Visualização interativa dos resultados.

## Arquitetura da aplicação

A aplicação possui uma arquitetura modular, separando
responsabilidades de processamento, visualização,
estatísticas, filtros e otimização de desempenho.

~~~
TCC_FaixaData_SP/
├── app/
│   ├── core/
│   ├── estatisticas/
│   ├── faixas/
│   ├── mapa/
│   └── sinistros/
├── analiseDeDados/
├── config/
├── data/
├── geodata/
├── cache/
├── scripts/
├── visualizacoes/
├── docs/
│   ├── images/
│   └── documentacao-tecnica-original.md
├── run_app.py
├── executar_app.sh
├── executar_app.bat
├── requirements.txt
└── requirements-macos.lock.txt
~~~

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento e processamento de dados |
| Pandas | Manipulação e análise de dados |
| NumPy | Operações numéricas |
| GeoPandas | Processamento geoespacial |
| Shapely | Manipulação de geometrias |
| PyProj | Sistemas de referência e projeções |
| Pyogrio | Leitura e escrita de dados geoespaciais |
| Streamlit | Interface interativa |
| Folium | Mapas interativos |
| Plotly | Visualizações e gráficos analíticos |
| OpenStreetMap | Base cartográfica |
| OpenRouteService | Processamento complementar de rotas |
| Git | Controle de versão |

## Competências demonstradas

- Data Analytics.
- Business Intelligence.
- Análise e visualização de dados.
- Inteligência geoespacial.
- Desenvolvimento de soluções analíticas.
- Processamento e integração de dados.
- Definição e interpretação de indicadores.
- Resolução de problemas.
- Desenvolvimento de aplicações Python.
- Otimização de desempenho.
- Pesquisa científica aplicada.

## Instalação e execução

### Pré-requisitos

- Python 3.12.
- Git.
- Conexão com a internet para carregamento dos mapas.

Clone o repositório, caso possua acesso:

~~~bash
git clone https://github.com/Turzeira/TCC_FaixaData_SP.git
cd TCC_FaixaData_SP
~~~

### macOS — ambiente homologado

Crie um ambiente virtual utilizando Python 3.12:

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
~~~

Instale as dependências homologadas:

~~~bash
python -m pip install -r requirements-macos.lock.txt
python -m pip check
~~~

Execute a aplicação:

~~~bash
./executar_app.sh
~~~

### Windows

Com Python 3.12 instalado:

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\executar_app.bat
~~~

### Linux

Com Python 3.12 e suporte a ambientes virtuais instalados:

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./executar_app.sh
~~~

As instruções para Windows e Linux estão disponíveis, mas
esses ambientes ainda não foram homologados após as
atualizações de compatibilidade.

### Inicialização manual

Com o ambiente virtual ativo, também é possível executar:

~~~bash
python -m streamlit run run_app.py --server.address=127.0.0.1
~~~

A aplicação estará disponível por padrão em:

http://localhost:8501

## Configuração da API

A visualização dos dados já processados não necessita de uma
chave pessoal do OpenRouteService.

Para executar o conversor de rotas que depende desse serviço,
configure a variável de ambiente:

~~~bash
export OPENROUTESERVICE_API_KEY="SUA_CHAVE"
~~~

No Windows, utilizando PowerShell:

~~~powershell
$env:OPENROUTESERVICE_API_KEY="SUA_CHAVE"
~~~

O arquivo .env.example documenta a variável necessária.
A aplicação não carrega automaticamente esse arquivo.

Credenciais reais não devem ser adicionadas ao repositório.

## Segurança e reprodutibilidade

O projeto passou por um processo de revisão de segurança,
organização do código e atualização de compatibilidade.

Entre as melhorias realizadas estão:

- Remoção de credenciais fixas do código atual.
- Tratamento do histórico Git local.
- Utilização de variáveis de ambiente.
- Proteção de arquivos locais por meio do .gitignore.
- Separação dos caches gerados durante a execução.
- Registro das versões das dependências homologadas.
- Substituição dos mapas de fundo da CARTO por OpenStreetMap.
- Disponibilização de inicializadores portáveis.

## Homologação funcional

A aplicação foi homologada localmente em dezembro de 2026
em um computador macOS com arquitetura Apple Silicon.

| Componente | Ambiente homologado |
|---|---|
| Sistema operacional | macOS |
| Arquitetura | ARM64 |
| Python | 3.12.16 |
| Streamlit | 1.51.0 |
| Folium | 0.19.5 |

Os testes funcionais realizados contemplaram a interface,
os mapas, os filtros, os indicadores, as exportações,
a alternância de temas e o desempenho da aplicação.

A integração externa com o OpenRouteService permanece
pendente de validação com uma nova credencial.

## Documentação técnica

A documentação original do projeto foi preservada em:

[Documentação técnica original](docs/documentacao-tecnica-original.md)

## Contexto acadêmico

**Instituição:** Universidade Estadual Paulista (UNESP)

**Curso:** Bacharelado em Sistemas de Informação

**Natureza:** Trabalho de Conclusão de Curso

**Área:** Análise de dados, inteligência geoespacial
e mobilidade urbana

**Ano de conclusão:** 2025

## Autor

**Arthur Nunes Ribeiro**

Bacharel em Sistemas de Informação pela UNESP.

Projeto acadêmico voltado à aplicação de tecnologia e
análise de dados na solução de problemas reais de
mobilidade urbana e segurança viária.

---

*Projeto desenvolvido para fins acadêmicos e de pesquisa.
A utilização e redistribuição das bases de dados devem
respeitar as condições estabelecidas por suas fontes originais.*


<!-- homologacao-tecnica-2026 -->

## Compatibilidade e homologação técnica

Em dezembro de 2026, o projeto passou por uma revisão
de compatibilidade, segurança e reprodutibilidade,
preservando os dados e os resultados científicos originais.

- Python 3.12.16.
- Ambiente virtual independente.
- OpenRouteService 2.3.3.
- Dependências homologadas registradas em lockfile.
- Aplicação Streamlit validada no macOS.
- Integração com o endpoint atualizado da API.


### Integração com OpenRouteService

A visualização das bases geoespaciais já processadas
não exige uma chave de API pessoal.

O processamento de novas rotas requer uma credencial
própria do OpenRouteService, disponível em:

https://account.heigit.org/manage/key

A credencial deve ser fornecida pela variável de
ambiente `OPENROUTESERVICE_API_KEY`.

Endpoint utilizado:

`https://api.heigit.org/openrouteservice`

Nenhuma credencial real deve ser adicionada ao
código-fonte ou ao repositório.

No macOS, é possível recuperar uma credencial
previamente armazenada no Keychain:

```bash
export OPENROUTESERVICE_API_KEY="$(security find-generic-password -a "$USER" -s "OpenRouteService.Portfolio" -w)"
```

Após a utilização, remova a variável:

```bash
unset OPENROUTESERVICE_API_KEY
```

O conversor realiza operações de gravação.
Antes de processar novas rotas, recomenda-se revisar
os diretórios configurados e trabalhar com cópias
das bases originais.

### Resultados da homologação do conversor

O teste foi realizado com uma rota de referência,
utilizando arquivos temporários e uma consulta real
ao OpenRouteService.

| Validação | Resultado |
| --- | --- |
| Autenticação na API | Aprovada |
| Tempo da consulta de referência | 0,76 segundo |
| Distância calculada | 3,404 km |
| Geometria | LineString |
| Vértices | 90 |
| Sistema de coordenadas | EPSG:4326 |
| Correspondência com a geometria da API | Aprovada |
| Reutilização do cache em memória | Aprovada |
| Novas consultas ao reutilizar o cache | 0 |
| Alterações nas bases científicas versionadas | Nenhuma |

A homologação foi realizada de forma isolada,
sem executar o processamento global das bases
nem substituir os resultados históricos.

Os tempos de resposta são observações pontuais,
não garantias de desempenho.

Os testes não constituem uma nova validação
estatística dos resultados da pesquisa.
