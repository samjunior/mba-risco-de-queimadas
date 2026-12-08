# Risco diário de queimadas no Brasil
**Samuel Pereira dos Santos Junior · Projeto final do MBA TripleTen · Entrega 1**

Quais municípios priorizar na triagem de alertas no início de cada dia? Este projeto prepara uma base municipal diária para estimar três níveis de ocorrência de focos detectados por satélite. O nível observado é uma aproximação operacional do risco. O horizonte é um dia e as entradas meteorológicas são da véspera.

**[Ler a análise exploratória com os resultados e os gráficos](01_diagnostico_e_preparacao.ipynb)**

## O que a primeira etapa mostrou

- O calendário cobre 572 municípios e 365 dias de 2025, totalizando 208.780 registros. Há 91.073 linhas elegíveis para treino, 21.893 para validação e 22.389 reservadas para teste. No treino, 447 municípios têm algum dia elegível.
- A regra proposta atribui baixo a zero focos registrados, médio a um e alto a dois ou mais. No treino, 96,09% das linhas pertencem à classe baixa. Um classificador constante com essa acurácia perderia todos os dias de classe alta. Os indicadores para modelagem são **F1 macro**, **sensibilidade da classe alta** e **volume de alertas por dia**. Para estimar valor operacional, será preciso conhecer o custo de verificar um alerta e o custo de uma omissão.
- Na comparação de dias dentro do mesmo município e mês, a ocorrência média de algum foco foi 1,61 ponto percentual maior no grupo de menor umidade na véspera (IC de 95% de 1,29 a 1,94 p.p., reamostrando municípios). Houve 237 municípios com diferenças positivas e 87 com diferenças negativas, entre 416 comparáveis. O teste bilateral dos sinais resultou em p < 0,001. A associação sustenta investigar a umidade como preditor; fatores sazonais, cobertura e dependência espacial limitam sua interpretação.
- O extrato registra observações do AQUA_M-T. Uma contagem igual a zero indica ausência de detecção registrada. Em cinco dias sem qualquer detecção no país, mantivemos o alvo desconhecido. A avaliação abrange um ano de meteorologia e os municípios cobertos pelas estações do recorte.

## Entregáveis

| Arquivo | Finalidade |
|---|---|
| [Notebook executado](01_diagnostico_e_preparacao.ipynb) | Consolidação, análise exploratória, distribuição do alvo, gráficos, correlações, ausências, extremos e teste de hipótese. |
| [Script de preparação](preparar_base_queimadas.py) | Reconstitui o painel a partir dos quatro extratos da TripleTen. |
| [Base consolidada](dados/processados/painel_municipio_dia_2025.csv.gz) | CSV compactado com as chaves, seis variáveis preditoras, o alvo e campos de auditoria. |
| [Dicionário](DICIONARIO.md) | Significado, uso e disponibilidade das colunas. |
| [Dependências](requirements.txt) | Versões usadas na análise. |

## Como reproduzir

Com Python 3.12, abra um terminal na raiz do repositório. Use um ambiente virtual e execute `python -m pip install -r requirements.txt`. Abra o notebook no Jupyter ou VS Code com esse ambiente, mantenha a raiz do projeto como diretório de trabalho e execute todas as células. A base consolidada incluída permite reproduzir a análise exploratória imediatamente.

Para reconstruir também a consolidação, coloque os CSVs fornecidos pela TripleTen em `dados/brutos/`. São eles `queimadas_2024_2025.csv`, `mapbiomas.csv`, `BDMEP-estacao.csv` e `BDMEP-2025.csv`. Para usar outra pasta, defina `MBA_DADOS_BRUTOS` com o caminho correspondente. Execute `python preparar_base_queimadas.py` ou rode o notebook com os quatro arquivos presentes. O painel é gravado em `dados/processados/`.

**Origem dos dados.** Extratos da Base dos Dados distribuídos pela TripleTen para o projeto final: focos de queimadas, estatísticas municipais do MapBiomas, cadastro de estações e medições do BDMEP. A reconstrução exata usa os recortes do curso.
