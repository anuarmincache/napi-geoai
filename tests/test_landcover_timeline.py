"""O mapa com linha do tempo leva a série inteira sem inventar ano nenhum."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from geoai.connectors.ibge import EXPECTED_PR_MUNICIPALITY_COUNT
from geoai.portal.landcover_panel import landcover_share, load_landcover_bundle
from geoai.portal.landcover_timeline import (
    CLASSES_EM_DESTAQUE,
    COR_NEUTRA,
    landcover_timeline_map_html,
)
from geoai.portal.municipal_explorer import load_municipality_layer

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def mapa() -> tuple[str, dict]:
    lc = load_landcover_bundle(REPO)
    mb = load_municipality_layer(REPO)
    if not lc.available or not mb.available:
        pytest.skip("painel MapBiomas ou malha municipal indisponível")
    html = landcover_timeline_map_html(mb, lc)
    # Os dados vão embutidos numa única atribuição no script da página.
    marca = "const D = "
    ini = html.index(marca) + len(marca)
    fim = html.index(";\n", ini)
    return html, json.loads(html[ini:fim])


def test_sem_marcador_sobrando_no_gabarito(mapa: tuple[str, dict]) -> None:
    html, _ = mapa
    for marcador in ("__DADOS__", "__NEUTRA__", "__REALCE__", "__TITULO__"):
        assert marcador not in html, f"{marcador} não foi substituído"


def test_leva_os_399_municipios(mapa: tuple[str, dict]) -> None:
    _, d = mapa
    assert len(d["nomes"]) == EXPECTED_PR_MUNICIPALITY_COUNT
    assert len(d["valores"]) == EXPECTED_PR_MUNICIPALITY_COUNT
    assert len(d["malha"]["features"]) == EXPECTED_PR_MUNICIPALITY_COUNT


def test_so_existem_os_anos_oficiais_do_painel(mapa: tuple[str, dict]) -> None:
    """Nenhum ano é interpolado.

    A transição suave entre um ano e o seguinte é de cor, feita no navegador.
    Se algum dia alguém preencher os anos que faltam por interpolação, este
    teste cai, que é o ponto dele.
    """
    _, d = mapa
    oficiais = [int(a) for a in load_landcover_bundle(REPO).panel["years"]]
    assert d["anos"] == oficiais
    for linha in d["valores"]:
        assert len(linha) == len(oficiais)


def test_valores_batem_com_a_fonte(mapa: tuple[str, dict]) -> None:
    _, d = mapa
    lc = load_landcover_bundle(REPO)
    chaves = [g["chave"] for g in d["grupos"]]
    # Uma amostra ampla: todo município, primeiro e último ano, todas as classes.
    for i, (code, _nome) in enumerate(d["nomes"]):
        for a in (0, len(d["anos"]) - 1):
            for g, chave in enumerate(chaves):
                esperado = landcover_share(lc, code, chave, d["anos"][a])
                assert d["valores"][i][a][g] == round(esperado or 0.0, 1)


def test_escala_de_uma_classe_vale_para_a_serie_inteira(mapa: tuple[str, dict]) -> None:
    """O teto é o da série, não o do ano.

    Com teto por ano, a mesma cor significaria percentuais diferentes em 1985 e
    em 2025, e a animação passaria a mentir sobre a mudança.
    """
    _, d = mapa
    for g in range(len(d["grupos"])):
        da_serie = max(
            linha[a][g]
            for linha in d["valores"]
            for a in range(len(d["anos"]))
        )
        assert d["maximos"][g] == pytest.approx(round(da_serie, 1))


def test_classe_dominante_usa_poucas_cores(mapa: tuple[str, dict]) -> None:
    """Três classes com cor própria, o resto no neutro.

    As nove cores oficiais do MapBiomas usadas juntas num mapa só não se
    separam: duas delas ficam a ΔE 6,4 mesmo para quem enxerga todas as cores.
    """
    html, d = mapa
    assert len(d["destaque"]) == CLASSES_EM_DESTAQUE
    assert COR_NEUTRA in html
    cores = {d["grupos"][g]["cor"] for g in d["destaque"]}
    assert len(cores) == CLASSES_EM_DESTAQUE
    assert COR_NEUTRA not in cores


def test_html_estavel_entre_chamadas() -> None:
    """Mesma entrada, mesmo HTML.

    É o que faz o Streamlit gravar o arquivo do mapa uma vez só, em vez de a
    cada recarga da página.
    """
    lc = load_landcover_bundle(REPO)
    mb = load_municipality_layer(REPO)
    if not lc.available or not mb.available:
        pytest.skip("painel MapBiomas ou malha municipal indisponível")
    assert landcover_timeline_map_html(mb, lc) == landcover_timeline_map_html(mb, lc)
