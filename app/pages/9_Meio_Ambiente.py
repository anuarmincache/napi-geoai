"""Meio Ambiente — moldura territorial IBGE, sem indicador ambiental inventado."""

from __future__ import annotations

import pandas as pd
import streamlit as st
from geoai.portal import (
    environment_source_inventory,
    explorer_attribution_lines,
    list_municipalities,
    municipality_label,
    municipality_map_html,
)
from geoai.portal.landcover_panel import (
    landcover_attribution_lines,
    landcover_change,
    landcover_composition,
    landcover_ranked,
)
from geoai.portal.landcover_timeline import landcover_timeline_map_html
from geoai.portal.textos_legados import atualizar, atualizar_lista

from _bootstrap import (
    br_num,
    cached_landcover_panel,
    cached_municipality_layer,
    configure_page,
    page_header,
    render_html_map,
    sidebar_brand,
)

configure_page("Meio Ambiente")
sidebar_brand()

page_header(
    "Cobertura e uso da terra",
    "Floresta, agricultura, pastagem e área urbana nos 399 municípios, de 1985 a 2025.",
    art_kind="forest",
    eyebrow="Território",
    banner="banner-cobertura.webp",
    banner_alt="Mapa do Paraná com camadas de cobertura da terra sobrepostas",
    chips=(
        "Floresta",
        "Agricultura",
        "Pastagem",
        "Área urbana",
        "De 1985 a 2025",
    ),
)
lc = cached_landcover_panel()
if lc.available:
    st.caption(
        "Cobertura e uso da terra dos 399 municípios do Paraná, de 1985 a "
        f"{lc.panel['last_year']}, segundo o MapBiomas Coleção 11. Não há taxa "
        "de desmatamento, unidade de conservação ou recurso hídrico nesta página."
    )
else:
    st.caption(
        "Consulta territorial do Paraná. Não há percentual de vegetação, "
        "desmatamento, unidade de conservação ou recurso hídrico nesta página."
    )

inventory = environment_source_inventory()
_sources = st.expander(
    "Fontes ambientais e situação de cada uma", expanded=not lc.available
)
for item in inventory:
    if not item.catalogued and not item.local_file:
        continue
    if item.validated and item.integrated:
        state = (
            "arquivo validado e integrado"
            if item.supports_environmental_indicator
            else "arquivo validado e integrado como moldura territorial"
        )
    elif item.catalogued and not item.local_file:
        state = "catalogada, sem arquivo local"
    elif not item.catalogued and not item.local_file:
        state = "não catalogada e sem arquivo local"
    else:
        state = "arquivo presente, ainda não validado"
    _sources.markdown(f"**{item.theme_pt}** — {item.organization}: {state}.")
    _sources.caption(item.note_pt)

if lc.available:
    st.warning(
        "Unidades de conservação e recursos hídricos estão indisponíveis. "
        "A cobertura da terra vem do MapBiomas: floresta mapeada não é área "
        "protegida, e a mudança entre anos não é taxa de desmatamento."
    )
else:
    st.warning(
        "MapBiomas, unidades de conservação e recursos hídricos estão "
        "indisponíveis. Nenhum indicador ambiental foi calculado."
    )
    st.caption(
        "A tabela municipal da Coleção 11 está identificada na página oficial "
        "de estatísticas (1985–2025, hectares). " + (lc.missing_reason_pt or "")
    )

lc_year = None
group_labels: dict[str, str] = {}
if lc.available:
    group_labels = {g["key"]: g["label_pt"] for g in lc.panel["groups"]}

bundle = cached_municipality_layer()
if not bundle.validated_for_map:
    st.error(atualizar(bundle.missing_reason_pt) or "Malha municipal indisponível.")
    st.stop()

records = list_municipalities(bundle)
label_to_code = {municipality_label(rec): rec.code for rec in records}
code_to_label = {code: label for label, code in label_to_code.items()}
labels = list(label_to_code.keys())

if "env_code" not in st.session_state:
    st.session_state.env_code = None


