"""Serviços do painel energético SIGA (sem Streamlit)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from geoai.connectors.ibge import EXPECTED_PR_MUNICIPALITY_COUNT
from geoai.energy.siga_aggregate import (
    PHASE_OPERACAO,
    EnergyPanelBundle,
    load_energy_panel_bundle,
)
from geoai.portal.formatos import data_br, numero_br
from geoai.portal.municipal_explorer import MunicipalityLayerBundle
from geoai.portal.paths import derived_dir, repo_root_from_here
from geoai.portal.textos_legados import atualizar_lista

__all__ = [
    "PHASE_OPERACAO",
    "EnergyPanelBundle",
    "compare_municipal_energy",
    "energy_attribution_lines",
    "energy_map_html",
    "energy_public_notice",
    "energy_scope_totals",
    "load_energy_panel_bundle",
    "municipalities_ranked",
    "municipality_generation_mix",
    "plants_table_path",
    "project_municipality_metrics",
]

_TYPE_ORDER = ("UTE", "CGH", "PCH", "UFV", "UHE", "EOL")


def energy_attribution_lines(bundle: EnergyPanelBundle) -> tuple[str, ...]:
    prov = bundle.provenance
    qual = bundle.quality
    dat = qual.get("dat_conjunto_sample") or "n/d"
    totals = bundle.panel.get("totals") or {}
    lines = [
        "Fonte: ANEEL — SIGA (Sistema de Informações de Geração)",
        f"Licença: {prov.get('license_note') or 'ODbL (Dados Abertos ANEEL)'}",
        f"Arquivo baixado em {data_br(prov.get('retrieved_at'))}",
        f"Conjunto de dados gerado pela ANEEL em {data_br(dat)}",
        "O número somado é a potência fiscalizada, em MW. Registro sem "
        "potência declarada fica fora da soma e não vira zero. Potência "
        "não é geração, que se mede em MWh.",
        "Escopo: usinas de grande porte do cadastro SIGA. A geração "
        "distribuída vem de outro cadastro da ANEEL e não se soma a esta.",
        f"Fase considerada: {PHASE_OPERACAO}",
        "Cada usina foi associada ao seu município pela coordenada do "
        "cadastro, sobre a Malha Municipal do IBGE, no QGIS.",
        f"Municípios no painel: {bundle.panel.get('municipality_count')} "
        f"(esperado {EXPECTED_PR_MUNICIPALITY_COUNT})",
        f"Cobertura da soma MW: {totals.get('soma_cobertura', 'n/d')}",
    ]
    if bundle.panel.get("nao_associados_limitation_pt"):
        lines.append(str(bundle.panel["nao_associados_limitation_pt"]))
    if bundle.panel.get("totals_caveat_pt"):
        lines.append(str(bundle.panel["totals_caveat_pt"]))
    if bundle.qgis_report:
        eng = bundle.qgis_report.get("engine") or {}
        lines.append(
            "Programas usados na associação ao município: QGIS "
            f"{eng.get('qgis_version', '?')} / GDAL {eng.get('gdal_version', '?')} "
            f"/ PROJ {eng.get('proj_version', '?')}"
        )
    recon = qual.get("spatial_reconciliation") or {}
    if recon:
        lines.append(
            "A associação de cada usina ao seu município foi conferida por "
            "dois caminhos independentes: "
            + (
                "os dois concordaram em todos os casos."
                if recon.get("ok")
                else (
                    f"{(recon.get('agreement') or {}).get('cd_mun_divergences')} "
                    "usinas ficaram com município divergente entre eles."
                )
            )
        )
    return tuple(atualizar_lista(lines))


def _tipo_metrics(row: dict[str, Any], tipo: str) -> dict[str, Any] | None:
    por = row.get("por_tipo") or {}
    hit = por.get(tipo)
    if hit is None:
        return None
    if isinstance(hit, dict):
        return hit
    # legado: por_tipo era Contagem simples
    return {
        "n": int(hit),
        "potencia_fiscalizada_mw": None,
        "n_potencia_fiscalizada_ausente": 0,
    }


def _known_mw(metrics: dict[str, Any], key: str) -> float | None:
    if key not in metrics or metrics.get(key) is None:
        return None
    return float(metrics[key])


def project_municipality_metrics(
    row: dict[str, Any],
    *,
    tipo: str | None = None,
) -> dict[str, Any]:
    """Projeta n/MW do município no escopo total ou de uma tecnologia."""

    out = dict(row)
    if not tipo:
        out["metric_scope"] = "todas_tecnologias"
        out["display_n"] = int(row.get("n_empreendimentos") or 0)
        out["display_mw"] = float(row.get("potencia_fiscalizada_mw") or 0.0)
        out["display_outorgada_mw"] = _known_mw(row, "potencia_outorgada_mw")
        out["display_ausente"] = int(row.get("n_potencia_fiscalizada_ausente") or 0)
        out["display_completa"] = bool(row.get("potencia_fiscalizada_completa", True))
        return out
    metrics = _tipo_metrics(row, tipo)
    if metrics is None:
        out["metric_scope"] = f"tipo:{tipo}"
        out["display_n"] = 0
        out["display_mw"] = 0.0
        out["display_outorgada_mw"] = 0.0
        out["display_ausente"] = 0
        out["display_completa"] = True
        out["status_dados"] = "sem_empreendimento"
        return out
    n = int(metrics.get("n") or 0)
    mw = metrics.get("potencia_fiscalizada_mw")
    aus = int(metrics.get("n_potencia_fiscalizada_ausente") or 0)
    out["metric_scope"] = f"tipo:{tipo}"
    out["display_n"] = n
    out["display_mw"] = float(mw or 0.0)
    out["display_outorgada_mw"] = _known_mw(metrics, "potencia_outorgada_mw")
    out["display_ausente"] = aus
    out["display_completa"] = aus == 0
    out["n_empreendimentos"] = n
    out["potencia_fiscalizada_mw"] = float(mw or 0.0)
    out["n_potencia_fiscalizada_ausente"] = aus
    out["potencia_fiscalizada_completa"] = aus == 0
    if n == 0:
        out["status_dados"] = "sem_empreendimento"
    else:
        out["status_dados"] = "agregado"
    return out


def municipality_generation_mix(
    row: dict[str, Any],
    *,
    tipo: str | None = None,
) -> tuple[dict[str, Any], ...]:
    """Composição das usinas já associadas ao município.

    A potência fiscalizada e a outorgada permanecem em campos distintos.
    Usina sem CD_MUN não entra nesta conta.
    """

    por = row.get("por_tipo") or {}
    if tipo:
        keys = (tipo,)
    else:
        keys = tuple(k for k in _TYPE_ORDER if k in por) + tuple(
            sorted(k for k in por if k not in _TYPE_ORDER)
        )
    items: list[dict[str, Any]] = []
    for key in keys:
        metrics = _tipo_metrics(row, key)
        if metrics is None:
            continue
        count = int(metrics.get("n") or 0)
        if count <= 0:
            continue
        items.append(
            {
                "tipo": key,
                "n": count,
                "potencia_fiscalizada_mw": _known_mw(
                    metrics, "potencia_fiscalizada_mw"
                ),
                "potencia_outorgada_mw": _known_mw(metrics, "potencia_outorgada_mw"),
            }
        )
    return tuple(items)


def energy_public_notice(bundle: EnergyPanelBundle) -> dict[str, Any]:
    """Datas e a ressalva estadual. Não depende do filtro de tecnologia."""

    totals = bundle.panel.get("totals") or {}
    provenance = bundle.provenance
    quality = bundle.quality
    unassigned = int(totals.get("n_empreendimentos_nao_associados") or 0)
    unassigned_mw = float(totals.get("potencia_fiscalizada_mw_nao_associados") or 0.0)
    dataset_date = str(quality.get("dat_conjunto_sample") or "indisponível")
    retrieved = str(provenance.get("retrieved_at") or "indisponível")[:10]
    prepared = str(provenance.get("prepared_at") or "indisponível")[:10]
    return {
        "n_nao_associados_operacao": unassigned,
        "mw_fiscalizada_nao_associados": unassigned_mw,
        "dat_conjunto": dataset_date,
        "retrieved_at": retrieved,
        "prepared_at": prepared,
        "notice_pt": (
            f"{unassigned} usinas em operação não aparecem no mapa porque a "
            "coordenada do cadastro está ausente, é inválida ou cai fora da "
            f"malha municipal. Elas somam {numero_br(unassigned_mw, 1)} MW e "
            "entram no total do estado, não no de um município. Potência em "
            "MW não é energia gerada em MWh."
        ),
    }


def energy_scope_totals(
    bundle: EnergyPanelBundle,
    *,
    tipo: str | None = None,
) -> dict[str, Any]:
    """KPIs do cabeçalho no escopo (todas as tecnologias ou um SigTipoGeracao).

    Preserva catálogo 399. Recalcula usinas, MW conhecida, municípios com
    usinas associadas e não associados no mesmo escopo.
    """

    panel = bundle.panel
    projected = [
        project_municipality_metrics(r, tipo=tipo)
        for r in (panel.get("municipalities") or [])
    ]
    n_mun_catalog = int(panel.get("municipality_count") or len(projected))
    n_mun_with = sum(1 for r in projected if int(r.get("display_n") or 0) > 0)
    n_mun_assoc = sum(int(r.get("display_n") or 0) for r in projected)
    mw_mun = sum(float(r.get("display_mw") or 0.0) for r in projected)
    aus_mun = sum(int(r.get("display_ausente") or 0) for r in projected)

    nao = list(panel.get("nao_associados") or [])
    if tipo:
        nao = [p for p in nao if str(p.get("tipo") or "") == tipo]
    n_un = len(nao)
    mw_un = sum(
        float(p.get("potencia_fiscalizada_mw") or 0.0)
        for p in nao
        if p.get("potencia_fiscalizada_conhecida")
    )
    aus_un = sum(1 for p in nao if not p.get("potencia_fiscalizada_conhecida"))
    aus_fase = aus_mun + aus_un
    n_fase = n_mun_assoc + n_un
    mw_fase = round(mw_mun + mw_un, 6)
    completa = aus_fase == 0
    scope = f"tipo:{tipo}" if tipo else "todas_tecnologias"
    return {
        "metric_scope": scope,
        "municipality_count": n_mun_catalog,
        "municipality_count_expected": EXPECTED_PR_MUNICIPALITY_COUNT,
        "n_empreendimentos_municipios": n_mun_assoc,
        "n_empreendimentos_nao_associados": n_un,
        "n_empreendimentos_fase": n_fase,
        "n_municipios_com_usinas": n_mun_with,
        "potencia_fiscalizada_mw_municipios": round(mw_mun, 6),
        "potencia_fiscalizada_mw_nao_associados": round(mw_un, 6),
        "potencia_fiscalizada_mw_conhecida_fase": mw_fase,
        "n_potencia_fiscalizada_ausente_fase": aus_fase,
        "soma_cobertura": "completa" if completa else "parcial",
        "soma_rotulo": (
            "capacidade_fiscalizada_conhecida_mw"
            if completa
            else "capacidade_fiscalizada_conhecida_mw_parcial"
        ),
        "nao_associados_limitation_pt": (
            f"{n_un} usina(s) de {scope} não têm município associado, porque "
            "a coordenada do cadastro está ausente, é inválida ou cai fora da "
            "malha municipal. Elas entram no total do estado e ficam de fora "
            "do mapa. Município sem usina no mapa significa nenhuma usina "
            "georreferenciada e vinculada, não ausência comprovada."
        ),
        "totals_caveat_pt": (
            None
            if completa
            else (
                f"Soma parcial no escopo «{scope}»: {aus_fase} registro(s) "
                "sem potência fiscalizada válida."
            )
        ),
        "kpi_caption_pt": (
            f"Números acima: {escopo_em_portugues(scope)}, somados sobre os "
            f"{n_mun_catalog} municípios do Paraná"
            + (
                "."
                if completa
                else ", com cobertura parcial do cadastro neste recorte."
            )
        ),
    }


def escopo_em_portugues(scope: object) -> str:
    """Converte o código interno do recorte em texto para a tela.

    Os códigos («todas_tecnologias», «ufv», «uhe»…) são chaves do cadastro da
    ANEEL e servem ao motor, não a quem lê a página.
    """
    bruto = str(scope or "").strip()
    if not bruto or bruto.lower() in ("todas", "todas_tecnologias"):
        return "todas as tecnologias"
    # O cadastro identifica o recorte por tipo como «tipo:UFV».
    sigla = bruto.split(":", 1)[1].strip().upper() if ":" in bruto else bruto.upper()
    nomes = {
        "UFV": "usinas solares fotovoltaicas",
        "UHE": "usinas hidrelétricas",
        "PCH": "pequenas centrais hidrelétricas",
        "CGH": "centrais geradoras hidrelétricas",
        "UTE": "usinas termelétricas",
        "EOL": "usinas eólicas",
        "CGU": "centrais geradoras undi-elétricas",
    }
    nome = nomes.get(sigla)
    if nome:
        return f"{nome} ({sigla})"
    return bruto.replace("_", " ")


def municipalities_ranked(
    bundle: EnergyPanelBundle,
    *,
    metric: str = "potencia_fiscalizada_mw",
    only_with_plants: bool = True,
    tipo: str | None = None,
    limit: int = 25,
) -> list[dict[str, Any]]:
    """Ranking com MW/contagens no escopo do filtro de tecnologia."""

    rows = [
        project_municipality_metrics(r, tipo=tipo)
        for r in (bundle.panel.get("municipalities") or [])
    ]
    if only_with_plants:
        rows = [r for r in rows if int(r.get("display_n") or 0) > 0]
    if metric == "potencia_fiscalizada_mw":
        rows.sort(key=lambda r: float(r.get("display_mw") or 0.0), reverse=True)
    else:
        rows.sort(key=lambda r: float(r.get(metric) or 0.0), reverse=True)
    return rows[: max(0, limit)]


def compare_municipal_energy(
    bundle: EnergyPanelBundle,
    code_a: str,
    code_b: str,
    *,
    tipo: str | None = None,
) -> dict[str, Any]:
    by_code = {str(r["CD_MUN"]): r for r in (bundle.panel.get("municipalities") or [])}
    raw_a = by_code.get(str(code_a).strip())
    raw_b = by_code.get(str(code_b).strip())
    if raw_a is None or raw_b is None:
        return {
            "ok": False,
            "message": "Código municipal ausente no painel SIGA.",
        }
    a = project_municipality_metrics(raw_a, tipo=tipo)
    b = project_municipality_metrics(raw_b, tipo=tipo)
    scope = a.get("metric_scope") or "todas_tecnologias"
    return {
        "ok": True,
        "a": a,
        "b": b,
        "metric_scope": scope,
        "delta_fiscalizada_mw_a_minus_b": round(
            float(a.get("display_mw") or 0) - float(b.get("display_mw") or 0),
            6,
        ),
        "delta_n_a_minus_b": int(a.get("display_n") or 0)
        - int(b.get("display_n") or 0),
        "disclaimer_pt": (
            "A comparação usa a potência fiscalizada e a contagem de usinas "
            f"de {escopo_em_portugues(scope)}. Potência não é energia "
            "gerada, não inclui a geração distribuída e não indica aptidão "
            "solar. Registro sem potência declarada fica fora da soma, e isso "
            "não quer dizer que a potência seja zero."
        ),
    }


def energy_choropleth_geojson(
    mun_bundle: MunicipalityLayerBundle,
    energy: EnergyPanelBundle,
    *,
    metric: str = "potencia_fiscalizada_mw",
    tipo: str | None = None,
) -> dict[str, Any]:
    """GeoJSON de apresentação com propriedades energéticas (UI leve)."""

    if not mun_bundle.available or not energy.available:
        raise FileNotFoundError("malha ou painel energético indisponível")
    by_code = {
        str(r["CD_MUN"]): project_municipality_metrics(r, tipo=tipo)
        for r in (energy.panel.get("municipalities") or [])
    }
    gdf = mun_bundle.gdf.copy()
    status = []
    metric_vals = []
    n_vals = []
    scopes = []
    for _, row in gdf.iterrows():
        code = str(row["CD_MUN"])
        hit = by_code.get(code) or {}
        status.append(hit.get("status_dados") or "sem_empreendimento")
        if metric == "potencia_fiscalizada_mw":
            metric_vals.append(hit.get("display_mw"))
        else:
            metric_vals.append(hit.get(metric))
        n_vals.append(int(hit.get("display_n") or 0))
        scopes.append(hit.get("metric_scope") or "todas_tecnologias")
    gdf["status_dados"] = status
    gdf[metric] = metric_vals
    gdf["n_empreendimentos"] = n_vals
    gdf["metric_scope"] = scopes
    gdf_plot = gdf.to_crs(epsg=4326)
    return json.loads(gdf_plot.to_json())


def energy_map_html(
    mun_bundle: MunicipalityLayerBundle,
    energy: EnergyPanelBundle,
    *,
    metric: str = "potencia_fiscalizada_mw",
    selected_code: str | None = None,
    fill_opacity: float = 0.55,
    tipo: str | None = None,
) -> str:
    try:
        import folium
        from branca.colormap import LinearColormap
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("folium necessário: pip install 'napi-geoai[ui]'") from exc

    data = energy_choropleth_geojson(mun_bundle, energy, metric=metric, tipo=tipo)
    values = [
        float(f["properties"].get(metric) or 0)
        for f in data.get("features") or []
        if (f.get("properties") or {}).get("status_dados") == "agregado"
    ]
    vmax = max(values) if values else 1.0
    scope = f"tipo {tipo}" if tipo else "todas as tecnologias"
    cmap = LinearColormap(
        colors=["#f7fbff", "#6baed6", "#08306b"],
        vmin=0.0,
        vmax=vmax if vmax > 0 else 1.0,
        caption=(f"Capacidade fiscalizada conhecida (MW) — escopo: {scope}"),
    )

    import geopandas as gpd

    gdf = gpd.GeoDataFrame.from_features(data["features"], crs="EPSG:4326")
    minx, miny, maxx, maxy = gdf.total_bounds
    fmap = folium.Map(
        location=[(miny + maxy) / 2, (minx + maxx) / 2],
        zoom_start=7,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    def style_fn(feat: dict[str, Any]) -> dict[str, Any]:
        props = feat.get("properties") or {}
        code = str(props.get("CD_MUN") or "")
        status = props.get("status_dados")
        selected = selected_code and code == str(selected_code)
        if status != "agregado":
            base = {
                "fillColor": "#e2e8f0",
                "color": "#94a3b8",
                "weight": 0.6,
                "fillOpacity": 0.25,
            }
        else:
            val = float(props.get(metric) or 0.0)
            base = {
                "fillColor": cmap(val),
                "color": "#0b2545",
                "weight": 0.7,
                "fillOpacity": fill_opacity,
            }
        if selected:
            base["color"] = "#c45c26"
            base["weight"] = 2.5
            base["fillOpacity"] = min(fill_opacity + 0.2, 0.9)
        return base

    folium.GeoJson(
        data=data,
        name="Capacidade fiscalizada SIGA (MW)",
        style_function=style_fn,
        tooltip=folium.GeoJsonTooltip(
            fields=[
                "NM_MUN",
                "CD_MUN",
                "n_empreendimentos",
                metric,
                "status_dados",
                "metric_scope",
            ],
            aliases=[
                "Município",
                "Código",
                "Nº empreendimentos (escopo)",
                "MW fiscalizada conhecida",
                "Status dados",
                "Escopo métrica",
            ],
        ),
    ).add_to(fmap)
    cmap.add_to(fmap)
    if selected_code:
        hit = gdf[gdf["CD_MUN"].astype(str) == str(selected_code)]
        if not hit.empty:
            b = hit.total_bounds
            fmap.fit_bounds([[b[1], b[0]], [b[3], b[2]]], padding=(28, 28))
        else:
            fmap.fit_bounds([[miny, minx], [maxy, maxx]], padding=(12, 12))
    else:
        fmap.fit_bounds([[miny, minx], [maxy, maxx]], padding=(12, 12))
    try:
        from branca.element import Element

        fmap.get_root().html.add_child(
            Element(
                "<style>html,body{margin:0;background:#e8eef5;}"
                ".leaflet-container{background:#e8eef5!important;}</style>"
            )
        )
    except Exception:  # pragma: no cover
        pass
    return fmap.get_root().render()


def plants_table_path(repo_root: Path | None = None) -> Path:
    root = repo_root or repo_root_from_here()
    return derived_dir(root) / "siga_pr_operacao_plants.json"
