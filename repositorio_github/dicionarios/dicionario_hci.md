# Dicionário de dados: atendimentos do Hospital de Clínicas de Itajubá (HCI)

Descreve o arquivo exportado do sistema de gestão do HCI, antes do tratamento.
A estrutura do dado consiste em um objeto JSON, com a chave 'items', que é um array de atendimentos.

Ex. {"items": [...]}

## Campos

| Campo | Tipo | Descrição |
|---|---|---|
| `nr_atendimento` | inteiro | Identificador do atendimento |
| `dt_entrada` | texto | Data de entrada do atendimento |
| `dt_alta` | texto | Data de alta |
| `procedencia` | texto | De onde o paciente veio |
| `procedimento` | texto | Procedimento realizado no paciente |
| `setor` | texto | Setor em que o atendimento foi realizado |
| `tipo_atendimento` | texto | Tipo de atendimento |
| `convenio` | texto | Convênio ou fonte pagadora |
| `nome` | texto | Nome do paciente |
| `prontuario` | inteiro | Número do prontuário (identifica o paciente) |
| `idade` | texto | Idade do paciente em texto |
| `anos_numero` | inteiro | Idade em anos completos |
| `anos` | texto | Idade completa em texto |
| `anos_meses` | texto | Idade completa em texto abreviada |
| `sexo` | texto | Sexo do paciente |
| `estado_civil` | texto | Estado civil |
| `grau_instrucao` | texto | Escolaridade em texto |
| `clinica` | texto | Especialidade médica responsável |
| `dias_internado_completo` | decimal | Tempo entre a entrada e a alta, em dias fracionários |
| `dias_internado` | inteiro | Parte inteira de `dias_internado_completo` |
| `endereco` | texto | Endereço do paciente |
| `cep` | texto | CEP da residência |
| `bairro` | texto | Bairro da residência |
| `cidade` | texto | Município de residência |
| `urgencia` | texto | Classificação de risco na triagem |
| `cid_principal` | texto | CID-10 principal do atendimento |
| `cid_secundario` | texto | CID-10 secundário |
| `motivo_alta` | texto | Motivo da alta ou do encerramento |
