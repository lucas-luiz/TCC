import argparse
import unicodedata

import pandas as pd
from pymongo import MongoClient

CAMPOS = ["dt_entrada", "tipo_atendimento", "convenio", "cidade","cid_principal", "dias_internado_completo"]
N_MUNICIPIOS_VIZINHOS = 7

#tira acentos, espaços das pontas e caixa
def normalizar(texto):
    if not isinstance(texto, str):
        return "";
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.strip().lower()

def pct(parte, total):
    return 100 * parte / total if total else 0.0

def formata_int(n):
    return f"{n:,}".replace(",", ".")

def formata_pct(x):
    return f"{x:.1f}%".replace(".", ",")

def formata_dec(x):
    return f"{x:.1f}".replace(".", ",")

def contar_campos(col):
    #campos que não estavam no arquivo original 
    criados = {"_id", "lat", "lon", "precisao", "desvio_metros", "origem_geo",
               "localizacao", "cd_setor", "cd_mun"}
    #junta os nomes de campo de todos os documentos
    campos = set()
    for doc in col.find():
        campos.update(doc.keys())
    return len(campos - criados)


def carregar(col):
    projecao = {campo: 1 for campo in CAMPOS}
    projecao["_id"] = 0
    df = pd.DataFrame(list(col.find({}, projecao)))
    df["cidade_n"] = df["cidade"].map(normalizar)
    df["tipo_n"] = df["tipo_atendimento"].map(normalizar)
    return df


def analisar(df, n_campos):
    total = len(df)

    print(f"  Atendimentos: {formata_int(total)}")
    print(f"  Período: {df['dt_entrada'].min():%d/%m/%Y} a {df['dt_entrada'].max():%d/%m/%Y}")
    print(f"  Campos: {n_campos}")

    itajuba = df["cidade_n"] == "itajuba"
    print(f"  Residentes em Itajubá: {formata_pct(pct(itajuba.sum(), total))}")
    #conta pela grafia normalizada e mostra a grafia original mais comum de cada uma
    fora = df[~itajuba & (df["cidade_n"] != "")]
    mais_frequentes = fora["cidade_n"].value_counts().head(N_MUNICIPIOS_VIZINHOS).index
    nomes = [fora.loc[fora["cidade_n"] == c, "cidade"].str.strip().mode()[0] for c in mais_frequentes]
    print("  Municípios mais frequentes fora Itajubá: " + ", ".join(nomes))
    print(f"  SUS: {formata_pct(pct((df['convenio'] == 'SUS').sum(), total))}")

    print("  Por tipo de atendimento:")
    for tipo, n in df["tipo_atendimento"].value_counts().items():
        print(f"    {tipo}: {formata_int(n)} ({formata_pct(pct(n, total))})")

    ps = df[df["tipo_n"] == "pronto socorro"]
    por_ano = ps["dt_entrada"].dt.year.value_counts()
    print(f"  Pronto-socorro em 2024: {formata_int(por_ano.get(2024, 0))}")
    print(f"  Pronto-socorro em 2025: {formata_int(por_ano.get(2025, 0))}")
    print(f"  Pronto-socorro, residentes em Itajubá: "
          f"{formata_pct(pct((ps['cidade_n'] == 'itajuba').sum(), len(ps)))}")

    internacoes = df[df["tipo_n"] == "internado"]
    perm = internacoes.loc[internacoes["dias_internado_completo"] >= 0, "dias_internado_completo"]
    print(f"  Internações: {formata_int(len(internacoes))} ")
    print(f"  Permanência média: {formata_dec(perm.mean())} dias")
    print(f"  Permanência mediana: {formata_dec(perm.median())} dias")

    sem_cid = (df["cid_principal"].str.strip() == "0 -").sum()
    print(f"  Sem CID principal: {formata_pct(pct(sem_cid, total))}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Perfil dos atendimentos do Hospital de Clínicas de Itajubá")
    parser.add_argument("--uri", default="mongodb://localhost:27017")
    parser.add_argument("--db", default="tcc")
    parser.add_argument("--colecao", default="atendimentos")
    args = parser.parse_args()

    cliente = MongoClient(args.uri)
    colecao = cliente[args.db][args.colecao]
    analisar(carregar(colecao), contar_campos(colecao))
    cliente.close()
