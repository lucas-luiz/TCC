# Dicionário de dados: IBGE

Este dicionário descreve os dados do Instituto Brasileiro de Geografia e Estatística (IBGE) usados no projeto. Os arquivos são baixados pelo `etl/ibge_baixar.py` e integrados ao banco de dados pelo `etl/ibge_carregar.py`.

## Fontes

| Fonte | Conteúdo | Acesso |
|---|---|---|
| Censo Demográfico 2022: malha de setores censitários com atributos | Polígono de cada setor e variáveis básicas do Censo (população e domicílios) | [ftp.ibge.gov.br, malha_com_atributos/setores/gpkg/UF](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/setores/gpkg/UF/). Versão de 13/11/2024. Acesso em: 30 nov. 2026 |
| Dicionário da malha com atributos | Descrição das variáveis | [Dicionario_de_dados_malha_agregados.xlsx](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Agregados_por_Setores_Censitarios/malha_com_atributos/Dicionario_de_dados_malha_agregados.xlsx). Acesso em: 30 nov. 2026 |
| Estimativas de população (API de agregados) | População residente estimada | `https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/2024\|2025\|2026/variaveis/9324?localidades=N6[N3[31]]` (todos os municípios de MG). Acesso em: 30 nov. 2026 |
| CNEFE 2022 (Cadastro Nacional de Endereços para Fins Estatísticos) | Coordenadas dos endereços | Baixada automaticamente pelo geocodebr ([ipea.github.io/geocodebr](https://ipea.github.io/geocodebr/)) |

## Campos usados

### Malha de setores censitários com atributos (Censo 2022)

| Campo | Tipo | Descrição |
|---|---|---|
| `CD_SETOR` | texto (15 dígitos) | Geocódigo do setor censitário |
| `CD_MUN` | texto (7 dígitos) | Código do município 
| `NM_MUN` | texto | Nome oficial do município |
| `CD_UF` | texto (2 dígitos) | Código da unidade da federação (31 = MG, 35 = SP) |
| `SITUACAO` | texto | `Urbana` ou `Rural` |
| `CD_TIPO` | texto (1 dígito) | Tipo do setor|
| `NM_BAIRRO` | texto ou nulo | Nome do bairro do IBGE|
| `AREA_KM2` | decimal | Área do setor em km² |
| `v0001` | inteiro | Total de pessoas |
| `v0002` | inteiro | Total de domicílios (particulares + coletivos) |
| `geometry` | polígono | Limites do setor |


### Estimativas de população (API de agregados)

| Campo da resposta | Tipo | Descrição |
|---|---|---|
| `localidade.id` | texto (7 dígitos) | Código do município |
| `localidade.nome` | texto | Nome do município |
| `serie.{ano}` | texto (número) | População residente estimada no ano |

### CNEFE (via geocodebr)

O CNEFE não é guardado no projeto. Dele resultam os campos que a geocodificação acrescenta a cada atendimento:

| Campo | Tipo | Descrição |
|---|---|---|
| `lat`, `lon` | decimal | Coordenada da residência |
| `precisao` | texto | Nível em que o endereço foi encontrado |
| `desvio_metros` | decimal ou nulo | Desvio em metros |
