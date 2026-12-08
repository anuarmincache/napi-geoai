"""Catálogo de fontes e retrato de qualidade dos dados preparados."""

from __future__ import annotations

import streamlit as st
from geoai.connectors.catalog import list_sources
from geoai.portal.relatorios import relatorios_tecnicos

from _bootstrap import (
    configure_page,
    page_header,
    sidebar_brand,
)

configure_page("Fontes e qualidade")
sidebar_brand()

page_header(
    "Fontes e qualidade dos dados",
    "De onde vem cada dado, quando foi coletado e como foi conferido.",
    art_kind="docs",
    eyebrow="Transparência",
    banner="banner-fontes.webp",
    banner_alt=(
        "Logos de IBGE, ANEEL, INPE, MapBiomas, ONS e Governo do Paraná sobre "
        "um notebook com o painel do projeto"
    ),
    # Os logos ficam à esquerda da arte: sem isso o recorte da tela estreita
    # corta justamente as instituições que fornecem o dado.
    banner_pos="center left",
    # As três primeiras alimentam o site hoje. O "(previsto)" nas duas últimas
    # é o que separa fonte em uso de fonte ainda não coletada, desde que a
    # tabela abaixo deixou de trazer a coluna de situação.
    chips=(
        "IBGE",
        "ANEEL",
        "MapBiomas",
        "INPE (previsto)",
        "ONS (previsto)",
    ),
)
st.caption(
    "Catálogo das fontes oficiais usadas ou previstas no projeto. As fontes "
    "são conferidas na preparação dos dados, não a cada visita."
)

sources = list_sources()
rows = [
    {
        "Organização": s.organization,
        "Produto": s.product,
    }
    for s in sources
]
st.dataframe(rows, width="stretch", hide_index=True)

st.markdown("### Relatórios técnicos")
st.caption(
    "As duas verificações que sustentam os números das outras páginas. O "
    "arquivo original de cada uma fica disponível para quem quiser conferir "
    "fora daqui."
)

for relatorio in relatorios_tecnicos():
    with st.expander(relatorio.titulo):
        st.write(relatorio.resumo)
        st.dataframe(
            [
                {"O que foi verificado": rotulo, "Resultado": valor}
                for rotulo, valor in relatorio.linhas
            ],
            width="stretch",
            hide_index=True,
        )
        st.caption(
            f"Gerado em {relatorio.gerado_em} com {relatorio.motor}. As versões "
            "ficam registradas porque mudança de biblioteca pode alterar "
            "resultado de reprojeção."
        )
        if relatorio.arquivo is not None and relatorio.arquivo.exists():
            st.download_button(
                "Baixar o relatório completo",
                data=relatorio.arquivo.read_bytes(),
                file_name=relatorio.nome_do_arquivo,
                mime="application/json",
                key=f"baixar-{relatorio.nome_do_arquivo}",
            )
