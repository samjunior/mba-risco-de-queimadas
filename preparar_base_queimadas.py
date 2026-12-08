"""Consolidação reproduzível dos quatro CSVs originais fornecidos pela TripleTen."""
import os
from pathlib import Path

import pandas as pd

PASTA = Path(os.environ.get("MBA_DADOS_BRUTOS", "dados/brutos"))
SAIDA = Path("dados/processados")
ARQUIVO_PAINEL = SAIDA / "painel_municipio_dia_2025.csv.gz"


def carregar():
    def ler(nome, **opcoes):
        return pd.read_csv(PASTA / nome, **opcoes)

    est = ler("BDMEP-estacao.csv", dtype={"id_municipio": str})
    mapa = ler("mapbiomas.csv", dtype={"id_municipio": str})
    fogo = ler("queimadas_2024_2025.csv", dtype={"id_municipio": str}, parse_dates=["data_hora"])
    clima = ler("BDMEP-2025.csv", usecols=["data", "hora", "id_estacao", "precipitacao_total",
                                          "temperatura_max", "umidade_rel_min"], parse_dates=["data"])
    print("Linhas em estações, MapBiomas, focos e medições:", len(est), len(mapa), len(fogo), len(clima))
    print("Anos MapBiomas:", mapa.ano.min(), "a", mapa.ano.max())
    print("Satélites e detecções:", fogo.satelite.value_counts().to_dict())
    print("Início e fim das medições:", clima.data.min().date(), clima.data.max().date())
    print("Dias sem chuva com código -999:", int(fogo.dias_sem_chuva.eq(-999).sum()))
    return est, mapa, fogo, clima


def verificar(est, mapa, fogo, clima):
    assert est.id_estacao.is_unique
    assert not clima.duplicated(["id_estacao", "data", "hora"]).any()
    assert not mapa.duplicated(["ano", "id_municipio", "id_classe"]).any()
    assert not fogo.duplicated().any()
    est_medidas = est[est.id_estacao.isin(clima.id_estacao.unique())]
    assert set(est_medidas.id_estacao) == set(clima.id_estacao.unique())
    municipios = sorted(est_medidas.id_municipio.unique())
    print("Estações cadastradas:", len(est), "| com medições:", len(est_medidas))
    print("Municípios com medições:", len(municipios))
    print(clima[["precipitacao_total", "temperatura_max", "umidade_rel_min"]].isna().mean()
            .mul(100).round(1).rename("percentual_horario_ausente").to_frame())
    return municipios


def agregar_clima(clima, est):
    clima["precipitacao_total"] = clima.precipitacao_total.where(clima.precipitacao_total.ge(0))
    clima["umidade_rel_min"] = clima.umidade_rel_min.where(clima.umidade_rel_min.between(0, 100))
    clima["temperatura_max"] = clima.temperatura_max.replace([-999, -9999], float("nan"))
    est_dia = clima.groupby(["id_estacao", "data"]).agg(
        chuva_d1=("precipitacao_total", "sum"), horas_chuva=("precipitacao_total", "count"),
        temp_max_d1=("temperatura_max", "max"), horas_temp=("temperatura_max", "count"),
        umidade_min_d1=("umidade_rel_min", "min"), horas_umidade=("umidade_rel_min", "count"),
    ).reset_index()
    for coluna, contagem, minimo in [("chuva_d1", "horas_chuva", 24), ("temp_max_d1", "horas_temp", 18),
                                    ("umidade_min_d1", "horas_umidade", 18)]:
        est_dia[coluna] = est_dia[coluna].where(est_dia[contagem].ge(minimo))
    est_dia = est_dia.merge(est[["id_estacao", "id_municipio"]], on="id_estacao", validate="many_to_one")
    variaveis_clima = ["chuva_d1", "temp_max_d1", "umidade_min_d1"]
    mun_dia = est_dia.groupby(["id_municipio", "data"])[variaveis_clima].mean().reset_index()
    mun_dia["data"] += pd.Timedelta(days=1)
    return mun_dia, variaveis_clima


def montar_calendario(mapa, fogo, municipios, mun_dia):
    solo = (mapa.loc[mapa.ano.eq(2021) & mapa.id_classe.isin([1, 2, 3])]
            .pivot(index="id_municipio", columns="id_classe", values="area")
            .rename(columns={1:"area_antropica_km2", 2:"area_veg_primaria_km2", 3:"area_veg_secundaria_km2"}))
    dias = pd.date_range("2025-01-01", "2025-12-31")
    painel = pd.MultiIndex.from_product([municipios, dias], names=["id_municipio", "data"]).to_frame(index=False)
    painel = painel.merge(mun_dia, on=["id_municipio", "data"], how="left", validate="one_to_one")
    painel = painel.merge(solo, on="id_municipio", how="left", validate="many_to_one")
    ref = fogo[fogo.satelite.eq("AQUA_M-T") & fogo.ano.eq(2025)].copy()
    ref["data"] = ref.data_hora.dt.normalize()
    nacional = pd.DatetimeIndex(ref.data.unique())
    contagens = ref.groupby(["id_municipio", "data"]).size().rename("focos_observados")
    painel = painel.merge(contagens, on=["id_municipio", "data"], how="left", validate="one_to_one")
    painel["atividade_nacional"] = painel.data.isin(nacional)
    painel["focos_observados"] = painel.focos_observados.fillna(0).where(painel.atividade_nacional).astype("Int64")
    assert len(painel) == len(municipios) * len(dias)
    assert not painel.duplicated(["id_municipio", "data"]).any()
    assert painel.focos_observados.sum() == ref.id_municipio.isin(municipios).sum()
    print("Datas sem detecção nacional:", dias.difference(nacional).strftime("%d/%m/%Y").tolist())
    print("Linhas no calendário:", len(painel))
    print("Municípios presentes no MapBiomas de 2021:", len(set(municipios) & set(solo.index)))
    return painel


def rotular(painel, variaveis_clima):
    painel["risco_observado"] = pd.cut(painel.focos_observados.astype("float64"), bins=[-1, 0, 1, float("inf")],
                                      labels=["baixo", "médio", "alto"])
    painel["amostra"] = "treino"
    painel.loc[painel.data.ge("2025-09-01"), "amostra"] = "validacao"
    painel.loc[painel.data.ge("2025-11-01"), "amostra"] = "teste"
    painel["elegivel"] = painel.risco_observado.notna() & painel[variaveis_clima].notna().any(axis=1)
    print(painel.groupby("amostra").elegivel.agg(linhas="size", elegiveis="sum"))
    desenv = painel[painel.elegivel & painel.amostra.ne("teste")]
    print(pd.crosstab(desenv.amostra, desenv.risco_observado))
    print("Municípios elegíveis no treino:", desenv.loc[desenv.amostra.eq("treino"), "id_municipio"].nunique())
    return painel


def exportar(painel):
    SAIDA.mkdir(parents=True, exist_ok=True)
    painel.to_csv(ARQUIVO_PAINEL, index=False, compression="gzip")
    print(f"Base consolidada salva em {ARQUIVO_PAINEL}")


if __name__ == "__main__":
    est, mapa, fogo, clima = carregar()
    municipios = verificar(est, mapa, fogo, clima)
    meteo, nomes_clima = agregar_clima(clima, est)
    painel = montar_calendario(mapa, fogo, municipios, meteo)
    exportar(rotular(painel, nomes_clima))
