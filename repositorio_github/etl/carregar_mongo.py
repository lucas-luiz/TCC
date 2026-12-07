import json
from datetime import datetime

from pymongo import MongoClient, ReplaceOne


def ler_json_tratado(arquivo):
    try:
        with open(arquivo, encoding="utf-8") as f:
            dados = json.load(f)
    except json.JSONDecodeError as erro:
        raise ValueError(
            f"{arquivo} não é um json válido ({erro}). "
            f"Rode o tratamento_json.py antes de carregar no Mongo."
        )
    return dados["items"]


def converter_data(valor):
    #converte "19/08/26" para datetime
    if not valor:
        return None
    return datetime.strptime(valor, "%d/%m/%y")


def carregar(arquivo="conjunto_total_treated.json", uri="mongodb://localhost:27017", db="tcc", colecao="atendimentos", tamanho_lote=5000):
    registros = ler_json_tratado(arquivo)
    print(f"json válido: {len(registros)} registros")
    for registro in registros:
        registro["dt_entrada"] = converter_data(registro.get("dt_entrada"))
        registro["dt_alta"] = converter_data(registro.get("dt_alta"))
        registro["_id"] = registro["nr_atendimento"]
    #conecta no banco
    cliente = MongoClient(uri)
    col = cliente[db][colecao]
    #grava em lotes para não mandar tudo de uma vez
    #se o _id já existe no banco, atualiza o documento; se não existe, insere
    inseridos = 0
    atualizados = 0
    i = 0
    while(i < len(registros)):
        lote = registros[i : i + tamanho_lote]
        operacoes = []
        for registro in lote:
            operacoes.append(ReplaceOne({"_id": registro["_id"]}, registro, upsert=True))
        #envia o lote inteiro de uma vez
        resultado = col.bulk_write(operacoes)
        inseridos = inseridos + resultado.upserted_count
        atualizados = atualizados + resultado.matched_count
        i = i + tamanho_lote
        print(f"{min(i, len(registros))} registros gravados...")

    print(f"novos: {inseridos} | já existiam (atualizados): {atualizados}")

    col.create_index("dt_entrada")
    col.create_index("cidade")
    col.create_index("cep")
    col.create_index("clinica")
    col.create_index("tipo_atendimento")
    col.create_index("prontuario")

    print(f"concluído: {col.count_documents({})} documentos em {db}.{colecao}")
    cliente.close()


if __name__ == "__main__":
    carregar()
