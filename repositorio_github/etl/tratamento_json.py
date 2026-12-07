"""     
nr_atendimento - identificador
dt_entrada - formato DD/MM/YY
procedencia - "Residência" | "Ensino" | "Produtividade"
dt_alta - formato DD/MM/YYYY (por que nem sempre essse campo existe?)
procedimento - procedimento realizado no paciente (qual o significado quando esse campo é "0"?)
setor - setor em que o procedimento foi realizado
tipo_atendimento - "Externo" | "Atendimento Ambulatorial" | "Pronto socorro" | "Internado"
convenio - "SUS" | "Particular" | "Unimed" | "Cismas" | "Cemig Saude" | "Sul America" | "IPSM -Policia Militar"
nome - nome do paciente
prontuario - numero do prontuario
idade - idade do paciente em texto
anos_numero - idade em anos completos em numero
anos - idade completa em texto
anos_meses - idade completa em texto abreviada
sexo - "Feminino" | "Masculino"
estado_civil - "Solteiro" | "Casado" | "Divorciado" | "Viúvo" | "Concubinato/união estável" | "Separado" | "Desquitado" | "Outros"
grau_instrucao - nível de escolaridade em texto 
clinica - especialidade médica responsável ("Clínica Médica", "Cirurgia Geral", "Cardiologia", "Ortopedia", "Pediátrica", "Ginecologia e Obstetrícia", "Oncologia", "Cirurgia Vascular", "Nefrologia", "Multi/Amb Especialidades", "Exames"...)
dias_internado_completo - tempo internado em float em dias
dias_internado - dias internado em número inteiro 
endereco - endereço do paciente '{rua}, {numero} {complemento}'
cep - cep do endereço
bairro - bairro do endereço
urgencia - classificação de risco/triagem: "Não informado" | "Branco" | "Não Urgente" | "Pouco Urgente" | "Urgente" | "Muito Urgente"
cidade - cidade de residência do paciente
cid_principal - CID-10 principal do atendimento, formato "CÓDIGO - DESCRIÇÃO" ("0 - " quando não informado)
cid_secundario - CID-10 secundário do atendimento, mesmo formato ("0 - " quando não informado)
"""
import json


def tratamento_json(file_in = "conjunto_total.json", file_out = "conjunto_total_treated.json"):
    # lê arquivo como txt
    #troca vírgula de "dias_internado_completo" para ponto

    #abre arquivo
    bufferRead = open(file_in,encoding="utf-8", mode="r")

    #get lines
    lines = bufferRead.readlines()

    i = 0
    #itera sobre as linhas
    while(i < len(lines) ):

        line = lines[i]

        #index do começo do campo
        index_dias_internado_completo = line.find("\"dias_internado_completo\":")

        #index da vírgula a ser trocada
        index_virgula = line.find(",", index_dias_internado_completo)

        #só troca se a vírgula estiver entre dois dígitos (parte decimal)
        entre_digitos = (
            index_dias_internado_completo != -1
            and index_virgula != -1
            and index_virgula + 1 < len(line)
            and line[index_virgula - 1].isdigit()
            and line[index_virgula + 1].isdigit()
        )

        if(entre_digitos):

            #transforma a linha em array
            arr_line = list(line)

            #opera na linha
            arr_line[index_virgula]= "."

            #sobrescreve
            line = "".join(arr_line)
            lines[i] = line

        #itera
        i = i+1


    bufferRead.close()

    bufferWrite = open(file_out,encoding="utf-8", mode="w")
    bufferWrite.writelines(lines)
    bufferWrite.close()

    #valida: se o json tratado não for válido, isso lança erro
    with open(file_out, encoding="utf-8") as f:
        total = len(json.load(f)["items"])
    print(f"tratamento_json: {total} registros tratados em {file_out}")
    return file_out


if __name__ == "__main__":
    tratamento_json()
