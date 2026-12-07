# Dicionário de dados: dataset consolidado (MongoDB)

Este dicionário descreve o *dataset* que o painel consome: os dados do HCI depois do ETL, somados aos dados do IBGE e à geocodificação.

- **Banco:** MongoDB Community Server 9.0.4, local (`mongodb://localhost:27017`).
- **Nome do banco:** `tcc`.

## Coleção `atendimentos`


### Identificação e atendimento

| Campo | Tipo | Descrição | Situação |
|---|---|---|---|
| `_id` | inteiro | Identificador do atendimento | Carregado |
| `nr_atendimento` | inteiro | Identificador do atendimento | Carregado |
| `dt_entrada` | data | Data de entrada | Carregado |
| `dt_alta` | data ou nulo | Data de alta | Carregado |
| `tipo_atendimento`, `procedencia`, `setor`, `clinica`, `convenio`, `procedimento`, `motivo_alta` | texto | Ver o dicionário do HCI | Carregado |
| `urgencia` | texto | Classificação de risco | Carregado |
| `dias_internado_completo`, `dias_internado` | decimal, inteiro | Tempo entre a entrada e a alta | Carregado |
| `nome` | texto | Nome do paciente | Carregado |
| `prontuario` | inteiro | Prontuário | Carregado |
| `paciente_id` | texto | Código pseudônimo do paciente | Previsto |
| `sexo`, `estado_civil`, `grau_instrucao` | texto | Ver o dicionário do HCI | Carregado |
| `anos_numero` | inteiro | Idade em anos completos | Carregado |
| `idade`, `anos`, `anos_meses` | texto | Idade em texto | Carregado |
| `faixa_etaria` | texto | Faixa etária | Previsto |
| `cid_principal`, `cid_secundario` | texto | CID-10 principal e secundário | Carregado |
| `cid_codigo` | texto ou nulo | Código do CID principal | Previsto |
| `cid_capitulo` | texto ou nulo | Capítulo da CID-10 | Previsto |
| `cid_agrupamento` | texto ou nulo | Agrupamento da CID-10 | Previsto |
| `baixa_complexidade` | booleano ou nulo | Atendimento de baixa complexidade no pronto-socorro | Previsto |
| `ano_epi`, `semana_epi` | inteiro | Ano e semana epidemiológica da entrada | Previsto |
| `dia_semana` | inteiro | Dia da semana da entrada | Previsto |
| `feriado` | booleano | Entrada em feriado | Previsto |
| `endereco`, `bairro`, `cep`, `cidade` | texto | Endereço informado pelo hospital | Carregado |
| `lat`, `lon` | decimal ou nulo | Coordenada da residência | Carregado |
| `precisao` | texto ou nulo | Nível em que o endereço foi encontrado | Carregado |
| `desvio_metros` | decimal ou nulo | Raio de incerteza da coordenada | Carregado |
| `origem_geo` | texto ou nulo | Método que gerou a coordenada | Carregado |
| `localizacao` | GeoJSON Point ou nulo | Coordenada para consultas geográficas | Carregado |
| `cd_setor` | texto (15 dígitos) ou nulo | Setor censitário da coordenada | Carregado |
| `cd_mun` | texto (7 dígitos) ou nulo | Código IBGE do município da coordenada | Carregado |


### Índices

`dt_entrada`, `cidade`, `cep`, `clinica`, `tipo_atendimento`, `prontuario`, `precisao`, `cd_mun`, `cd_setor` e `localizacao`

## Coleção `municipios`

| Campo | Tipo | Descrição |
|---|---|---|
| `_id` | texto (7 dígitos) | Código IBGE do município |
| `nome` | texto | Nome oficial |
| `uf` | texto | Sigla da UF |
| `populacao_censo_2022` | inteiro | População no Censo 2022 |
| `populacao_estimada` | objeto | População estimada por ano |
| `n_setores` | inteiro | Número de setores censitários |
| `area_km2` | decimal | Área total |
| `geometry` | GeoJSON (Polygon ou MultiPolygon) | Contorno do município |

## Coleção `setores`

| Campo | Tipo | Descrição |
|---|---|---|
| `_id` | texto (15 dígitos) | Código do setor |
| `cd_mun`, `nm_mun` | texto | Município do setor |
| `nm_bairro` | texto ou nulo | Bairro do IBGE |
| `situacao` | texto | Situação urbana ou rural |
| `cd_tipo` | inteiro | Tipo do setor |
| `area_km2` | decimal | Área do setor |
| `populacao` | inteiro | Total de pessoas em 2022 |
| `domicilios` | inteiro | Total de domicílios em 2022 |
| `geometry` | GeoJSON (Polygon) | Polígono do setor |


## Regras de exibição no painel

- Todo indicador por diagnóstico mostra a proporção de registros com CID preenchido.
- Pontos com `precisao` igual a `cep` ou `localidade` são aproximados e aparecem distinguidos no mapa.
- Valores calculados sobre menos de 5 atendimentos não são exibidos.
- O painel mostra apenas dados agregados; nenhum documento individual é exposto.
