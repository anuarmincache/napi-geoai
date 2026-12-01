"""Explorador territorial interativo — 399 municípios do Paraná (MVP 09.1)."""

from __future__ import annotations

import json

import streamlit as st
from geoai.connectors.ibge import EXPECTED_PR_MUNICIPALITY_COUNT
from geoai.portal import (
    compare_municipalities,
    explorer_attribution_lines,
    get_municipality,
    list_municipalities,
    municipality_label,
    municipality_map_html,
    polo_city_records,
)
from geoai.portal.textos_legados import atualizar

from _bootstrap import (
    br_num,
    cached_municipality_layer,
    configure_page,
    page_header,
    render_footer,
    render_html_map,
    sidebar_brand,
)

NONE_SELECTION = "— Mapa geral do Paraná (sem destaque) —"

configure_page("Explorador territorial")
sidebar_brand()

page_header(
    "Explorar o mapa do Paraná",
    "Os 399 municípios em um mapa, com busca por nome ou código IBGE.",
    art_kind="map",
    eyebrow="Comece aqui",
    banner="banner-explorador.webp",
    banner_alt=(
        "Mapa do Paraná com a divisa de todos os municípios desenhada, sobre "
        "uma paisagem de lavouras ao entardecer"
    ),
    chips=(
        "Os 399 municípios",
        "Busca por nome ou código",
        "Comparação entre dois",
    ),
)
st.caption(
    "Malha Municipal oficial do IBGE, edição 2025 — **todos os "
    f"{EXPECTED_PR_MUNICIPALITY_COUNT} municípios** disponíveis. "
    "Limite administrativo **não** é aptidão solar nem viabilidade comercial."
)

bundle = cached_municipality_layer()
if not bundle.validated_for_map:
    st.error(
        bundle.missing_reason_pt
        or "A malha municipal não passou na validação e não será exibida."
    )
    render_footer()
    st.stop()

all_recs = list_municipalities(bundle)
label_to_code = {municipality_label(r): r.code for r in all_recs}
labels_all = list(label_to_code.keys())
code_to_label = {code: lab for lab, code in label_to_code.items()}
polos = polo_city_records(bundle)
polo_labels = {municipality_label(r): r.code for r in polos}

if "explorer_code" not in st.session_state:
    # Primeira visita: mapa geral, sem município pré-selecionado.
    st.session_state.explorer_code = None
if "polo_choice" not in st.session_state:
    st.session_state.polo_choice = "(nenhum)"
if "explorer_select_label" not in st.session_state:
    st.session_state.explorer_select_label = NONE_SELECTION


def _on_polo_change() -> None:
    choice = st.session_state.get("polo_choice")
    if choice and choice != "(nenhum)":
        code = polo_labels[choice]
        st.session_state.explorer_code = code
        st.session_state.explorer_select_label = code_to_label[code]
        st.session_state.polo_choice = "(nenhum)"
        if code in code_to_label:
            st.session_state.cmp_a = code_to_label[code]


def _on_select_change() -> None:
    lab = st.session_state.get("explorer_select_label")
    if lab == NONE_SELECTION:
        st.session_state.explorer_code = None
    elif lab in label_to_code:
        st.session_state.explorer_code = label_to_code[lab]
        st.session_state.cmp_a = lab


st.markdown("### Escolher município")

c_search, c_polo = st.columns([2, 1], gap="medium")
with c_search:
    options = [NONE_SELECTION, *labels_all]
    if st.session_state.explorer_select_label not in options:
        st.session_state.explorer_select_label = NONE_SELECTION
    st.selectbox(
        "Município selecionado",
        options=options,
        key="explorer_select_label",
        on_change=_on_select_change,
        help=(
            "Digite para filtrar pelo nome ou pelo código IBGE. Escolha o "
            "mapa geral para ver o Paraná sem destaque."
        ),
    )
    lab = st.session_state.explorer_select_label
    if lab == NONE_SELECTION:
        st.session_state.explorer_code = None
    elif lab in label_to_code:
        st.session_state.explorer_code = label_to_code[lab]

with c_polo:
    st.markdown("#### Cidades-polo (atalhos)")
    st.caption(
        f"20 atalhos regionais — **não** é ranking. "
        f"O catálogo tem {EXPECTED_PR_MUNICIPALITY_COUNT} municípios."
    )
    st.selectbox(
        "Atalho rápido",
        options=["(nenhum)", *polo_labels.keys()],
        key="polo_choice",
        on_change=_on_polo_change,
        help="Ao escolher um polo, a busca é limpa e o mapa destaca a cidade.",
    )

selected_code = st.session_state.explorer_code

