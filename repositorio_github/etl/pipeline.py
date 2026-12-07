import argparse
import sys

import carregar_mongo
import geocodificacao
import ibge_baixar
import ibge_carregar
import tratamento_json

ETAPAS = ["tratamento", "geo", "ibge"]


def rodar(modulo, argumentos):
    #reaproveita o main() de cada script, com os argumentos de linha de comando
    sys.argv = [modulo.__name__] + argumentos
    modulo.main()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--entrada", default="conjunto_total.json")
    ap.add_argument("--saida", default="conjunto_total_treated.json")
    ap.add_argument("--uri", default="mongodb://localhost:27017")
    ap.add_argument("--db", default="tcc")
    ap.add_argument("--colecao", default="atendimentos")
    ap.add_argument("--dados-ibge", default="ibge")
    ap.add_argument("--sem-mongo", action="store_true")
    ap.add_argument("--a-partir-de", choices=ETAPAS, default="tratamento")
    args = ap.parse_args()

    inicio = ETAPAS.index(args.a_partir_de)
    banco = ["--uri", args.uri, "--db", args.db, "--colecao", args.colecao]

    if inicio <= 0:
        arquivo_tratado = tratamento_json.tratamento_json(args.entrada, args.saida)
        if args.sem_mongo:
            return
        carregar_mongo.carregar(arquivo_tratado, args.uri, args.db, args.colecao)

    if inicio <= 1:
        rodar(geocodificacao, banco)

    rodar(ibge_baixar, ["--destino", args.dados_ibge])
    rodar(ibge_carregar, banco + ["--dados", args.dados_ibge])


if __name__ == "__main__":
    main()
