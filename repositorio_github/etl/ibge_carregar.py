import argparse
import json
import os
import unicodedata

import geopandas as gpd
import pandas as pd
from pymongo import ASCENDING, MongoClient, UpdateOne
from shapely.geometry import mapping

COLUNAS_MALHA = ["CD_SETOR", "CD_MUN", "NM_MUN", "CD_UF", "SITUACAO", "CD_TIPO",
                 "AREA_KM2", "NM_BAIRRO", "v0001", "v0002"]

SIGLA_UF = {"31": "MG"}

TOLERANCIA_SETOR = 0.0001
TOLERANCIA_MUNICIPIO = 0.0005


def normalizar(texto):
    if not isinstance(texto, str):
        return ""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().replace("'", " ").split())


def geojson(geometria, tolerancia):
    return mapping(geometria.simplify(tolerancia, preserve_topology=True))


def ler_setores(pasta, ufs):
    partes = []
    for uf in ufs:
        caminho = os.path.join(pasta, f"{uf}_setores_CD2022.gpkg")
        print(f"lendo {caminho}")
        partes.append(gpd.read_file(caminho, columns=COLUNAS_MALHA))
    setores = pd.concat(partes, ignore_index=True)
    print(f"  {len(setores)} setores ({setores.crs})")
    return gpd.GeoDataFrame(setores, crs=partes[0].crs)


def ler_estimativas(pasta):
    with open(os.path.join(pasta, "estimativas_populacao.json"), encoding="utf-8") as f:
        return json.load(f)

def associar(col, setores):
    docs = list(col.find({"lat": {"$ne": None}}, {"lat": 1, "lon": 1, "cidade": 1}))
    pontos = pd.DataFrame(docs)
    print(f"\n{len(pontos)} atendimentos com coordenada")

    unicos = pontos[["lon", "lat"]].drop_duplicates().reset_index(drop=True)
    gdf = gpd.GeoDataFrame(unicos, geometry=gpd.points_from_xy(unicos.lon, unicos.lat),
                           crs=setores.crs)
    juncao = gpd.sjoin(gdf, setores[["CD_SETOR", "CD_MUN", "NM_MUN", "geometry"]],
                       how="left", predicate="within")
    juncao = juncao[~juncao.index.duplicated(keep="first")]
    unicos[["cd_setor", "cd_mun", "nm_mun"]] = juncao[["CD_SETOR", "CD_MUN", "NM_MUN"]]
    print(f"  {len(unicos)} coordenadas distintas, {unicos.cd_setor.isna().sum()} fora da malha")

    pontos = pontos.merge(unicos, on=["lon", "lat"], how="left")
    pontos = pontos.astype(object).where(pontos.notna(), None)

    operacoes = [UpdateOne({"_id": p["_id"]}, {"$set": {"cd_setor": p["cd_setor"], "cd_mun": p["cd_mun"]}})
                 for p in pontos.to_dict("records")]
    col.update_many({"lat": None}, {"$set": {"cd_setor": None, "cd_mun": None}})
    for i in range(0, len(operacoes), 5000):
        col.bulk_write(operacoes[i:i + 5000], ordered=False)
    col.create_index([("cd_mun", ASCENDING)])
    col.create_index([("cd_setor", ASCENDING)])
    com_mun = pontos[pontos.cd_mun.notna()]
    iguais = (com_mun.cidade.map(normalizar) == com_mun.nm_mun.map(normalizar)).sum()
    print(f"  associados a um setor: {len(com_mun)} ({100 * len(com_mun) / len(pontos):.2f}%)")
    print(f"  cidade digitada = município da coordenada: {100 * iguais / len(com_mun):.1f}%")

def contar_por_municipio(col):
    resultado = col.aggregate([{"$match": {"cd_mun": {"$ne": None}}},
                               {"$group": {"_id": "$cd_mun", "n": {"$sum": 1}}}])
    return {r["_id"]: r["n"] for r in resultado}

def gravar_municipios(db, setores, estimativas, contagem):
    sub = setores[setores.CD_MUN.isin(contagem.keys())]
    docs = []
    for cd_mun, grupo in sub.groupby("CD_MUN"):
        estimativa = estimativas.get(cd_mun, {}).get("populacao", {})
        docs.append({
            "_id": cd_mun,
            "nome": grupo.NM_MUN.iloc[0],
            "uf": SIGLA_UF.get(grupo.CD_UF.iloc[0], grupo.CD_UF.iloc[0]),
            "populacao_censo_2022": int(grupo.v0001.sum()),
            "populacao_estimada": {ano: pop for ano, pop in estimativa.items()},
            "n_setores": len(grupo),
            "area_km2": float(grupo.AREA_KM2.sum()),
            "geometry": geojson(grupo.geometry.union_all(), TOLERANCIA_MUNICIPIO),
        })
    db.municipios.drop()
    db.municipios.insert_many(docs)
    print(f"\nmunicipios: {len(docs)} documentos")


def gravar_setores(db, setores, contagem, min_atendimentos):
    municipios = [m for m, n in contagem.items() if n >= min_atendimentos]
    sub = setores[setores.CD_MUN.isin(municipios)]
    docs = [{
        "_id": s.CD_SETOR,
        "cd_mun": s.CD_MUN,
        "nm_mun": s.NM_MUN,
        "nm_bairro": s.NM_BAIRRO,
        "situacao": s.SITUACAO,
        "cd_tipo": int(s.CD_TIPO),
        "area_km2": float(s.AREA_KM2),
        "populacao": int(s.v0001),
        "domicilios": int(s.v0002),
        "geometry": geojson(s.geometry, TOLERANCIA_SETOR),
    } for s in sub.itertuples()]
    db.setores.drop()
    db.setores.insert_many(docs)
    db.setores.create_index([("cd_mun", ASCENDING)])
    print(f"setores: {len(docs)} documentos, de {len(municipios)} municípios "
          f"com pelo menos {min_atendimentos} atendimentos")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--uri", default="mongodb://localhost:27017")
    ap.add_argument("--db", default="tcc")
    ap.add_argument("--colecao", default="atendimentos")
    ap.add_argument("--dados", default="ibge", help="pasta com os arquivos do ibge_baixar.py")
    ap.add_argument("--ufs", nargs="+", default=["MG", "SP"])
    ap.add_argument("--min-atendimentos", type=int, default=500, help="mínimo de atendimentos para o município ter os setores gravados")
    args = ap.parse_args()

    setores = ler_setores(args.dados, args.ufs)
    estimativas = ler_estimativas(args.dados)

    cliente = MongoClient(args.uri)
    db = cliente[args.db]
    associar(db[args.colecao], setores)

    contagem = contar_por_municipio(db[args.colecao])
    gravar_municipios(db, setores, estimativas, contagem)
    gravar_setores(db, setores, contagem, args.min_atendimentos)
    cliente.close()


if __name__ == "__main__":
    main()
