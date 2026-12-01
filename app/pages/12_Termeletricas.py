"""Termelétricas do Paraná, separadas pelo combustível que queimam."""

from __future__ import annotations

import streamlit as st
from geoai.portal.formatos import (
    explicacao_do_combustivel,
    numero_br,
    rotulo_combustivel,
)
from geoai.portal.termeletricas import (
    COR_GRUPO,
    ROTULO_CADASTRO,
    fontes_do_grupo,
    grupos_do_cadastro,
    load_termeletricas_bundle,
    municipios_da_fonte,
    termeletricas_attribution_lines,
    termeletricas_map_html,
    unidade,
)

from _bootstrap import (
    barras_html,
    cached_municipality_layer,
    configure_page,
    page_header,
    render_footer,
    render_html_map,
    sidebar_brand,
)

configure_page("Termelétricas")
sidebar_brand()

page_header(
    "Termelétricas por combustível",
    "O que cada térmica do Paraná queima, onde ela está e quanto ela instala.",
    art_kind="map",
    eyebrow="Energia",
    banner="banner-termeletricas.webp",
    banner_alt=(
        "Usina térmica ao pôr do sol sobre o mapa do Paraná, com "
        "biodigestores de cúpula verde, tanques e uma pilha de resíduo de "
        "madeira em primeiro plano"
    ),
    chips=("Biomassa", "Biogás", "Fóssil", "Rede", "Consumo próprio"),
)

st.info(
    "A ANEEL registra toda térmica com a mesma sigla, UTE. O que separa um "
    "biodigestor de granja de uma usina a gás natural é o combustível, e ele "
    "fica em outra coluna do cadastro. Esta página abre essa coluna."
)

mun = cached_municipality_layer()
termo = load_termeletricas_bundle()
if not termo.available:
    st.error(termo.missing_reason_pt or "Painel de termelétricas indisponível.")
    render_footer()
    st.stop()

cadastro = st.radio(
    "Para onde vai a energia",
    options=list(ROTULO_CADASTRO),
    format_func=ROTULO_CADASTRO.__getitem__,
    horizontal=True,
    help=(
        "São dois cadastros separados da ANEEL. Vai para a rede é a geração "
        "centralizada, medida em MW. Consumo próprio é a geração distribuída, "
        "medida em kW. Os dois não se somam."
    ),
)
un = unidade(termo, cadastro)
st.caption(str((termo.panel.get(cadastro) or {}).get("nota_pt") or ""))

grupos = grupos_do_cadastro(termo, cadastro)
if not grupos:
    st.warning("Nenhuma térmica registrada neste cadastro.")
    render_footer()
    st.stop()

st.markdown("#### Por grupo de combustível")
st.markdown(
    barras_html(
        f"Potência instalada ({un})",
        [
            (
                g,
                p,
                COR_GRUPO.get(g, "#55655a"),
                f" · {n} unidade" + ("" if n == 1 else "s"),
            )
            for g, n, p in grupos
        ],
        sufixo=f" {un}",
        casas=2,
    ),
    unsafe_allow_html=True,
)

nomes_grupos = [g for g, _n, _p in grupos]
grupo = st.radio(
    "Abrir um grupo",
    options=nomes_grupos,
    horizontal=True,
    key=f"termo_grupo_{cadastro}",
)

fontes = fontes_do_grupo(termo, cadastro, grupo)
cor = COR_GRUPO.get(grupo, "#55655a")
st.markdown(f"#### Combustíveis do grupo {grupo}")
st.markdown(
    barras_html(
        f"Potência instalada ({un})",
        [
            (
                rotulo_combustivel(f),
                p,
                cor,
                f" · {n} unidade" + ("" if n == 1 else "s"),
            )
            for f, n, p in fontes
        ],
        sufixo=f" {un}",
        casas=2,
    ),
    unsafe_allow_html=True,
)

fonte = st.radio(
    "Ver no mapa",
    options=[f for f, _n, _p in fontes],
    format_func=rotulo_combustivel,
    horizontal=True,
    key=f"termo_fonte_{cadastro}_{grupo}",
)
explicacao = explicacao_do_combustivel(fonte)
if explicacao:
    st.info(f"**{rotulo_combustivel(fonte)}.** {explicacao}")

dados = municipios_da_fonte(termo, cadastro, fonte)
nomes = termo.panel.get("municipios") or {}

esq, dir_ = st.columns([2.1, 1], gap="medium")
with dir_:
    st.markdown("#### Onde está")
    if not dados:
        st.warning("Nenhum município com este combustível no cadastro.")
    else:
        ordenado = sorted(dados.items(), key=lambda x: -x[1]["potencia"])
        st.markdown(
            barras_html(
                f"Maiores do Paraná ({un})",
                [
                    (
                        nomes.get(cod, cod),
                        d["potencia"],
                        cor,
                        f" · {int(d['n'])} unidade" + ("" if d["n"] == 1 else "s"),
                    )
                    for cod, d in ordenado[:10]
                ],
                sufixo=f" {un}",
                casas=2,
            ),
            unsafe_allow_html=True,
        )
        total = sum(d["potencia"] for d in dados.values())
        st.caption(
            f"**{rotulo_combustivel(fonte)}** aparece em "
            f"**{len(dados)}** dos 399 municípios, "
            f"somando **{numero_br(total, 2)} {un}**. "
            "Município em cinza tracejado não tem nenhuma unidade deste "
            "combustível registrada, o que não é o mesmo que ter zero potência."
        )

with esq:
    with st.spinner("Renderizando o mapa…"):
        try:
            html = termeletricas_map_html(
                mun, termo, cadastro, fonte, cor=cor, unidade_texto=un
            )
            render_html_map(html, height=560)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Falha no mapa: {exc}")

nao = (termo.panel.get("rede") or {}).get("nao_associadas") or []
if cadastro == "rede" and nao:
    st.caption(
        f"{len(nao)} térmica(s) do cadastro não puderam ser associadas a um "
        "município, porque a coordenada está ausente, é inválida ou cai fora "
        "da malha do Paraná. Elas entram nos totais por combustível e ficam "
        "fora do mapa."
    )

for aviso in termo.panel.get("notices_pt") or []:
    st.caption(str(aviso))

with st.expander("Fonte e metodologia", expanded=False):
    for linha in termeletricas_attribution_lines(termo):
        st.markdown(f'<p class="napi-meta">{linha}</p>', unsafe_allow_html=True)

render_footer()
