
import argparse
import json
import os
import urllib.request

URL_MALHA = ("https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/"
             "Agregados_por_Setores_Censitarios/malha_com_atributos/setores/gpkg/UF/"
             "{uf}/{uf}_setores_CD2022.gpkg")

URL_ESTIMATIVAS = ("https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/{anos}"
                   "/variaveis/9324?localidades=N6[N3[{ufs}]]")

#código IBGE de cada UF (usado na API de agregados)
CODIGO_UF = {"RO": 11, "AC": 12, "AM": 13, "RR": 14, "PA": 15, "AP": 16, "TO": 17,
             "MA": 21, "PI": 22, "CE": 23, "RN": 24, "PB": 25, "PE": 26, "AL": 27,
             "SE": 28, "BA": 29, "MG": 31, "ES": 32, "RJ": 33, "SP": 35, "PR": 41,
             "SC": 42, "RS": 43, "MS": 50, "MT": 51, "GO": 52, "DF": 53}


def baixar(url, caminho):
    if os.path.exists(caminho):
        print(f"já existe: {caminho}")
        return
    print(f"baixando {url}")
    temporario = caminho + ".parcial"
    urllib.request.urlretrieve(url, temporario)
    os.replace(temporario, caminho)
    print(f"  salvo em {caminho} ({os.path.getsize(caminho) / 1e6:.0f} MB)")


def baixar_malhas(ufs, destino):
    for uf in ufs:
        baixar(URL_MALHA.format(uf=uf), os.path.join(destino, f"{uf}_setores_CD2022.gpkg"))


def baixar_estimativas(ufs, anos, destino):
    #a resposta vem como uma lista de séries: uma por município, com um valor por ano
    url = URL_ESTIMATIVAS.format(anos="|".join(str(a) for a in anos),
                                 ufs=",".join(str(CODIGO_UF[uf]) for uf in ufs))
    print(f"consultando {url}")
    with urllib.request.urlopen(url, timeout=120) as resposta:
        dados = json.load(resposta)

    estimativas = {}
    for serie in dados[0]["resultados"][0]["series"]:
        codigo = serie["localidade"]["id"]
        estimativas[codigo] = {
            "nome": serie["localidade"]["nome"],
            #"..." ou "-" significam valor indisponível
            "populacao": {ano: int(v) for ano, v in serie["serie"].items() if v.isdigit()},
        }

    caminho = os.path.join(destino, "estimativas_populacao.json")
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(estimativas, f, ensure_ascii=False, indent=1)
    print(f"  {len(estimativas)} municípios salvos em {caminho}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ufs", nargs="+", default=["MG", "SP"], help="UFs de residência dos pacientes")
    ap.add_argument("--anos", nargs="+", type=int, default=[2024, 2025, 2026])
    ap.add_argument("--destino", default="ibge")
    args = ap.parse_args()

    os.makedirs(args.destino, exist_ok=True)
    baixar_malhas(args.ufs, args.destino)
    baixar_estimativas(args.ufs, args.anos, args.destino)


if __name__ == "__main__":
    main()
