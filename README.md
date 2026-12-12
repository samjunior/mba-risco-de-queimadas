# Risco diário de queimadas no Brasil
**Samuel Pereira dos Santos Junior · Projeto final do MBA TripleTen · Entrega 1**

Quais municípios priorizar na triagem de alertas no início de cada dia? Este projeto prepara uma base municipal diária para estimar três níveis de ocorrência de focos detectados por satélite. O nível observado é uma aproximação operacional do risco. O horizonte é um dia e as entradas meteorológicas são da véspera.

**[Ler a análise exploratória com os resultados e os gráficos](01_diagnostico_e_preparacao.ipynb)**

## O que a primeira etapa mostrou

- O calendário cobre 572 municípios e 365 dias de 2025, totalizando 208.780 registros. Há 91.073 linhas elegíveis para treino, 21.893 para validação e 22.389 reservadas para teste. No treino, 447 municípios têm algum dia elegível.
- A regra de triagem atribui **baixo** a zero focos registrados, **médio** a um e **alto** a dois ou mais. Dois focos são o primeiro nível de ocorrência múltipla. O notebook mostra como cortes mais altos reduzem os exemplos disponíveis para aprender essa classe. Zero indica ausência de registro no extrato e pode incluir dias com fogo sem detecção. Em cinco dias sem qualquer registro no país, o rótulo ficou desconhecido.
- No treino, 96,09% das linhas elegíveis são da classe baixa. Uma previsão constante nessa classe perderia todos os dias altos. Os indicadores são **F1 macro**, **sensibilidade da classe alta** e **número de municípios sinalizados como alto por dia**. O filtro de disponibilidade meteorológica preservou **57,5%** dos município-dias altos com rótulo, frente a **66,9%** dos baixos. Entre os elegíveis, a classe alta passou de **2,04%** no treino para **6,72%** na validação. A avaliação deve apresentar desempenho e cobertura em conjunto.
- Na comparação dentro de cada município e mês, a frequência de dias com algum foco foi em média **1,61 ponto percentual maior** no grupo de menor umidade na véspera (IC de 95% de 1,29 a 1,94 p.p.). Dos 416 municípios comparáveis, 237 tiveram diferença positiva, 87 negativa e 92 empataram. O teste bilateral dos sinais usou os 324 casos sem empate (p < 0,001). A dependência espacial limita a inferência. O ganho de previsão para a classe alta será avaliado na modelagem.

## Entregáveis

| Arquivo | Finalidade |
|---|---|
| [Notebook executado](01_diagnostico_e_preparacao.ipynb) | Consolidação, análise exploratória, distribuição do alvo, gráficos, correlações, ausências, extremos e teste de hipótese. |
| [Script de preparação](preparar_base_queimadas.py) | Reconstitui o painel a partir dos quatro extratos da TripleTen. |
| [Base consolidada](dados/processados/painel_municipio_dia_2025.csv.gz) | CSV compactado com as chaves, seis variáveis preditoras, o alvo e campos de auditoria. |
| [Dicionário](DICIONARIO.md) | Significado, uso e disponibilidade das colunas. |
| [Dependências](requirements.txt) | Versões usadas na análise. |

## Revisão e reprodução

O notebook está executado e pode ser revisado no GitHub, com tabelas, gráficos e conclusões.

- **Reexecutar a análise.** Para reexecutar a análise, instalar as dependências na raiz do repositório, com `python -m pip install -r requirements.txt` e executar o notebook com Python 3.12. A base consolidada acompanha o projeto.
- **Reconstruir a base.** Também são necessários os quatro CSVs utilizados no projeto, em `dados/brutos/` ou indicar a pasta pela variável `MBA_DADOS_BRUTOS`. Após executar `python preparar_base_queimadas.py` na raiz do repositório. O painel será salvo em `dados/processados/`.

**Origem dos dados.** Todas as bases foram extraídas do sistema Base dos Dados, uma ONG que mantém a maior plataforma pública de dados do Brasil. Para este projeto, a TripleTen distribuiu quatro extratos da Base dos Dados. Eles contêm focos de queimadas (`queimadas_2024_2025.csv`), dados municipais do MapBiomas (`mapbiomas.csv`), cadastro de estações (`BDMEP-estacao.csv`) e medições meteorológicas (`BDMEP-2025.csv`).
