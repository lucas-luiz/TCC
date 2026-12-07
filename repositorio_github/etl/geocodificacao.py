import argparse
import statistics
import time

import polars as pl
from geocodebr import busca_por_cep, definir_campos, geocode
from pymongo import ASCENDING, GEOSPHERE, MongoClient, UpdateOne

CAMPOS_GEO = ["lat", "lon", "precisao", "desvio_metros", "origem_geo", "localizacao"]

def limpar_cep(cep):
    if not cep:
        return None
    cep = cep.replace("-", "").replace(".", "").replace(" ", "")
    if cep.isdigit() and len(cep) == 8:
        return cep
    return None


def estado_pelo_cep(cep):
    if cep is None:
        return None
    prefixo = int(cep[:5])
    if 30000 <= prefixo <= 39999:
            return "MG"
    return None


def separar_endereco(endereco):
    if not endereco or " , " not in endereco:
        return endereco, None
    logradouro, resto = endereco.rsplit(" , ", 1)
    partes = resto.split()
    numero = partes[0] if partes else None
    if numero == "0":
        numero = None
    return logradouro.strip(), numero


def montar_tabela(registros):
    #monta a tabela no formato que o geocodebr espera
    linhas = []
    for registro in registros:
        logradouro, numero = separar_endereco(registro.get("endereco"))
        cep = limpar_cep(registro.get("cep"))
        linhas.append({
            "nr_atendimento": registro["_id"],
            "logradouro": logradouro,
            "numero": numero,
            "cep": cep,
            "localidade": registro.get("bairro"),
            "municipio": registro.get("cidade"),
            "estado": estado_pelo_cep(cep),
        })
    return pl.DataFrame(linhas)


#GEOCODIFICAÇÃO

def geocodificar_por_endereco(tabela):
    campos = definir_campos(logradouro="logradouro", numero="numero", cep="cep",localidade="localidade", municipio="municipio", estado="estado")
    resultado = pl.from_arrow(geocode(enderecos=tabela, campos_endereco=campos, verboso=False))

    coordenadas = {}
    for linha in resultado.iter_rows(named=True):
        if linha["lat"] is not None:
            coordenadas[linha["nr_atendimento"]] = {
                "lat": linha["lat"],
                "lon": linha["lon"],
                "precisao": linha["precisao"],
                "desvio_metros": linha["desvio_metros"],
                "origem_geo": "endereco",
            }
    return coordenadas


def geocodificar_por_cep(ceps):
    if not ceps:
        return {}
    resultado = pl.from_arrow(busca_por_cep(ceps, verboso=False))
    resultado = resultado.with_columns(pl.col("cep").cast(pl.Utf8).str.replace("-", ""))
    medias = resultado.group_by("cep").agg(pl.col("lat").mean(), pl.col("lon").mean())
    medias = medias.filter(pl.col("lat").is_not_null() & pl.col("lon").is_not_null())

    coordenadas = {}
    for linha in medias.iter_rows(named=True):
        coordenadas[linha["cep"]] = {
            "lat": linha["lat"],
            "lon": linha["lon"],
            "precisao": "cep",
            "desvio_metros": None,
            "origem_geo": "cep",
        }
    return coordenadas


def geocodificar(registros):
    tabela = montar_tabela(registros)
    coordenadas = geocodificar_por_endereco(tabela)

    pendentes = []
    for linha in tabela.iter_rows(named=True):
        coord = coordenadas.get(linha["nr_atendimento"])
        if coord is None or coord["precisao"] == "municipio":
            pendentes.append(linha)

    ceps_pendentes = list({linha["cep"] for linha in pendentes if linha["cep"]})
    coordenadas_cep = geocodificar_por_cep(ceps_pendentes)

    for linha in pendentes:
        coord_cep = coordenadas_cep.get(linha["cep"])
        if coord_cep is not None:
            coordenadas[linha["nr_atendimento"]] = coord_cep

    return coordenadas


#GRAVAÇÃO NO MONGO

def gravar(col, registros, coordenadas, tamanho_lote=5000):
    operacoes = []
    for registro in registros:
        coord = coordenadas.get(registro["_id"])
        if coord is None:
            campos = {campo: None for campo in CAMPOS_GEO}
        else:
            campos = dict(coord)
            campos["localizacao"] = {"type": "Point", "coordinates": [coord["lon"], coord["lat"]]}
        operacoes.append(UpdateOne({"_id": registro["_id"]}, {"$set": campos}))

    for i in range(0, len(operacoes), tamanho_lote):
        col.bulk_write(operacoes[i:i + tamanho_lote], ordered=False)
        print(f"  {min(i + tamanho_lote, len(operacoes))} documentos atualizados...")

    #atendimentos sem coordenada (localizacao nula) ficam fora do índice
    col.create_index([("localizacao", GEOSPHERE)], sparse=True)
    col.create_index([("precisao", ASCENDING)])


def mostrar_resumo(total, coordenadas, duracao):
    print(f"\natendimentos:                {total}")
    print(f"coordenadas encontradas:     {len(coordenadas)} ({100 * len(coordenadas) / total:.2f}%)")
    print(f"coordenadas não encontradas: {total - len(coordenadas)}")

    contagem = {}
    for coord in coordenadas.values():
        contagem[coord["precisao"]] = contagem.get(coord["precisao"], 0) + 1
    print("\npor precisão:")
    for precisao, qtd in sorted(contagem.items(), key=lambda item: -item[1]):
        print(f"  {precisao:<18}{qtd:>8} ({100 * qtd / total:.1f}%)")

    desvios = [c["desvio_metros"] for c in coordenadas.values() if c["desvio_metros"] is not None]
    if desvios:
        print(f"\ndesvio mediano: {statistics.median(desvios):.0f} m")
    print(f"tempo de geocodificação: {duracao:.1f}s")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--uri", default="mongodb://localhost:27017")
    ap.add_argument("--db", default="tcc")
    ap.add_argument("--colecao", default="atendimentos")
    ap.add_argument("--limite", type=int, default=0, help="0 = todos os atendimentos")
    args = ap.parse_args()

    cliente = MongoClient(args.uri)
    col = cliente[args.db][args.colecao]

    projecao = {"endereco": 1, "cep": 1, "bairro": 1, "cidade": 1}
    registros = list(col.find({}, projecao).sort("_id", 1).limit(args.limite))
    print(f"{len(registros)} atendimentos lidos de {args.db}.{args.colecao}")

    inicio = time.perf_counter()
    coordenadas = geocodificar(registros)
    duracao = time.perf_counter() - inicio
    mostrar_resumo(len(registros), coordenadas, duracao)

    print("\ngravando no MongoDB...")
    gravar(col, registros, coordenadas)
    print(f"concluído: {col.count_documents({'lat': {'$ne': None}})} atendimentos com coordenada")
    cliente.close()


if __name__ == "__main__":
    main()