st.markdown(
    """
    <style>
    iframe[title="streamlit_html"] {
      background: #e8eef5 !important;
      border: 0 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

map_col, meta_col = st.columns([2.2, 1], gap="medium")
with meta_col:
    with st.expander("Personalizar mapa", expanded=False):
        fill_opacity = st.slider(
            "Opacidade do preenchimento", 0.05, 0.7, 0.28, 0.05
        )
        line_weight = st.slider("Espessura do contorno", 0.5, 3.0, 1.0, 0.5)
        map_height = st.select_slider(
            "Altura do mapa (px)",
            options=[420, 520, 600, 680, 760],
            value=600,
            help="Ajuste para notebooks ou telas estreitas.",
        )

    st.markdown("#### Município em foco")
    rec = get_municipality(bundle, selected_code) if selected_code else None
    if rec:
        st.metric("Nome", rec.name)
        st.metric("Código IBGE", rec.code)
        st.metric("Área oficial (km²)", f"{br_num(rec.area_km2, 1)}")
    else:
        st.info(
            f"Mapa geral: {EXPECTED_PR_MUNICIPALITY_COUNT} municípios. "
            "Selecione um município na busca ou use um atalho."
        )

    with st.expander("Fonte e metodologia", expanded=False):
        for line in explorer_attribution_lines(bundle):
            st.markdown(
                f'<p class="napi-meta">{line}</p>', unsafe_allow_html=True
            )
        st.caption("Basemap: © OpenStreetMap contributors.")

with map_col:
    with st.spinner("Renderizando mapa municipal…"):
        try:
            html = municipality_map_html(
                bundle,
                selected_code=selected_code,
                fill_opacity=float(fill_opacity),
                line_weight=float(line_weight),
            )
            render_html_map(html, height=int(map_height))
        except Exception as exc:  # noqa: BLE001
            st.error(f"Falha ao renderizar mapa: {exc}")

st.subheader("Comparação territorial (dois municípios)")
st.caption(
    "Somente atributos verificáveis da malha. Sem população, PIB, irradiação "
    "ou oportunidade inventados."
)

if selected_code and selected_code in code_to_label:
    preferred_a = code_to_label[selected_code]
else:
    preferred_a = labels_all[0]
if "cmp_a" not in st.session_state:
    st.session_state.cmp_a = preferred_a
if st.session_state.cmp_a not in labels_all:
    st.session_state.cmp_a = preferred_a

if "cmp_b" not in st.session_state:
    # Prefer Londrina quando A é Maringá; senão o segundo da lista.
    londrina = next((lab for lab in labels_all if "4113700" in lab), None)
    if preferred_a != londrina and londrina:
        st.session_state.cmp_b = londrina
    else:
        st.session_state.cmp_b = next(
            (lab for lab in labels_all if lab != preferred_a),
            labels_all[0],
        )
if st.session_state.cmp_b not in labels_all:
    st.session_state.cmp_b = labels_all[min(1, len(labels_all) - 1)]

left, right = st.columns(2)
with left:
    a_lab = st.selectbox(
        "Município A",
        labels_all,
        key="cmp_a",
        help="Usa a seleção do mapa como padrão, quando houver.",
    )
with right:
    b_lab = st.selectbox(
        "Município B",
        labels_all,
        key="cmp_b",
    )

cmp = compare_municipalities(
    bundle,
    label_to_code[a_lab],
    label_to_code[b_lab],
)
if not cmp.get("ok"):
    st.warning(cmp.get("message", "Comparação indisponível."))
else:
    ca, cb = st.columns(2)
    with ca:
        st.markdown(f"**{cmp['a']['name']}** (`{cmp['a']['code']}`)")
        st.write(f"Área IBGE: **{br_num(cmp['a']['area_km2'], 1)} km²**")
    with cb:
        st.markdown(f"**{cmp['b']['name']}** (`{cmp['b']['code']}`)")
        st.write(f"Área IBGE: **{br_num(cmp['b']['area_km2'], 1)} km²**")
    if cmp.get("area_km2_delta_a_minus_b") is not None:
        st.write(
            f"Diferença de área (A − B): "
            f"**{br_num(cmp['area_km2_delta_a_minus_b'], 1)} km²**"
        )
    st.caption(str(cmp["area_source"]))
    st.warning(atualizar(str(cmp["disclaimer_pt"])))

    report = {
        "produto": "comparacao_territorial_parana",
        "fonte": "IBGE Malha Municipal Digital",
        "edicao": bundle.provenance.get("edition"),
        "comparacao": cmp,
        "aviso": "Não é aptidão solar nem ranking comercial.",
    }
    st.download_button(
        "Baixar comparação (JSON)",
        data=json.dumps(report, ensure_ascii=False, indent=2),
        file_name=f"comparacao_{cmp['a']['code']}_{cmp['b']['code']}.json",
        mime="application/json",
    )

render_footer()