def _on_city() -> None:
    label = st.session_state.get("env_city")
    if label in label_to_code:
        st.session_state.env_code = label_to_code[label]


NONE_SELECTION = "— Mapa geral do Paraná —"

options = [NONE_SELECTION, *label_to_code]
current = code_to_label.get(str(st.session_state.env_code or ""))
if "env_city" not in st.session_state or st.session_state.env_city not in options:
    st.session_state.env_city = current or options[0]
chosen = st.session_state.env_city
st.session_state.env_code = label_to_code.get(chosen)

left, right = st.columns([2.2, 1], gap="medium")
with right:
    st.markdown("#### Município")
    st.selectbox(
        "Município das tabelas",
        options=options,
        key="env_city",
        on_change=_on_city,
        help="Digite para filtrar pelo nome ou pelo código IBGE.",
    )

with left:
    with st.spinner("Renderizando malha municipal…"):
        try:
            if lc.available:
                html = landcover_timeline_map_html(bundle, lc)
            else:
                html = municipality_map_html(
                    bundle,
                    selected_code=st.session_state.env_code,
                )
            render_html_map(html, height=640)
            if lc.available:
                st.caption(
                    "O mapa tem os nove anos do painel dentro dele. **Classe "
                    "dominante** pinta cada município com a cor da classe "
                    "maior; **Uma classe** mostra uma só, repartida em "
                    "faixas de percentual. O botão de play percorre 1985 a "
                    "2025. A cor caminha devagar entre um ano e o seguinte, "
                    "mas nenhum número é interpolado: só existem os anos "
                    "oficiais do painel. As faixas são as mesmas em todos os "
                    "anos, senão a mesma cor diria coisas diferentes em 1985 "
                    "e em 2025. As cores são as do MapBiomas em versão mais "
                    "forte: as oficiais foram feitas para mapa de pixel e "
                    "somem quando viram polígono de município."
                )
        except Exception as exc:  # noqa: BLE001
            st.error(f"Falha no mapa: {exc}")

if lc.available:
    if "env_year" not in st.session_state:
        st.session_state.env_year = lc.panel["last_year"]
    lc_year = st.select_slider(
        "Ano das tabelas abaixo",
        options=lc.panel["years"],
        key="env_year",
        help=lc.panel["year_rule_pt"],
    )
    st.caption(
        "Hectares são dado oficial, e o percentual é calculado sobre a área "
        "mapeada. O mapa acima tem linha do tempo própria e não depende "
        "deste controle."
    )

code = st.session_state.env_code
selected = next((rec for rec in records if rec.code == code), None)
st.subheader("Território selecionado")
if selected is None:
    st.info("Nenhum município selecionado. O mapa mostra o Paraná.")
else:
    st.markdown(f"**{selected.name}** · código IBGE `{selected.code}`")
    c1, c2, c3 = st.columns(3)
    c1.metric("Código IBGE", selected.code)
    c2.metric("Área oficial (km²)", f"{br_num(selected.area_km2, 1)}")
    if lc.available:
        maior = max(
            landcover_composition(lc, selected.code, int(lc_year)),
            key=lambda r: r["hectares"],
        )
        tem = maior["percent"] is not None and maior["hectares"] > 0
        c3.metric(
            f"{maior['label_pt']} em {lc_year}" if tem else f"Cobertura em {lc_year}",
            f"{br_num(maior['percent'], 1)}%" if tem else "sem dado",
            help="Maior classe do município nesse ano, em % da área mapeada.",
        )
    else:
        c3.metric("Indicador ambiental", "indisponível")
    st.caption(
        "A área é o valor oficial da Malha Municipal do IBGE de 2025. "
        "Não representa vegetação, desmatamento nem aptidão ambiental."
    )

