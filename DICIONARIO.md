# Dicionário do painel municipal diário

Uma linha por município brasileiro com estação no recorte e dia UTC de 2025. Ausência de valor é representada por célula vazia no CSV. Área em km², precipitação acumulada expressa na escala da fonte meteorológica, temperatura em °C e umidade relativa em %.

| Coluna | Definição e uso |
|---|---|
| id_municipio | Código IBGE de sete dígitos. Ler como texto. Chave geográfica. |
| data | Dia UTC para o qual o alerta é emitido. Usado para divisão temporal e calendário. |
| chuva_d1 | Acumulado de precipitação do dia anterior por estação, com 24 leituras válidas. Média entre estações elegíveis do município. |
| temp_max_d1 | Máxima das temperaturas máximas horárias do dia anterior, com pelo menos 18 leituras. Média entre estações elegíveis. |
| umidade_min_d1 | Mínima das umidades mínimas horárias do dia anterior, com pelo menos 18 leituras. Média entre estações elegíveis. |
| area_antropica_km2 | Área de classe 1 no município, MapBiomas 2021. |
| area_veg_primaria_km2 | Área de classe 2, vegetação primária, no mesmo recorte. |
| area_veg_secundaria_km2 | Área de classe 3, vegetação secundária, no mesmo recorte. |
| focos_observados | Contagem de detecções AQUA_M-T na data e município, usada na construção do alvo. |
| atividade_nacional | Existência de qualquer detecção do sensor no Brasil naquele dia. Marcador de auditoria. |
| risco_observado | Alvo operacional: baixo para 0, médio para 1 e alto para 2 ou mais focos. Ausente nos dias sem detecção nacional. |
| amostra | treino (jan–ago), validacao (set–out) ou teste (nov–dez). |
| elegivel | Alvo preenchido e pelo menos uma variável climática da véspera disponível. Marcador de seleção da amostra. |

Os brutos da TripleTen derivam de quatro extratos da Base dos Dados. Os arquivos de origem e as instruções de reprodução estão no README. Para previsão, use uma lista explícita de entradas, restrita ao clima da véspera, cobertura histórica do solo e variáveis de calendário disponíveis na emissão.
