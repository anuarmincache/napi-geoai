"""Apresentação das termelétricas do Paraná, separadas por combustível.

A ANEEL registra a termelétrica como uma tecnologia só, ``UTE``. O que
separa um biodigestor de granja de uma térmica a gás natural é o
combustível, e ele vem em uma coluna à parte do cadastro. Este módulo
expõe essa coluna, que é o que permite ver o biogás.

Dois cadastros entram, e eles não se somam:

- **rede**: SIGA, geração centralizada, potência fiscalizada em MW.
- **consumo próprio**: MMGD, geração distribuída, potência instalada em kW.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from geoai.portal.formatos import rotulo_combustivel
from geoai.portal.municipal_explorer import MunicipalityLayerBundle
from geoai.portal.paths import repo_root_from_here

__all__ = [
    "COR_GRUPO",
    "TermeletricasBundle",
    "fontes_do_grupo",
    "grupos_do_cadastro",
    "load_termeletricas_bundle",
    "municipios_da_fonte",
    "termeletricas_attribution_lines",
    "termeletricas_map_html",
]

#: Uma cor por grupo. Conferidas no validador de paleta exigindo separação
#: entre todos os pares, não só entre vizinhos, porque no mapa qualquer
#: município pode encostar em qualquer outro. Separação mínima para
#: deuteranopia: ΔE 16,8.
COR_GRUPO: dict[str, str] = {
    "Biomassa": "#008a17",
    "Biogás": "#00b894",
    "Fóssil": "#6a4ce2",
    "Não classificado": "#55655a",
}

CADASTROS = ("rede", "consumo_proprio")

ROTULO_CADASTRO = {
    "rede": "Vai para a rede",
    "consumo_proprio": "Consumo próprio",
}


@dataclass(frozen=True)
class TermeletricasBundle:
    """Painel carregado, com proveniência ao lado."""

    available: bool
    panel: dict[str, Any]
    provenance: dict[str, Any]
    quality: dict[str, Any]
    missing_reason_pt: str | None = None


def _ler(caminho: Path) -> dict[str, Any]:
    if not caminho.is_file():
        return {}
    return json.loads(caminho.read_text(encoding="utf-8"))


def load_termeletricas_bundle(root: Path | None = None) -> TermeletricasBundle:
    raiz = root or repo_root_from_here()
    base = raiz / "data" / "derived"
    painel = _ler(base / "termeletricas_pr_panel.json")
    if not painel:
        return TermeletricasBundle(
            available=False,
            panel={},
            provenance={},
            quality={},
            missing_reason_pt=(
                "O painel das termelétricas ainda não foi preparado nesta "
                "cópia do repositório."
            ),
        )
    return TermeletricasBundle(
        available=True,
        panel=painel,
        provenance=_ler(base / "termeletricas_pr.provenance.json"),
        quality=_ler(base / "termeletricas_pr.quality.json"),
    )


def _chave_potencia(cadastro: str) -> str:
    return "mw" if cadastro == "rede" else "kw"


def unidade(bundle: TermeletricasBundle, cadastro: str) -> str:
    return str((bundle.panel.get(cadastro) or {}).get("unidade") or "")


def grupos_do_cadastro(
    bundle: TermeletricasBundle, cadastro: str
) -> list[tuple[str, int, float]]:
    """Soma por grupo: nome, número de unidades e potência."""

    chave = _chave_potencia(cadastro)
    soma: dict[str, list[float]] = {}
    for dados in ((bundle.panel.get(cadastro) or {}).get("por_fonte") or {}).values():
        linha = soma.setdefault(dados.get("grupo") or "Não classificado", [0, 0.0])
        linha[0] += int(dados.get("n") or 0)
        linha[1] += float(dados.get(chave) or 0.0)
    return sorted(
        ((g, int(v[0]), v[1]) for g, v in soma.items()), key=lambda x: -x[2]
    )


def fontes_do_grupo(
    bundle: TermeletricasBundle, cadastro: str, grupo: str
) -> list[tuple[str, int, float]]:
    """Combustíveis de um grupo: nome, número de unidades e potência."""

    chave = _chave_potencia(cadastro)
    saida = [
        (fonte, int(d.get("n") or 0), float(d.get(chave) or 0.0))
        for fonte, d in (
            (bundle.panel.get(cadastro) or {}).get("por_fonte") or {}
        ).items()
        if (d.get("grupo") or "Não classificado") == grupo
    ]
    return sorted(saida, key=lambda x: -x[2])


def municipios_da_fonte(
    bundle: TermeletricasBundle, cadastro: str, fonte: str
) -> dict[str, dict[str, float]]:
    """Município por município, para um combustível. Código IBGE como chave."""

    chave = _chave_potencia(cadastro)
    saida: dict[str, dict[str, float]] = {}
    por_mun = (bundle.panel.get(cadastro) or {}).get("por_municipio") or {}
    for codigo, fontes in por_mun.items():
        celula = fontes.get(fonte)
        if not celula:
            continue
        saida[str(codigo)] = {
            "n": int(celula.get("n") or 0),
            "potencia": float(celula.get(chave) or 0.0),
        }
    return saida


def termeletricas_attribution_lines(bundle: TermeletricasBundle) -> tuple[str, ...]:
    if not bundle.available:
        return ()
    prov, qual = bundle.provenance, bundle.quality
    linhas = [
        str(prov.get("attribution_pt") or ""),
        f"Licença: {prov.get('license_note') or ''}",
        "Cada usina foi associada ao seu município pela coordenada do "
        "cadastro, sobre a Malha Municipal do IBGE, no QGIS.",
        f"Termelétricas em operação no Paraná: "
        f"{qual.get('siga_termeletricas_operacao')}, das quais "
        f"{qual.get('siga_com_municipio')} com município associado.",
        f"Instalações de geração distribuída: {qual.get('mmgd_instalacoes')} "
        f"em {qual.get('mmgd_municipios')} municípios.",
        f"Impressão digital do arquivo do SIGA: "
        f"{str(prov.get('siga_sha256'))[:16]}…",
    ]
    if prov.get("mmgd_recorte_nota_pt"):
        linhas.append(str(prov["mmgd_recorte_nota_pt"]))
    return tuple(linha for linha in linhas if linha.strip())


def termeletricas_map_html(
    mun_bundle: MunicipalityLayerBundle,
    bundle: TermeletricasBundle,
    cadastro: str,
    fonte: str,
    *,
    cor: str,
    unidade_texto: str,
    fill_opacity: float = 0.72,
) -> str:
    """Mapa de um combustível só, em escala de intensidade da cor do grupo.

    Uma cor por vez é proposital: cinco cores de grupo no mesmo mapa não
    passam no teste de separação para daltonismo, porque no mapa qualquer
    município pode encostar em qualquer outro. Com um combustível por vez,
    a cor identifica o grupo e a intensidade informa a grandeza.
    """

    try:
        import folium
        from branca.colormap import LinearColormap
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("folium necessário: pip install 'napi-geoai[ui]'") from exc
    if not mun_bundle.available or not bundle.available:
        raise FileNotFoundError("malha ou painel de termelétricas indisponível")

    dados = municipios_da_fonte(bundle, cadastro, fonte)
    gdf = mun_bundle.gdf.to_crs(epsg=4326).copy()

    valores: list[float] = []
    textos: list[str] = []
    tem: list[bool] = []
    for codigo in gdf["CD_MUN"].astype(str):
        celula = dados.get(codigo)
        if celula:
            valores.append(celula["potencia"])
            plural = "" if celula["n"] == 1 else "s"
            textos.append(
                f"{celula['potencia']:,.2f} {unidade_texto} · "
                f"{celula['n']} unidade{plural}".replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
            )
            tem.append(True)
        else:
            valores.append(0.0)
            textos.append("nenhuma unidade deste combustível")
            tem.append(False)
    gdf["valor"] = valores
    gdf["texto"] = textos
    gdf["tem"] = tem

    conhecidos = [v for v, ok in zip(valores, tem, strict=True) if ok]
    vmax = max(conhecidos) if conhecidos else 1.0
    cmap = LinearColormap(
        colors=["#ffffff", cor],
        vmin=0.0,
        vmax=vmax if vmax > 0 else 1.0,
        caption=f"{rotulo_combustivel(fonte)} ({unidade_texto})",
    )

    minx, miny, maxx, maxy = gdf.total_bounds
    fmap = folium.Map(
        location=[(miny + maxy) / 2, (minx + maxx) / 2],
        zoom_start=7,
        tiles="OpenStreetMap",
        control_scale=True,
    )

    def estilo(feat: dict[str, Any]) -> dict[str, Any]:
        props = feat.get("properties") or {}
        if props.get("tem"):
            return {
                "fillColor": cmap(float(props.get("valor") or 0.0)),
                "color": "#334155",
                "weight": 0.7,
                "fillOpacity": fill_opacity,
            }
        # Ausência fica visualmente distinta de zero: cinza tracejado.
        return {
            "fillColor": "#e2e8f0",
            "color": "#94a3b8",
            "weight": 0.5,
            "fillOpacity": 0.3,
            "dashArray": "3",
        }

    folium.GeoJson(
        data=json.loads(gdf.to_json()),
        name=rotulo_combustivel(fonte),
        style_function=estilo,
        tooltip=folium.GeoJsonTooltip(
            fields=["NM_MUN", "CD_MUN", "texto"],
            aliases=["Município", "Código IBGE", rotulo_combustivel(fonte)],
        ),
    ).add_to(fmap)
    cmap.add_to(fmap)
    fmap.fit_bounds([[miny, minx], [maxy, maxx]])
    return fmap.get_root().render()