if lc.available:
    scope_code = selected.code if selected is not None else None
    scope_name = selected.name if selected is not None else "Paraná"
    last_year = lc.panel["last_year"]
    first_year = lc.panel["years"][0]
    st.subheader(f"Cobertura e uso da terra em {lc_year}: {scope_name}")
    comp = landcover_composition(lc, scope_code, int(lc_year))
    comp_df = pd.DataFrame(
        [
            {
                "Classe": r["label_pt"],
                "Hectares": round(r["hectares"]),
                "% da área mapeada": round(r["percent"], 1)
                if r["percent"] is not None
                else None,
            }
            for r in comp
        ]
    )
    b1, b2 = st.columns([1.3, 1])
    with b1:
        st.bar_chart(comp_df, x="Classe", y="% da área mapeada", horizontal=True)
    with b2:
        st.dataframe(comp_df, hide_index=True, width="stretch")
    if selected is not None:
        row = lc.panel["municipalities"][selected.code]
        st.caption(
            f"Área mapeada em {last_year}: "
            f"{br_num(row['mapped_ha_last'] / 100, 1)} km². Área oficial IBGE: "
            f"{br_num(row['ibge_area_km2'], 1)} km². Diferença: "
            f"{br_num(100 * row['relative_delta_vs_ibge'], 2)}%. "
            "Os hectares não foram reescalados."
        )

    st.subheader(f"O que mudou de {first_year} a {last_year}: {scope_name}")
    change = landcover_change(lc, scope_code, first_year, last_year)
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Classe": r["label_pt"],
                    f"Hectares em {first_year}": round(r["hectares_a"]),
                    f"Hectares em {last_year}": round(r["hectares_b"]),
                    "Diferença (ha)": round(r["delta_ha"]),
                    "Diferença (pontos percentuais)": round(r["delta_pp"], 1)
                    if r["delta_pp"] is not None
                    else None,
                }
                for r in change
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Diferença de estoque entre os dois anos, por classe. Não é taxa de "
        "desmatamento, não mostra onde a mudança ocorreu e não distingue "
        "conversão de regeneração."
    )

    st.subheader("Maiores percentuais por classe")
    rank_group = st.selectbox(
        "Classe do ranking",
        options=list(group_labels),
        format_func=lambda k: group_labels[k],
        key="env_group",
    )
    st.caption(f"Dez maiores em {group_labels[rank_group]}, {lc_year}.")
    names_by_code = {rec.code: rec.name for rec in records}
    top = landcover_ranked(lc, rank_group, int(lc_year), names_by_code, limit=10)
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Município": r["NM_MUN"],
                    "Código IBGE": r["CD_MUN"],
                    "% da área mapeada": round(r["percent"], 1),
                }
                for r in top
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption("Ordenação descritiva. Não é ranking ambiental nem de aptidão.")
    export = [
        {
            "CD_MUN": rec.code,
            "NM_MUN": rec.name,
            "ano": int(lc_year),
            **{
                f"{r['key']}_ha": round(r["hectares"], 2)
                for r in landcover_composition(lc, rec.code, int(lc_year))
            },
        }
        for rec in records
    ]
    st.download_button(
        f"Baixar cobertura dos 399 municípios em {lc_year} (CSV)",
        pd.DataFrame(export).to_csv(index=False).encode("utf-8-sig"),
        file_name=f"napi_geoai_cobertura_{lc_year}.csv",
        mime="text/csv",
    )

st.subheader("Fonte, referência e método")
for line in explorer_attribution_lines(bundle):
    st.caption(line)
if lc.available:
    for line in landcover_attribution_lines(lc):
        st.caption(line)
    for line in atualizar_lista(lc.panel.get("notices_pt")):
        st.caption(line)
    st.caption("CNUC/ICMBio e ANA/IAT ainda não foram integrados.")
else:
    st.caption(
        "Resolução ambiental: não se aplica. A malha municipal não tem "
        "resolução de sensor. MapBiomas, CNUC/ICMBio e ANA/IAT ainda não "
        "foram integrados."
    )
    st.caption(
        "Próximo dado: estatística municipal oficial de uso do solo, com "
        "código IBGE conferido contra os 399, antes de qualquer percentual."
    )
